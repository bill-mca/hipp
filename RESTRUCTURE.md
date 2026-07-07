# Restructuring this repository

*Written 2026-07-07 by Claude, after a structural review of the repo. This is a
findings-and-recommendations document — nothing has been moved yet.*

## Summary

This repository started as a fork of [friedrichknuth/hipp](https://github.com/friedrichknuth/hipp)
with a "minimal edits to upstream" policy. That policy succeeded so completely
that **zero lines of upstream code have been changed** (`git diff
origin/master...HEAD -- hipp/` is empty). Instead, an entire research project
has accreted *around* the untouched library: a script pile, a growing dataset
of solved cameras, a web application, and agent-loop automation, all sharing
one root directory and one branch namespace.

The recommendation is to stop treating this as a fork and split it into
purpose-built repositories, with `hipp` demoted to an ordinary pinned
dependency.

## Findings

The repo is currently doing six jobs at once:

| Concern | Where it lives | State |
|---|---|---|
| Upstream `hipp` library | `hipp/`, `examples/`, `test/`, `setup.py`, `environment.yml` | byte-identical to upstream master; conda-based install |
| Our code (agentic HAP pipeline) | `scripts/` (~1,500 lines, imports `hipp`) | flat script pile; no package structure, no tests |
| Deliverable data (per-camera recipes) | `workspace/hap_eval_*/` — configs, templates, coordinates, characterization notes | mixed in with scratch output |
| Scratch / QC artifacts | the same `workspace/` directories | 300 tracked files, ~40 MB of regenerable PNG/TIF binaries in git history; `.gitignore` has grown six special-case rules to hold the line |
| Fiducial Studio web app | `fidstudio/` — ~17 GB on disk (node_modules, caches, image workspace) | gitignored on this branch but *tracked on sibling branches* (`fiducial-studio`, `claude/fiducial-web-studio`) of the same repo |
| Agent-loop automation ("Ralph") | `ralph.sh`, `PROMPT.md`, `backlog.md`, `progress.md`, `BLOCKERS.md`, stray logs at root | root clutter |

Specific problems this causes:

1. **The fork identity buys nothing.** The one thing a fork is for — carrying
   patches against upstream — is unused. Meanwhile it costs us: upstream's
   conda/setup.py packaging dictates our environment, upstream's directory
   layout dictates where our code can't go, and every `git log` / branch
   listing interleaves two unrelated projects.
2. **Deliverables and scratch are conflated in `workspace/`.** Per-camera
   templates and configs are expensive to regenerate (hours of agent iteration
   per camera) and are therefore a genuine publishable artifact. QC overlays,
   closeups, and detection grids are cheap to regenerate from those artifacts.
   Today both live in the same `hap_eval_*` directories, which is why 40 MB of
   throwaway binaries are in git history and the gitignore needs per-subdirectory
   exceptions.
3. **Template duplication.** Root-level `fiducial_templates/` (CAC80, CAC81,
   CAC88, SO345) duplicates `workspace/hap_eval_*/templates/`. Two homes for
   the same artifact means one will silently go stale.
4. **`fidstudio/` is a landmine.** A 17 GB directory that is ignored on this
   branch but tracked on others, sitting inside another project's working
   tree, is one gitignore edit away from disaster. It shares no code with
   `hipp/` and already has its own frontend/backend/workspace split — it is a
   separate application in every sense except its git address.
5. **No package, no entry points.** `scripts/hap_fiducials.py` (544 lines) and
   friends are the real product but are unimportable, untested, and
   undiscoverable. One-off builders (`build_svy1358.py`, `build_svy306.py`,
   `qc_svy1358.py`) sit beside general tools with nothing marking which is
   which.

## Recommendations

### 1. New repository: `hap-geometry` (name negotiable), on Gitea

The agentic HAP toolkit becomes its own uv-managed project with `hipp` as a
pinned dependency rather than a host:

```
hap-geometry/
  pyproject.toml            # uv-managed; hipp pinned as git dependency
  src/hap/                  # scripts/ promoted to a real package
    fiducials.py            #   from scripts/hap_fiducials.py
    qc.py                   #   from scripts/hap_qc.py
    qc_visual.py            #   from scripts/hap_qc_visual.py
  cohorts/                  # THE deliverable: one dir per solved camera
    CAC80/
      config.json           #   detection parameters
      templates/*.tif       #   the expensive-to-regenerate part
      fiducial_coordinates.csv
      characterization.md   #   camera notes and quirks
      iteration_log.md      #   how it was solved — worked example for agents
    CAC81/ ...              #   (~24 cohorts currently in workspace/hap_eval_*)
  docs/                     # fiducial-detection-guidelines.md + phase reports
  ops/                      # ralph.sh, PROMPT.md, backlog.md, progress.md
  workspace/                # gitignored wholesale — all QC/scratch output
```

Key principles baked into this layout:

- **Recipe vs. scratch.** A *recipe* is everything an agent or human needs to
  process new frames from a camera with zero re-solving: config, templates,
  calibrated coordinates, characterization notes, and the iteration log (which
  doubles as a worked example when an agent faces a new camera). Recipes are
  small, mostly text, expensive to produce → tracked and published. Everything
  else (overlays, closeups, detection grids, worst-frame crops) is cheap to
  regenerate from recipe + frames → one gitignore rule, never tracked.
- **Repo identity.** This is not a hipp fork; it is an agentic toolkit:
  tools (`src/hap/`), solved cameras (`cohorts/` — data *and* worked
  examples), and the playbook (`docs/`). The README pitch: *point an agent at
  a new image set; it uses these tools and prior solutions to characterize the
  camera.*
- **Fresh history.** Starting clean drops the ~40 MB of dead binaries (and the
  interleaved upstream history) rather than carrying them forever. The current
  repo remains as the archive; `progress.md` already chronicles the sessions.
- **One home for templates.** Root `fiducial_templates/` is absorbed into
  `cohorts/`; the duplicate dies.
- **One-off scripts** (`build_svy*.py`, `qc_svy1358.py`) either move into the
  relevant cohort directory as provenance or into an `attic/`; they are not
  part of the package API.

### 2. `fidstudio` gets its own repository

Not optional in my view. It is an independent web application; extract the
`fiducial-studio` / `claude/fiducial-web-studio` branches into their own repo
(preserving history via `git subtree split` or a filtered clone if worth it),
and remove the 17 GB directory from this working tree. Note the existing
publish split: the public `fiducial-studio` branch goes to GitHub + Gitea,
while `agentic` (with `image_urls.txt` and the runbook) stays Gitea-only —
carry that constraint into the new repo's remote setup.

### 3. This repo shrinks back to being a fork

After extraction, `bill-mca/hipp` holds only upstream code plus, if ever
needed, small PR-able patches against it. Today there are none. If `hipp`
itself never needs changes, the fork can eventually be archived and the
dependency pointed straight at upstream.

## Cheaper alternative (if the split feels heavy)

Stay in one repo but formally abandon the fork identity:

- promote `scripts/` → `src/hap/` with a `pyproject.toml` alongside upstream's
  `setup.py`;
- adopt the `cohorts/` recipe/scratch split and collapse the gitignore
  special cases;
- move Ralph files into `ops/`;
- **still extract `fidstudio`** — that piece is not optional either way.

This works, but keeps the dead binaries in history and upstream-merge friction
forever. The full split is recommended.

## Suggested execution order

1. Extract `fidstudio` to its own repo; delete the directory and its branches
   here. (Biggest risk removed first.)
2. Create `hap-geometry` on Gitea; move `src/hap/`, `docs/`, `ops/`, and
   migrate `workspace/hap_eval_*` → `cohorts/` (recipes only).
3. Point `hap-geometry` at `hipp` as a dependency; verify the pipeline runs
   end-to-end on one known cohort.
4. Retire root `fiducial_templates/` after confirming `cohorts/` supersedes it.
5. Leave this repo as archive/fork; update its README to point at the new
   repos.

## Execution note (2026-07-07)

Executed locally (nothing pushed — pending review):

1. `fidstudio` extracted to `~/repos/fiducial-studio` via `git filter-repo`
   (paths `fidstudio/`, `scripts/`, `image_urls.txt`,
   `hipp-new-imageset-runbook.md`). Branches: `main` (from
   `fiducial-studio`, public-safe) and `agentic` (main + private inputs,
   Gitea-only). The 17 GB of runtime data (cache, workspace, node_modules)
   was moved into the new checkout (gitignored); the directory here is gone.
2. `hap-geometry` created at `~/repos/hap-geometry` with fresh history:
   `src/hap/` package + console scripts, 24 cohorts migrated (recipes only,
   QC PNGs left behind), docs, ops. Config paths rewritten to the new layout.
3. Verified end-to-end: `uv pip install -e .` then
   `hap-fiducials` → `hap-qc` → `hap-qc-visual` on CAC80 (3 frames).
4. Root `fiducial_templates/` retired — TIFs byte-identical in cohorts,
   manifests copied over.
5. This branch is now the archive. Old `fiducial-studio` /
   `claude/fiducial-web-studio` / `agentic` branches left in place here
   until the new repos are reviewed and pushed.

**Update (2026-07-07, later):** `hap-geometry` renamed to `agentic-hipp` and
published at https://github.com/bill-mca/agentic-hipp (local checkout
`~/repos/agentic-hipp`).
