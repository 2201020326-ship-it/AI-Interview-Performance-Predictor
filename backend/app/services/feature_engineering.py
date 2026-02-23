import re

COMMON_TECH_SKILLS = {
    "python", "java", "javascript", "typescript", "sql", "react", "node", "fastapi", "django",
    "flask", "docker", "kubernetes", "aws", "azure", "gcp", "ml", "nlp", "pandas", "numpy",
    "scikit-learn", "tensorflow", "pytorch", "postgresql", "mysql", "redis", "git", "ci/cd"
}


def tokenize_lower(text: str) -> list[str]:
    tokens = re.findall(r"[a-zA-Z0-9+/.-]+", text.lower())
    return [token for token in tokens if len(token) > 1]


def keyword_overlap_score(source_text: str, target_text: str) -> float:
    source_tokens = set(tokenize_lower(source_text))
    target_tokens = set(tokenize_lower(target_text))
    if not target_tokens:
        return 0.0
    return round((len(source_tokens & target_tokens) / len(target_tokens)) * 100, 2)


def detect_skills(text: str) -> list[str]:
    tokens = set(tokenize_lower(text))
    return sorted([skill for skill in COMMON_TECH_SKILLS if skill in tokens])


def normalize_score(value: float, min_val: float = 0.0, max_val: float = 100.0) -> float:
    value = max(min_val, min(max_val, value))
    return round(value, 2)
