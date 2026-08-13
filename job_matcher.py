"""job_matcher.py

Compares the resume's extracted skills against each job role in
data/job_roles.csv and ranks roles from highest to lowest match score,
as described in Module 5 of the project guide (Matching and Recommendation).
"""

from typing import Dict, List, Tuple

import pandas as pd


def load_job_roles(path: str = "data/job_roles.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def _parse_required_skills(raw: str) -> List[str]:
    return [skill.strip().lower() for skill in str(raw).split(";") if skill.strip()]


def rank_job_roles(
    resume_skills: List[str], job_roles: pd.DataFrame
) -> List[Dict]:
    """Rank every job role by the fraction of its required skills found in the resume.

    Returns a list of dicts sorted by score descending:
    {role, score (0-100), matched_skills, missing_skills}
    """
    resume_skill_set = {skill.lower() for skill in resume_skills}
    results: List[Dict] = []

    for _, row in job_roles.iterrows():
        role_name = str(row["job_role"]).strip()
        required = _parse_required_skills(row["required_skills"])

        if not required:
            continue

        matched = [skill for skill in required if skill in resume_skill_set]
        missing = [skill for skill in required if skill not in resume_skill_set]
        score = round((len(matched) / len(required)) * 100)

        results.append(
            {
                "role": role_name,
                "score": score,
                "matched_skills": matched,
                "missing_skills": missing,
            }
        )

    results.sort(key=lambda item: item["score"], reverse=True)
    return results


def top_roles(ranked_roles: List[Dict], top_n: int = 3) -> List[Dict]:
    return ranked_roles[:top_n]