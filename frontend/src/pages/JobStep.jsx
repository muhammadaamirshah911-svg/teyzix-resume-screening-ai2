import { useState } from "react";
import { submitJob } from "../api";
import "./JobStep.css";

const PLACEHOLDER = `Paste the job description here — required skills, preferred skills, and experience requirements will be detected automatically.

Example:
We're hiring a backend engineer. Required: Python, Flask, PostgreSQL, REST APIs, Git. Minimum 3 years experience required. Preferred: Docker, AWS, and experience with microservices is a plus.`;

export default function JobStep({ onSubmitted, initialJob }) {
  const [title, setTitle] = useState(initialJob?.title || "");
  const [description, setDescription] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);

  async function handleSubmit() {
    if (!description.trim()) {
      setError("Paste a job description first.");
      return;
    }
    setIsSubmitting(true);
    setError(null);
    try {
      const job = await submitJob(title.trim() || "Untitled Position", description.trim());
      onSubmitted(job);
    } catch (err) {
      setError(err.message || "Couldn't process the job description.");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="job-step">
      <div className="step-intro">
        <span className="step-intro-eyebrow">Step 02</span>
        <h1 className="step-intro-title">Describe the role</h1>
        <p className="step-intro-copy">
          Drop in the job posting as-is. The parser splits required skills from
          preferred ones and reads the experience requirement straight out of the text.
        </p>
      </div>

      <label className="field-label" htmlFor="job-title">Role title</label>
      <input
        id="job-title"
        className="text-input"
        placeholder="e.g. AI Engineer — NLP Focus"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
      />

      <label className="field-label" htmlFor="job-desc">Job description</label>
      <textarea
        id="job-desc"
        className="text-area"
        placeholder={PLACEHOLDER}
        value={description}
        onChange={(e) => setDescription(e.target.value)}
        rows={12}
      />

      {error && <div className="inline-error">{error}</div>}

      <div className="step-actions">
        <button className="btn btn-primary" onClick={handleSubmit} disabled={isSubmitting}>
          {isSubmitting ? "Parsing role…" : "Parse & continue →"}
        </button>
      </div>
    </div>
  );
}
