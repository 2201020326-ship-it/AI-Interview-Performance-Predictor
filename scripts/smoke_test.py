from pathlib import Path

import requests
from docx import Document

BASE_URL = "http://127.0.0.1:8000"


def ensure_resume(path: Path):
    doc = Document()
    doc.add_heading("Sample Resume", level=1)
    doc.add_paragraph("Python developer with FastAPI, SQL, Docker, and ML project experience.")
    doc.add_paragraph("Built AI interview predictor using NLP, scikit-learn, and GitHub API integration.")
    doc.save(path)


def main():
    email = "smoke.user@example.com"
    password = "Pass@1234"
    full_name = "Smoke Test User"

    resume_path = Path("data") / "smoke_resume.docx"
    ensure_resume(resume_path)

    register_payload = {"full_name": full_name, "email": email, "password": password}
    register_res = requests.post(f"{BASE_URL}/api/auth/register", json=register_payload, timeout=30)

    if register_res.status_code not in (200, 400):
        raise RuntimeError(f"Register failed: {register_res.status_code} {register_res.text}")

    login_payload = {"email": email, "password": password}
    login_res = requests.post(f"{BASE_URL}/api/auth/login", json=login_payload, timeout=30)
    login_res.raise_for_status()
    token = login_res.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}
    files = {
        "resume_file": (
            resume_path.name,
            resume_path.read_bytes(),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    }
    data = {
        "answers_text": "I designed scalable APIs with FastAPI and optimized SQL queries. I use GitHub regularly and follow CI/CD best practices.",
        "job_description": "Looking for backend engineer with Python, FastAPI, SQL, Docker, and machine learning exposure.",
        "github_username": "",
        "camera_engagement_score": "78",
        "speech_pace_wpm": "142",
        "filler_word_ratio": "0.03",
        "response_duration_sec": "96",
    }

    analyze_res = requests.post(f"{BASE_URL}/api/analyze", headers=headers, files=files, data=data, timeout=90)
    analyze_res.raise_for_status()

    result = analyze_res.json()
    print("Smoke test successful")
    print("Selection Probability:", result["selection_probability"])
    print("Technical Score:", result["technical_score"])
    print("Communication Score:", result["communication_score"])


if __name__ == "__main__":
    main()
