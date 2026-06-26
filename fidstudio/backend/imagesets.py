"""imagesets.py -- discover GA film directories, scan a cohort, and hold a
path<->id registry so the image endpoints only ever serve frames the client has
actually opened (no arbitrary filesystem reads via crafted paths).

Layout mirrored from GA (see ~/hap-frames/README.md):
    <root>/<PREFIX>/<FILM>/<FILM>_frame<FRAME>.tif
"""
import hashlib
import os

from PIL import Image

Image.MAX_IMAGE_PIXELS = None  # these scans are 250-400 MP; not a decompression bomb

DEFAULT_ROOTS = [os.path.expanduser(p) for p in
                 os.environ.get("FIDSTUDIO_ROOTS", "~/hap-frames").split(os.pathsep)]

_IMG_EXT = (".tif", ".tiff")

# id -> absolute path, populated as imagesets are scanned
_REGISTRY: dict[str, str] = {}


def frame_id(path):
    return hashlib.sha1(os.path.abspath(path).encode()).hexdigest()[:12]


def register(path):
    fid = frame_id(path)
    _REGISTRY[fid] = os.path.abspath(path)
    return fid


def path_for(fid):
    if fid not in _REGISTRY:
        raise KeyError(fid)
    return _REGISTRY[fid]


def _is_frame(name):
    return name.lower().endswith(_IMG_EXT)


def _frames_in(d):
    try:
        return sorted(os.path.join(d, f) for f in os.listdir(d) if _is_frame(f))
    except OSError:
        return []


def discover(roots=None):
    """Find film directories (>=2 frames) under the configured roots."""
    roots = roots or DEFAULT_ROOTS
    sets = []
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dirpath, _dirs, files in os.walk(root):
            if os.path.basename(dirpath).lower() == "thumbnail":
                continue
            frames = [f for f in files if _is_frame(f)]
            if len(frames) >= 2:
                sets.append({
                    "id": frame_id(dirpath),
                    "name": os.path.basename(dirpath),
                    "dir": dirpath,
                    "n_frames": len(frames),
                })
    sets.sort(key=lambda s: s["name"])
    return sets


def _dims(path):
    try:
        with Image.open(path) as im:
            return list(im.size)  # (W, H)
    except Exception:
        return None


def scan_dir(d):
    """Register a cohort's frames and return frame list + dims + suggested ref/sample."""
    d = os.path.expanduser(d)
    paths = _frames_in(d)
    if not paths:
        raise FileNotFoundError(f"no frames in {d}")
    frames = [{"id": register(p), "name": os.path.basename(p), "path": p} for p in paths]
    dims = _dims(paths[0])

    # suggest the middle frame as the reference (cut templates from a typical frame)
    ref_idx = len(paths) // 2
    reference = frames[ref_idx]
    # a couple of held-out sample frames, spread away from the reference
    others = [i for i in range(len(paths)) if i != ref_idx]
    sample_idx = []
    if others:
        sample_idx = [others[0], others[-1]] if len(others) > 1 else [others[0]]
    samples = [frames[i] for i in sample_idx]

    return {
        "id": frame_id(d),
        "name": os.path.basename(d),
        "dir": d,
        "dims": dims,
        "frames": frames,
        "reference_id": reference["id"],
        "sample_ids": [s["id"] for s in samples],
    }
