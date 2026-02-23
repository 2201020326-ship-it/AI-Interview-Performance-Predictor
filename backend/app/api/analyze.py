import os
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.core.database import get_db
from backend.app.ml.inference import predictor
from backend.app.models.interview_report import InterviewReport
from backend.app.models.user import User
from backend.app.schemas.report import ReportResponse
from backend.app.services.answer_analyzer import analyze_answers_text
from backend.app.services.github_analyzer import analyze_github_profile
from backend.app.services.resume_analyzer import analyze_resume_text, extract_text_from_resume
from backend.app.services.scoring import build_improvement_suggestions, calculate_technical_score

router = APIRouter(prefix="/api", tags=["Analysis"])

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/analyze", response_model=ReportResponse)
async def analyze_candidate(
    answers_text: str = Form(...),
    github_username: str = Form(""),
    job_description: str = Form(""),
    camera_engagement_score: float | None = Form(None),
    speech_pace_wpm: float | None = Form(None),
    filler_word_ratio: float | None = Form(None),
    response_duration_sec: float | None = Form(None),
    resume_file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Convert empty strings to None for optional fields
    github_username = github_username if github_username else None
    job_description = job_description if job_description else None
    
    if not resume_file.filename:
        raise HTTPException(status_code=400, detail="Resume file is required")

    destination = UPLOAD_DIR / resume_file.filename
    file_bytes = await resume_file.read()
    with open(destination, "wb") as output:
        output.write(file_bytes)

    try:
        resume_text = extract_text_from_resume(str(destination))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    resume_features = analyze_resume_text(resume_text, job_description)
    answer_features = analyze_answers_text(
        answers_text,
        camera_engagement_score=camera_engagement_score,
        speech_pace_wpm=speech_pace_wpm,
        filler_word_ratio=filler_word_ratio,
        response_duration_sec=response_duration_sec,
    )
    github_features = analyze_github_profile(github_username)

    technical_score = calculate_technical_score(
        resume_features["resume_score"],
        github_features["github_score"],
        answer_features["technical_keyword_density"],
    )
    communication_score = answer_features["communication_score"]

    model_features = {
        "technical_score": technical_score,
        "communication_score": communication_score,
        "resume_skill_count": resume_features["skills_count"],
        "resume_experience_score": resume_features["experience_score"],
        "job_keyword_match": resume_features["job_keyword_match"],
        "github_repos_count": github_features["repos_count"],
        "github_commit_frequency": github_features["commit_frequency"],
        "github_languages_count": github_features["languages_count"],
        "answer_grammar_score": answer_features["grammar_score"],
        "answer_confidence_score": answer_features["confidence_score"],
    }

    merged_text = f"{resume_text}\n{answers_text}\n{job_description or ''}"
    selection_probability = predictor.predict_probability(model_features, merged_text)

    improvement_suggestions = build_improvement_suggestions(resume_features, answer_features, github_features)

    report = InterviewReport(
        user_id=current_user.id,
        github_username=github_username,
        job_description=job_description,
        technical_score=technical_score,
        communication_score=communication_score,
        selection_probability=selection_probability,
        resume_features=resume_features,
        answer_features=answer_features,
        github_features=github_features,
        improvement_suggestions=improvement_suggestions,
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    if destination.exists():
        os.remove(destination)

    return ReportResponse(
        report_id=report.id,
        technical_score=technical_score,
        communication_score=communication_score,
        selection_probability=selection_probability,
        improvement_suggestions=improvement_suggestions,
        resume_features=resume_features,
        answer_features=answer_features,
        github_features=github_features,
    )


@router.get("/reports", response_model=list[ReportResponse])
def list_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reports = (
        db.query(InterviewReport)
        .filter(InterviewReport.user_id == current_user.id)
        .order_by(InterviewReport.id.desc())
        .all()
    )

    return [
        ReportResponse(
            report_id=report.id,
            technical_score=report.technical_score,
            communication_score=report.communication_score,
            selection_probability=report.selection_probability,
            improvement_suggestions=report.improvement_suggestions,
            resume_features=report.resume_features,
            answer_features=report.answer_features,
            github_features=report.github_features,
        )
        for report in reports
    ]
