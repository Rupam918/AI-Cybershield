"""Train the three AI CyberShield models and write model_card.json.

Usage (from the backend/ folder):
    python -m ml.train                       # demo mode, synthetic data
    python -m ml.train --urls-csv urls.csv   # real data: columns url,label  (label 1 = phishing)
                      --emails-csv e.csv     # columns text,label
                      --sms-csv s.csv        # columns text,label
An optional `group` column enables the stricter held-out-group evaluation.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from ml import dataset as ds
from ml.features import FEATURE_NAMES, InvalidURL, extract_url_features, normalize_url
from ml.text_utils import tokenizer

MODELS_DIR = Path(__file__).resolve().parent / "models"
DATA_DIR = ds.DATA_DIR
SEED = 42


def _metrics(y_true, y_pred, y_prob) -> dict:
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
        "false_positive_rate": round(float(fp / max(fp + tn, 1)), 4),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "n_test": int(len(y_true)),
    }


def _evaluate(make_model, X, y, groups):
    """Return metrics for (a) random stratified split and (b) held-out groups."""
    out = {}
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=SEED)
    m = make_model().fit(Xtr, ytr)
    out["random_split"] = _metrics(yte, m.predict(Xte), m.predict_proba(Xte)[:, 1])
    if groups is not None and len(set(groups)) >= 4:
        gss = GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=SEED)
        tr, te = next(gss.split(X, y, groups))
        if len(set(np.asarray(y)[tr])) == 2 and len(set(np.asarray(y)[te])) == 2:
            Xa = X.iloc[tr] if hasattr(X, "iloc") else [X[i] for i in tr]
            Xb = X.iloc[te] if hasattr(X, "iloc") else [X[i] for i in te]
            m2 = make_model().fit(Xa, np.asarray(y)[tr])
            out["held_out_groups"] = _metrics(np.asarray(y)[te], m2.predict(Xb), m2.predict_proba(Xb)[:, 1])
            out["held_out_groups"]["groups_in_test"] = sorted(set(np.asarray(groups)[te]))
    return out


# ------------------------------------------------------------------ URL model
def url_matrix(urls):
    rows, keep = [], []
    for i, u in enumerate(urls):
        try:
            url, _ = normalize_url(u)
            f = extract_url_features(url)
            rows.append([f[n] for n in FEATURE_NAMES]); keep.append(i)
        except InvalidURL:
            continue
    return np.array(rows, dtype=float), keep


def make_url_model():
    return Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(C=0.5, max_iter=3000, random_state=SEED))])


def train_url(df: pd.DataFrame) -> tuple[Pipeline, dict]:
    X, keep = url_matrix(df["url"].tolist())
    y = df["label"].to_numpy()[keep]
    groups = df["group"].to_numpy()[keep] if "group" in df else None
    ev = _evaluate(make_url_model, pd.DataFrame(X, columns=FEATURE_NAMES), y, groups)
    # reference comparison: non-linear model on the same split (not deployed - less explainable)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=SEED)
    rf = RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=-1).fit(Xtr, ytr)
    ev["reference_random_forest_random_split"] = _metrics(yte, rf.predict(Xte), rf.predict_proba(Xte)[:, 1])
    model = make_url_model().fit(X, y)
    coefs = sorted(zip(FEATURE_NAMES, model.named_steps["clf"].coef_[0]), key=lambda t: -abs(t[1]))
    return model, {"evaluation": ev, "n_samples": int(len(y)), "top_coefficients": [{"feature": f, "coef": round(float(c), 3)} for f, c in coefs[:10]]}


# ------------------------------------------------------------------ text models
def make_text_model():
    return Pipeline([
        ("tfidf", TfidfVectorizer(tokenizer=tokenizer, lowercase=False, token_pattern=None, ngram_range=(1, 2), sublinear_tf=True, min_df=2)),
        ("clf", LogisticRegression(C=4.0, max_iter=3000, random_state=SEED)),
    ])


def train_text(df: pd.DataFrame) -> tuple[Pipeline, dict]:
    texts = pd.Series(df["text"].astype(str).tolist())
    y = df["label"].to_numpy()
    groups = df["group"].to_numpy() if "group" in df else None
    ev = _evaluate(make_text_model, texts, y, groups)
    model = make_text_model().fit(texts, y)
    names = np.array(model.named_steps["tfidf"].get_feature_names_out())
    coef = model.named_steps["clf"].coef_[0]
    order = np.argsort(coef)
    info = {
        "evaluation": ev, "n_samples": int(len(y)), "vocabulary_size": int(len(names)),
        "top_scam_terms": [{"term": names[i], "coef": round(float(coef[i]), 2)} for i in order[::-1][:12]],
        "top_legit_terms": [{"term": names[i], "coef": round(float(coef[i]), 2)} for i in order[:12]],
    }
    return model, info


# ------------------------------------------------------------------ orchestration
def _load(path: str | None, fallback_name: str, generator, required: list[str]):
    if path:
        df = pd.read_csv(path)
        missing = [c for c in required if c not in df.columns]
        if missing:
            raise SystemExit(f"{path}: missing column(s) {missing}")
        return df, False
    f = DATA_DIR / fallback_name
    if f.exists():
        return pd.read_csv(f), True
    df = generator()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(f, index=False)
    return df, True


def train_all(urls_csv=None, emails_csv=None, sms_csv=None, verbose=True) -> dict:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    card = {
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sklearn_version": sklearn.__version__,
        "thresholds": {"safe_below": 35, "high_risk_from": 70},
        "models": {},
    }
    jobs = [
        ("url", urls_csv, "sample_urls.csv", ds.generate_url_dataset, ["url", "label"], train_url,
         "Logistic Regression on 30 lexical URL features (standardised)"),
        ("email", emails_csv, "sample_emails.csv", ds.generate_email_dataset, ["text", "label"], train_text,
         "TF-IDF (1-2 grams) + Logistic Regression"),
        ("sms", sms_csv, "sample_sms.csv", ds.generate_sms_dataset, ["text", "label"], train_text,
         "TF-IDF (1-2 grams) + Logistic Regression"),
    ]
    for name, path, fallback, gen, req, trainer, algo in jobs:
        df, synthetic = _load(path, fallback, gen, req)
        model, info = trainer(df)
        joblib.dump(model, MODELS_DIR / f"{name}_model.joblib")
        info.update({
            "algorithm": algo,
            "demo_mode": synthetic,
            "data_source": "Synthetic demo dataset generated by ml/dataset.py (NOT real-world data)" if synthetic else f"User supplied: {Path(path).name}",
            "production_grade": False,
        })
        card["models"][name] = info
        if verbose:
            ev = info["evaluation"]
            rs = ev["random_split"]
            hg = ev.get("held_out_groups")
            print(f"[{name}] n={info['n_samples']} random-split acc={rs['accuracy']} f1={rs['f1']} auc={rs['roc_auc']}"
                  + (f" | held-out-groups acc={hg['accuracy']} f1={hg['f1']} recall={hg['recall']}" if hg else ""))
    (MODELS_DIR / "model_card.json").write_text(json.dumps(card, indent=2))
    return card


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--urls-csv"); ap.add_argument("--emails-csv"); ap.add_argument("--sms-csv")
    ap.add_argument("--regenerate-data", action="store_true", help="rebuild the synthetic CSVs first")
    a = ap.parse_args()
    if a.regenerate_data:
        ds.write_all()
    train_all(a.urls_csv, a.emails_csv, a.sms_csv)
    print("models + model_card.json written to", MODELS_DIR)
