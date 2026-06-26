import { useEffect, useState } from "react";
import { cropUrl, fetchImage } from "../api";
import BoxEditor, { type Box } from "../components/BoxEditor";
import { useStore } from "../store";

// Crop half-size (full-res px) — context window around the fiducial in Define.
const CROP_HALF = 750;

export default function DefineCanvas() {
  const ts = useStore((s) => s.ts)!;
  const selected = useStore((s) => s.selected);
  const upsert = useStore((s) => s.upsertFiducial);
  const fid = selected ? ts.fiducials.find((f) => f.name === selected) : undefined;

  // crop is anchored at a fixed point; editing happens within it until "recenter"
  const [anchor, setAnchor] = useState<[number, number] | null>(null);
  const [crop, setCrop] = useState<{ url: string; meta: any } | null>(null);

  // pick / reset the anchor when the selected fiducial changes
  useEffect(() => {
    if (fid) setAnchor(fid.center as [number, number]);
    else setAnchor(null);
  }, [selected]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!anchor) { setCrop(null); return; }
    let alive = true;
    setCrop(null);
    fetchImage(cropUrl(ts.reference_id, ts.clean, anchor[0], anchor[1], CROP_HALF))
      .then((r) => { if (alive) setCrop(r); });
    return () => { alive = false; };
  }, [anchor, ts.reference_id, ts.clean.clahe_clip, ts.clean.clahe_tile[0], ts.clean.clahe_tile[1], ts.clean.stretch[0], ts.clean.stretch[1]]);

  if (!selected) return <Centered>Select a fiducial to define its template.</Centered>;
  if (!fid || !anchor) return <Centered>Seed <b>{selected}</b> in Survey first (click its location).</Centered>;
  if (!crop) return <Centered>loading crop…</Centered>;

  const ox = crop.meta.x0, oy = crop.meta.y0;
  const natW = crop.meta.x1 - crop.meta.x0, natH = crop.meta.y1 - crop.meta.y0;

  // full-res <-> crop-natural conversions
  const boxNat: Box = { x0: fid.box[0] - ox, y0: fid.box[1] - oy, x1: fid.box[2] - ox, y1: fid.box[3] - oy };
  const centerNat: [number, number] = [fid.center[0] - ox, fid.center[1] - oy];

  const onBox = (b: Box) =>
    upsert(selected, { box: [Math.round(b.x0 + ox), Math.round(b.y0 + oy), Math.round(b.x1 + ox), Math.round(b.y1 + oy)] });
  const onCenter = (c: [number, number]) =>
    upsert(selected, { center: [c[0] + ox, c[1] + oy] });

  return (
    <div className="h-full flex flex-col">
      <div className="px-3 py-1.5 text-[11px] text-[var(--color-muted)] border-b border-[var(--color-edge)] flex items-center gap-3">
        <span>Drag to draw the template box · drag the <span className="text-[var(--color-bad)]">red cross</span> onto the fiducial point · click to place the cross</span>
        <button onClick={() => setAnchor(fid.center as [number, number])} className="ml-auto text-[var(--color-accent)] hover:underline">
          recenter crop
        </button>
      </div>
      <div className="flex-1 overflow-auto grid place-items-center p-4">
        <div style={{ width: "min(100%, 760px)" }}>
          <BoxEditor
            src={crop.url}
            naturalW={natW}
            naturalH={natH}
            box={boxNat}
            center={centerNat}
            onBox={onBox}
            onCenter={onCenter}
          />
          <div className="text-[11px] text-[var(--color-muted)] mt-2 tabular-nums">
            box {fid.box[2] - fid.box[0]}×{fid.box[3] - fid.box[1]} px · center ({Math.round(fid.center[0])}, {Math.round(fid.center[1])}) ·
            offset ({Math.round(fid.center[0] - fid.box[0])}, {Math.round(fid.center[1] - fid.box[1])})
          </div>
        </div>
      </div>
    </div>
  );
}

function Centered({ children }: { children: React.ReactNode }) {
  return <div className="h-full grid place-items-center text-[var(--color-muted)] text-[12px] text-center px-6">{children}</div>;
}
