# Fiducial Studio

A local web UI for defining and testing fiducial-mark templates on GA historical
aerial scans — fast enough to blast through many image sets in one sitting. It
replaces the hand-edited JSON + `preview_fiducials.py --reticle` + notebook loop
(see `../hipp-new-imageset-runbook.md`) with an interactive workflow:

**survey → define a template by selecting a region → post-process it → test on
held-out frames → full-cohort QA → compare attempts → pick a winner → export.**

Covers both **corner** and **mid-side** fiducials.

## Why a server

The scans are 250–400 MP TIFFs; they never reach the browser. The FastAPI backend
keeps all pixels server-side and sends only downsampled previews and small full-res
crops. The detection/scoring is the **same engine the CLI uses**
(`backend/engine.py`, refactored out of `scripts/evaluate_hipp.py`), so the numbers
in the UI match `evaluate_hipp.py` exactly.

## Run

From the repo root, inside the HIPP venv (the backend imports `hipp`):

```bash
# one-time: backend deps into the venv
VIRTUAL_ENV=.venv uv pip install fastapi "uvicorn[standard]" python-multipart pillow

./fidstudio/run.sh          # backend :8000 + frontend :5173
```

Open http://localhost:5173. Image sets are discovered under `~/hap-frames`
(override with `FIDSTUDIO_ROOTS=/path/a:/path/b`).

## Workflow

1. **Pick an image set** (left rail). The middle frame is the reference; two
   spread frames are the held-out test sample.
2. **Survey**: select a fiducial chip (tl/tr/…/left/top/…), then click its
   approximate location on the downsampled frame to seed it.
3. **Define**: a full-res crop opens. Drag the template box, drag the red cross
   onto the exact fiducial point (this is the match offset). `recenter crop` to
   re-fetch around a moved point.
4. **Post-process** (right panel, live preview):
   - *Clean (whole set)* — CLAHE clip/tile + stretch percentiles. These clean the
     search frames too, so they are a per-set global (changing them re-cleans every
     frame: a cache miss).
   - *Per-fiducial, template-only* — binary threshold (manual/Otsu), morphological
     close/open/dilate/erode + hole-fill, invert, mask rects.
5. **Test on samples** — scores + match thumbnails on the held-out frames. Never
   the reference (it scores ~1.0 trivially). A red-outlined thumb = the match
   landed >`position_reject_px` from the reference centre (runaway).
6. **Full evaluate** — background job over the whole cohort. Produces the
   principal-point scatter metrics (`corner4`/`midside4`/`all8`:
   `pp_radial_rms`, `pp_radial_max`, PP vs image centre, rejected count), scatter
   plots, and a QC overlay gallery. Each run is saved to **history** automatically.
7. **Compare** attempts (left rail → compare): sort by best RMS, eyeball overlays,
   **set winner**, **export**.

Rule of thumb (from the runbook): `pp_radial_rms` < ~30 px good · 30–150 marginal ·
>150 suspect. Corners typically beat mid-sides ~5×.

## Export

Writes to a directory you choose:

- `config.json` — an `evaluate_hipp.py`-compatible cohort config (fiducial centres,
  derived half-sizes, clean params). Runs in the existing CLI:
  `python scripts/evaluate_hipp.py --config <dir>/config.json --out <out>`.
- `template_set.json` — the exact Fiducial Studio model (per-fiducial box +
  post-processing) for faithful reproduction.
- `templates/*.png` — the processed template patches actually matched.

## Layout

```
backend/   engine.py (shared w/ CLI) · detect.py (web TemplateSet detection) ·
           cache.py (cleaned-frame .npy + preview/crop) · imagesets.py · jobs.py
           (background eval + SSE) · workspace.py (attempt history) · export.py · main.py
frontend/  Vite + React + Tailwind v4; Zustand store; SVG-over-img BoxEditor
cache/     cleaned-frame + preview cache         (gitignored)
workspace/ saved attempts (template set + result + overlays)   (gitignored)
```

Caches and saved attempts live under `fidstudio/cache` and `fidstudio/workspace`
(override with `FIDSTUDIO_CACHE` / `FIDSTUDIO_WORKSPACE`).
