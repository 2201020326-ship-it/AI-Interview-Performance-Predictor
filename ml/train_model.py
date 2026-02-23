from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split

DATASET_PATH = Path("data/synthetic_interview_dataset.csv")
ARTIFACT_DIR = Path("ml/artifacts")


def train():
    if not DATASET_PATH.exists():
        raise FileNotFoundError("Synthetic dataset not found. Run data/generate_synthetic_data.py first.")

    df = pd.read_csv(DATASET_PATH)

    y = df["selected"]
    text_col = df["nlp_text"].fillna("")
    numeric_df = df.drop(columns=["selected", "nlp_text"])

    vectorizer = TfidfVectorizer(max_features=120)
    text_matrix = vectorizer.fit_transform(text_col)

    text_df = pd.DataFrame(text_matrix.toarray(), columns=[f"tfidf_{i}" for i in range(text_matrix.shape[1])])
    X = pd.concat([numeric_df.reset_index(drop=True), text_df], axis=1)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    model = LogisticRegression(max_iter=2000)
    model.fit(X_train, y_train)

    pred = model.predict(X_test)
    pred_prob = model.predict_proba(X_test)[:, 1]

    print(classification_report(y_test, pred))
    print("ROC-AUC:", round(roc_auc_score(y_test, pred_prob), 4))

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, ARTIFACT_DIR / "selection_model.joblib")
    joblib.dump(vectorizer, ARTIFACT_DIR / "tfidf_vectorizer.joblib")
    joblib.dump(list(X.columns), ARTIFACT_DIR / "feature_columns.joblib")

    print("Artifacts saved in ml/artifacts/")


if __name__ == "__main__":
    train()
