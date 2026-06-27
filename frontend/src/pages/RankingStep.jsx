import { useEffect, useState } from "react";
import { runRanking, exportRankingUrl } from "../api";
import CandidateCard from "../components/CandidateCard";
import "./RankingStep.css";

export default function RankingStep({ job, candidateCount, results, onRanked }) {
  const [isLoading, setIsLoading] = useState(!results);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (results) return;
    let cancelled = false;

    async function rank() {
      setIsLoading(true);
      setError(null);
      try {
        const res = await runRanking(job.id);
        if (!cancelled) onRanked(res);
      } catch (err) {
        if (!cancelled) setError(err.message || "Ranking failed.");
      } finally {
        if (!cancelled) setIsLoading(false);
      }
    }
    rank();
    return () => {
      cancelled = true;
    };
  }, [job.id, results, onRanked]);

  return (
    <div className="ranking-step">
      <div className="step-intro ranking-intro">
        <div>
          <span className="step-intro-eyebrow">Step 03</span>
          <h1 className="step-intro-title">{job.title}</h1>
          <p className="step-intro-copy">
            {candidateCount} candidate{candidateCount === 1 ? "" : "s"} scored against{" "}
            {job.required_skills.length} required and {job.preferred_skills.length} preferred skill
            {job.preferred_skills.length === 1 ? "" : "s"}
            {job.min_experience_years ? `, ${job.min_experience_years}+ years experience` : ""}.
          </p>
        </div>
        {results && (
          <a className="btn btn-secondary" href={exportRankingUrl(job.id)} download>
            Export CSV ↓
          </a>
        )}
      </div>

      <div className="jd-skill-tags">
        {job.required_skills.map((s) => (
          <span key={s} className="tag tag-required">{s}</span>
        ))}
        {job.preferred_skills.map((s) => (
          <span key={s} className="tag tag-preferred">{s}</span>
        ))}
      </div>

      {isLoading && <p className="loading-text">Scoring candidates…</p>}
      {error && <div className="inline-error">{error}</div>}

      {results && (
        <div className="results-list">
          <div className="results-list-header">
            <span className="col-label col-rank">Rank</span>
            <span className="col-label col-name">Candidate</span>
            <span className="col-label col-bar">Skill match</span>
            <span className="col-label col-score">Score</span>
          </div>
          {results.results.map((r) => (
            <CandidateCard key={r.candidate_id} result={r} jobId={job.id} rank={r.rank} />
          ))}
        </div>
      )}
    </div>
  );
}
