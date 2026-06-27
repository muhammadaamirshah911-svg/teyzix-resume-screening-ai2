"""
jd_parser.py
-------------
Parses a job description (plain text) into structured requirements:
  - required_skills
  - preferred_skills (nice-to-have)
  - min_experience_years
  - raw_text

Heuristics:
  - Skills are matched against the same SKILLS_DB taxonomy used for resumes,
    so resume<->JD skill comparison is apples-to-apples.
  - "Required" vs "Preferred" skills are split by scanning for section
    cues like "must have", "required", "preferred", "nice to have",
    "good to have". If no such split exists, all detected skills are
    treated as required.
  - Experience: regex for patterns like "3+ years", "2-4 years experience".
"""

import re
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.skills_taxonomy import SKILLS_DB, normalize_skill


EXPERIENCE_RE = re.compile(
    r"(\d+)\+?\s*(?:-|to)?\s*\d*\s*years?", re.IGNORECASE
)

PREFERRED_CUES = [
    "preferred", "nice to have", "good to have", "bonus", "a plus",
    "desirable", "advantageous", "is a plus",
]
REQUIRED_CUES = [
    "required", "must have", "must-have", "mandatory", "essential",
    "minimum qualification", "requirements",
]


def _find_skills_in(text: str):
    text_lower = " " + text.lower() + " "
    found = set()
    for skill in sorted(SKILLS_DB, key=len, reverse=True):
        pattern = r"(?<![a-zA-Z0-9+#.])" + re.escape(skill) + r"(?![a-zA-Z0-9+#])"
        if re.search(pattern, text_lower):
            found.add(normalize_skill(skill))
    return found


def extract_min_experience(text: str):
    match = EXPERIENCE_RE.search(text)
    if match:
        try:
            return int(match.group(1))
        except (ValueError, TypeError):
            return None
    return None


def split_required_preferred(text: str):
    """
    Splits the JD text into a 'preferred' block and a 'required'/remaining
    block based on cue phrases, then extracts skills separately from each.
    If no preferred cues are found, everything is treated as required.
    """
    lower = text.lower()
    pref_idx = None
    for cue in PREFERRED_CUES:
        idx = lower.find(cue)
        if idx != -1 and (pref_idx is None or idx < pref_idx):
            pref_idx = idx

    if pref_idx is None:
        return text, ""  # required_block, preferred_block

    required_block = text[:pref_idx]
    preferred_block = text[pref_idx:]
    return required_block, preferred_block


def parse_job_description(text: str) -> dict:
    required_block, preferred_block = split_required_preferred(text)

    required_skills = _find_skills_in(required_block)
    preferred_skills = _find_skills_in(preferred_block) if preferred_block else set()

    # Don't double count: if a skill is in both, keep it as required only
    preferred_skills -= required_skills

    # If literally nothing was split out as preferred, fall back to
    # treating all found skills (from the whole doc) as required.
    if not required_skills and not preferred_skills:
        required_skills = _find_skills_in(text)

    return {
        "required_skills": sorted(required_skills),
        "preferred_skills": sorted(preferred_skills),
        "min_experience_years": extract_min_experience(text),
        "raw_text": text,
    }
