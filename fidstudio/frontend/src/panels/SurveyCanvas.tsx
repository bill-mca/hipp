import { useEffect, useRef, useState } from "react";
import { fetchImage, previewUrl } from "../api";
import { useStore } from "../store";
import { CORNERS, defaultProc, groupOf } from "../types";

// Default template half-size (full-res px) when first seeding a fiducial.
const SEED_HALF: Record<"corner" | "midside", number> = { corner: 400, midside: 300 };

export default function SurveyCanvas() {
  const ts = useStore((s) => s.ts)!;
  const selected = useStore((s) => s.selected);
  const upsert = useStore((s) => s.upsertFiducial);
  const setRefMeta = useStore((s) => s.setRefMeta);
  const clean = ts.clean;

  const wrapRef = useRef<HTMLDivElement>(null);
  const [img, setImg] = useState<{ url: string; meta: any } | null>(null);
  const [disp, setDisp] = useState({ w: 1, h: 1 });

  // (re)load preview when the reference or clean params change
  useEffect(() => {
    let alive = true;
    setImg(null);
    fetchImage(previewUrl(ts.reference_id, clean, 2000)).then((r) => {
      if (!alive) return;
      setImg(r);
      setRefMeta(r.meta.width, r.meta.height);
    });
    return () => { alive = false; };
  }, [ts.reference_id, clean.clahe_clip, clean.clahe_tile[0], clean.clahe_tile[1], clean.stretch[0], clean.stretch[1], setRefMeta]);

  useEffect(() => {
    const el = wrapRef.current;
    if (!el) return;
    const ro = new ResizeObserver(() => {
      const r = el.getBoundingClientRect();
      setDisp({ w: r.width, h: r.height });
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, [img]);

  if (!img) return <Centered>cleaning reference frame…</Centered>;

  const W = img.meta.width;
  const s = disp.w / W;

  const onClick = (e: React.MouseEvent) => {
    if (!selected) return;
    const r = wrapRef.current!.getBoundingClientRect();
    const fx = (e.clientX - r.left) / s;
    const fy = (e.clientY - r.top) / s;
    const g = groupOf(selected);
    const half = SEED_HALF[g];
    upsert(selected, {
      center: [fx, fy],
      box: [Math.round(fx - half), Math.round(fy - half), Math.round(fx + half), Math.round(fy + half)],
      proc: useStore.getState().fiducial(selected)?.proc ?? defaultProc(),
    });
    useStore.getState().setMode("define");
  };

  return (
    <div className="h-full flex flex-col">
      <div className="px-3 py-1.5 text-[11px] text-[var(--color-muted)] border-b border-[var(--color-edge)]">
        {selected
          ? <>Click the approximate <b className="text-[var(--color-ink)]">{selected}</b> fiducial to seed it, then refine in Define.</>
          : <>Select a fiducial in the left rail, then click its location here.</>}
      </div>
      <div className="flex-1 overflow-auto grid place-items-center p-3">
        <div ref={wrapRef} className="relative" style={{ width: "min(100%, 1100px)", lineHeight: 0 }}>
          <img src={img.url} draggable={false} style={{ width: "100%", display: "block", cursor: selected ? "crosshair" : "default" }} onClick={onClick} />
          <svg className="absolute inset-0 pointer-events-none" width={disp.w} height={disp.h}>
            {ts.fiducials.map((f) => {
              const cx = f.center[0] * s, cy = f.center[1] * s;
              const col = (CORNERS as string[]).includes(f.name) ? "#f85149" : "#34d3ee";
              const on = f.name === selected;
              return (
                <g key={f.name}>
                  <rect x={f.box[0] * s} y={f.box[1] * s} width={(f.box[2] - f.box[0]) * s} height={(f.box[3] - f.box[1]) * s}
                        fill="none" stroke={col} strokeWidth={on ? 2 : 1} opacity={on ? 1 : 0.7} />
                  <circle cx={cx} cy={cy} r={3} fill={col} />
                  <text x={cx + 5} y={cy - 4} fontSize={11} fill={col}>{f.name}</text>
                </g>
              );
            })}
          </svg>
        </div>
      </div>
    </div>
  );
}

function Centered({ children }: { children: React.ReactNode }) {
  return <div className="h-full grid place-items-center text-[var(--color-muted)] text-[12px]">{children}</div>;
}
