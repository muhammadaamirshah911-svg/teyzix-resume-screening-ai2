"""
resume_parser.py
------------------
Rule-based + heuristic resume parser. Converts raw resume text into a
structured dictionary: name, email, phone, links, skills, education,
experience, certifications, and projects.

Design notes (for explainability):
  - Contact info (email/phone/links) -> regex, very reliable.
  - Name -> heuristic: first non-empty, non-contact line near the top
    of the resume that looks like a human name (title case, 2-4 words,
    no digits/symbols).
  - Sections (skills/education/experience/certifications/projects) ->
    detected via common header keywords, then the text block following
    each header (until the next recognized header) is captured.
  - Skills -> cross-referenced against a curated taxonomy (skills_taxonomy.py)
    so matches are deterministic and easy to justify in the UI.
"""

import re
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.skills_taxonomy import SKILLS_DB, normalize_skill


EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_RE = re.compile(
    r"(\+?\d{1,3}[-.\s]?)?(\(?\d{2,4}\)?[-.\s]?)\d{3,4}[-.\s]?\d{3,4}"
)
LINKEDIN_RE = re.compile(r"(https?://)?(www\.)?linkedin\.com/[A-Za-z0-9_\-/]+", re.IGNORECASE)
GITHUB_RE = re.compile(r"(https?://)?(www\.)?github\.com/[A-Za-z0-9_\-/]+", re.IGNORECASE)

# Section header keywords -> canonical section name
SECTION_HEADERS = {
    "skills": ["skills", "technical skills", "core competencies", "technologies",
               "tools & technologies", "key skills"],
    "education": ["education", "academic background", "academic qualification",
                  "educational background"],
    "experience": ["experience", "work experience", "professional experience",
                   "employment history", "work history", "internship experience"],
    "certifications": ["certifications", "certificates", "licenses & certifications",
                        "courses & certifications"],
    "projects": ["projects", "academic projects", "personal projects",
                 "key projects", "project experience"],
    "summary": ["summary", "professional summary", "objective", "career objective",
                "profile", "about me"],
}

# Flatten for quick lookup: header text -> canonical section
_HEADER_LOOKUP = {}
for canonical, variants in SECTION_HEADERS.items():
    for v in variants:
        _HEADER_LOOKUP[v.lower()] = canonical


def _is_probable_header(line: str):
    """Returns canonical section name if `line` looks like a section header."""
    clean = line.strip().lower().strip(":").strip()
    if not clean or len(clean) > 40:
        return None
    if clean in _HEADER_LOOKUP:
        return _HEADER_LOOKUP[clean]
    # also allow headers like "SKILLS" with extra punctuation/spacing
    compact = re.sub(r"[^a-z& ]", "", clean).strip()
    return _HEADER_LOOKUP.get(compact)


def extract_email(text: str):
    match = EMAIL_RE.search(text)
    return match.group(0) if match else None


def extract_phone(text: str):
    for line in text.split("\n")[:40]:  # phones usually appear early
        match = PHONE_RE.search(line)
        if match:
            candidate = match.group(0).strip()
            digits = re.sub(r"\D", "", candidate)
            if 7 <= len(digits) <= 15:
                return candidate
    # fallback: search whole text
    match = PHONE_RE.search(text)
    return match.group(0).strip() if match else None


def extract_links(text: str):
    links = {}
    li = LINKEDIN_RE.search(text)
    gh = GITHUB_RE.search(text)
    if li:
        links["linkedin"] = li.group(0)
    if gh:
        links["github"] = gh.group(0)
    return links


def extract_name(text: str, email: str = None):
    """
    Heuristic: scan the first ~10 non-empty lines. Skip lines that are
    contact info, section headers, or contain digits/emails. The first
    line that looks like 'First Last' or 'First Middle Last' (Title Case,
    2-4 words, alphabetic) is taken as the candidate's name.
    """
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    for line in lines[:10]:
        if EMAIL_RE.search(line) or PHONE_RE.search(line):
            continue
        if _is_probable_header(line):
            continue
        if any(ch.isdigit() for ch in line):
            continue
        words = line.split()
        if 1 < len(words) <= 4 and all(w.replace("-", "").replace(".", "").isalpha() for w in words):
            # Title-case-ish check (allows ALL CAPS names too)
            if line.isupper() or line.istitle() or sum(w[0].isupper() for w in words) >= len(words) - 1:
                return line.title() if line.isupper() else line
    # fallback: use the email prefix
    if email:
        prefix = email.split("@")[0]
        cleaned = re.sub(r"[._\d]+", " ", prefix).strip()
        if cleaned:
            return cleaned.title()
    return "Unknown Candidate"


def split_into_sections(text: str):
    """
    Walks line by line, detects header lines, and groups subsequent
    lines under the most recently seen canonical section.
    Lines before the first detected header go into 'header' (name/contact area).
    """
    sections = {"header": []}
    current = "header"
    for line in text.split("\n"):
        header = _is_probable_header(line)
        if header:
            current = header
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def extract_skills(text: str):
    """
    Cross-references resume text (lowercased) against SKILLS_DB.
    Uses word-boundary matching so 'java' doesn't falsely match inside
    'javascript', etc. (handled by checking longer multi-word skills first).
    """
    text_lower = " " + text.lower() + " "
    found = set()

    # Sort by length desc so multi-word skills are checked before short ones
    # (prevents 'react' from over-matching when 'react native' is present, etc.)
    for skill in sorted(SKILLS_DB, key=len, reverse=True):
        pattern = r"(?<![a-zA-Z0-9+#.])" + re.escape(skill) + r"(?![a-zA-Z0-9+#])"
        if re.search(pattern, text_lower):
            found.add(normalize_skill(skill))

    return sorted(found)


def parse_resume(text: str, filename: str = None) -> dict:
    """
    Main entry point: takes raw resume text, returns a structured dict.
    """
    email = extract_email(text)
    phone = extract_phone(text)
    links = extract_links(text)
    name = extract_name(text, email)
    sections = split_into_sections(text)
    skills = extract_skills(text)

    return {
        "filename": filename,
        "name": name,
        "email": email,
        "phone": phone,
        "links": links,
        "skills": skills,
        "education": sections.get("education", ""),
        "experience": sections.get("experience", ""),
        "certifications": sections.get("certifications", ""),
        "projects": sections.get("projects", ""),
        "summary": sections.get("summary", ""),
        "raw_text": text,
    }
