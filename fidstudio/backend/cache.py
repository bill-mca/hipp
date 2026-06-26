"""cache.py -- on-disk cache for the expensive bits: cleaned full-res frames,
downsampled previews, and full-res crops.

Cleaning a 256-407 MP frame (CLAHE + stretch) is the costly step (~10 s). We do it
once per (frame, clean-params), persist the cleaned array as a .npy memmap, and then
serve previews and crops as cheap slices of it. Keyed on the file's mtime so edits
invalidate automatically.
"""
import hashlib
import os
import threading
from collections import OrderedDict

import cv2
import numpy as np

from . import engine

CACHE_DIR = os.environ.get(
    "FIDSTUDIO_CACHE",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache"),
)
_CLEAN_DIR = os.path.join(CACHE_DIR, "clean")
_RAW_DIR = os.path.join(CACHE_DIR, "raw")
for _d in (_CLEAN_DIR, _RAW_DIR):
    os.makedirs(_d, exist_ok=True)

# small in-RAM LRU of memmapped arrays so repeated crops/previews don't re-open files
_LRU_MAX = 6
_lru: "OrderedDict[str, np.ndarray]" = OrderedDict()
_lock = threading.Lock()


def clean_params(clahe_clip=2.0, clahe_tile=(8, 8), stretch=(0.1, 99.9)):
    """Normalise clean parameters into a hashable, JSON-friendly dict."""
    return {
        "clahe_clip": float(clahe_clip),
        "clahe_tile": [int(clahe_tile[0]), int(clahe_tile[1])],
        "stretch": [float(stretch[0]), float(stretch[1])],
    }


def _key(path, suffix):
    st = os.stat(path)
    h = hashlib.sha1(f"{os.path.abspath(path)}|{st.st_mtime_ns}|{suffix}".encode()).hexdigest()[:16]
    return h


def _lru_get(key):
    with _lock:
        if key in _lru:
            _lru.move_to_end(key)
            return _lru[key]
    return None


def _lru_put(key, arr):
    with _lock:
        _lru[key] = arr
        _lru.move_to_end(key)
        while len(_lru) > _LRU_MAX:
            _lru.popitem(last=False)


def get_raw(path):
    """Full-res raw grayscale (uint8) frame, memmapped + LRU cached."""
    key = _key(path, "raw")
    arr = _lru_get(key)
    if arr is not None:
        return arr
    npy = os.path.join(_RAW_DIR, key + ".npy")
    if not os.path.exists(npy):
        a = engine.load(path)
        np.save(npy, a)
    arr = np.load(npy, mmap_mode="r")
    _lru_put(key, arr)
    return arr


def get_clean(path, params=None):
    """Full-res CLEANED (CLAHE+stretch) frame, memmapped + LRU cached.

    params: a clean_params() dict (clahe_clip, clahe_tile:[h,w], stretch:[lo,hi])."""
    p = clean_params(**params) if params else clean_params()
    sig = f"{p['clahe_clip']}_{p['clahe_tile']}_{p['stretch']}"
    key = _key(path, "clean_" + sig)
    arr = _lru_get(key)
    if arr is not None:
        return arr
    npy = os.path.join(_CLEAN_DIR, key + ".npy")
    if not os.path.exists(npy):
        a = engine.load(path)
        c = engine.clean(a, p["clahe_clip"], tuple(p["clahe_tile"]), tuple(p["stretch"]))
        np.save(npy, np.ascontiguousarray(c, dtype=np.uint8))
    arr = np.load(npy, mmap_mode="r")
    _lru_put(key, arr)
    return arr


def _png(arr):
    ok, buf = cv2.imencode(".png", arr)
    if not ok:
        raise RuntimeError("png encode failed")
    return buf.tobytes()


def preview_png(path, params, width=2000, do_clean=True):
    """Downsampled full-frame PNG (for the survey canvas) + scale factor (px->preview)."""
    src = get_clean(path, params) if do_clean else get_raw(path)
    H, W = src.shape
    width = min(width, W)
    h = max(1, int(round(width * H / W)))
    small = cv2.resize(np.asarray(src), (width, h), interpolation=cv2.INTER_AREA)
    return _png(small), {"width": W, "height": H, "preview_width": width,
                         "preview_height": h, "scale": width / W}


def crop_png(path, params, cx, cy, half, do_clean=True):
    """Full-res crop (uint8 PNG) centred on (cx, cy), plus its origin in frame coords."""
    src = get_clean(path, params) if do_clean else get_raw(path)
    H, W = src.shape
    x0, x1 = max(0, int(cx - half)), min(W, int(cx + half))
    y0, y1 = max(0, int(cy - half)), min(H, int(cy + half))
    crop = np.asarray(src[y0:y1, x0:x1])
    return _png(crop), {"x0": x0, "y0": y0, "x1": x1, "y1": y1, "width": W, "height": H}
