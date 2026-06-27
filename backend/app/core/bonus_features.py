"""
bonus_features.py
-------------------
Implements two of the optional bonus features from the task spec:
  1. Interview Question Generation - generates targeted questions based
     on the candidate's matched skills (to verify depth) and missing
     skills (to probe willingness/ability to learn).
  2. Candidate Skill Gap Analysis - a structured breakdown of exactly
     which required/preferred skills are missing, already covered in
     matching_engine's skill_breakdown, surfaced here as a readable report.

Kept rule-based/template-driven (no external LLM call) so the whole
project runs offline with zero API keys, consistent with the rest of
the pipeline's explainability goal.
"""

QUESTION_TEMPLATES_BY_SKILL = {
    "python": "Can you walk me through a Python project where you optimized performance or memory usage?",
    "machine learning": "Describe a machine learning model you built end-to-end — from data prep to evaluation.",
    "deep learning": "What architecture choices did you make in a deep learning project, and why?",
    "nlp": "Tell me about an NLP task you've solved. How did you handle preprocessing and evaluation?",
    "sql": "How would you optimize a slow-running SQL query on a large table?",
    "react": "Walk me through how you manage state in a non-trivial React application.",
    "react.js": "Walk me through how you manage state in a non-trivial React application.",
    "flask": "How do you structure a Flask application for a production-grade API?",
    "django": "How do you handle authentication and permissions in Django?",
    "docker": "Describe how you containerized an application and any challenges you faced.",
    "aws": "Which AWS services have you used in production, and for what purpose?",
    "git": "Tell me about a time you resolved a tricky merge conflict.",
}

GENERIC_QUESTION_TEMPLATES = [
    "Can you describe a project where you used {skill}? What was your specific contribution?",
    "What challenges have you faced while working with {skill}, and how did you resolve them?",
    "How would you explain {skill} to someone with no technical background?",
]

LEARNING_GAP_TEMPLATES = [
    "This role requires {skill}, which isn't listed on your resume — have you worked with it informally, or how would you approach learning it quickly?",
    "We use {skill} heavily in this role. What's your plan to ramp up on it if you haven't used it before?",
]


def generate_interview_questions(matched_skills, missing_required_skills, max_questions=8):
    """
    Builds a mixed list of questions:
      - Depth questions for top matched skills (verify real proficiency)
      - Gap questions for missing required skills (assess learning ability)
    """
    questions = []

    for skill in matched_skills[:5]:
        if skill in QUESTION_TEMPLATES_BY_SKILL:
            questions.append({"type": "depth_check", "skill": skill,
                               "question": QUESTION_TEMPLATES_BY_SKILL[skill]})
        else:
            template = GENERIC_QUESTION_TEMPLATES[len(questions) % len(GENERIC_QUESTION_TEMPLATES)]
            questions.append({"type": "depth_check", "skill": skill,
                               "question": template.format(skill=skill)})

    for skill in missing_required_skills[:4]:
        template = LEARNING_GAP_TEMPLATES[len(questions) % len(LEARNING_GAP_TEMPLATES)]
        questions.append({"type": "gap_check", "skill": skill,
                           "question": template.format(skill=skill)})

    return questions[:max_questions]


def generate_skill_gap_report(skill_breakdown: dict) -> dict:
    """
    Turns the matching engine's skill_breakdown into a readable gap report.
    """
    missing_required = skill_breakdown.get("missing_required", [])
    missing_preferred = skill_breakdown.get("missing_preferred", [])

    severity = "Low"
    if len(missing_required) >= 4:
        severity = "High"
    elif len(missing_required) >= 1:
        severity = "Medium"

    return {
        "severity": severity,
        "missing_required_skills": missing_required,
        "missing_preferred_skills": missing_preferred,
        "recommendation": (
            "Strong fit — minimal upskilling needed."
            if severity == "Low" else
            "Moderate gap — candidate may need ramp-up time on a few required skills."
            if severity == "Medium" else
            "Significant gap — candidate is missing multiple core requirements for this role."
        ),
    }
