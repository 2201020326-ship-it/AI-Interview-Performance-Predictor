from pathlib import Path

import joblib
import pandas as pd

from backend.app.core.config import settings
from backend.app.services.feature_engineering import normalize_score


class SelectionPredictor:
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.feature_columns = None
        self._load_assets()

    def _load_assets(self):
        model_path = Path(settings.model_path)
        vec_path = Path(settings.vectorizer_path)
        cols_path = Path(settings.label_columns_path)

        if model_path.exists() and vec_path.exists() and cols_path.exists():
            self.model = joblib.load(model_path)
            self.vectorizer = joblib.load(vec_path)
            self.feature_columns = joblib.load(cols_path)

    def is_ready(self) -> bool:
        return self.model is not None and self.vectorizer is not None and self.feature_columns is not None

    def predict_probability(self, feature_payload: dict, merged_text: str) -> float:
        if not self.is_ready():
            heuristic = 0.6 * feature_payload["technical_score"] + 0.4 * feature_payload["communication_score"]
            return normalize_score(heuristic)

        text_vector = self.vectorizer.transform([merged_text]).toarray()
        numeric_df = pd.DataFrame([feature_payload])
        final_df = pd.concat([numeric_df.reset_index(drop=True), pd.DataFrame(text_vector)], axis=1)

        for column in self.feature_columns:
            if column not in final_df.columns:
                final_df[column] = 0.0

        final_df = final_df[self.feature_columns]
        probability = self.model.predict_proba(final_df)[0][1] * 100
        return normalize_score(probability)


predictor = SelectionPredictor()
