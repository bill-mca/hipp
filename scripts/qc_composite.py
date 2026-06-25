#!/usr/bin/env python3
"""
qc_composite.py -- one-glance visual QC for HIPP fiducial detection.

For each frame in a cohort it builds a 9-panel composite so you can eyeball
detection quality across a whole image set in seconds:

    +------------------+--------+--------+
    |                  |  tl    |  left  |   left  : full frame, downsampled,
    |                  +--------+--------+           with PP (green), corners (red)
    |   full frame     |  tr    |  top   |           and mid-sides (cyan) overlaid
    |   + overlays     +--------+--------+   middle: full-res zoom on each of the
    |                  |  br    | right  |           4 corner fiducials, marked
    |                  +--------+--------+   right : full-res zoom on each of the
    |                  |  bl    | bottom |           4 mid-side fiducials, marked
    +------------------+--------+--------+

Consumes the config + results.json that evaluate_hipp.py wrote (it does NOT
re-run detection -- it draws what the matcher already found). Only needs
opencv-python + numpy + hipp (for the same CLAHE/stretch the matcher saw).
Part of the T53 toolkit; see docs/hipp-new-imageset-runbook.md.

Examples
--------
# composites for every frame of a cohort
python qc_composite.py --config workspace/config_CACD16.json \
       --out workspace/hipp_eval_CACD16

# bigger zoom window, only two frames
python qc_composite.py --config workspace/config_SVY952.json \
       --out workspace/hipp_eval_SVY952 --zoom-half 140 \
       --frames SVY952_frame5093.jpg SVY952_frame5094.jpg
"""
import argparse
import json
import os

import cv2
import numpy as np

import hipp.image

CORNERS = ["tl", "tr", "br", "bl"]
MIDSIDES = ["left", "top", "right", "bottom"]
CORNER_PAIRS = [("tl", "br"), ("tr", "bl")]
MIDSIDE_PAIRS = [("left", "right"), ("top", "bottom")]

RED = (60, 60, 255)      # corners (BGR)
CYAN = (255, 255, 0)     # mid-sides
GREEN = (0, 255, 0)      # principal point
GREY = (90, 90, 90)


def stretch(a):
    """Same legibility transform the matcher's search image got."""
    return hipp.image.img_linear_stretch(hipp.image.clahe_equalize_image(a))


def pp_from_pairs(positions, pairs):
    mids = [((positions[a][0] + positions[b][0]) / 2,
             (positions[a][1] + positions[b][1]) / 2)
            for a, b in pairs if a in positions and b in positions]
    if not mids:
        return None
    return (float(np.mean([m[0] for m in mids])), float(np.mean([m[1] for m in mids])))


def draw_point_marker(img, x, y, colour, r=9, gap=4, thick=1):
    """Cross-hair with a centre gap (so the actual mark stays visible) + circle."""
    x, y = int(round(x)), int(round(y))
    cv2.line(img, (x - r, y), (x - gap, y), colour, thick, cv2.LINE_AA)
    cv2.line(img, (x + gap, y), (x + r, y), colour, thick, cv2.LINE_AA)
    cv2.line(img, (x, y - r), (x, y - gap), colour, thick, cv2.LINE_AA)
    cv2.line(img, (x, y + gap), (x, y + r), colour, thick, cv2.LINE_AA)
    cv2.circle(img, (x, y), r + 3, colour, thick, cv2.LINE_AA)


def label(img, text, org, colour=(255, 255, 255), scale=0.45, thick=1):
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale,
                (0, 0, 0), thick + 2, cv2.LINE_AA)
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale,
                colour, thick, cv2.LINE_AA)


def zoom_cell(full_bgr, pos, score, name, colour, cell, half):
    """Full-res crop around a detected point, upscaled to a `cell`-px square."""
    H, W = full_bgr.shape[:2]
    out = np.zeros((cell, cell, 3), np.uint8)
    if pos is None:
        out[:] = GREY
        label(out, f"{name}: n/a", (8, cell // 2), scale=0.5)
        cv2.rectangle(out, (0, 0), (cell - 1, cell - 1), GREY, 2)
        return out

    x, y = pos
    x0, x1 = int(max(0, x - half)), int(min(W, x + half))
    y0, y1 = int(max(0, y - half)), int(min(H, y + half))
    crop = full_bgr[y0:y1, x0:x1]
    if crop.size == 0:
        out[:] = GREY
        return out
    ch, cw = crop.shape[:2]
    sx, sy = cell / cw, cell / ch
    cell_img = cv2.resize(crop, (cell, cell), interpolation=cv2.INTER_NEAREST)

    draw_point_marker(cell_img, (x - x0) * sx, (y - y0) * sy, colour, r=11, gap=5, thick=1)
    label(cell_img, f"{name}  s={score:.2f}", (6, 18), scale=0.45)
    cv2.rectangle(cell_img, (0, 0), (cell - 1, cell - 1), colour, 2)
    return cell_img


def stack(cells, gap):
    h = sum(c.shape[0] for c in cells) + gap * (len(cells) - 1)
    w = cells[0].shape[1]
    col = np.zeros((h, w, 3), np.uint8)
    y = 0
    for c in cells:
        col[y:y + c.shape[0]] = c
        y += c.shape[0] + gap
    return col


def composite(full_gray, entry, cfg_fids, summary, cell, gap, half, header_h):
    full_bgr = cv2.cvtColor(full_gray, cv2.COLOR_GRAY2BGR)
    H, W = full_gray.shape
    pos = {n: tuple(v) for n, v in entry["positions"].items()}
    scores = entry["scores"]
    have_corner = all(n in pos for n in CORNERS)
    have_mid = all(n in pos for n in MIDSIDES)

    # --- principal point: corners if available, else mid-sides ---
    if have_corner:
        pp, pp_src = pp_from_pairs(pos, CORNER_PAIRS), "corner"
    elif have_mid:
        pp, pp_src = pp_from_pairs(pos, MIDSIDE_PAIRS), "midside"
    else:
        pp, pp_src = None, ""

    grid_h = 4 * cell + 3 * gap
    left_w = int(grid_h * W / H)
    left = cv2.resize(full_bgr, (left_w, grid_h), interpolation=cv2.INTER_AREA)
    sx, sy = left_w / W, grid_h / H

    # opposing-pair lines through PP, then markers
    for a, b in (CORNER_PAIRS if have_corner else []) + (MIDSIDE_PAIRS if have_mid else []):
        if a in pos and b in pos:
            pa = (int(pos[a][0] * sx), int(pos[a][1] * sy))
            pb = (int(pos[b][0] * sx), int(pos[b][1] * sy))
            cv2.line(left, pa, pb, (70, 70, 70), 1, cv2.LINE_AA)
    for n in CORNERS:
        if n in pos:
            draw_point_marker(left, pos[n][0] * sx, pos[n][1] * sy, RED, r=8, gap=4)
    for n in MIDSIDES:
        if n in pos:
            draw_point_marker(left, pos[n][0] * sx, pos[n][1] * sy, CYAN, r=8, gap=4)
    if pp is not None:
        draw_point_marker(left, pp[0] * sx, pp[1] * sy, GREEN, r=13, gap=6, thick=2)
        cx, cy = W / 2 * sx, H / 2 * sy
        cv2.drawMarker(left, (int(cx), int(cy)), (200, 200, 200),
                       cv2.MARKER_TILTED_CROSS, 14, 1)
        dx, dy = pp[0] - W / 2, pp[1] - H / 2
        label(left, f"PP({pp_src}) {pp[0]:.0f},{pp[1]:.0f}  off {dx:+.0f},{dy:+.0f}px",
              (8, grid_h - 12), GREEN, scale=0.5)

    # --- middle (corners) + right (mid-sides) columns ---
    mid_cells = [zoom_cell(full_bgr, pos.get(n), scores.get(n, 0.0), n, RED, cell, half)
                 for n in CORNERS]
    right_cells = [zoom_cell(full_bgr, pos.get(n), scores.get(n, 0.0), n, CYAN, cell, half)
                   for n in MIDSIDES]
    mid_col = stack(mid_cells, gap)
    right_col = stack(right_cells, gap)

    body_h = grid_h
    body_w = left_w + gap + mid_col.shape[1] + gap + right_col.shape[1]
    canvas = np.full((header_h + body_h, body_w, 3), 25, np.uint8)
    canvas[header_h:header_h + body_h, 0:left_w] = left
    x = left_w + gap
    canvas[header_h:header_h + body_h, x:x + mid_col.shape[1]] = mid_col
    x += mid_col.shape[1] + gap
    canvas[header_h:header_h + body_h, x:x + right_col.shape[1]] = right_col

    # header: frame name + cohort repeatability + per-frame mean score
    cfgs = summary.get("configs", {})
    bits = []
    for key in ("corner4", "midside4", "all8"):
        if key in cfgs:
            s = cfgs[key]
            bits.append(f"{key} RMS {s['pp_radial_rms']}px (rej {s['n_fiducials_position_rejected']})")
    label(canvas, entry["frame"], (10, 22), (255, 255, 255), scale=0.6, thick=1)
    label(canvas, "   |   ".join(bits), (10, header_h - 8), (200, 200, 200), scale=0.45)
    # column captions
    label(canvas, "full frame: PP=green corners=red midside=cyan",
          (10, header_h + 16), (220, 220, 220), scale=0.4)
    return canvas


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True, help="cohort JSON config (for frame paths)")
    ap.add_argument("--out", required=True, help="evaluate_hipp output dir (holds results.json)")
    ap.add_argument("--composite-out", default=None,
                    help="where to write composites (default <out>/qc_composite)")
    ap.add_argument("--zoom-half", type=int, default=90,
                    help="half-size (full-res px) of each fiducial zoom crop (default 90)")
    ap.add_argument("--cell", type=int, default=240, help="zoom cell display size px (default 240)")
    ap.add_argument("--gap", type=int, default=6, help="gap between panels px")
    ap.add_argument("--header", type=int, default=58, help="header strip height px")
    ap.add_argument("--no-stretch", action="store_true",
                    help="show raw pixels instead of CLAHE+linear stretch")
    ap.add_argument("--frames", nargs="*", default=None,
                    help="only these frame basenames (default: all)")
    args = ap.parse_args()

    cfg = json.load(open(os.path.expanduser(args.config)))
    results = json.load(open(os.path.join(args.out, "results.json")))
    summary = results["summary"]
    by_name = {e["frame"]: e for e in results["per_frame"]}

    comp_dir = args.composite_out or os.path.join(args.out, "qc_composite")
    os.makedirs(comp_dir, exist_ok=True)

    n = 0
    for fp in cfg["frames"]:
        base = os.path.basename(os.path.expanduser(fp))
        if args.frames and base not in args.frames:
            continue
        entry = by_name.get(base)
        if entry is None:
            print(f"  skip {base}: not in results.json")
            continue
        gray = cv2.imread(os.path.expanduser(fp), cv2.IMREAD_GRAYSCALE)
        if gray is None:
            print(f"  skip {base}: could not read {fp}")
            continue
        if not args.no_stretch:
            gray = stretch(gray)
        canvas = composite(gray, entry, cfg["fiducials"], summary,
                           args.cell, args.gap, args.zoom_half, args.header)
        out = os.path.join(comp_dir, f"composite_{base}.png")
        cv2.imwrite(out, canvas)
        print(f"  wrote {out}")
        n += 1
    print(f"\n{n} composite(s) -> {comp_dir}")


if __name__ == "__main__":
    main()
