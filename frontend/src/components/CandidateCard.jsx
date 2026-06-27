import { useState } from "react";
import SkillBar from "./SkillBar";
import { getInterviewQuestions, getSkillGap } from "../api";
import "./CandidateCard.css";

function scoreClass(score) {
  if (score >= 70) return "score-strong";
  if (score >= 40) return "score-partial";
  return "score-weak";
}

export default function CandidateCard({ result, jobId, rank }) {
  const [expanded, setExpanded] = useState(false);
  const [tab, setTab] = useState("breakdown");
  const [questions, setQuestions] = useState(null);
  const [gapReport, setGapReport] = useState(null);
  const [loadingExtra, setLoadingExtra] = useState(false);

  const { skill_breakdown, scores, summary, candidate_years_experience } = result;

  async function handleTabChange(nextTab) {
    setTab(nextTab);
    if (nextTab === "questions" && !questions) {
      setLoadingExtra(true);
      try {
        const res = await getInterviewQuestions(result.candidate_id, jobId);
        setQuestions(res.questions);
      } catch {
        setQuestions([]);
      } finally {
        setLoadingExtra(false);
      }
    }
    if (nextTab === "gap" && !gapReport) {
      setLoadingExtra(true);
      try {
        const res = await getSkillGap(result.candidate_id, jobId);
        setGapReport(res.report);
      } catch {
        setGapReport(null);
      } finally {
        setLoadingExtra(false);
      }
    }
  }

  return (
    <div className={`candidate-card ${rank === 1 ? "candidate-card-top" : ""}`}>
      <button className="candidate-card-summary" onClick={() => setExpanded((v) => !v)}>
        <span className="rank-badge">{String(rank).padStart(2, "0")}</span>

        <span className="candidate-id-block">
          <span className="candidate-card-name">{result.candidate_name}</span>
          <span className="candidate-card-email">{result.email || "—"}</span>
        </span>

        <span className="candidate-skillbar-block">
          <SkillBar
            matchedRequired={skill_breakdown.matched_required}
            missingRequired={skill_breakdown.missing_required}
            matchedPreferred={skill_breakdown.matched_preferred}
          />
          <span className="skillbar-caption">
            {skill_breakdown.matched_required.length}/
            {skill_breakdown.matched_required.length + skill_breakdown.missing_required.length} required
            {skill_breakdown.matched_preferred.length > 0 &&
              ` · +${skill_breakdown.matched_preferred.length} preferred`}
          </span>
        </span>

        <span className={`final-score ${scoreClass(result.final_score)}`}>
          {result.final_score.toFixed(0)}
        </span>

        <span className="expand-chevron" aria-hidden="true">{expanded ? "−" : "+"}</span>
      </button>

      {expanded && (
        <div className="candidate-card-detail">
          <div className="detail-tabs">
            <button
              className={`detail-tab ${tab === "breakdown" ? "detail-tab-active" : ""}`}
              onClick={() => handleTabChange("breakdown")}
            >
              Score breakdown
            </button>
            <button
              className={`detail-tab ${tab === "gap" ? "detail-tab-active" : ""}`}
              onClick={() => handleTabChange("gap")}
            >
              Skill gap
            </button>
            <button
              className={`detail-tab ${tab === "questions" ? "detail-tab-active" : ""}`}
              onClick={() => handleTabChange("questions")}
            >
              Interview questions
            </button>
          </div>

          {tab === "breakdown" && (
            <div className="detail-panel">
              <div className="sub-scores">
                <div className="sub-score">
                  <span className="sub-score-label">Skill match</span>
                  <span className="sub-score-value">{scores.skill_match.toFixed(0)}</span>
                </div>
                <div className="sub-score">
                  <span className="sub-score-label">Semantic similarity</span>
                  <span className="sub-score-value">{scores.semantic_similarity.toFixed(0)}</span>
                </div>
                <div className="sub-score">
                  <span className="sub-score-label">Experience match</span>
                  <span className="sub-score-value">{scores.experience_match.toFixed(0)}</span>
                </div>
                <div className="sub-score">
                  <span className="sub-score-label">Years detected</span>
                  <span className="sub-score-value">{candidate_years_experience}</span>
                </div>
              </div>

              <div className="summary-cols">
                <div>
                  <p className="summary-heading">Strengths</p>
                  <ul className="summary-list">
                    {summary.strengths.map((s, i) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <p className="summary-heading">Gaps</p>
                  <ul className="summary-list">
                    {summary.weaknesses.map((s, i) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}

          {tab === "gap" && (
            <div className="detail-panel">
              {loadingExtra && <p className="loading-text">Loading…</p>}
              {!loadingExtra && gapReport && (
                <>
                  <div className={`severity-tag severity-${gapReport.severity.toLowerCase()}`}>
                    {gapReport.severity} gap
                  </div>
                  <p className="gap-recommendation">{gapReport.recommendation}</p>
                  {gapReport.missing_required_skills.length > 0 && (
                    <p className="gap-line">
                      <strong>Missing required:</strong> {gapReport.missing_required_skills.join(", ")}
                    </p>
                  )}
                  {gapReport.missing_preferred_skills.length > 0 && (
                    <p className="gap-line">
                      <strong>Missing preferred:</strong> {gapReport.missing_preferred_skills.join(", ")}
                    </p>
                  )}
                </>
              )}
            </div>
          )}

          {tab === "questions" && (
            <div className="detail-panel">
              {loadingExtra && <p className="loading-text">Generating…</p>}
              {!loadingExtra && questions && (
                <ol className="question-list">
                  {questions.map((q, i) => (
                    <li key={i}>
                      <span className={`question-tag question-tag-${q.type}`}>
                        {q.type === "depth_check" ? "verify" : "probe gap"}
                      </span>
                      {q.question}
                    </li>
                  ))}
                </ol>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
