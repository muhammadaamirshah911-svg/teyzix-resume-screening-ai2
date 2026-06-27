import { useState } from "react";
import AppShell from "./components/AppShell";
import UploadStep from "./pages/UploadStep";
import JobStep from "./pages/JobStep";
import RankingStep from "./pages/RankingStep";

const STEPS = [
  { key: "upload", label: "Resumes", eyebrow: "01" },
  { key: "job", label: "Role brief", eyebrow: "02" },
  { key: "ranking", label: "Shortlist", eyebrow: "03" },
];

export default function App() {
  const [activeStep, setActiveStep] = useState("upload");
  const [candidates, setCandidates] = useState([]);
  const [job, setJob] = useState(null);
  const [rankingResults, setRankingResults] = useState(null);

  function handleResumesUploaded(uploaded) {
    setCandidates((prev) => [...prev, ...uploaded]);
  }

  function handleJobSubmitted(submittedJob) {
    setJob(submittedJob);
    setActiveStep("ranking");
  }

  function handleRankingComplete(results) {
    setRankingResults(results);
  }

  return (
    <AppShell
      steps={STEPS}
      activeStep={activeStep}
      onStepChange={setActiveStep}
      candidateCount={candidates.length}
      jobReady={!!job}
    >
      {activeStep === "upload" && (
        <UploadStep
          candidates={candidates}
          onUploaded={handleResumesUploaded}
          onContinue={() => setActiveStep("job")}
        />
      )}
      {activeStep === "job" && (
        <JobStep onSubmitted={handleJobSubmitted} initialJob={job} />
      )}
      {activeStep === "ranking" && job && (
        <RankingStep
          job={job}
          candidateCount={candidates.length}
          results={rankingResults}
          onRanked={handleRankingComplete}
        />
      )}
      {activeStep === "ranking" && !job && (
        <div className="empty-redirect">
          <p>Add a role brief first to generate a shortlist.</p>
          <button className="btn btn-primary" onClick={() => setActiveStep("job")}>
            Go to role brief
          </button>
        </div>
      )}
    </AppShell>
  );
}
