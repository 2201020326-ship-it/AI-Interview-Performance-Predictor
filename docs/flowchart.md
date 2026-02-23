# Flowchart - AI Interview Performance Predictor

```mermaid
flowchart TD
    A[User Login/Register] --> B[Upload Resume + Enter Answers + GitHub Username]
    B --> C[FastAPI /api/analyze]
    C --> D[Resume Analyzer\nPDF/DOC text extraction\nskill + experience + JD match]
    C --> E[Mock Answer Analyzer\nGrammar + keyword density + confidence]
    C --> F[GitHub Analyzer\nrepos + commits + languages]
    D --> G[Feature Engineering]
    E --> G
    F --> G
    G --> H[Technical Score Formula\n40% resume + 40% github + 20% answers]
    G --> I[Communication Score Formula\nNLP answer quality]
    H --> J[ML Model Inference\nSelection Probability]
    I --> J
    J --> K[Store report in DB]
    K --> L[Return Dashboard Response\nprobability + scores + suggestions]
```
