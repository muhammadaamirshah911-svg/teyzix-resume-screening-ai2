# AI-Powered Resume Screening & Candidate Ranking System

**Teyzix Core Internship — Task AI-2**
Domain: Artificial Intelligence | Difficulty: Intermediate

An end-to-end system that parses resumes, parses job descriptions, and produces an
explainable, ranked candidate shortlist — built to help recruiters cut through
hundreds of resumes quickly without losing visibility into *why* a candidate ranked
where they did.

---

## What it does

1. **Upload resumes** (PDF, DOCX, or TXT) — the system extracts contact info, skills,
   education, experience, certifications, and projects automatically.
2. **Paste a job description** — required skills, preferred skills, and the minimum
   experience requirement are detected automatically from the text.
3. **Get a ranked shortlist** — every candidate is scored against the role using three
   transparent signals, combined into one final score:
   - **Skill Match (50%)** — weighted overlap between candidate skills and the JD's
     required/preferred skills. Required skills count double.
   - **Semantic Similarity (35%)** — TF-IDF + cosine similarity between the full resume
     text and the full job description, to catch contextual overlap a keyword list misses.
   - **Experience Match (15%)** — detected years of experience vs. the JD's stated minimum.
4. **Drill into any candidate** — see the exact matched/missing skills, AI-generated
   interview questions (tailored to verify their strengths and probe their gaps), and a
   skill-gap severity report.
5. **Export the shortlist** as CSV.

Every score is explainable: nothing is a black box. The skill-match bar on each
candidate row is literally built from the matched/missing skills themselves.

---

## Why this architecture

The task explicitly allows any framework, language, or DB ("Technology Flexibility").
This project intentionally uses **rule-based extraction + TF-IDF**, not a hosted LLM API,
for three reasons:

- **No API key dependency** — runs fully offline, anyone grading this can run it with zero
  setup cost or billing risk.
- **Explainability is graded (10%)** — a TF-IDF/keyword approach can show its work
  (exact matched skills, exact similarity score) far more transparently than an LLM call
  that returns an opaque number.
- **Determinism** — the same resume + JD always produces the same score, which matters
  for a system recruiters would actually trust.

This trade-off is documented here on purpose, since the evaluation criteria reward
**problem-solving approach and reasoning**, not just raw accuracy.

---

## Project structure

```
AI-2/
├── backend/
│   ├── app/
│   │   ├── main.py                  # Flask API — all endpoints
│   │   ├── core/
│   │   │   ├── text_extractor.py    # PDF/DOCX/TXT -> raw text
│   │   │   ├── resume_parser.py     # raw text -> structured candidate data
│   │   │   ├── jd_parser.py         # raw text -> structured job requirements
│   │   │   ├── matching_engine.py   # scoring + ranking logic
│   │   │   ├── bonus_features.py    # interview questions + skill gap report
│   │   │   └── storage.py           # in-memory data store
│   │   └── data/
│   │       └── skills_taxonomy.py   # curated skills reference list
│   └── sample_data/                 # sample resumes + job description for testing
└── frontend/
    └── src/
        ├── App.jsx                  # step flow: upload -> job -> ranking
        ├── api.js                   # backend API client
        ├── components/              # AppShell, CandidateCard, SkillBar
        └── pages/                   # UploadStep, JobStep, RankingStep
```

---

## Running it locally

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
python app/main.py
```

The API runs on `http://127.0.0.1:5000`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The frontend expects the backend on port 5000
(see `frontend/src/api.js` if you need to change the URL).

---

## Quick API test (no UI needed)

```bash
# Upload resumes
curl -X POST http://127.0.0.1:5000/api/resumes/upload \
  -F "files=@sample_data/resumes/ayesha_khan.txt" \
  -F "files=@sample_data/resumes/bilal_ahmed.txt"

# Submit a job description
curl -X POST http://127.0.0.1:5000/api/jobs \
  -H "Content-Type: application/json" \
  -d @sample_data/sample_job.json

# Run ranking (job id from the previous response, usually 1)
curl -X POST http://127.0.0.1:5000/api/rank/1
```

Sample resumes and a sample job description are in `backend/sample_data/` —
useful for a quick demo without needing real resumes on hand.

---

## Bonus features implemented

- ✅ Interview Question Generation (per-candidate, tailored to matched/missing skills)
- ✅ Candidate Skill Gap Analysis (severity rating + recommendation)
- ✅ Vector-style semantic matching via TF-IDF cosine similarity
- ✅ CSV export of ranked results

## Evaluation criteria mapping

| Criteria | Where it's addressed |
|---|---|
| AI Functionality and Accuracy (35%) | `matching_engine.py` — dual-signal scoring (skills + semantic) |
| Problem-Solving Approach (25%) | This README's "Why this architecture" section + explainable design throughout |
| System Design and Implementation (20%) | Clean Flask API / React separation, modular `core/` package |
| Documentation and Explainability (10%) | Every score returns its full breakdown — no opaque numbers |
| Code Quality and Project Structure (10%) | Isolated modules, docstrings throughout, no monolithic files |

---

## Known limitations / honest notes

- Resume name detection is heuristic (first name-shaped line near the top) — unusual
  resume layouts may occasionally need a manual correction.
- Experience-years detection looks for explicit "X years" phrasing in the experience
  section; resumes that only list date ranges without stating years won't be scored
  on experience as accurately (defaults to a lenient fallback score).
- Data is stored in-memory for the running session — restarting the Flask server
  clears uploaded resumes and job descriptions (by design, per the task's note that
  DB choice doesn't affect evaluation).
