# AI CyberShield – Intelligent Cyber Threat Detection & Protection System

Explainable, AI-powered **defensive** web app that detects phishing URLs, phishing e-mails and scam SMS/WhatsApp messages, gives a 0-100 risk score with a *separate* confidence value, highlights suspicious phrases and explains every verdict.

> **Demo-mode honesty notice.** No redistributable real-world dataset is bundled, so the models are trained on a clearly-labelled **synthetic** dataset (`ml/data`). They demonstrate the full ML pipeline and explainability, **not production-grade accuracy**. The app shows this everywhere (banner, reports, About page). See `docs/MODEL.md` to retrain on real data.

## Features
URL / Email / SMS detectors · risk meter · confidence · explainable indicators · phrase highlighting · dashboard & charts · SQLite scan history (view, filter, delete, clear) · PDF reports · threat reports · awareness center + quiz · feedback · admin dashboard · one-click demo account with sample test cases · 10 pages (Landing, Login/Register, Dashboard, URL, Email, SMS, History, Threat Reports, Awareness, About) + Admin.

## Stack
React 18 · Tailwind CSS · Chart.js · Vite | FastAPI · Python | scikit-learn · Pandas · NumPy | SQLite | bcrypt · JWT · ReportLab

## Structure
```
ai-cybershield/
├── backend/app/      FastAPI (main, config, security, db, schemas, api/routes, services, content)
├── ml/               features, indicators, train, predictor, analyzer, data/, models/
├── database/         schema.sql
├── frontend/src/     pages, components, api, context, lib   (+ public/ assets)
├── sample_data/      hand-written test cases
├── tests/            pytest suite (28 tests)
├── docs/             ARCHITECTURE.md (diagram), MODEL.md
└── requirements.txt
```
Architecture diagram: `docs/ARCHITECTURE.md` (Mermaid) and the About page in the app.

## Install & run
Requires Python 3.10+ and Node 18+.

```bash
# 1. Backend + ML
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m ml.train            # optional: pre-trained demo models are included (~1 min); the API also trains if missing
cd backend && uvicorn app.main:app --reload --port 8000

# 2. Frontend (new terminal)
cd frontend && npm install && npm run dev               # http://localhost:5173
```
API docs: http://localhost:8000/docs

**Accounts** (seeded when `DEMO_MODE=1`, the default): click **Try live demo**, or admin login `admin@cybershield.local` / `Admin@12345`. Change with `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `JWT_SECRET`, or set `DEMO_MODE=0` for real deployments.

## Tests
```bash
python -m pytest -q tests       # ML, sanitiser, auth, scans, PDF, dashboard, admin, privacy
cd frontend && npm run build    # production build check
```

## Security design
bcrypt password hashes · JWT · rate limiting · input validation & control-char stripping · OTP/card/password **redaction before analysis and storage** · only http/https/ftp accepted · **URLs are never fetched/resolved/opened (no SSRF)** · defanged, non-clickable display · parameterised SQL · per-user data isolation · admin role guard · security headers. Not covered (future work): HTTPS termination, Redis rate limiting, refresh tokens, audit logging.

## Using real data
`python -m ml.train --urls urls.csv --sms sms.csv --emails emails.csv` (CSV columns `text,label`, 1 = malicious). Suggested sources: PhishTank/OpenPhish (URLs), UCI SMS Spam Collection, public phishing e-mail corpora — check each license. The app flips off the DEMO banner only if all three datasets are user-supplied.

## Limitations & future scope
See `docs/MODEL.md` and the About page: synthetic training data, English-centric, no page-content/WHOIS checks, false positives/negatives possible. Future: real-data training, multilingual transformers, sandboxed enrichment, header/attachment analysis, active learning, browser extension, Docker + PostgreSQL.
