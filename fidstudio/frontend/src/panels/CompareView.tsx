import { useState } from "react";
import { api } from "../api";
import { useStore } from "../store";
import type { Attempt, ScatterCfg } from "../types";

function headlineCfg(a: Attempt): [string, ScatterCfg] | null {
  const cfgs = a.result?.summary.configs;
  if (!cfgs) return null;
  return (cfgs["corner4"] ? ["corner4", cfgs["corner4"]]
    : (Object.entries(cfgs)[0] as [string, ScatterCfg] | undefined)) ?? null;
}

export default function CompareView() {
  const attempts = useStore((s) => s.attempts);
  const setShowCompare = useStore((s) => s.setShowCompare);
  const loadAttempt = useStore((s) => s.loadAttempt);
  const loadAttempts = useStore((s) => s.loadAttempts);
  const [sortBy, setSortBy] = useState<"rms" | "date">("rms");
  const [exporting, setExporting] = useState<string | null>(null);

  const rows = [...attempts].sort((a, b) => {
    if (sortBy === "date") return b.created.localeCompare(a.created);
    return (a.headline ?? 1e9) - (b.headline ?? 1e9);
  });

  const setWinner = async (id: string) => { await api.setWinner(id); loadAttempts(); };
  const doExport = async (id: string) => {
    const dir = prompt("Export config + templates to directory:", "~/fidstudio-export");
    if (!dir) return;
    setExporting(id);
    try {
      const r = await api.export(id, dir);
      alert(`Wrote ${r.written.length} files.\nConfig: ${r.config}`);
    } catch (e) { alert(String(e)); } finally { setExporting(null); }
  };

  return (
    <div className="fixed inset-0 bg-black/70 z-40 grid place-items-center p-6" onClick={() => setShowCompare(false)}>
      <div className="panel rounded-lg w-full max-w-6xl max-h-[90vh] overflow-hidden flex flex-col" onClick={(e) => e.stopPropagation()}>
        <div className="px-4 py-3 border-b border-[var(--color-edge)] flex items-center justify-between">
          <div className="text-sm font-semibold">Compare attempts</div>
          <div className="flex items-center gap-3 text-[12px]">
            <span className="text-[var(--color-muted)]">sort</span>
            <button onClick={() => setSortBy("rms")} className={sortBy === "rms" ? "text-[var(--color-accent)]" : "text-[var(--color-muted)]"}>best rms</button>
            <button onClick={() => setSortBy("date")} className={sortBy === "date" ? "text-[var(--color-accent)]" : "text-[var(--color-muted)]"}>newest</button>
            <button onClick={() => setShowCompare(false)} className="ml-2 text-[var(--color-muted)] hover:text-[var(--color-ink)]">✕</button>
          </div>
        </div>
        <div className="overflow-auto p-4">
          <table className="w-full text-[12px]">
            <thead className="text-[10px] uppercase text-[var(--color-muted)]">
              <tr>
                <th className="text-left pb-2">attempt</th>
                <th className="text-left">config</th>
                <th className="text-right px-2">rms</th>
                <th className="text-right px-2">max</th>
                <th className="text-right px-2">n / rej</th>
                <th className="text-left pl-3">overlay</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {rows.map((a) => {
                const hc = headlineCfg(a);
                return (
                  <tr key={a.id} className="border-t border-[var(--color-edge)] align-middle">
                    <td className="py-2 pr-3">
                      <button onClick={() => { loadAttempt(a); setShowCompare(false); }} className="font-medium hover:text-[var(--color-accent)]">
                        {a.winner ? "★ " : ""}{a.label}
                      </button>
                      <div className="text-[10px] text-[var(--color-muted)]">{new Date(a.created).toLocaleString()}</div>
                    </td>
                    <td>{hc?.[0] ?? "—"}</td>
                    <td className="text-right px-2 tabular-nums" style={{ color: a.headline != null ? (a.headline < 30 ? "var(--color-good)" : a.headline < 150 ? "var(--color-warn)" : "var(--color-bad)") : undefined }}>
                      {hc ? hc[1].pp_radial_rms : "—"}
                    </td>
                    <td className="text-right px-2 tabular-nums">{hc ? hc[1].pp_radial_max : "—"}</td>
                    <td className="text-right px-2 tabular-nums">{hc ? `${hc[1].n} / ${hc[1].n_fiducials_position_rejected}` : "—"}</td>
                    <td className="pl-3">
                      {a.result?.overlays?.[0] && <img src={a.result.overlays[0]} className="w-24 rounded border border-[var(--color-edge)]" />}
                    </td>
                    <td className="text-right whitespace-nowrap">
                      <button onClick={() => setWinner(a.id)} className="text-[11px] text-[var(--color-warn)] hover:underline mr-3">set winner</button>
                      <button onClick={() => doExport(a.id)} disabled={exporting === a.id} className="text-[11px] text-[var(--color-accent)] hover:underline">
                        {exporting === a.id ? "exporting…" : "export"}
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
