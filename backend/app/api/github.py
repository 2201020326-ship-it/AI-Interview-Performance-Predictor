from fastapi import APIRouter, Depends

from backend.app.api.deps import get_current_user
from backend.app.models.user import User
from backend.app.services.github_analyzer import analyze_github_profile

router = APIRouter(prefix="/api/github", tags=["GitHub"])


@router.get("/{username}")
def github_profile_summary(username: str, current_user: User = Depends(get_current_user)):
    return analyze_github_profile(username)
