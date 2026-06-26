import { useEffect, useState } from "react";
import { api } from "../api";
import { useStore } from "../store";

// Live preview of the processed template patch for the selected fiducial — exactly
// the pixels the matcher will use. Debounced; re-renders as box/proc/clean change.
export default function TemplateInspector() {
  const ts = useStore((s) => s.ts)!;
  const selected = useStore((s) => s.selected);
  const fid = selected ? ts.fiducials.find((f) => f.name === selected) : undefined;
  const [img, setImg] = useState<{ url: string; meta: any } | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const key = fid ? JSON.stringify([fid.box, fid.proc, ts.clean]) : "";

  useEffect(() => {
    if (!fid || fid.box[2] <= fid.box[0] || fid.box[3] <= fid.box[1]) { setImg(null); return; }
    let alive = true;
    const t = setTimeout(() => {
      api.templatePreview(ts.reference_id, fid.box, ts.clean, fid.proc)
        .then((r) => { if (alive) { setImg(r); setErr(null); } })
        .catch((e) => { if (alive) setErr(String(e)); });
    }, 150);
    return () => { alive = false; clearTimeout(t); };
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="p-3 border-b border-[var(--color-edge)]">
      <div className="text-[10px] uppercase tracking-wide text-[var(--color-muted)] mb-2">
        Template preview {fid ? `· ${fid.name}` : ""}
      </div>
      <div className="bg-[var(--color-panel2)] rounded grid place-items-center" style={{ minHeight: 140 }}>
        {!fid && <span className="text-[11px] text-[var(--color-muted)]">no fiducial selected</span>}
        {fid && !img && !err && <span className="text-[11px] text-[var(--color-muted)]">rendering…</span>}
        {err && <span className="text-[11px] text-[var(--color-bad)] px-2 text-center">{err}</span>}
        {img && (
          <img
            src={img.url}
            style={{ imageRendering: "pixelated", maxWidth: "100%", maxHeight: 220 }}
            alt="template"
          />
        )}
      </div>
      {img?.meta?.width && (
        <div className="text-[11px] text-[var(--color-muted)] mt-1 tabular-nums">
          {img.meta.width}×{img.meta.height} px
        </div>
      )}
    </div>
  );
}
