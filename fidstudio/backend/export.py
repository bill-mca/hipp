"""export.py -- write a winning attempt out as reusable artefacts:

  config.json        evaluate_hipp.py-compatible cohort config (centres + derived
                     half-sizes + clean params) -- runs in the existing CLI.
  template_set.json  the exact Fiducial Studio model (per-fiducial box + post-
                     processing) for faithful reproduction.
  templates/*.png    the processed template patches actually matched.
"""
import json
import os

import cv2
import numpy as np

from . import cache, detect, imagesets

CORNERS = detect.CORNERS
MIDSIDES = detect.MIDSIDES


def _classic_config(ts, frame_paths, ref_path):
    fids = {f["name"]: f for f in ts["fiducials"]}
    corner = {n: [round(fids[n]["center"][0]), round(fids[n]["center"][1])] for n in CORNERS if n in fids}
    midside = {n: [round(fids[n]["center"][0]), round(fids[n]["center"][1])] for n in MIDSIDES if n in fids}

    def half(names):
        hs = []
        for n in names:
            if n in fids:
                x0, y0, x1, y1 = fids[n]["box"]
                hs.append(round(max(x1 - x0, y1 - y0) / 2))
        return int(np.median(hs)) if hs else 400

    cfg = {
        "frames": frame_paths,
        "reference": ref_path,
        "fiducials": {},
        "clahe_clip": ts["clean"]["clahe_clip"],
        "clahe_tile": ts["clean"]["clahe_tile"],
        "stretch": ts["clean"]["stretch"],
        "position_reject_px": ts.get("position_reject_px", 150),
    }
    if corner:
        cfg["fiducials"]["corner"] = corner
        cfg["corner_half"] = half(CORNERS)
    if midside:
        cfg["fiducials"]["midside"] = midside
        cfg["midside_template"] = ts.get("midside_template", "box")
        cfg["midside_half"] = half(MIDSIDES)
        cfg["midside_buffer"] = half(MIDSIDES)
    if ts.get("search_margin_px"):
        cfg["search_margin_px"] = ts["search_margin_px"]
    return cfg


def export_attempt(attempt, out_dir):
    ts = attempt["template_set"]
    out_dir = os.path.expanduser(out_dir)
    tpl_dir = os.path.join(out_dir, "templates")
    os.makedirs(tpl_dir, exist_ok=True)

    ref_path = imagesets.path_for(ts["reference_id"])
    info = imagesets.scan_dir(ts["imageset_dir"])
    frame_paths = [f["path"] for f in info["frames"]]

    written = []

    # exact model
    p = os.path.join(out_dir, "template_set.json")
    json.dump(ts, open(p, "w"), indent=2)
    written.append(p)

    # classic, CLI-runnable config
    cfg = _classic_config(ts, frame_paths, ref_path)
    cfg_path = os.path.join(out_dir, "config.json")
    json.dump(cfg, open(cfg_path, "w"), indent=2)
    written.append(cfg_path)

    # the processed template patches actually used
    ref = cache.get_clean(ref_path, ts["clean"])
    for f in ts["fiducials"]:
        tpl, _ = detect.build_template_patch(ref, f["box"], f.get("proc"))
        tp = os.path.join(tpl_dir, f"tpl_{f['group']}_{f['name']}.png")
        cv2.imwrite(tp, np.asarray(tpl))
        written.append(tp)

    return written, cfg_path
