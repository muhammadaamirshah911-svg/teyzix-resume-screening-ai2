AI-Powered Resume Screening & Candidate Ranking System
Teyzix Core Internship — Task AI-2

WHAT THIS IS
A full-stack system (Flask backend + React frontend) that parses resumes,
parses job descriptions, and produces an explainable ranked candidate
shortlist, with AI-generated interview questions and skill-gap analysis
as bonus features.

See README.md in this folder for full documentation, architecture
reasoning, and the evaluation-criteria mapping.

HOW TO RUN

Backend:
  cd backend
  python3 -m venv venv
  source venv/bin/activate        (Windows: venv\Scripts\activate)
  pip install -r requirements.txt
  python app/main.py
  -> runs on http://127.0.0.1:5000

Frontend:
  cd frontend
  npm install
  npm run dev
  -> open http://localhost:5173

QUICK DEMO WITHOUT THE UI
Sample resumes (PDF + TXT) and a sample job description are included in
backend/sample_data/ — see README.md "Quick API test" section for
ready-to-run curl commands.

Author: Aamir
Submission date: see ZIP filename / form submission
