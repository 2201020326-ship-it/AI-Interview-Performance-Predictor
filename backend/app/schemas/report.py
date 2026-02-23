from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    github_username: str | None = None
    answers_text: str = Field(min_length=20)
    job_description: str | None = None


class ReportResponse(BaseModel):
    report_id: int
    technical_score: float
    communication_score: float
    selection_probability: float
    improvement_suggestions: list[str]
    resume_features: dict
    answer_features: dict
    github_features: dict
