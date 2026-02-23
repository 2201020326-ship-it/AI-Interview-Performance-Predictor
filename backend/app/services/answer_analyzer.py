import re

from textblob import TextBlob
from transformers import pipeline

from backend.app.services.feature_engineering import detect_skills, normalize_score

_SENTIMENT_PIPELINE = None


def get_sentiment_pipeline():
    global _SENTIMENT_PIPELINE
    if _SENTIMENT_PIPELINE is None:
        try:
            _SENTIMENT_PIPELINE = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")
        except Exception:
            _SENTIMENT_PIPELINE = False
    return _SENTIMENT_PIPELINE


def _pace_score(speech_pace_wpm: float | None) -> float:
    if speech_pace_wpm is None:
        return 60.0
    if 120 <= speech_pace_wpm <= 165:
        return 90.0
    if 100 <= speech_pace_wpm <= 185:
        return 75.0
    if 80 <= speech_pace_wpm <= 210:
        return 60.0
    return 45.0


def _filler_penalty_score(filler_word_ratio: float | None) -> float:
    if filler_word_ratio is None:
        return 65.0
    ratio = max(0.0, min(1.0, filler_word_ratio))
    return normalize_score(100 - (ratio * 180))


def analyze_answers_text(
    answers_text: str,
    camera_engagement_score: float | None = None,
    speech_pace_wpm: float | None = None,
    filler_word_ratio: float | None = None,
    response_duration_sec: float | None = None,
) -> dict:
    blob = TextBlob(answers_text)

    sentences = [line.strip() for line in re.split(r"[.!?]", answers_text) if line.strip()]
    words = re.findall(r"\b\w+\b", answers_text)

    grammar_score = normalize_score(100 - (max(0, len(words) * 0.02 - len(sentences) * 2)))

    technical_keywords = detect_skills(answers_text)
    keyword_density = normalize_score((len(technical_keywords) / max(1, len(words))) * 1000)

    sentiment_model = get_sentiment_pipeline()
    if sentiment_model:
        sentiment_result = sentiment_model(answers_text[:512])[0]
        raw_confidence = sentiment_result["score"] * (100 if sentiment_result["label"] == "POSITIVE" else 65)
        confidence_score = normalize_score(raw_confidence)
    else:
        confidence_score = normalize_score(60 + max(0, blob.sentiment.polarity) * 40)

    pace_score = _pace_score(speech_pace_wpm)
    filler_score = _filler_penalty_score(filler_word_ratio)
    camera_score = normalize_score(camera_engagement_score if camera_engagement_score is not None else 60)

    communication_score = normalize_score(
        (0.3 * grammar_score)
        + (0.15 * keyword_density)
        + (0.25 * confidence_score)
        + (0.15 * pace_score)
        + (0.10 * filler_score)
        + (0.05 * camera_score)
    )

    return {
        "grammar_score": grammar_score,
        "technical_keyword_density": keyword_density,
        "confidence_score": confidence_score,
        "camera_engagement_score": camera_score,
        "speech_pace_wpm": round(speech_pace_wpm, 2) if speech_pace_wpm is not None else None,
        "pace_score": pace_score,
        "filler_word_ratio": round(filler_word_ratio, 3) if filler_word_ratio is not None else None,
        "filler_score": filler_score,
        "response_duration_sec": round(response_duration_sec, 2) if response_duration_sec is not None else None,
        "communication_score": communication_score,
        "polarity": round(blob.sentiment.polarity, 3),
    }
