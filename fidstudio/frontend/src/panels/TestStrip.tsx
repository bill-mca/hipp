import { useEffect, useState } from "react";
import { cropUrl, fetchImage } from "../api";
import ScoreBadge from "../components/ScoreBadge";
import { useStore } from "../store";
import { CORNERS, MIDSIDES, type CleanParams, type FidName } from "../types";

const THUMB_HALF = 110; // full-res px around the match

function CropThumb({ frameId, clean, pos, ok }: { frameId: string; clean: CleanParams; pos: [number, number]; ok: boolean }) {
  const [img, setImg] = useState<{ url: string; meta: any } | null>(null);
  useEffect(() => {
    let alive = true;
    fetchImage(cropUrl(frameId, clean, pos[0], pos[1], THUMB_HALF)).then((r) => { if (alive) setImg(r); });
    return () => { alive = false; };
  }, [frameId, pos[0], pos[1]]); // eslint-disable-line react-hooks/exhaustive-deps

  const sz = 64;
  if (!img) return <div style={{ width: sz, height: sz }} className="bg-[var(--color-panel2)] rounded" />;
  const natW = img.meta.x1 - img.meta.x0, natH = img.meta.y1 - img.meta.y0;
  const cx = ((pos[0] - img.meta.x0) / natW) * sz, cy = ((pos[1] - img.meta.y0) / natH) * sz;
  return (
    <div className="relative" style={{ width: sz, height: sz }} title={`(${Math.round(pos[0])}, ${Math.round(pos[1])})`}>
      <img src={img.url} width={sz} height={sz} style={{ imageRendering: "pixelated", borderRadius: 3, outline: ok ? "none" : "1.5px solid var(--color-bad)" }} />
      <svg className="absolute inset-0 pointer-events-none" width={sz} height={sz}>
        <line x1={cx - 7} y1={cy} x2={cx + 7} y2={cy} stroke="#f85149" strokeWidth={1} />
        <line x1={cx} y1={cy - 7} x2={cx} y2={cy + 7} stroke="#f85149" strokeWidth={1} />
      </svg>
    </div>
  );
}

export default function TestStrip() {
  const ts = useStore((s) => s.ts)!;
  const test = useStore((s) => s.test);
  const select = useStore((s) => s.select);

  if (!test) return <div className="p-4 text-[11px] text-[var(--color-muted)]">Run a test to score the current templates on held-out frames.</div>;

  const present: FidName[] = [...CORNERS, ...MIDSIDES].filter((n) => ts.fiducials.some((f) => f.name === n));

  return (
    <div className="p-3 overflow-auto h-full">
      <table className="border-separate" style={{ borderSpacing: "8px 6px" }}>
        <thead>
          <tr>
            <th></th>
            {test.frames.map((fr) => (
              <th key={fr.frame_id} className="text-[11px] font-normal text-[var(--color-muted)] text-center">{fr.name}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {present.map((n) => (
            <tr key={n}>
              <td className="align-middle">
                <button onClick={() => select(n)} className="text-[12px] text-[var(--color-ink)] hover:text-[var(--color-accent)]">{n}</button>
              </td>
              {test.frames.map((fr) => {
                const r = fr.fids[n];
                if (!r) return <td key={fr.frame_id} />;
                return (
                  <td key={fr.frame_id}>
                    <div className="flex flex-col items-center gap-1">
                      <CropThumb frameId={fr.frame_id} clean={ts.clean} pos={r.position} ok={r.ok} />
                      <ScoreBadge score={r.score} ok={r.ok} />
                    </div>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
