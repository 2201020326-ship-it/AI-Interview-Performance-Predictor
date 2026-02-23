from backend.app.services.feature_engineering import normalize_score


def calculate_technical_score(resume_score: float, github_score: float, answers_technical_density: float) -> float:
    return normalize_score((0.4 * resume_score) + (0.4 * github_score) + (0.2 * answers_technical_density))


def build_improvement_suggestions(resume_features: dict, answer_features: dict, github_features: dict) -> list[str]:
    suggestions = []

    if resume_features.get("job_keyword_match", 0) < 45:
        suggestions.append("Tailor your resume keywords to the target job description.")
    if resume_features.get("skills_count", 0) < 6:
        suggestions.append("Add more project-backed technical skills in your resume.")
    if answer_features.get("grammar_score", 0) < 65:
        suggestions.append("Improve answer grammar and sentence structure through mock practice.")
    if answer_features.get("confidence_score", 0) < 60:
        suggestions.append("Use STAR format and concise examples to improve confidence in responses.")
    if answer_features.get("camera_engagement_score", 100) < 55:
        suggestions.append("Maintain eye contact with camera and keep posture stable during answers.")
    if answer_features.get("speech_pace_wpm") is not None and answer_features.get("pace_score", 100) < 65:
        suggestions.append("Adjust speaking pace toward 120-165 words per minute for clearer delivery.")
    if answer_features.get("filler_word_ratio") is not None and answer_features.get("filler_score", 100) < 60:
        suggestions.append("Reduce filler words like 'um' and 'uh' by pausing briefly before key points.")
    if github_features.get("commit_frequency", 0) < 35:
        suggestions.append("Increase consistency of GitHub commits and project activity.")

    if not suggestions:
        suggestions.append("Strong profile overall. Keep refining system design and communication depth.")

    return suggestions
