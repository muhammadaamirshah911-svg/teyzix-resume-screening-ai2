"""
main.py
--------
Flask REST API for the AI-Powered Resume Screening & Candidate Ranking System.

Endpoints:
  POST   /api/resumes/upload        Upload one or more resume files (PDF/DOCX/TXT)
  GET    /api/resumes                List all parsed candidates
  GET    /api/resumes/<id>           Get one candidate's full parsed detail
  DELETE /api/resumes                Clear all uploaded candidates (reset session)

  POST   /api/jobs                   Submit a job description (raw text)
  GET    /api/jobs                   List all submitted job descriptions
  GET    /api/jobs/<id>               Get one job description's parsed detail

  POST   /api/rank/<jd_id>            Run ranking of all candidates against a JD
  GET    /api/rank/<jd_id>            Get cached ranking results for a JD
  GET    /api/rank/<jd_id>/export     Export ranking results as CSV

  GET    /api/candidate/<id>/interview-questions?jd_id=<jd_id>
                                      Bonus: generate interview questions
  GET    /api/candidate/<id>/skill-gap?jd_id=<jd_id>
                                      Bonus: skill gap analysis report

  GET    /api/health                 Health check
"""

import os
import io
import csv
import sys
import tempfile

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.text_extractor import extract_text, TextExtractionError
from core.resume_parser import parse_resume
from core.jd_parser import parse_job_description
from core.matching_engine import rank_candidates, score_candidate
from core.bonus_features import generate_interview_questions, generate_skill_gap_report
from core import storage

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE_MB = 10

app = Flask(__name__)
CORS(app)
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE_MB * 1024 * 1024 * 20  # generous for batch uploads


def _allowed_file(filename: str) -> bool:
    return os.path.splitext(filename)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "resume-screening-api"})


# ---------------------------------------------------------------------------
# Resume endpoints
# ---------------------------------------------------------------------------

@app.route("/api/resumes/upload", methods=["POST"])
def upload_resumes():
    if "files" not in request.files:
        return jsonify({"error": "No files provided. Use form field name 'files'."}), 400

    files = request.files.getlist("files")
    if not files:
        return jsonify({"error": "No files provided."}), 400

    results = []
    errors = []

    for f in files:
        if f.filename == "":
            continue
        if not _allowed_file(f.filename):
            errors.append({"filename": f.filename, "error": "Unsupported file type. Use PDF, DOCX, or TXT."})
            continue

        suffix = os.path.splitext(f.filename)[1].lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            f.save(tmp.name)
            tmp_path = tmp.name

        try:
            text = extract_text(tmp_path)
            parsed = parse_resume(text, filename=f.filename)
            cid = storage.add_candidate(parsed)
            results.append({
                "id": cid,
                "filename": f.filename,
                "name": parsed["name"],
                "email": parsed["email"],
                "skills_found": len(parsed["skills"]),
            })
        except TextExtractionError as e:
            errors.append({"filename": f.filename, "error": str(e)})
        finally:
            os.unlink(tmp_path)

    return jsonify({"uploaded": results, "errors": errors}), 200


@app.route("/api/resumes", methods=["GET"])
def list_resumes():
    candidates = storage.list_candidates()
    summary = [
        {
            "id": c["id"],
            "filename": c["filename"],
            "name": c["name"],
            "email": c["email"],
            "phone": c["phone"],
            "skills": c["skills"],
        }
        for c in candidates
    ]
    return jsonify({"count": len(summary), "candidates": summary})


@app.route("/api/resumes/<int:cid>", methods=["GET"])
def get_resume(cid):
    candidate = storage.get_candidate(cid)
    if not candidate:
        return jsonify({"error": "Candidate not found"}), 404
    return jsonify(candidate)


@app.route("/api/resumes", methods=["DELETE"])
def clear_resumes():
    storage.clear_candidates()
    return jsonify({"message": "All candidates cleared."})


# ---------------------------------------------------------------------------
# Job description endpoints
# ---------------------------------------------------------------------------

@app.route("/api/jobs", methods=["POST"])
def submit_job():
    data = request.get_json(silent=True) or {}
    text = data.get("description", "").strip()
    title = data.get("title", "Untitled Position").strip()

    if not text:
        return jsonify({"error": "Job 'description' text is required."}), 400

    parsed = parse_job_description(text)
    parsed["title"] = title
    jid = storage.add_job_description(parsed)

    return jsonify({
        "id": jid,
        "title": title,
        "required_skills": parsed["required_skills"],
        "preferred_skills": parsed["preferred_skills"],
        "min_experience_years": parsed["min_experience_years"],
    }), 201


@app.route("/api/jobs", methods=["GET"])
def list_jobs():
    jobs = storage.list_job_descriptions()
    summary = [
        {
            "id": j["id"],
            "title": j.get("title", "Untitled Position"),
            "required_skills": j["required_skills"],
            "preferred_skills": j["preferred_skills"],
        }
        for j in jobs
    ]
    return jsonify({"count": len(summary), "jobs": summary})


@app.route("/api/jobs/<int:jid>", methods=["GET"])
def get_job(jid):
    job = storage.get_job_description(jid)
    if not job:
        return jsonify({"error": "Job description not found"}), 404
    return jsonify(job)


# ---------------------------------------------------------------------------
# Ranking endpoints
# ---------------------------------------------------------------------------

@app.route("/api/rank/<int:jid>", methods=["POST"])
def run_ranking(jid):
    job = storage.get_job_description(jid)
    if not job:
        return jsonify({"error": "Job description not found"}), 404

    candidates = storage.list_candidates()
    if not candidates:
        return jsonify({"error": "No candidates uploaded yet."}), 400

    body = request.get_json(silent=True) or {}
    weights = body.get("weights")  # optional custom weights override

    results = rank_candidates(candidates, job, weights=weights)
    storage.cache_results(jid, results)

    return jsonify({"job_id": jid, "job_title": job.get("title"), "results": results})


@app.route("/api/rank/<int:jid>", methods=["GET"])
def get_ranking(jid):
    results = storage.get_cached_results(jid)
    if results is None:
        return jsonify({"error": "No ranking has been run for this job yet. POST to /api/rank/<jid> first."}), 404
    job = storage.get_job_description(jid)
    return jsonify({"job_id": jid, "job_title": job.get("title") if job else None, "results": results})


@app.route("/api/rank/<int:jid>/export", methods=["GET"])
def export_ranking(jid):
    results = storage.get_cached_results(jid)
    if results is None:
        return jsonify({"error": "No ranking results to export. Run ranking first."}), 404

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Rank", "Candidate Name", "Email", "Phone", "Final Score",
        "Skill Match Score", "Semantic Similarity Score", "Experience Score",
        "Matched Required Skills", "Missing Required Skills", "Years Experience",
    ])
    for r in results:
        writer.writerow([
            r["rank"], r["candidate_name"], r["email"], r["phone"], r["final_score"],
            r["scores"]["skill_match"], r["scores"]["semantic_similarity"], r["scores"]["experience_match"],
            "; ".join(r["skill_breakdown"]["matched_required"]),
            "; ".join(r["skill_breakdown"]["missing_required"]),
            r["candidate_years_experience"],
        ])

    mem = io.BytesIO(output.getvalue().encode("utf-8"))
    mem.seek(0)
    return send_file(
        mem,
        mimetype="text/csv",
        as_attachment=True,
        download_name=f"candidate_ranking_job_{jid}.csv",
    )


# ---------------------------------------------------------------------------
# Bonus feature endpoints
# ---------------------------------------------------------------------------

@app.route("/api/candidate/<int:cid>/interview-questions", methods=["GET"])
def interview_questions(cid):
    jd_id = request.args.get("jd_id", type=int)
    candidate = storage.get_candidate(cid)
    job = storage.get_job_description(jd_id) if jd_id else None

    if not candidate:
        return jsonify({"error": "Candidate not found"}), 404
    if not job:
        return jsonify({"error": "Valid jd_id query param is required"}), 400

    score_result = score_candidate(candidate, job)
    questions = generate_interview_questions(
        score_result["skill_breakdown"]["matched_required"] + score_result["skill_breakdown"]["matched_preferred"],
        score_result["skill_breakdown"]["missing_required"],
    )
    return jsonify({"candidate_id": cid, "job_id": jd_id, "questions": questions})


@app.route("/api/candidate/<int:cid>/skill-gap", methods=["GET"])
def skill_gap(cid):
    jd_id = request.args.get("jd_id", type=int)
    candidate = storage.get_candidate(cid)
    job = storage.get_job_description(jd_id) if jd_id else None

    if not candidate:
        return jsonify({"error": "Candidate not found"}), 404
    if not job:
        return jsonify({"error": "Valid jd_id query param is required"}), 400

    score_result = score_candidate(candidate, job)
    report = generate_skill_gap_report(score_result["skill_breakdown"])
    return jsonify({"candidate_id": cid, "job_id": jd_id, "report": report})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
