# Project Architecture

## High-Level Architecture
- Frontend: HTML/CSS/JS dashboard + Chart.js
- Backend API: FastAPI (`backend/app`)
- Data layer: PostgreSQL/MySQL via SQLAlchemy
- ML layer: Scikit-learn classification + TF-IDF text features
- NLP layer: Resume extraction + TextBlob + Transformer sentiment model
- External API: GitHub REST API

## Core Modules
- `auth`: JWT register/login and protected routes
- `resume_analyzer`: Extract text, detect skills, experience scoring, JD keyword match
- `answer_analyzer`: Grammar score, technical keyword density, confidence estimation
- `github_analyzer`: Repos, recent activity, languages, contribution scoring
- `ml/inference`: Load model artifacts and return selection probability

## Feature Engineering Overview
- Numerical Features:
  - Resume skill count, experience score, keyword match
  - GitHub repos, commit frequency, languages count
  - Answer grammar and confidence
- Text Features:
  - TF-IDF vectors from merged text context
- Final feature vector:
  - Numeric + TF-IDF concatenation

## Scoring Formulae
- Technical Score = `0.4 * resume_score + 0.4 * github_score + 0.2 * answer_technical_density`
- Communication Score = NLP-based answer quality (grammar + confidence + keyword clarity)
- Selection Probability = ML classifier output probability (`predict_proba`)

## Industry-Level Extension (Bonus)
For an advanced industry architecture:
- Split into microservices:
  - API Gateway + Auth service
  - Resume NLP service
  - GitHub ingestion service
  - Scoring service
  - Model inference service
- Add Redis caching:
  - Cache GitHub API responses and repeated scoring outputs
- Add async processing:
  - Use Celery/RQ workers for heavy file parsing and model inference
- Add model versioning:
  - MLflow / DVC for model artifacts and experiment tracking
- Add CI/CD:
  - GitHub Actions for tests, linting, Docker build, deploy to Render/Railway/K8s
