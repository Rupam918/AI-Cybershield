"""Inference + explainability layer on top of the trained scikit-learn pipelines.

Risk score  = model probability of "phishing / scam" x 100  (0-100)
Confidence  = how decisive the model is, max(p, 1-p), reduced when the input looks
              unlike the training data (low vocabulary coverage, extreme feature values,
              very short text).  It is *not* the same thing as the risk score.
Explanation = exact linear contributions of the logistic-regression models
              (coefficient x feature value), so every indicator really influenced the score.
"""
from __future__ import annotations

import json
import threading
from pathlib import Path

import joblib
import numpy as np

from ml.features import (FEATURE_INFO, FEATURE_NAMES, BRANDS, InvalidURL, extract_url_features, normalize_url,
                         private_or_local_host, registered_domain)
from ml.text_utils import categorize, extract_urls, lexicon_summary, sender_domain, tokenize_with_spans

MODELS_DIR = Path(__file__).resolve().parent / "models"
SAFE_BELOW, HIGH_FROM = 35, 70

DEMO_DISCLAIMER = ("DEMO MODE: this model was trained on a synthetic demonstration dataset. Results are indicative only, "
                   "are not production-grade, and can contain false positives and false negatives.")


def level_for(score: int) -> str:
    return "Safe" if score < SAFE_BELOW else "Suspicious" if score < HIGH_FROM else "High Risk"


def _confidence(p: float, coverage: float = 1.0, outlier: bool = False, short: bool = False) -> int:
    conf = max(p, 1 - p) * 100 * (0.7 + 0.3 * min(max(coverage, 0.0), 1.0))
    if outlier:
        conf *= 0.9
    if short:
        conf *= 0.8
    return int(round(min(conf, 99)))


REASSURE = {
    "uses_https": (lambda v: v == 1, "Uses HTTPS", "The link uses encrypted HTTPS (a weak positive signal on its own)."),
    "suspicious_tld": (lambda v: v == 0, "Common top-level domain", "The domain ends in a TLD that is not typically abused."),
    "is_ip_host": (lambda v: v == 0, "Domain name used (not a raw IP)", "The link uses a registered domain name rather than an IP address."),
    "keyword_hits": (lambda v: v == 0, "No sensitive keywords", "The URL does not contain phishing-style keywords such as login, verify or secure."),
    "hyphens_in_host": (lambda v: v == 0, "No hyphens in domain", "The domain has no hyphen-chained words."),
    "domain_entropy": (lambda v: v < 3.0, "Readable domain name", "The domain looks like a pronounceable name, not a random string."),
    "subdomain_count": (lambda v: v <= 1, "Simple sub-domain structure", "The host has at most one sub-domain level."),
    "special_chars": (lambda v: v <= 2, "Few special characters", "The URL is clean and contains few special characters."),
    "url_length": (lambda v: v < 60, "Short URL", "The URL is short and easy to inspect."),
}


class Analyzer:
    def __init__(self, models_dir: Path | None = None):
        self.dir = Path(models_dir) if models_dir else MODELS_DIR
        self._lock = threading.Lock()
        self._models: dict = {}
        self._card: dict | None = None

    # ------------------------------------------------------------ loading
    def ensure_models(self) -> None:
        with self._lock:
            if self._models:
                return
            needed = [self.dir / f"{n}_model.joblib" for n in ("url", "email", "sms")]
            if not all(p.exists() for p in needed) or not (self.dir / "model_card.json").exists():
                from ml.train import train_all  # lazy: training on first run
                train_all(verbose=False)
            for n in ("url", "email", "sms"):
                self._models[n] = joblib.load(self.dir / f"{n}_model.joblib")
            self._card = json.loads((self.dir / "model_card.json").read_text())

    def model_card(self) -> dict:
        self.ensure_models()
        return self._card or {}

    def _demo(self, kind: str) -> bool:
        return bool(self.model_card().get("models", {}).get(kind, {}).get("demo_mode", True))

    def _model_meta(self, kind: str) -> dict:
        m = self.model_card().get("models", {}).get(kind, {})
        return {"algorithm": m.get("algorithm"), "demo_mode": m.get("demo_mode", True), "data_source": m.get("data_source"),
                "disclaimer": DEMO_DISCLAIMER if m.get("demo_mode", True) else "Trained on user supplied data; still verify important decisions manually."}

    # ------------------------------------------------------------ URL
    def analyze_url(self, raw: str) -> dict:
        self.ensure_models()
        url, assumed = normalize_url(raw)  # raises InvalidURL (never fetches anything)
        feats = extract_url_features(url)
        x = np.array([[feats[n] for n in FEATURE_NAMES]], dtype=float)
        pipe = self._models["url"]
        scaler, clf = pipe.named_steps["scaler"], pipe.named_steps["clf"]
        p = float(pipe.predict_proba(x)[0, 1])
        z = (x[0] - scaler.mean_) / scaler.scale_
        contrib = clf.coef_[0] * z
        score = int(round(p * 100))
        reg_domain = registered_domain(normalize_host(url))
        shortener_cap = feats["is_shortener"] == 1 and score > 60
        if shortener_cap:
            # POLICY RULE (not learned): the destination of a shortened link cannot be judged lexically.
            score = 60
        level = level_for(score)

        indicators = []
        order = np.argsort(-contrib)
        for i in order:
            name, c, v = FEATURE_NAMES[i], float(contrib[i]), feats[FEATURE_NAMES[i]]
            if c < 0.3 or len(indicators) >= 7:
                break
            # Correlated length features can get counter-intuitive coefficients, so only show an
            # indicator when its *direction* matches its human-readable description.
            if name == "uses_https":
                if v != 0:
                    continue
            elif not (z[i] > 0 and clf.coef_[0][i] > 0):
                continue
            title, fn = FEATURE_INFO[name]
            indicators.append({"id": name, "title": title, "detail": fn(v), "impact": "increases", "weight": round(c, 2), "value": v})
        reassure = []
        for i in order[::-1]:
            name, c, v = FEATURE_NAMES[i], float(contrib[i]), feats[FEATURE_NAMES[i]]
            if c > -0.25 or len(reassure) >= 4:
                break
            if name in REASSURE and REASSURE[name][0](v):
                _, title, detail = REASSURE[name]
                reassure.append({"id": name, "title": title, "detail": detail, "impact": "decreases", "weight": round(c, 2), "value": v})
        indicators += reassure

        host = (normalize_host(url))
        reg = registered_domain(host)
        official = [b for b, doms in BRANDS.items() if reg in doms]
        if official:
            indicators.append({"id": "official_domain", "title": f"Official {official[0].title()} domain",
                               "detail": f"{reg} is on the list of known official domains for this brand.", "impact": "info", "weight": 0.0, "value": 1})
        notes = []
        if shortener_cap:
            notes.append("Policy rule: shortened links hide their destination, so the score is capped at 'Suspicious'. Expand the link with a safe preview service before trusting it.")
        if assumed:
            notes.append("No scheme was given, so https:// was assumed for analysis.")
        if private_or_local_host(url):
            notes.append("The host is a private / loopback address. It was NOT contacted; such links in a message are unusual.")
        notes.append("The URL was analysed lexically only. It was never opened, resolved or fetched.")

        outlier = bool(np.max(np.abs(z)) > 8)
        top = [i for i in indicators if i["impact"] == "increases"][:3]
        if level == "Safe":
            summary = f"This URL looks {'consistent with a legitimate site' if score < 15 else 'mostly benign'}: no strong phishing structure was detected."
        else:
            summary = ("The URL shows phishing-style characteristics: " + "; ".join(t["title"].lower() for t in top) + ".") if top else "The URL has some unusual characteristics."
        return {
            "input_type": "url", "normalized_input": url, "risk_score": score, "label": level, "probability": round(p, 4),
            "confidence": _confidence(p, outlier=outlier), "summary": summary, "indicators": indicators, "highlights": [],
            "links": [], "categories": {}, "notes": notes, "recommendations": recommendations("url", level),
            "model": self._model_meta("url"), "features": {k: round(v, 3) for k, v in feats.items()},
        }

    # ------------------------------------------------------------ Text (email / SMS)
    def analyze_text(self, text: str, kind: str, display_text: str | None = None) -> dict:
        """`display_text` = same-length redacted copy used for every user-facing string (never the raw secrets)."""
        assert kind in ("email", "sms")
        shown = display_text if display_text is not None and len(display_text) == len(text) else text
        self.ensure_models()
        pipe = self._models[kind]
        vec, clf = pipe.named_steps["tfidf"], pipe.named_steps["clf"]
        X = vec.transform([text])
        p_text = float(clf.predict_proba(X)[0, 1])
        vocab_inv = np.array(vec.get_feature_names_out())
        coo = X.tocoo()
        contrib = {vocab_inv[j]: float(clf.coef_[0][j] * v) for j, v in zip(coo.col, coo.data)}

        toks = tokenize_with_spans(text)
        words = [t for t in toks if t[3] in ("word",)]
        vocab = vec.vocabulary_
        coverage = (sum(t[0] in vocab for t in words) / len(words)) if words else 0.0

        # ----- highlights: map positive-contribution terms back to the original text
        pos = {t: c for t, c in contrib.items() if c > 0}
        max_c = max(pos.values(), default=0.0)
        thresh = max(0.12, 0.2 * max_c)
        spans = []
        i = 0
        while i < len(toks):
            tok, s, e, k = toks[i]
            best = None
            if i + 1 < len(toks):
                bg = tok + " " + toks[i + 1][0]
                if pos.get(bg, 0) >= thresh:
                    best = (s, toks[i + 1][2], pos[bg] + pos.get(tok, 0) + pos.get(toks[i + 1][0], 0), k)
            if best is None and pos.get(tok, 0) >= thresh:
                best = (s, e, pos[tok], k)
            if best:
                spans.append(best)
                i += 2 if (best[1] != e) else 1
            else:
                i += 1
        merged = []
        for s, e, w, k in sorted(spans):
            if merged and s < merged[-1][1]:
                ps, pe, pw, pk = merged[-1]
                merged[-1] = (ps, max(pe, e), pw + w, pk if pk == "url" else k)
            else:
                merged.append((s, e, w, k))
        merged.sort(key=lambda t: -t[2])
        merged = sorted(merged[:25])
        highlights = [{"start": s, "end": e, "text": shown[s:e], "weight": round(w, 2), "category": categorize(text[s:e], "url" if k == "url" else None)}
                      for s, e, w, k in merged]

        # ----- link analysis (lexical only)
        links = []
        targets = [("link", u) for u in extract_urls(text)]
        if kind == "email":
            sd = sender_domain(text)
            if sd:
                targets.append(("sender", sd))
        for role, u in targets:
            try:
                r = self.analyze_url(u)
            except InvalidURL:
                continue
            links.append({"url": u if len(u) < 200 else u[:197] + "...", "role": role, "risk_score": r["risk_score"], "label": r["label"],
                          "top_reason": next((i["title"] for i in r["indicators"] if i["impact"] == "increases"), None)})
        max_link = max((l["risk_score"] for l in links if l["role"] == "link"), default=0) / 100
        max_sender = max((l["risk_score"] for l in links if l["role"] == "sender"), default=0) / 100
        evidence = max(max_link, max_sender)
        # a risky link can only *raise* the text score (never lower it)
        p = p_text + (1 - p_text) * 0.6 * max(0.0, (evidence - 0.5) * 2)
        score = int(round(p * 100))
        level = level_for(score)

        # ----- indicators from the strongest model terms
        indicators = []
        for term, c in sorted(pos.items(), key=lambda t: -t[1])[:8]:
            if c < thresh:
                continue
            indicators.append({"id": f"term:{term}", "title": f"“{term}”", "detail": f"Phrase associated with {kind} scams ({categorize(term)}).",
                               "impact": "increases", "weight": round(c, 2), "category": categorize(term, "url" if term == "urltoken" else None)})
        for term, c in sorted(contrib.items(), key=lambda t: t[1])[:3]:
            if c <= -0.08 and term not in ("urltoken",):
                indicators.append({"id": f"term:{term}", "title": f"“{term}”", "detail": "Phrase more typical of legitimate messages.",
                                   "impact": "decreases", "weight": round(c, 2), "category": "Reassuring term"})
        for l in links:
            if l["risk_score"] >= HIGH_FROM:
                who = "Sender domain" if l["role"] == "sender" else "A link in the message"
                indicators.insert(0, {"id": "link_risk", "title": f"{who} rated High Risk", "detail": f"{l['url']} scored {l['risk_score']}/100 ({l['top_reason'] or 'structure'}).",
                                      "impact": "increases", "weight": round(l["risk_score"] / 100 * 2, 2), "category": "Suspicious link"})
                break

        short = len(words) < 4
        notes = ["Text was analysed locally. No link or attachment was opened or fetched.",
                 "Pattern categories shown below are annotations; the score comes from the trained model."]
        if short:
            notes.append("Very short text: reliability is reduced.")
        if coverage < 0.5 and words:
            notes.append("Much of the wording is outside the model's vocabulary, so confidence is lowered.")
        if level == "Safe":
            summary = "No strong scam or phishing language was found."
        else:
            terms = [h["text"] for h in sorted(highlights, key=lambda h: -h["weight"])[:3]]
            summary = f"The message contains language typical of {'phishing emails' if kind == 'email' else 'scam SMS messages'}" + (f", e.g. “{'”, “'.join(terms)}”." if terms else ".")
            if evidence >= 0.7:
                summary += " A link or sender domain in the message is also rated high risk."
        return {
            "input_type": kind, "risk_score": score, "label": level, "probability": round(p, 4), "text_probability": round(p_text, 4),
            "confidence": _confidence(p_text if evidence < 0.5 else p, coverage=coverage, short=short), "summary": summary,
            "indicators": indicators, "highlights": highlights, "links": links, "categories": lexicon_summary(text), "notes": notes,
            "recommendations": recommendations(kind, level), "model": self._model_meta(kind),
        }


def normalize_host(url: str) -> str:
    from urllib.parse import urlsplit
    h = (urlsplit(url).hostname or "").lower()
    try:
        return h.encode("idna").decode("ascii") if any(ord(c) > 127 for c in h) else h
    except UnicodeError:
        return h


def recommendations(kind: str, level: str) -> list[str]:
    if level == "High Risk":
        base = ["Do not click links, open attachments or reply.", "Never share passwords, OTPs, PINs or card details.",
                "Report it (India: cybercrime.gov.in / 1930; or your email/SMS provider's report option) and delete it."]
        if kind == "url":
            base.insert(1, "If you already entered credentials, change that password immediately and enable 2-factor authentication.")
        else:
            base.insert(2, "Contact the organisation using the phone number or app you already trust - not the one in the message.")
        return base
    if level == "Suspicious":
        return ["Treat with caution: verify the sender or site through an independent, trusted channel.",
                "Type the official address yourself instead of clicking links.", "Do not enter credentials until you are sure."]
    return ["No strong threat indicators were found, but no tool is perfect - stay alert.",
            "Check the address bar carefully before entering any password or payment details.", "Keep your browser and OS updated and use 2-factor authentication."]


analyzer = Analyzer()
