import { useEffect, useState } from "react";
import { useStore } from "../store";
import { CORNERS, MIDSIDES, type FidName } from "../types";

function FidGrid() {
  const ts = useStore((s) => s.ts);
  const selected = useStore((s) => s.selected);
  const select = useStore((s) => s.select);
  if (!ts) return null;
  const defined = new Set(ts.fiducials.map((f) => f.name));

  const Chip = ({ n }: { n: FidName }) => {
    const on = defined.has(n);
    const sel = selected === n;
    return (
      <button
        onClick={() => select(n)}
        className="px-1.5 py-1 rounded text-[11px] font-medium border transition-colors"
        style={{
          borderColor: sel ? "var(--color-accent)" : "var(--color-edge)",
          background: on ? "var(--color-accent)26" : "transparent",
          color: on ? "var(--color-ink)" : "var(--color-muted)",
          outline: sel ? "1px solid var(--color-accent)" : "none",
        }}
      >
        {on ? "●" : "○"} {n}
      </button>
    );
  };

  return (
    <div className="space-y-1.5">
      <div className="text-[10px] uppercase tracking-wide text-[var(--color-muted)]">Corners</div>
      <div className="grid grid-cols-2 gap-1">{CORNERS.map((n) => <Chip key={n} n={n} />)}</div>
      <div className="text-[10px] uppercase tracking-wide text-[var(--color-muted)] pt-1">Mid-sides</div>
      <div className="grid grid-cols-2 gap-1">{MIDSIDES.map((n) => <Chip key={n} n={n} />)}</div>
    </div>
  );
}

export default function HistoryRail() {
  const imagesets = useStore((s) => s.imagesets);
  const loadImagesets = useStore((s) => s.loadImagesets);
  const openImageset = useStore((s) => s.openImageset);
  const scan = useStore((s) => s.scan);
  const attempts = useStore((s) => s.attempts);
  const loadAttempt = useStore((s) => s.loadAttempt);
  const setShowCompare = useStore((s) => s.setShowCompare);
  const [busy, setBusy] = useState(false);

  useEffect(() => { loadImagesets(); }, [loadImagesets]);

  const open = async (dir: string) => {
    if (!dir) return;
    setBusy(true);
    try { await openImageset(dir); } finally { setBusy(false); }
  };

  return (
    <div className="h-full flex flex-col panel border-r overflow-hidden">
      <div className="px-3 py-2.5 border-b border-[var(--color-edge)]">
        <div className="text-sm font-semibold">Fiducial Studio</div>
      </div>

      <div className="p-3 space-y-2 border-b border-[var(--color-edge)]">
        <div className="text-[10px] uppercase tracking-wide text-[var(--color-muted)]">Image set</div>
        <select
          className="w-full bg-[var(--color-panel2)] border border-[var(--color-edge)] rounded px-2 py-1.5 text-[12px]"
          value={scan?.dir ?? ""}
          onChange={(e) => open(e.target.value)}
          disabled={busy}
        >
          <option value="">{busy ? "loading…" : "select…"}</option>
          {imagesets.map((s) => (
            <option key={s.id} value={s.dir}>{s.name} ({s.n_frames})</option>
          ))}
        </select>
        {scan && (
          <div className="text-[11px] text-[var(--color-muted)]">
            {scan.frames.length} frames · {scan.dims ? `${scan.dims[0]}×${scan.dims[1]}` : "?"}<br />
            ref: {scan.frames.find((f) => f.id === scan.reference_id)?.name}
          </div>
        )}
      </div>

      {scan && (
        <div className="p-3 border-b border-[var(--color-edge)]">
          <FidGrid />
        </div>
      )}

      <div className="flex-1 overflow-y-auto p-3 space-y-2">
        <div className="flex items-center justify-between">
          <div className="text-[10px] uppercase tracking-wide text-[var(--color-muted)]">Attempts</div>
          {attempts.length > 1 && (
            <button onClick={() => setShowCompare(true)} className="text-[11px] text-[var(--color-accent)] hover:underline">
              compare
            </button>
          )}
        </div>
        {attempts.length === 0 && <div className="text-[11px] text-[var(--color-muted)]">none yet</div>}
        {attempts.map((a) => (
          <button
            key={a.id}
            onClick={() => loadAttempt(a)}
            className="w-full text-left panel rounded px-2 py-1.5 hover:border-[var(--color-accent)]"
          >
            <div className="flex items-center justify-between">
              <span className="text-[12px] truncate">{a.winner ? "★ " : ""}{a.label}</span>
              {a.headline != null && (
                <span className="text-[11px] tabular-nums" style={{ color: a.headline < 30 ? "var(--color-good)" : a.headline < 150 ? "var(--color-warn)" : "var(--color-bad)" }}>
                  {a.headline}px
                </span>
              )}
            </div>
            <div className="text-[10px] text-[var(--color-muted)]">{new Date(a.created).toLocaleString()}</div>
          </button>
        ))}
      </div>
    </div>
  );
}
