from datetime import datetime, timezone

import requests

from backend.app.core.config import settings
from backend.app.services.feature_engineering import normalize_score


BASE_URL = "https://api.github.com"


def _headers() -> dict:
    headers = {"Accept": "application/vnd.github+json"}
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"
    return headers


def analyze_github_profile(username: str | None) -> dict:
    if not username:
        return {
            "repos_count": 0,
            "commit_frequency": 0.0,
            "languages_count": 0,
            "contribution_score": 0.0,
            "github_score": 0.0,
            "top_languages": [],
        }

    user_res = requests.get(f"{BASE_URL}/users/{username}", headers=_headers(), timeout=20)
    repos_res = requests.get(f"{BASE_URL}/users/{username}/repos?per_page=100", headers=_headers(), timeout=20)

    if user_res.status_code != 200 or repos_res.status_code != 200:
        return {
            "repos_count": 0,
            "commit_frequency": 0.0,
            "languages_count": 0,
            "contribution_score": 0.0,
            "github_score": 0.0,
            "top_languages": [],
        }

    repos = repos_res.json()

    repos_count = len(repos)
    language_counter = {}
    recent_pushes = 0

    for repo in repos:
        language = repo.get("language")
        if language:
            language_counter[language] = language_counter.get(language, 0) + 1

        pushed_at = repo.get("pushed_at")
        if pushed_at:
            pushed_dt = datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
            if (datetime.now(timezone.utc) - pushed_dt).days <= 30:
                recent_pushes += 1

    commit_frequency = normalize_score(recent_pushes * 10)
    languages_count = len(language_counter)

    contribution_score = normalize_score((repos_count * 1.5) + (languages_count * 7) + (0.6 * commit_frequency))
    github_score = normalize_score((0.4 * contribution_score) + (0.3 * commit_frequency) + (0.3 * min(100, repos_count * 4)))

    top_languages = sorted(language_counter, key=language_counter.get, reverse=True)[:5]

    return {
        "repos_count": repos_count,
        "commit_frequency": commit_frequency,
        "languages_count": languages_count,
        "contribution_score": contribution_score,
        "github_score": github_score,
        "top_languages": top_languages,
    }
