# AI Interview Performance Predictor

An end-to-end major project that predicts a candidate’s interview selection probability using:
- Resume analysis (PDF/DOC/DOCX)
- Mock interview answer NLP analysis
- GitHub profile activity signals

## 1) Tech Stack

### Backend
- Python + FastAPI
- JWT Authentication
- SQLAlchemy ORM
- GitHub REST API integration

### ML + NLP
- Scikit-learn (Logistic Regression)
- TF-IDF feature extraction
- TextBlob + Transformers sentiment model (BERT-family DistilBERT)
- Feature engineering + score normalization

### Database
- PostgreSQL (default in Docker compose)
- MySQL-compatible via `DATABASE_URL`

### Frontend
- HTML + CSS + JavaScript
- Chart.js dashboard visualization

---

## 2) Project Architecture

```text
frontend/
  index.html
  app.js
  styles.css
backend/
  app/
    main.py
    api/
      auth.py
      analyze.py
      github.py
      deps.py
    core/
      config.py
      database.py
      security.py
    models/
      user.py
      interview_report.py
    schemas/
      auth.py
      report.py
    services/
      resume_analyzer.py
      answer_analyzer.py
      github_analyzer.py
      feature_engineering.py
      scoring.py
    ml/
      inference.py
ml/
  train_model.py
  artifacts/
data/
  generate_synthetic_data.py
  synthetic_interview_dataset.csv
docs/
  architecture.md
  database_schema.sql
  flowchart.md
  presentation-guide.md
docker/
  Dockerfile.backend
```

---

## 3) Features Implemented

### Resume Analyzer
- Extract text from PDF/DOC/DOCX
- Detect technical skills
- Compute experience score
- Keyword match score against job description

### Mock Answer Analyzer
- Grammar quality score
- Technical keyword density
- NLP confidence score
- Communication score aggregation

### Smart Interview (Camera + Mic)
- Live webcam preview in frontend
- Browser speech-to-text transcript capture
- Camera engagement score (face visibility ratio)
- Speech pace estimation (WPM)
- Filler-word ratio tracking
- These metrics are merged into communication scoring for smarter interview evaluation

### GitHub Analyzer
- Number of repositories
- Recent activity (push frequency)
- Languages used count
- Contribution-like scoring

### ML Prediction
- Combines numeric engineered features + TF-IDF embeddings
- Trains on synthetic dataset
- Returns selection probability (%)

### Scoring Formula
- Technical Score = `40% resume + 40% GitHub + 20% answers`
- Communication Score = NLP answer quality
- Final Probability = ML prediction (`predict_proba`)

---

## 4) API Endpoints

### Auth
- `POST /api/auth/register`
- `POST /api/auth/login`

### Analysis
- `POST /api/analyze` (multipart)
  - `resume_file`
  - `answers_text`
  - `github_username` (optional)
  - `job_description` (optional)
  - `camera_engagement_score` (optional)
  - `speech_pace_wpm` (optional)
  - `filler_word_ratio` (optional)
  - `response_duration_sec` (optional)

### Reports
- `GET /api/reports`

### GitHub
- `GET /api/github/{username}`

All except auth require JWT bearer token.

---

## 5) Local Setup (Step-by-Step)

1. Create virtual env and install dependencies:
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Create runtime env file:
```bash
copy .env.example .env
```
(For local quick start you can set SQLite inside `.env` as `DATABASE_URL=sqlite:///./interview_ai.db`.)

3. Generate synthetic data:
```bash
python data/generate_synthetic_data.py
```

4. Train model and save artifacts:
```bash
python ml/train_model.py
```

5. Run backend:
```bash
uvicorn backend.app.main:app --reload --port 8000
```

6. Open frontend:
- Open `frontend/index.html` in browser (or serve using any static server).

### Smart Interview Usage
1. Click `Start Camera` and allow camera/microphone permissions.
2. Click `Start Smart Interview` and answer interview questions.
3. Click `Stop Smart Interview` to compute camera/speech metrics.
4. Transcript auto-fills the answer field if empty.
5. Click `Analyze Candidate` to include smart interview metrics in final scoring.

---

## 6) Docker Deployment

Run complete stack (FastAPI + PostgreSQL):
```bash
docker compose up --build
```

Backend will be available at `http://localhost:8000`.

---

## 7) Deploy on Railway / Render

### Railway
1. Push this project to GitHub.
2. Create a new Railway project from repo.
3. Add PostgreSQL service.
4. Set env vars from `.env.example`.
5. Deploy command: `uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`.

### Render
1. Create Web Service from Git repo.
2. Build command: `pip install -r requirements.txt`.
3. Start command: `uvicorn backend.app.main:app --host 0.0.0.0 --port 10000`.
4. Add managed PostgreSQL and `DATABASE_URL` env var.

---

## 8) Flowchart and Viva Support
- Flowchart: `docs/flowchart.md`
- Architecture: `docs/architecture.md`
- DB schema: `docs/database_schema.sql`
- Interview presentation script: `docs/presentation-guide.md`

---

## 9) Industry-Level Upgrade Path (Bonus)
- Microservices split (Auth, NLP, GitHub ingestion, Inference)
- Redis caching for GitHub/API outputs
- Async workers (Celery/RQ) for heavy tasks
- Model versioning with MLflow / DVC
- CI/CD with GitHub Actions + container deploy

This is already structured so you can incrementally move toward production-level architecture.
