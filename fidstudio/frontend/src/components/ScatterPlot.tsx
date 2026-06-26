import type { ScatterCfg } from "../types";

// Principal-point scatter, centred on the mean PP, in pixel units. The tighter
// the cluster the more repeatable (trustworthy) the fiducial set.
export default function ScatterPlot({ cfg, size = 180 }: { cfg: ScatterCfg; size?: number }) {
  const pts = cfg.pps ?? [];
  const [mx, my] = cfg.pp_mean;
  const rel = pts.map(([x, y]) => [x - mx, y - my] as [number, number]);
  const span = Math.max(cfg.pp_radial_max * 1.15, 5);
  const c = size / 2;
  const sc = (c - 10) / span;

  const rings = [span * 0.5, span].map((r) => r);

  return (
    <svg width={size} height={size} className="bg-[var(--color-panel2)] rounded">
      {/* axes */}
      <line x1={c} y1={6} x2={c} y2={size - 6} stroke="#30363d" />
      <line x1={6} y1={c} x2={size - 6} y2={c} stroke="#30363d" />
      {rings.map((r, i) => (
        <circle key={i} cx={c} cy={c} r={r * sc} fill="none" stroke="#30363d" strokeDasharray="2 3" />
      ))}
      {rel.map(([x, y], i) => (
        <circle key={i} cx={c + x * sc} cy={c + y * sc} r={2.5} fill="var(--color-accent)" opacity={0.85} />
      ))}
      <text x={6} y={size - 4} fontSize={9} fill="var(--color-muted)">
        ±{span.toFixed(0)}px · rms {cfg.pp_radial_rms}
      </text>
    </svg>
  );
}
