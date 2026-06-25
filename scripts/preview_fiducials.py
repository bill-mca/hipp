#!/usr/bin/env python3
"""
preview_fiducials.py -- inspect a raw GA scan to identify its fiducial layout.

Writes a downsampled full-frame PNG plus full-resolution crops of the four
edge-midpoints and four corners, so you can see whether a cohort has mid-side
fiducials, corner fiducials, or both, and what style each mark is (dark-on-light
vs cross-on-bright-patch vs cross-on-terrain). With --reticle it drops a cross-hair
at a guessed (x,y) to help refine a fiducial coordinate by eye.

Only needs opencv-python + numpy (no HIPP). Part of the T53 toolkit; see
docs/hipp-new-imageset-runbook.md.

Examples
--------
# survey the layout of one frame
python preview_fiducials.py --frame CAC80_frame5010.tif --out /tmp/preview

# refine a guessed corner-cross location (iterate until reticle is on the cross)
python preview_fiducials.py --frame CAC80_frame5010.tif --out /tmp/preview \
       --reticle 650 600 --reticle-half 350
"""
import argparse
import os

import cv2


def _save(img, path, max_disp=None):
    if max_disp and max(img.shape[:2]) > max_disp:
        s = max_disp / max(img.shape[:2])
        img = cv2.resize(img, (int(img.shape[1] * s), int(img.shape[0] * s)),
                         interpolation=cv2.INTER_AREA)
    cv2.imwrite(path, img)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frame", required=True, help="path to a raw scan (.tif)")
    ap.add_argument("--out", required=True, help="output directory for PNGs")
    ap.add_argument("--edge-half", type=int, default=900,
                    help="half-size of each edge-midpoint crop (px, default 900)")
    ap.add_argument("--corner", type=int, default=900,
                    help="size of each corner crop (px, default 900)")
    ap.add_argument("--reticle", type=int, nargs=2, metavar=("X", "Y"), default=None,
                    help="draw a cross-hair at (x,y) in a zoom crop, for refining a coordinate")
    ap.add_argument("--reticle-half", type=int, default=350,
                    help="half-size of the reticle zoom crop (px, default 350)")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    img = cv2.imread(os.path.expanduser(args.frame), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise SystemExit(f"could not read {args.frame}")
    H, W = img.shape
    print(f"loaded {args.frame}  {W}x{H}")

    if args.reticle is not None:
        x, y = args.reticle
        R = args.reticle_half
        y0, x0 = max(0, y - R), max(0, x - R)
        crop = img[y0:y + R, x0:x + R].copy()
        cy, cx = y - y0, x - x0
        cv2.line(crop, (cx, 0), (cx, crop.shape[0]), 255, 1)
        cv2.line(crop, (0, cy), (crop.shape[1], cy), 255, 1)
        out = os.path.join(args.out, f"reticle_{x}_{y}.png")
        _save(crop, out)
        print(f"reticle crop -> {out}  (cross-hair at requested ({x},{y}))")
        return

    # full-frame overview
    _save(img, os.path.join(args.out, "full.png"), max_disp=1400)

    hh, ww = H // 2, W // 2
    b = args.edge_half
    edges = {
        "edge_left":   (hh - b, hh + b, 0, 2 * b),
        "edge_right":  (hh - b, hh + b, W - 2 * b, W),
        "edge_top":    (0, 2 * b, ww - b, ww + b),
        "edge_bottom": (H - 2 * b, H, ww - b, ww + b),
    }
    c = args.corner
    corners = {
        "corner_tl": (0, c, 0, c),
        "corner_tr": (0, c, W - c, W),
        "corner_bl": (H - c, H, 0, c),
        "corner_br": (H - c, H, W - c, W),
    }
    for name, (y0, y1, x0, x1) in {**edges, **corners}.items():
        _save(img[y0:y1, x0:x1], os.path.join(args.out, name + ".png"))
        print(f"  {name}.png  rows[{y0}:{y1}] cols[{x0}:{x1}]")
    print(f"\nwrote previews to {args.out} -- open them and identify the fiducial layout.")


if __name__ == "__main__":
    main()
