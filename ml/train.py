"""
Train the AI CyberShield models.

    python -m ml.train                         # demo mode: synthetic dataset (auto-generated)
    python -m ml.train --urls my_urls.csv      # real data: CSV with columns  text,label  (1=malicious)
                      --sms my_sms.csv --emails my_emails.csv

Models
  * URL   : 35 lexical features  -> RandomForestClassifier
  * SMS   : TF-IDF(1-2 grams) + stylometric features -> LogisticRegression
  * Email : TF-IDF(1-2 grams) + stylometric features -> LogisticRegression
Artifacts are saved with joblib in ml/models/, metrics in ml/models/metrics.json.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import FunctionTransformer, MaxAbsScaler

from ml.text_features import damp, preprocess_text, text_stats
from ml.url_features import FEATURE_NAMES, vectorize

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
MODELS = ROOT / "models"
SAMPLE_CASES = ROOT.parent / "sample_data" / "test_cases.json"
MODEL_VERSION = "1.0.0"


def _load(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.dropna(subset=["text", "label"]).drop_duplicates("text")
    df["label"] = df["label"].astype(int)
    return df


def _metrics(y_true, proba, thr=0.5) -> dict:
    pred = (proba >= thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, pred, labels=[0, 1]).ravel()
    return {
        "accuracy": round(accuracy_score(y_true, pred), 4), "precision": round(precision_score(y_true, pred, zero_division=0), 4),
        "recall": round(recall_score(y_true, pred, zero_division=0), 4), "f1": round(f1_score(y_true, pred, zero_division=0), 4),
        "roc_auc": round(float(roc_auc_score(y_true, proba)), 4),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def build_text_pipeline() -> Pipeline:
    features = FeatureUnion([
        ("tfidf", TfidfVectorizer(preprocessor=preprocess_text, ngram_range=(1, 2), min_df=2, max_features=20000,
                                  sublinear_tf=True, strip_accents="unicode", token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z']+\b")),
        ("stats", Pipeline([("f", FunctionTransformer(text_stats)), ("scale", MaxAbsScaler()), ("damp", FunctionTransformer(damp))])),
    ])
    return Pipeline([("features", features), ("clf", LogisticRegression(C=3.0, class_weight="balanced", max_iter=2000, random_state=42))])


def train_url(df: pd.DataFrame, source: str) -> dict:
    X = vectorize(df["text"].tolist())
    y = df["label"].values
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    clf = RandomForestClassifier(n_estimators=250, min_samples_leaf=2, class_weight="balanced", random_state=42, n_jobs=-1)
    clf.fit(Xtr, ytr)
    m = _metrics(yte, clf.predict_proba(Xte)[:, 1])
    cv = cross_val_score(RandomForestClassifier(n_estimators=100, min_samples_leaf=2, class_weight="balanced", random_state=1, n_jobs=-1),
                         Xtr, ytr, cv=StratifiedKFold(5, shuffle=True, random_state=1), scoring="f1")
    m.update({"cv_f1_mean": round(float(cv.mean()), 4), "cv_f1_std": round(float(cv.std()), 4)})
    # "refit" on all data for the shipped model
    clf.fit(X, y)
    baseline = np.median(X[y == 0], axis=0)
    importances = sorted(zip(FEATURE_NAMES, clf.feature_importances_), key=lambda t: -t[1])[:12]
    artifact = {"model": clf, "feature_names": FEATURE_NAMES, "baseline": baseline}
    meta = {"algorithm": "RandomForestClassifier (250 trees)", "n_samples": int(len(df)), "n_features": len(FEATURE_NAMES),
            "metrics": m, "top_features": [{"name": n, "importance": round(float(i), 4)} for n, i in importances], "data_source": source}
    return artifact, meta


def train_text(df: pd.DataFrame, source: str) -> dict:
    X, y = df["text"].tolist(), df["label"].values
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    pipe = build_text_pipeline().fit(Xtr, ytr)
    m = _metrics(yte, pipe.predict_proba(Xte)[:, 1])
    cv = cross_val_score(build_text_pipeline(), Xtr, ytr, cv=StratifiedKFold(5, shuffle=True, random_state=1), scoring="f1")
    m.update({"cv_f1_mean": round(float(cv.mean()), 4), "cv_f1_std": round(float(cv.std()), 4)})
    pipe = build_text_pipeline().fit(X, y)
    feats = pipe.named_steps["features"]
    names = list(feats.transformer_list[0][1].get_feature_names_out()) + list(
        __import__("ml.text_features", fromlist=["STAT_NAMES"]).STAT_NAMES)
    coef = pipe.named_steps["clf"].coef_[0]
    order = np.argsort(coef)
    top_pos = [{"term": names[i], "weight": round(float(coef[i]), 3)} for i in order[::-1][:12]]
    top_neg = [{"term": names[i], "weight": round(float(coef[i]), 3)} for i in order[:12]]
    artifact = {"model": pipe, "feature_names": names}
    meta = {"algorithm": "TF-IDF (1-2 grams) + stylometric features -> LogisticRegression", "n_samples": int(len(df)),
            "n_features": len(names), "metrics": m, "top_scam_terms": top_pos, "top_legit_terms": top_neg, "data_source": source}
    return artifact, meta


def independent_check(artifacts: dict) -> dict:
    """Accuracy on hand-written cases that were NOT produced by the synthetic generator."""
    if not SAMPLE_CASES.exists():
        return {}
    from ml import predictor
    predictor.reload(artifacts)
    cases = json.loads(SAMPLE_CASES.read_text(encoding="utf-8"))
    out = {}
    for kind in ("url", "email", "sms"):
        rows = cases.get(kind, [])
        ok = 0
        for r in rows:
            p = predictor.predict_proba(kind, r["text"])
            ok += int((p >= 0.5) == (r["expected"] == "malicious"))
        out[kind] = {"n": len(rows), "correct": ok, "accuracy": round(ok / max(len(rows), 1), 3)}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--urls"), ap.add_argument("--sms"), ap.add_argument("--emails")
    ap.add_argument("--regenerate", action="store_true", help="re-create the synthetic CSVs")
    a = ap.parse_args()

    if a.regenerate or not (DATA / "urls.csv").exists():
        from ml.data.generate_dataset import generate_all
        generate_all()
    MODELS.mkdir(exist_ok=True)
    t0 = time.time()
    sources = {}
    frames = {}
    for key, custom, default in (("url", a.urls, "urls.csv"), ("sms", a.sms, "sms.csv"), ("email", a.emails, "emails.csv")):
        path = Path(custom) if custom else DATA / default
        frames[key] = _load(path)
        if not custom:
            sources[key] = "synthetic"
        elif "source" in frames[key].columns and frames[key]["source"].astype(str).str.contains("synthetic").any():
            sources[key] = "real+synthetic"      # real public data blended with synthetic augmentation
        else:
            sources[key] = "user-supplied"
    demo_mode = any(s == "synthetic" for s in sources.values())

    arts, metas = {}, {}
    arts["url"], metas["url"] = train_url(frames["url"], sources["url"])
    arts["sms"], metas["sms"] = train_text(frames["sms"], sources["sms"])
    arts["email"], metas["email"] = train_text(frames["email"], sources["email"])
    for k, art in arts.items():
        joblib.dump(art, MODELS / f"{k}_model.joblib", compress=3)
    checks = independent_check(arts)
    for k in metas:
        if k in checks:
            metas[k]["independent_check"] = checks[k]
    report = {
        "version": MODEL_VERSION, "demo_mode": demo_mode, "trained_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "data_sources": sources, "models": metas,
        "disclaimer": ("Real public data (blended with synthetic augmentation where noted): "
                       + ", ".join(f"{k}={v}" for k, v in sources.items())
                       + ". Probabilistic results - validate before relying on them."),
    }
    (MODELS / "metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v["metrics"] for k, v in metas.items()}, indent=2))
    print("independent hand-written checks:", json.dumps(checks))
    print(f"done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
