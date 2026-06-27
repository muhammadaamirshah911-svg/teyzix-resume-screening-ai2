import "./AppShell.css";

export default function AppShell({
  steps,
  activeStep,
  onStepChange,
  candidateCount,
  jobReady,
  children,
}) {
  function isStepReachable(stepKey) {
    if (stepKey === "upload") return true;
    if (stepKey === "job") return true;
    if (stepKey === "ranking") return jobReady;
    return false;
  }

  return (
    <div className="shell">
      <header className="shell-header">
        <div className="shell-header-inner">
          <div className="brand">
            <span className="brand-mark" aria-hidden="true" />
            <div className="brand-text">
              <span className="brand-name">Candidate Screen</span>
              <span className="brand-tagline">explainable resume ranking</span>
            </div>
          </div>
          <div className="brand-meta">
            <span className="meta-pill">{candidateCount} resume{candidateCount === 1 ? "" : "s"} loaded</span>
          </div>
        </div>
      </header>

      <nav className="step-nav" aria-label="Workflow steps">
        <div className="step-nav-inner">
          {steps.map((step) => {
            const reachable = isStepReachable(step.key);
            const active = activeStep === step.key;
            return (
              <button
                key={step.key}
                className={`step-tab ${active ? "step-tab-active" : ""}`}
                onClick={() => reachable && onStepChange(step.key)}
                disabled={!reachable}
                aria-current={active ? "step" : undefined}
              >
                <span className="step-eyebrow">{step.eyebrow}</span>
                <span className="step-label">{step.label}</span>
              </button>
            );
          })}
        </div>
      </nav>

      <main className="shell-main">{children}</main>
    </div>
  );
}
