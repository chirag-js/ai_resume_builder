"""roadmap_generator.py

Generates a simple, rule-based week-by-week learning roadmap based on
missing skills for a selected target role, as described in Module 6
(Skill-Gap Analysis) of the project guide.
"""

from typing import Dict, List

# A small set of topic hints for common skills. Falls back to a generic
# "Learn the basics of X" entry when a skill isn't in this dictionary.
TOPIC_HINTS: Dict[str, str] = {
    "fastapi": "FastAPI basics and building REST endpoints",
    "docker": "Docker fundamentals and containerizing an app",
    "mlflow": "MLflow for experiment tracking and model versioning",
    "cloud deployment": "Deploying an app to a cloud platform (Render/Streamlit Cloud)",
    "sql": "SQL fundamentals and writing queries",
    "git": "Git basics: commits, branches, pull requests",
    "github": "Using GitHub for version control and collaboration",
    "power bi": "Building dashboards in Power BI",
    "rest api": "Designing and consuming REST APIs",
    "pytorch": "PyTorch basics for building and training models",
    "opencv": "Image processing fundamentals with OpenCV",
}


def generate_roadmap(missing_skills: List[str], weeks: int = 4) -> List[str]:
    """Produce a simple week-by-week roadmap covering the missing skills."""
    if not missing_skills:
        return ["No major skill gaps found for this role. Focus on deepening existing skills."]

    roadmap: List[str] = []
    skills_per_week = max(1, -(-len(missing_skills) // weeks))  # ceiling division

    for week_index in range(weeks):
        start = week_index * skills_per_week
        chunk = missing_skills[start : start + skills_per_week]
        if not chunk:
            break

        topics = [TOPIC_HINTS.get(skill, f"Learn the basics of {skill}") for skill in chunk]
        roadmap.append(f"Week {week_index + 1}: {'; '.join(topics)}")

    return roadmap