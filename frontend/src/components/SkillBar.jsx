import "./SkillBar.css";

/**
 * The signature visual element: instead of a generic progress bar, the
 * bar itself is built from the actual matched/missing skill segments.
 * Hovering a segment reveals which skill it represents — the bar *is*
 * the explanation, not just a percentage.
 */
export default function SkillBar({ matchedRequired, missingRequired, matchedPreferred }) {
  const requiredTotal = matchedRequired.length + missingRequired.length;
  const totalSegments = requiredTotal + matchedPreferred.length || 1;

  return (
    <div className="skill-bar" role="img" aria-label={`${matchedRequired.length} of ${requiredTotal} required skills matched`}>
      {matchedRequired.map((skill) => (
        <span
          key={`mr-${skill}`}
          className="skill-segment skill-segment-matched"
          style={{ flexGrow: 1 / totalSegments }}
          title={`Matched required: ${skill}`}
        />
      ))}
      {missingRequired.map((skill) => (
        <span
          key={`xr-${skill}`}
          className="skill-segment skill-segment-missing"
          style={{ flexGrow: 1 / totalSegments }}
          title={`Missing required: ${skill}`}
        />
      ))}
      {matchedPreferred.map((skill) => (
        <span
          key={`mp-${skill}`}
          className="skill-segment skill-segment-preferred"
          style={{ flexGrow: 1 / totalSegments }}
          title={`Matched preferred: ${skill}`}
        />
      ))}
    </div>
  );
}
