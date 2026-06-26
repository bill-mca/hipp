"""workspace.py -- persist evaluation attempts (template set + result + overlays) to
disk so history and comparison survive restarts.

Layout:
    fidstudio/workspace/<imageset_id>/attempts/<attempt_id>/
        attempt.json          # {id, label, created, template_set, result, winner, headline}
        overlays/qc_*.png      # QC overlays for the gallery
        templates/*.png        # processed template patches (for export)
"""
import json
import os
import time
import uuid

WORKSPACE = os.environ.get(
    "FIDSTUDIO_WORKSPACE",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "workspace"),
)


def _imgdir(imageset_id):
    return os.path.join(WORKSPACE, imageset_id, "attempts")


def attempt_dir(imageset_id, attempt_id):
    return os.path.join(_imgdir(imageset_id), attempt_id)


def _overlay_url(imageset_id, attempt_id, name):
    return f"/api/attempts/{attempt_id}/overlay/{name}?iset={imageset_id}"


def create(template_set, label):
    """Create an attempt record (result pending). Returns the attempt dict."""
    iid = template_set["imageset_id"]
    aid = uuid.uuid4().hex[:10]
    d = attempt_dir(iid, aid)
    os.makedirs(os.path.join(d, "overlays"), exist_ok=True)
    os.makedirs(os.path.join(d, "templates"), exist_ok=True)
    attempt = {
        "id": aid, "label": label, "created": _now(),
        "template_set": template_set, "result": None, "winner": False, "headline": None,
    }
    _write(d, attempt)
    return attempt


def finalize(attempt, result):
    """Attach an eval result, compute the headline metric, and persist."""
    iid = attempt["template_set"]["imageset_id"]
    d = attempt_dir(iid, attempt["id"])
    overlay_files = result.pop("overlay_files", [])
    result["overlays"] = [_overlay_url(iid, attempt["id"], n) for n in overlay_files]
    attempt["result"] = result
    attempt["headline"] = _headline(result)
    _write(d, attempt)
    return attempt


def _headline(result):
    cfgs = result.get("summary", {}).get("configs", {})
    c = cfgs.get("corner4") or next(iter(cfgs.values()), None)
    return c["pp_radial_rms"] if c else None


def list_for(imageset_id):
    d = _imgdir(imageset_id)
    if not os.path.isdir(d):
        return []
    out = []
    for aid in os.listdir(d):
        p = os.path.join(d, aid, "attempt.json")
        if os.path.exists(p):
            out.append(json.load(open(p)))
    out.sort(key=lambda a: a["created"], reverse=True)
    return out


def get(imageset_id, attempt_id):
    p = os.path.join(attempt_dir(imageset_id, attempt_id), "attempt.json")
    if not os.path.exists(p):
        raise KeyError(attempt_id)
    return json.load(open(p))


def find(attempt_id, imageset_id=None):
    """Locate an attempt across imagesets when the caller only has the attempt id."""
    if imageset_id:
        return get(imageset_id, attempt_id)
    for iid in os.listdir(WORKSPACE) if os.path.isdir(WORKSPACE) else []:
        p = os.path.join(_imgdir(iid), attempt_id, "attempt.json")
        if os.path.exists(p):
            return json.load(open(p))
    raise KeyError(attempt_id)


def set_winner(imageset_id, attempt_id):
    """Mark one attempt the winner; clear the flag on its siblings."""
    for a in list_for(imageset_id):
        a["winner"] = (a["id"] == attempt_id)
        _write(attempt_dir(imageset_id, a["id"]), a)
    return get(imageset_id, attempt_id)


def overlay_path(imageset_id, attempt_id, name):
    return os.path.join(attempt_dir(imageset_id, attempt_id), "overlays", os.path.basename(name))


def _write(d, attempt):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "attempt.json"), "w") as f:
        json.dump(attempt, f, indent=2)


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")
