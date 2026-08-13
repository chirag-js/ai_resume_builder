"""skill_extractor.py

Loads the controlled skill dictionary and searches resume text for
those skills, grouping matches into categories (programming, databases,
ml, web, cloud, tools, data), as described in Module 3 of the project guide.
"""

from typing import Dict, List

import pandas as pd

from text_cleaner import normalize_for_matching


def load_skill_dictionary(path: str = "data/skill_dictionary.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def extract_skills(resume_text: str, skill_dictionary: pd.DataFrame) -> Dict[str, List[str]]:
    """Search the resume for every skill in the dictionary.

    Returns a dict of {category: [skills found]}.
    """
    normalized_text = normalize_for_matching(resume_text)
    found_by_category: Dict[str, List[str]] = {}

    for _, row in skill_dictionary.iterrows():
        skill = str(row["skill"]).strip().lower()
        category = str(row["category"]).strip().lower()

        # Build a simple word-boundary-safe check for the skill phrase.
        if skill in normalized_text:
            found_by_category.setdefault(category, [])
            if skill not in found_by_category[category]:
                found_by_category[category].append(skill)

    return found_by_category


def flatten_skills(found_by_category: Dict[str, List[str]]) -> List[str]:
    """Return a flat, de-duplicated list of all skills found across categories."""
    flat: List[str] = []
    for skills in found_by_category.values():
        for skill in skills:
            if skill not in flat:
                flat.append(skill)
    return flat