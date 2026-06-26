import { useStore } from "../store";
import Slider from "../components/Slider";

function Section({ title, children, right }: { title: string; children: React.ReactNode; right?: React.ReactNode }) {
  return (
    <div className="py-2.5 border-b border-[var(--color-edge)]">
      <div className="flex items-center justify-between mb-1.5">
        <div className="text-[10px] uppercase tracking-wide text-[var(--color-muted)]">{title}</div>
        {right}
      </div>
      {children}
    </div>
  );
}

function Toggle({ on, onClick, label }: { on: boolean; onClick: () => void; label: string }) {
  return (
    <button
      onClick={onClick}
      className="px-2 py-0.5 rounded text-[11px] border"
      style={{ borderColor: on ? "var(--color-accent)" : "var(--color-edge)", background: on ? "var(--color-accent)26" : "transparent", color: on ? "var(--color-ink)" : "var(--color-muted)" }}
    >
      {label}
    </button>
  );
}

export default function ProcessingControls() {
  const ts = useStore((s) => s.ts)!;
  const selected = useStore((s) => s.selected);
  const setClean = useStore((s) => s.setClean);
  const setProc = useStore((s) => s.setProc);
  const fid = selected ? ts.fiducials.find((f) => f.name === selected) : undefined;
  const c = ts.clean;

  return (
    <div className="px-3">
      {/* GLOBAL clean params — affect template AND search frames (the whole set) */}
      <Section title="Clean — whole set (CLAHE + stretch)">
        <div className="space-y-2">
          <Slider label="CLAHE clip" value={c.clahe_clip} min={0.5} max={8} step={0.5} onChange={(v) => setClean({ clahe_clip: v })} />
          <Slider label="CLAHE tile" value={c.clahe_tile[0]} min={2} max={32} step={2} onChange={(v) => setClean({ clahe_tile: [v, v] })} fmt={(v) => `${v}×${v}`} />
          <Slider label="stretch low %" value={c.stretch[0]} min={0} max={5} step={0.1} onChange={(v) => setClean({ stretch: [v, c.stretch[1]] })} />
          <Slider label="stretch high %" value={c.stretch[1]} min={95} max={100} step={0.1} onChange={(v) => setClean({ stretch: [c.stretch[0], v] })} />
          <div className="text-[10px] text-[var(--color-warn)]">changing these re-cleans every frame (cache miss)</div>
        </div>
      </Section>

      {/* PER-FIDUCIAL template post-processing */}
      {!fid && <div className="py-4 text-[11px] text-[var(--color-muted)]">select a fiducial to post-process its template</div>}
      {fid && (
        <>
          <Section
            title={`Threshold · ${fid.name}`}
            right={
              <div className="flex gap-1">
                <Toggle on={!fid.proc.threshold} onClick={() => setProc(fid.name, { threshold: null })} label="off" />
                <Toggle on={fid.proc.threshold?.mode === "otsu"} onClick={() => setProc(fid.name, { threshold: { mode: "otsu" } })} label="otsu" />
                <Toggle on={fid.proc.threshold?.mode === "manual"} onClick={() => setProc(fid.name, { threshold: { mode: "manual", level: fid.proc.threshold?.level ?? 128 } })} label="manual" />
              </div>
            }
          >
            {fid.proc.threshold?.mode === "manual" && (
              <Slider label="level" value={fid.proc.threshold.level ?? 128} min={0} max={255}
                      onChange={(v) => setProc(fid.name, { threshold: { mode: "manual", level: v } })} />
            )}
            {!fid.proc.threshold && <div className="text-[11px] text-[var(--color-muted)]">grayscale template (recommended baseline)</div>}
          </Section>

          <Section
            title="Morphological fill"
            right={
              <Toggle on={!!fid.proc.morph} onClick={() => setProc(fid.name, { morph: fid.proc.morph ? null : { op: "close", ksize: 3, iter: 1, fill_holes: false } })} label={fid.proc.morph ? "on" : "off"} />
            }
          >
            {fid.proc.morph && (
              <div className="space-y-2">
                <div className="flex gap-1">
                  {(["close", "open", "dilate", "erode"] as const).map((op) => (
                    <Toggle key={op} on={fid.proc.morph!.op === op} onClick={() => setProc(fid.name, { morph: { ...fid.proc.morph!, op } })} label={op} />
                  ))}
                </div>
                <Slider label="kernel" value={fid.proc.morph.ksize} min={1} max={15} step={2} onChange={(v) => setProc(fid.name, { morph: { ...fid.proc.morph!, ksize: v } })} fmt={(v) => `${v}px`} />
                <Slider label="iterations" value={fid.proc.morph.iter} min={1} max={5} onChange={(v) => setProc(fid.name, { morph: { ...fid.proc.morph!, iter: v } })} />
                <label className="flex items-center gap-2 text-[11px] text-[var(--color-muted)]">
                  <input type="checkbox" checked={fid.proc.morph.fill_holes} onChange={(e) => setProc(fid.name, { morph: { ...fid.proc.morph!, fill_holes: e.target.checked } })} />
                  fill enclosed holes
                </label>
              </div>
            )}
          </Section>

          <Section title="Polarity & mask" right={<Toggle on={fid.proc.invert} onClick={() => setProc(fid.name, { invert: !fid.proc.invert })} label="invert" />}>
            <div className="flex items-center justify-between">
              <span className="text-[11px] text-[var(--color-muted)]">{fid.proc.masks.length} mask rect(s)</span>
              {fid.proc.masks.length > 0 && (
                <button onClick={() => setProc(fid.name, { masks: [] })} className="text-[11px] text-[var(--color-accent)] hover:underline">clear</button>
              )}
            </div>
            <div className="text-[10px] text-[var(--color-muted)] mt-1">draw mask rects on the template preview (shift-drag)</div>
          </Section>
        </>
      )}
    </div>
  );
}
