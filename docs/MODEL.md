# How the AI works

## Data (DEMO MODE)
Real corpora (PhishTank, OpenPhish, UCI SMS Spam, public phishing e-mail sets) can't be redistributed here, so `ml/data/generate_dataset.py` builds a **synthetic, template-based** dataset (6,000 URLs; 2,400 SMS; 2,400 e-mails; labels 1 = malicious). Models trained on it are **demo models, not production-grade**; the UI, PDF reports and API all say so.
Hold-out scores on this data (~99-100 %) are optimistic because templates repeat. A small independent set of hand-written cases (`sample_data/test_cases.json`, 44 items) is reported separately in `ml/models/metrics.json`.

To train on real data: `python -m ml.train --urls urls.csv --sms sms.csv --emails emails.csv` (CSV columns `text,label`).

## URL model
`ml/url_features.py` extracts 35 static features (length, dots, hyphens, IP host, `@`, punycode, risky TLD, shortener, sensitive keywords, brand impersonation via official-domain lists, leet substitution and edit-distance typosquats, entropy, path depth, percent-encoding, embedded URLs …). A 250-tree RandomForest outputs P(malicious). Risk = P x 100. Confidence = mean of (max(P, 1-P)) and the share of trees agreeing.
**Explainability:** each feature is replaced by its typical legitimate (median) value; the change in P is that feature's impact (model-agnostic perturbation).

## Email / SMS models
Pipeline: `TfidfVectorizer` (1-2-grams, URLs/amounts/numbers replaced by placeholders) + 8 down-weighted stylometric features -> `LogisticRegression` (balanced). 
**Explainability:** linear model, so each term's log-odds contribution is exact; shown as share of total evidence and mapped back to text spans for highlighting. Confidence is reduced when few words are in the model vocabulary.
**Link fusion:** every link in the text is scored by the URL model; if the worst link scores >= 0.5, final = min(1, p + 0.6 x (p_link - 0.5)).

## Rule-based tactic labels
`ml/indicators.py` regexes name tactics (urgency, credential/OTP requests, threats, rewards, impersonation …). They explain results to humans and supply highlights; **they are not the classifier**.

## Known limitations
Synthetic data; English-centric; no page content/WHOIS/reputation; adversarial evasion possible; dataset artefacts (e.g. "contains a link" weighs heavily because links are more common in synthetic scams).

## Future scope
Real-data training + calibration, multilingual transformers, safe sandboxed enrichment, header/attachment analysis, feedback-driven retraining, browser extension, PostgreSQL/Redis, Docker.

## Training data used in this build
- **SMS:** UCI SMS Spam Collection (Almeida & Gomez Hidalgo, 2011; 5,572 real messages), blended with the synthetic Indian-context messages in `ml/data/sms.csv`.
- **URLs:** PhiUSIIL Phishing URL dataset (Prasad & Chandra, 2024; UCI) - 10,000 phishing + 10,000 legitimate URLs sampled, blended with synthetic URLs (`ml/data/urls.csv`). The real legitimate URLs are mostly bare domains, so synthetic URLs with paths were added to stop deep links from being flagged.
- **Email:** still synthetic (`ml/data/emails.csv`). Its 100% hold-out score is not meaningful; replace with a real corpus.
- Retrain: `python -m ml.train --urls ml/data/real_urls.csv --sms ml/data/real_sms.csv`
- Hold-out scores (real+synthetic): URL ~98.7% accuracy, SMS ~99.5%. Hand-written independent check: URL 23/24, SMS 10/10, email 10/10.
