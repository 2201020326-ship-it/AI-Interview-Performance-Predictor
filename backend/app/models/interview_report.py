from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from backend.app.core.database import Base


class InterviewReport(Base):
    __tablename__ = "interview_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    github_username = Column(String(100), nullable=True)
    job_description = Column(Text, nullable=True)

    technical_score = Column(Float, nullable=False)
    communication_score = Column(Float, nullable=False)
    selection_probability = Column(Float, nullable=False)

    resume_features = Column(JSON, nullable=False)
    answer_features = Column(JSON, nullable=False)
    github_features = Column(JSON, nullable=False)
    improvement_suggestions = Column(JSON, nullable=False)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    user = relationship("User")
