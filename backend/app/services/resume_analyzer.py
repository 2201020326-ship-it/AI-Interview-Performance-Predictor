from pathlib import Path

from docx import Document
from pypdf import PdfReader

from backend.app.services.feature_engineering import detect_skills, keyword_overlap_score, normalize_score


EXPERIENCE_TERMS = ["intern", "developer", "engineer", "project", "experience", "worked", "built"]


def extract_text_from_resume(file_path: str) -> str:
    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(file_path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if extension in {".docx", ".doc"}:
        document = Document(file_path)
        return "\n".join(paragraph.text for paragraph in document.paragraphs)

    raise ValueError("Unsupported resume format. Please upload PDF or DOC/DOCX")


def analyze_resume_text(resume_text: str, job_description: str | None) -> dict:
    skills = detect_skills(resume_text)

    term_hits = sum(resume_text.lower().count(term) for term in EXPERIENCE_TERMS)
    experience_score = normalize_score(term_hits * 8)

    jd_score = keyword_overlap_score(resume_text, job_description) if job_description else 50.0

    resume_score = normalize_score((len(skills) * 6) + (0.5 * experience_score) + (0.3 * jd_score))

    return {
        "skills": skills,
        "skills_count": len(skills),
        "experience_score": experience_score,
        "job_keyword_match": jd_score,
        "resume_score": resume_score,
    }
