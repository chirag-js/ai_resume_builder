"""text_cleaner.py

Cleans and normalizes raw resume text while preserving technical symbols
such as C++, C#, and .NET, as required by the project guidance.
"""

import re

# Technical tokens that must survive cleaning untouched.
PROTECTED_TOKENS = ["c++", "c#", ".net"]


def clean_text(text: str) -> str:
    """Collapse whitespace and strip the text, keeping technical symbols intact."""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def normalize_for_matching(text: str) -> str:
    """Lowercase the text for skill/keyword comparison while protecting
    technical symbols like C++, C#, and .NET from being mangled."""
    normalized = text.lower()
    for token in PROTECTED_TOKENS:
        normalized = normalized.replace(token, f" {token} ")
    normalized = re.sub(r"[^a-z0-9\.\#\+\s]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized.strip()


def word_count(text: str) -> int:
    return len(text.split())