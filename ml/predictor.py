"""Inference + explainability for the trained models (model-level, no I/O besides loading joblib files)."""
from __future__ import annotations

import json
import re
import threading
from pathlib import Path

import joblib
import numpy as np

from ml.text_features import MONEY_RE, STAT_LABELS, STAT_NAMES, extract_urls
from ml.url_features import FEATURE_NAMES, describe_feature, extract_features

MODELS_DIR = Path(__file__).resolve().parent / "models"
_lock = threading.Lock()
_cache: dict[str, dict] = {}


def models_ready() -> bool:
    return all((MODELS_DIR / f"{k}_model.joblib").exists() for k in ("url", "sms", "email"))


def reload(artifacts: dict | None = None):
    with _lock:
        _cache.clear()
        if artifacts:
            _cache.update(artifacts)


def _get(kind: str) -> dict:
    with _lock:
        if kind not in _cache:
            _cache[kind] = joblib.load(MODELS_DIR / f"{kind}_model.joblib")
        return _cache[kind]


def model_report() -> dict:
    p = MODELS_DIR / "metrics.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def predict_proba(kind: str, text: str) -> float:
    art = _get(kind)
    if kind == "url":
        x = np.array([[extract_features(text)[n] for n in FEATURE_NAMES]])
        return float(art["model"].predict_proba(x)[0, 1])
    return float(art["model"].predict_proba([text])[0, 1])


# ----------------------------------------------------------------------------- URL model
def explain_url(url: str, top_k: int = 8) -> dict:
    art = _get("url")
    rf, baseline = art["model"], art["baseline"]
    feats = extract_features(url)
    x = np.array([[feats[n] for n in FEATURE_NAMES]])
    p = float(rf.predict_proba(x)[0, 1])
    votes = np.array([t.predict_proba(x)[0, 1] for t in rf.estimators_])
    side = votes >= 0.5
    agreement = float((side == (p >= 0.5)).mean())
    confidence = (max(p, 1 - p) + agreement) / 2

    # model-agnostic explanation: replace one feature at a time with the "typical legitimate" value
    pert = np.repeat(x, len(FEATURE_NAMES), axis=0)
    for i in range(len(FEATURE_NAMES)):
        pert[i, i] = baseline[i]
    p_alt = rf.predict_proba(pert)[:, 1]
    deltas = p - p_alt
    indicators = []
    for i in np.argsort(-np.abs(deltas)):
        d = float(deltas[i])
        if abs(d) < 0.01 or len(indicators) >= top_k:
            break
        name = FEATURE_NAMES[i]
        label, text = describe_feature(name, x[0, i], d > 0)
        indicators.append({
            "name": name, "label": label, "description": text, "value": round(float(x[0, i]), 3),
            "impact": round(d * 100, 1), "direction": "increase" if d > 0 else "decrease", "source": "model",
        })
    return {"probability": p, "confidence": confidence, "indicators": indicators, "features": feats, "impact_unit": "risk points"}


# ----------------------------------------------------------------------------- text models
_STOP = {"a", "an", "the", "be", "is", "are", "to", "of", "our", "your", "you", "we", "in", "on", "at", "it", "and", "or", "for", "with", "this", "that", "as", "by", "will", "have", "has", "if", "so", "do", "me", "my", "i"}
_TOKEN_LABELS = {"urltoken": "a link", "moneytoken": "a money amount", "numtoken": "a long number"}


def explain_text(kind: str, text: str, top_k: int = 10) -> dict:
    art = _get(kind)
    pipe = art["model"]
    feats, clf = pipe.named_steps["features"], pipe.named_steps["clf"]
    names = art["feature_names"]
    x = feats.transform([text])
    xv = x.toarray()[0] if hasattr(x, "toarray") else np.asarray(x)[0]
    coef = clf.coef_[0]
    contrib = coef * xv
    z = float(clf.intercept_[0] + contrib.sum())
    p = float(_sigmoid(z))

    # coverage of the message by the model's vocabulary -> lowers confidence for unfamiliar text
    tfidf = feats.transformer_list[0][1]
    from ml.text_features import preprocess_text
    toks = re.findall(r"(?u)\b[a-zA-Z][a-zA-Z']+\b", preprocess_text(text))
    vocab = tfidf.vocabulary_
    coverage = (sum(t in vocab for t in toks) / len(toks)) if toks else 0.0
    conf = max(p, 1 - p) * (0.7 + 0.3 * min(1.0, coverage / 0.6))
    if len(toks) < 5:
        conf *= 0.85

    # Linear model => each feature's contribution to the log-odds is exact (coef * value).
    # We report it as a share of all evidence so it stays readable even when p saturates near 0/1.
    total = float(np.abs(contrib).sum()) or 1.0
    indicators, highlights = [], []
    for j in np.argsort(-np.abs(contrib)):
        c = float(contrib[j])
        if c == 0 or len(indicators) >= top_k:
            break
        term = names[j]
        if term in _STOP:  # bare function words ("be", "our") are noise to a human reader
            continue
        delta = c / total * 100
        if abs(delta) < 1.0:
            continue
        direction = "increase" if c > 0 else "decrease"
        if term in STAT_NAMES:
            label = STAT_LABELS[term]
            desc = f"Style feature: {label.lower()} {'raises' if c > 0 else 'lowers'} the scam likelihood in the trained model."
        else:
            shown = " ".join(_TOKEN_LABELS.get(w, w) for w in term.split())
            label = f"“{shown}”"
            desc = (f"The phrase “{shown}” appears in your text and is statistically associated with "
                    f"{'scam / phishing' if c > 0 else 'legitimate'} messages in the training data.")
        indicators.append({"name": term, "label": label, "description": desc, "value": round(float(xv[j]), 3),
                           "impact": round(delta, 1), "direction": direction, "source": "model"})
        if c > 0 and term not in STAT_NAMES:
            highlights.extend(_locate(term, text, delta))
    return {"probability": p, "confidence": float(conf), "indicators": indicators, "highlights": highlights, "coverage": round(coverage, 3), "impact_unit": "% of evidence"}


def _locate(term: str, text: str, weight: float) -> list[dict]:
    words = term.split()
    spans = []
    if words == ["urltoken"]:
        spans = [(s, e) for _, s, e in extract_urls(text)]
    elif words == ["moneytoken"]:
        spans = [(m.start(), m.end()) for m in MONEY_RE.finditer(text)]
    elif "numtoken" in words or "urltoken" in words or "moneytoken" in words:
        return []
    else:
        pat = r"\b" + r"\W+".join(re.escape(w) for w in words) + r"\b"
        spans = [(m.start(), m.end()) for m in re.finditer(pat, text, flags=re.I)]
    return [{"start": s, "end": e, "text": text[s:e], "category": "model", "source": "model", "weight": round(weight, 1)} for s, e in spans[:3]]
