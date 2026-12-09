# Architecture

```mermaid
flowchart LR
  U[User] --> FE[React + Tailwind + Chart.js]
  FE -- REST/JSON + JWT --> API[FastAPI]
  API --> SAN[Sanitiser: validate, redact OTP/card/password]
  SAN --> AN[Analyzer]
  AN --> UM[URL model: 35 features -> RandomForest]
  AN --> EM[Email model: TF-IDF -> LogisticRegression]
  AN --> SM[SMS model: TF-IDF -> LogisticRegression]
  AN --> EX[Explainer + tactic rules]
  API --> DB[(SQLite: users, scans, feedback)]
  API --> PDF[ReportLab PDF]
```

## Folder structure
| Folder | Purpose |
|---|---|
| `frontend/` | React app (`src/pages`, `src/components`, `src/api`, `src/context`, `src/lib`, `public`) |
| `backend/app/` | FastAPI: `main.py`, `config.py`, `security.py`, `db.py`, `schemas.py`, `api/routes/*` (API routes), `services/*`, `content/awareness.json` |
| `ml/` | Feature extraction, indicators, training (`train.py`), inference + explainability (`predictor.py`), `analyzer.py`, `data/` (synthetic dataset + generator), `models/` (joblib + metrics) |
| `database/` | `schema.sql` (applied at start-up) |
| `sample_data/` | Hand-written test cases (not generator-made) |
| `tests/` | pytest: ML, sanitiser, API |
| `docs/` | This file and `MODEL.md` |

## Request flow (scan)
1. JWT-authenticated POST `/api/scan/{url|email|sms}` (rate-limited).
2. Sanitiser: strips control characters, enforces limits, allows only http/https/ftp, redacts OTPs/cards/passwords.
3. Analyzer: model probability -> risk score (0-100) and verdict (Safe <35, Suspicious 35-64, High Risk 65+); confidence computed separately.
4. Explainer: per-feature impacts, highlighted phrases, tactic labels, recommendations.
5. Report stored in SQLite; returned as JSON; downloadable as PDF.

## Security controls
bcrypt hashing; JWT; per-IP rate limits; strict input validation; parameterised SQL; no network access to submitted URLs (no SSRF); defanged display; per-user isolation; admin role guard; security headers.
