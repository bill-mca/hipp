import { useCallback, useEffect, useRef, useState } from "react";

export interface Box { x0: number; y0: number; x1: number; y1: number } // natural (crop) px

interface Props {
  src: string;
  naturalW: number;
  naturalH: number;
  box: Box | null;
  center: [number, number] | null; // natural px
  onBox: (b: Box) => void;
  onCenter: (c: [number, number]) => void;
  color?: string;
}

type Drag =
  | { kind: "new"; x: number; y: number }
  | { kind: "move"; dx: number; dy: number }
  | { kind: "resize"; corner: 0 | 1 | 2 | 3 }
  | { kind: "center" };

const HANDLE = 4; // natural-px radius scaling handled in display

export default function BoxEditor({ src, naturalW, naturalH, box, center, onBox, onCenter, color = "#4493f8" }: Props) {
  const wrapRef = useRef<HTMLDivElement>(null);
  const [disp, setDisp] = useState({ w: 1, h: 1 });
  const [drag, setDrag] = useState<Drag | null>(null);

  useEffect(() => {
    const el = wrapRef.current;
    if (!el) return;
    const ro = new ResizeObserver(() => {
      const r = el.getBoundingClientRect();
      setDisp({ w: r.width, h: r.height });
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const s = disp.w / naturalW; // natural -> display scale
  const toNat = useCallback((e: { clientX: number; clientY: number }): [number, number] => {
    const r = wrapRef.current!.getBoundingClientRect();
    const x = (e.clientX - r.left) / s;
    const y = (e.clientY - r.top) / s;
    return [Math.max(0, Math.min(naturalW, x)), Math.max(0, Math.min(naturalH, y))];
  }, [s, naturalW, naturalH]);

  const norm = (b: Box): Box => ({
    x0: Math.min(b.x0, b.x1), y0: Math.min(b.y0, b.y1),
    x1: Math.max(b.x0, b.x1), y1: Math.max(b.y0, b.y1),
  });

  const onDown = (e: React.PointerEvent) => {
    (e.target as Element).setPointerCapture?.(e.pointerId);
    const [nx, ny] = toNat(e);
    // center dot hit?
    if (center && Math.hypot(nx - center[0], ny - center[1]) < 12 / s) {
      setDrag({ kind: "center" });
      return;
    }
    if (box) {
      const corners: [number, number][] = [[box.x0, box.y0], [box.x1, box.y0], [box.x1, box.y1], [box.x0, box.y1]];
      for (let i = 0; i < 4; i++) {
        if (Math.hypot(nx - corners[i][0], ny - corners[i][1]) < 10 / s) {
          setDrag({ kind: "resize", corner: i as 0 | 1 | 2 | 3 });
          return;
        }
      }
      if (nx > box.x0 && nx < box.x1 && ny > box.y0 && ny < box.y1) {
        setDrag({ kind: "move", dx: nx - box.x0, dy: ny - box.y0 });
        return;
      }
    }
    setDrag({ kind: "new", x: nx, y: ny });
    onBox({ x0: nx, y0: ny, x1: nx, y1: ny });
  };

  const onMove = (e: React.PointerEvent) => {
    if (!drag) return;
    const [nx, ny] = toNat(e);
    if (drag.kind === "center") { onCenter([nx, ny]); return; }
    if (!box && drag.kind !== "new") return;
    if (drag.kind === "new") { onBox({ ...(box as Box), x1: nx, y1: ny }); return; }
    if (drag.kind === "move") {
      const w = box!.x1 - box!.x0, h = box!.y1 - box!.y0;
      const x0 = Math.max(0, Math.min(naturalW - w, nx - drag.dx));
      const y0 = Math.max(0, Math.min(naturalH - h, ny - drag.dy));
      onBox({ x0, y0, x1: x0 + w, y1: y0 + h });
      return;
    }
    if (drag.kind === "resize") {
      const b = { ...box! };
      if (drag.corner === 0) { b.x0 = nx; b.y0 = ny; }
      if (drag.corner === 1) { b.x1 = nx; b.y0 = ny; }
      if (drag.corner === 2) { b.x1 = nx; b.y1 = ny; }
      if (drag.corner === 3) { b.x0 = nx; b.y1 = ny; }
      onBox(b);
    }
  };

  const onUp = (e: React.PointerEvent) => {
    if (drag?.kind === "new") {
      const [nx, ny] = toNat(e);
      const b = box!;
      // tiny drag => treat as a click that sets the center instead of a box
      if (Math.abs(nx - (drag as any).x) < 4 && Math.abs(ny - (drag as any).y) < 4) {
        onBox({ x0: b.x0, y0: b.y0, x1: b.x0, y1: b.y0 }); // discard the dot-box
        onCenter([nx, ny]);
      } else {
        onBox(norm(b));
      }
    } else if (drag?.kind === "resize" && box) {
      onBox(norm(box));
    }
    setDrag(null);
  };

  const D = (n: number) => n * s; // natural -> display

  return (
    <div ref={wrapRef} className="relative select-none touch-none" style={{ lineHeight: 0 }}>
      <img src={src} draggable={false} style={{ width: "100%", display: "block" }} />
      <svg
        className="absolute inset-0"
        width={disp.w} height={disp.h}
        onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp}
        style={{ cursor: drag ? "grabbing" : "crosshair" }}
      >
        {box && (box.x1 > box.x0 || box.y1 > box.y0) && (
          <>
            <rect x={D(box.x0)} y={D(box.y0)} width={D(box.x1 - box.x0)} height={D(box.y1 - box.y0)}
                  fill={color + "18"} stroke={color} strokeWidth={1.5} />
            {[[box.x0, box.y0], [box.x1, box.y0], [box.x1, box.y1], [box.x0, box.y1]].map(([hx, hy], i) => (
              <rect key={i} x={D(hx) - HANDLE} y={D(hy) - HANDLE} width={HANDLE * 2} height={HANDLE * 2}
                    fill="#fff" stroke={color} strokeWidth={1} />
            ))}
          </>
        )}
        {center && (
          <g>
            <line x1={D(center[0]) - 9} y1={D(center[1])} x2={D(center[0]) + 9} y2={D(center[1])} stroke="#f85149" strokeWidth={1.5} />
            <line x1={D(center[0])} y1={D(center[1]) - 9} x2={D(center[0])} y2={D(center[1]) + 9} stroke="#f85149" strokeWidth={1.5} />
            <circle cx={D(center[0])} cy={D(center[1])} r={7} fill="none" stroke="#f85149" strokeWidth={1.5} />
          </g>
        )}
      </svg>
    </div>
  );
}
