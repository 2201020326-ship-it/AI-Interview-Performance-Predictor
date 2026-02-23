from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Interview Performance Predictor"
    debug: bool = True
    secret_key: str = "change_this_to_a_secure_random_key"
    access_token_expire_minutes: int = 120
    database_url: str = "sqlite:///./interview_ai.db"

    model_path: str = "ml/artifacts/selection_model.joblib"
    vectorizer_path: str = "ml/artifacts/tfidf_vectorizer.joblib"
    label_columns_path: str = "ml/artifacts/feature_columns.joblib"

    github_token: str | None = None

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
