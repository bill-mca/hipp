// Colour a match score: TM_CCOEFF_NORMED, ~>0.5 strong, 0.3-0.5 marginal, <0.3 weak.
export function scoreColor(score: number): string {
  if (score >= 0.5) return "var(--color-good)";
  if (score >= 0.3) return "var(--color-warn)";
  return "var(--color-bad)";
}

export default function ScoreBadge({ score, ok = true }: { score: number; ok?: boolean }) {
  return (
    <span
      className="inline-flex items-center px-1.5 py-0.5 rounded text-[11px] font-medium tabular-nums"
      style={{ background: scoreColor(score) + "26", color: scoreColor(score) }}
      title={ok ? "" : "position-rejected (off from cohort median)"}
    >
      {score.toFixed(2)}{!ok && " ⚠"}
    </span>
  );
}
