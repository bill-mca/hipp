# MAP set — Stage 1 characterization (Session 10)

**Films:** MAP449 (1 frame), MAP450 (2 frames), MAP451 (1 frame), MAP454 (1
frame). MAP451 is parked (see `BLOCKERS.md`); the converged set is the four
16-bit frames of MAP449/450/454.

## Format
| Film | Frame(s) | Dims (W×H) | Depth | Notes |
|---|---|---|---|---|
| MAP449 | frame80758 | 19959×14573 | 16-bit L | |
| MAP450 | frame81338, frame81342 | 19867×14533, 19870×14538 | 16-bit L | |
| MAP454 | frame80627 | 20037×14545 | 16-bit L | marks ~20 px further apart + shifted ~75 px vs 449/450 |
| MAP451 | frame82970 | 15739×11589 | **8-bit L** | under-exposed, ~0.79× scale — PARKED |

All are a **distinct WIDE aspect (W:H ≈ 1.37)** — a different camera format from
the ~square Phase-1/2 films. The backlog expected ~19959×14573 16-bit for all;
MAP451 turned out 8-bit and ~0.79× smaller.

## Fiducial layout
- **4 mid-side marks only. NO corner marks** — the image corners are **45°
  chamfered** with no fiducial (only dust/emulsion blobs sit in the rebate).
- Each mid-side mark is a **long thin BLACK `+` cross on terrain**: the **long
  arm is PERPENDICULAR to its edge** (extending all the way to the rebate), the
  **short arm PARALLEL to the edge**, crossing at a junction **~6 % in from the
  edge**. So top/bottom marks are long-vertical, left/right marks are
  long-horizontal (different orientations → a shared *compact symmetric*
  reference, not one oriented template).
- Same mark family as the CAC mid-side `+` crosses, but here there are **no
  corner marks at all** and the arms are much longer.

## Detection approach
- Template matching **slides along the long arm** (busy bright terrain crosses
  the stem and forms false `+` junctions), incurably even at tight windows —
  MAP454's bottom mark slid 150–360 px in every template/window/preprocess
  combination tried.
- Solved with **line projection** (`detect_cross_junction`): after `blackhat:25`
  the thin cross lines are bright; the junction is the intersection of the
  dominant bright column (vertical line) and dominant bright row (horizontal
  line). Because each coordinate is the *whole line's* position it cannot slide.
- A **central-band guard** (`cross_band=0.15`) excludes the bright film **rebate
  edge** (a strong straight line near the window's outer margin) from the peak
  search; the junction sits at the window centre by construction.
- Windows proportional per-frame, `midside_window_half=400`.

## MAP451 (8-bit) — different regime, parked
Same camera scaled down, but each cross is a **dark `+` inside an over-exposed
bright box** on near-black terrain. Blackhat lights the box interior; the
`dark_cross_projection` method (dark-pixel-mask projection) instead located 3/4
marks. See `BLOCKERS.md` — n=1 frame + faint MR mark = not validatable.
