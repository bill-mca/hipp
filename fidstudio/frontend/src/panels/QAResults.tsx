import { useState } from "react";
import ScatterPlot from "../components/ScatterPlot";
import { useStore } from "../store";
import type { ScatterCfg } from "../types";

function rmsColor(v: number) {
  return v < 30 ? "var(--color-good)" : v < 150 ? "var(--color-warn)" : "var(--color-bad)";
}

export default function QAResults() {
  const job = useStore((s) => s.job);
  const [big, setBig] = useState<string | null>(null);
  const result = job.result;

  if (job.status === "running") {
    const pct = job.total ? Math.round((job.done / job.total) * 100) : 0;
    return (
      <div className="p-4">
        <div className="text-[12px] mb-2">Evaluating cohort… {job.done}/{job.total}</div>
        <div className="h-2 bg-[var(--color-panel2)] rounded overflow-hidden">
          <div className="h-full bg-[var(--color-accent)] transition-all" style={{ width: `${pct}%` }} />
        </div>
      </div>
    );
  }
  if (job.error) return <div className="p-4 text-[12px] text-[var(--color-bad)]">{job.error}</div>;
  if (!result) return <div className="p-4 text-[11px] text-[var(--color-muted)]">Run a full evaluate to score the whole cohort.</div>;

  const configs = Object.entries(result.summary.configs) as [string, ScatterCfg][];
  const [W, H] = result.summary.image_size;
  const [cxc, cyc] = result.summary.image_centre;

  return (
    <div className="p-3 overflow-auto h-full space-y-4">
      <div className="flex gap-6 flex-wrap">
        {/* metrics table */}
        <table className="text-[12px] tabular-nums">
          <thead>
            <tr className="text-[var(--color-muted)] text-[10px] uppercase">
              <th className="text-left pr-3 pb-1">config</th>
              <th className="text-right px-2">rms</th>
              <th className="text-right px-2">max</th>
              <th className="text-right px-2">n</th>
              <th className="text-right px-2">rejected</th>
              <th className="text-left pl-3">PP vs centre</th>
            </tr>
          </thead>
          <tbody>
            {configs.map(([name, c]) => {
              const dx = c.pp_mean[0] - cxc, dy = c.pp_mean[1] - cyc;
              return (
                <tr key={name} className="border-t border-[var(--color-edge)]">
                  <td className="pr-3 py-1 font-medium">{name}</td>
                  <td className="text-right px-2" style={{ color: rmsColor(c.pp_radial_rms) }}>{c.pp_radial_rms}</td>
                  <td className="text-right px-2">{c.pp_radial_max}</td>
                  <td className="text-right px-2">{c.n}</td>
                  <td className="text-right px-2">{c.n_fiducials_position_rejected}</td>
                  <td className="pl-3 text-[var(--color-muted)]">Δ({dx.toFixed(0)}, {dy.toFixed(0)})</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {/* scatter plots */}
        <div className="flex gap-3">
          {configs.map(([name, c]) => (
            <div key={name} className="text-center">
              <div className="text-[11px] text-[var(--color-muted)] mb-1">{name}</div>
              <ScatterPlot cfg={c} size={150} />
            </div>
          ))}
        </div>
      </div>
      <div className="text-[10px] text-[var(--color-muted)]">image {W}×{H} · centre ({cxc}, {cyc}) · reject &gt;{result.summary.position_reject_px}px</div>

      {/* overlay gallery */}
      {result.overlays && result.overlays.length > 0 && (
        <div>
          <div className="text-[10px] uppercase tracking-wide text-[var(--color-muted)] mb-2">Overlays (detected fiducials)</div>
          <div className="flex flex-wrap gap-2">
            {result.overlays.map((u) => (
              <img key={u} src={u} onClick={() => setBig(u)}
                   className="w-28 rounded border border-[var(--color-edge)] cursor-zoom-in hover:border-[var(--color-accent)]" />
            ))}
          </div>
        </div>
      )}

      {big && (
        <div className="fixed inset-0 bg-black/80 grid place-items-center z-50 p-8" onClick={() => setBig(null)}>
          <img src={big} className="max-w-full max-h-full rounded" />
        </div>
      )}
    </div>
  );
}
