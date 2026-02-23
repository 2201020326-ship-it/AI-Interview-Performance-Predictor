import random
from pathlib import Path

import pandas as pd


def generate_row() -> dict:
    resume_skill_count = random.randint(2, 18)
    resume_experience_score = random.uniform(20, 95)
    job_keyword_match = random.uniform(15, 95)

    github_repos_count = random.randint(0, 80)
    github_commit_frequency = random.uniform(0, 100)
    github_languages_count = random.randint(0, 10)

    answer_grammar_score = random.uniform(30, 98)
    answer_confidence_score = random.uniform(20, 95)

    technical_score = (
        0.4 * min(100, (resume_skill_count * 5 + resume_experience_score * 0.5 + job_keyword_match * 0.5) / 1.5)
        + 0.4 * min(100, github_repos_count * 1.5 + github_commit_frequency * 0.6 + github_languages_count * 5)
        + 0.2 * random.uniform(20, 95)
    )
    communication_score = 0.5 * answer_grammar_score + 0.5 * answer_confidence_score

    latent = 0.55 * technical_score + 0.45 * communication_score
    selected = 1 if latent + random.uniform(-12, 12) >= 62 else 0

    sample_text = (
        f"skills {resume_skill_count} repos {github_repos_count} keywords {round(job_keyword_match)} "
        f"confidence {round(answer_confidence_score)}"
    )

    return {
        "technical_score": round(technical_score, 2),
        "communication_score": round(communication_score, 2),
        "resume_skill_count": resume_skill_count,
        "resume_experience_score": round(resume_experience_score, 2),
        "job_keyword_match": round(job_keyword_match, 2),
        "github_repos_count": github_repos_count,
        "github_commit_frequency": round(github_commit_frequency, 2),
        "github_languages_count": github_languages_count,
        "answer_grammar_score": round(answer_grammar_score, 2),
        "answer_confidence_score": round(answer_confidence_score, 2),
        "nlp_text": sample_text,
        "selected": selected,
    }


def main(output_path: str = "data/synthetic_interview_dataset.csv", rows: int = 1500):
    data = [generate_row() for _ in range(rows)]
    df = pd.DataFrame(data)

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)

    print(f"Dataset saved: {output} | rows={len(df)}")


if __name__ == "__main__":
    main()
