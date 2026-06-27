"""
matching_engine.py
--------------------
Core AI matching logic. Combines two explainable signals into one
final score per candidate:

  1. Skill Match Score (0-100):
     Weighted overlap between candidate skills and JD required/preferred
     skills. Required skills carry more weight than preferred ones.
     This score is fully explainable: matched_required, missing_required,
     matched_preferred are all returned alongside the number.

  2. Semantic Similarity Score (0-100):
     TF-IDF vectorization + cosine similarity between the full resume
     text and the full JD text. Captures contextual/semantic overlap
     that a pure keyword list misses (e.g. similar phrasing, related
     terminology, project descriptions matching responsibilities).

  3. Experience Score (0-100):
     Simple comparison of detected years of experience (extracted from
     the resume's experience section) against the JD's minimum requirement.

Final Score = weighted sum of the three (weights configurable).
Default weights: skills 50%, semantic 35%, experience 15%.

Each candidate also gets a short, rule-based "summary" of strengths
and weaknesses, generated from the same signals (no opaque black box).
"""

import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DEFAULT_WEIGHTS = {
    "skills": 0.50,
    "semantic": 0.35,
    "experience": 0.15,
}

EXPERIENCE_YEAR_RE = re.compile(r"(\d+)\+?\s*years?", re.IGNORECASE)


def _skill_match_score(candidate_skills, required_skills, preferred_skills):
    """
    Returns (score_0_100, breakdown_dict).
    Required skills are weighted 2x preferred skills in the score.
    """
    candidate_set = set(candidate_skills)
    required_set = set(required_skills)
    preferred_set = set(preferred_skills)

    matched_required = sorted(candidate_set & required_set)
    missing_required = sorted(required_set - candidate_set)
    matched_preferred = sorted(candidate_set & preferred_set)
    missing_preferred = sorted(preferred_set - candidate_set)

    total_weight = len(required_set) * 2 + len(preferred_set) * 1
    earned_weight = len(matched_required) * 2 + len(matched_preferred) * 1

    if total_weight == 0:
        # No skills specified in JD at all -> neutral score
        score = 50.0
    else:
        score = round((earned_weight / total_weight) * 100, 2)

    return score, {
        "matched_required": matched_required,
        "missing_required": missing_required,
        "matched_preferred": matched_preferred,
        "missing_preferred": missing_preferred,
        "candidate_extra_skills": sorted(candidate_set - required_set - preferred_set),
    }


def _semantic_similarity_score(resume_text: str, jd_text: str):
    """
    TF-IDF + cosine similarity between resume and JD full text.
    Returns a 0-100 score.
    """
    if not resume_text.strip() or not jd_text.strip():
        return 0.0

    try:
        vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
        tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
        sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return round(float(sim) * 100, 2)
    except ValueError:
        # Happens if both texts reduce to empty vocab after stopword removal
        return 0.0


def _extract_years_experience(experience_text: str):
    """Finds the largest 'N years' mention in the experience section as a proxy."""
    matches = EXPERIENCE_YEAR_RE.findall(experience_text or "")
    years = [int(m) for m in matches]
    return max(years) if years else 0


def _experience_score(candidate_years: int, min_required_years):
    if not min_required_years or min_required_years <= 0:
        return 100.0  # no requirement specified -> full marks
    if candidate_years >= min_required_years:
        return 100.0
    if candidate_years == 0:
        return 20.0  # some leniency: many resumes don't state years explicitly
    ratio = candidate_years / min_required_years
    return round(max(20.0, ratio * 100), 2)


def _generate_summary(skill_breakdown, semantic_score, experience_score, final_score):
    """Rule-based natural-language summary of strengths/weaknesses."""
    strengths = []
    weaknesses = []

    if skill_breakdown["matched_required"]:
        strengths.append(
            f"Matches {len(skill_breakdown['matched_required'])} required skill(s): "
            f"{', '.join(skill_breakdown['matched_required'][:6])}"
            + ("..." if len(skill_breakdown["matched_required"]) > 6 else "")
        )
    if skill_breakdown["matched_preferred"]:
        strengths.append(
            f"Also has {len(skill_breakdown['matched_preferred'])} preferred skill(s): "
            f"{', '.join(skill_breakdown['matched_preferred'][:4])}"
        )
    if semantic_score >= 40:
        strengths.append("Strong overall textual/contextual alignment with the job description.")
    if experience_score >= 100:
        strengths.append("Meets or exceeds the stated experience requirement.")

    if skill_breakdown["missing_required"]:
        weaknesses.append(
            f"Missing {len(skill_breakdown['missing_required'])} required skill(s): "
            f"{', '.join(skill_breakdown['missing_required'][:6])}"
            + ("..." if len(skill_breakdown["missing_required"]) > 6 else "")
        )
    if semantic_score < 20:
        weaknesses.append("Low overall contextual overlap with the job description text.")
    if experience_score < 50:
        weaknesses.append("Experience appears below the stated requirement.")

    if not strengths:
        strengths.append("No strong skill or contextual matches detected.")
    if not weaknesses:
        weaknesses.append("No major gaps detected against this job description.")

    return {"strengths": strengths, "weaknesses": weaknesses}


def score_candidate(parsed_resume: dict, parsed_jd: dict, weights: dict = None) -> dict:
    """
    Scores a single parsed resume against a single parsed job description.
    Returns a full breakdown dict including the final weighted score.
    """
    weights = weights or DEFAULT_WEIGHTS

    skill_score, skill_breakdown = _skill_match_score(
        parsed_resume.get("skills", []),
        parsed_jd.get("required_skills", []),
        parsed_jd.get("preferred_skills", []),
    )

    semantic_score = _semantic_similarity_score(
        parsed_resume.get("raw_text", ""), parsed_jd.get("raw_text", "")
    )

    candidate_years = _extract_years_experience(parsed_resume.get("experience", ""))
    exp_score = _experience_score(candidate_years, parsed_jd.get("min_experience_years"))

    final_score = round(
        skill_score * weights["skills"]
        + semantic_score * weights["semantic"]
        + exp_score * weights["experience"],
        2,
    )

    summary = _generate_summary(skill_breakdown, semantic_score, exp_score, final_score)

    return {
        "candidate_id": parsed_resume.get("id"),
        "candidate_name": parsed_resume.get("name"),
        "filename": parsed_resume.get("filename"),
        "email": parsed_resume.get("email"),
        "phone": parsed_resume.get("phone"),
        "final_score": final_score,
        "scores": {
            "skill_match": skill_score,
            "semantic_similarity": semantic_score,
            "experience_match": exp_score,
        },
        "weights_used": weights,
        "skill_breakdown": skill_breakdown,
        "candidate_years_experience": candidate_years,
        "summary": summary,
    }


def rank_candidates(parsed_resumes: list, parsed_jd: dict, weights: dict = None) -> list:
    """
    Scores and ranks a list of parsed resumes against one job description.
    Returns results sorted by final_score descending, with a 'rank' field added.
    """
    results = [score_candidate(r, parsed_jd, weights) for r in parsed_resumes]
    results.sort(key=lambda x: x["final_score"], reverse=True)
    for i, r in enumerate(results, start=1):
        r["rank"] = i
    return results
