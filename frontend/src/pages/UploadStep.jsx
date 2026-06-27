import { useRef, useState } from "react";
import { uploadResumes } from "../api";
import "./UploadStep.css";

export default function UploadStep({ candidates, onUploaded, onContinue }) {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState(null);
  const inputRef = useRef(null);

  async function handleFiles(fileList) {
    const files = Array.from(fileList);
    if (files.length === 0) return;

    setIsUploading(true);
    setError(null);
    try {
      const result = await uploadResumes(files);
      onUploaded(result.uploaded);
      if (result.errors?.length) {
        setError(
          `${result.errors.length} file(s) couldn't be processed: ${result.errors
            .map((e) => `${e.filename} (${e.error})`)
            .join("; ")}`
        );
      }
    } catch (err) {
      setError(err.message || "Upload failed. Is the backend running?");
    } finally {
      setIsUploading(false);
    }
  }

  function handleDrop(e) {
    e.preventDefault();
    setIsDragging(false);
    handleFiles(e.dataTransfer.files);
  }

  return (
    <div className="upload-step">
      <div className="step-intro">
        <span className="step-intro-eyebrow">Step 01</span>
        <h1 className="step-intro-title">Load the resume pile</h1>
        <p className="step-intro-copy">
          Drop in every resume for this role. PDF, DOCX, or plain text — the parser
          reads each one and pulls out skills, experience, and contact details automatically.
        </p>
      </div>

      <div
        className={`dropzone ${isDragging ? "dropzone-active" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          multiple
          accept=".pdf,.docx,.txt"
          hidden
          onChange={(e) => handleFiles(e.target.files)}
        />
        <div className="dropzone-icon" aria-hidden="true">+</div>
        <p className="dropzone-label">
          {isUploading ? "Reading resumes…" : "Drag resumes here, or click to browse"}
        </p>
        <p className="dropzone-hint">PDF · DOCX · TXT</p>
      </div>

      {error && <div className="inline-error">{error}</div>}

      {candidates.length > 0 && (
        <div className="candidate-list">
          <div className="candidate-list-header">
            <span>{candidates.length} candidate{candidates.length === 1 ? "" : "s"} parsed</span>
          </div>
          <ul>
            {candidates.map((c) => (
              <li key={c.id} className="candidate-row">
                <span className="candidate-name">{c.name}</span>
                <span className="candidate-email">{c.email || "no email found"}</span>
                <span className="candidate-skills-count">{c.skills_found} skills detected</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="step-actions">
        <button
          className="btn btn-primary"
          disabled={candidates.length === 0}
          onClick={onContinue}
        >
          Continue to role brief →
        </button>
      </div>
    </div>
  );
}
