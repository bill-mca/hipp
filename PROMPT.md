# Ralph Wiggum Loop Prompt

**Goal:** identify the fiducial marks in every frame of every image set in
`~/hap-frames/`, following `docs/fiducial-detection-guidelines.md`, then
report on the process and results.

**Method:** one work session per image set (or per camera family, where a
family has several small films), then a reporting session that rolls the phase
up. Each image-set session runs the full guidelines pipeline independently —
characterize, template, detect, iterate, verify, spot-check — and must leave
behind enough logged history for the report to reconstruct the iteration
narrative.

## Read before acting (every iteration)

1. `CLAUDE.md` — architecture, Docker conventions, GA metadata schema, tooling rules
2. `AGENTS.md` — coding-level hard rules and gotchas (including the GA download/egress rule)
3. `PROGRESS.md` — learnings and gotchas from previous iterations
4. `backlog.md` — find the **first** task marked `[ ]`, skipping `[x]` (done)
   and `[b]` (blocked on a human; see `BLOCKERS.md`)

---

## Do exactly one task per iteration

### Step 1 — Understand the task
- Read the task description carefully

### Step 2 — Implement
- Make the minimum changes required to complete the task
- Do not change code outside the scope of the current task

### Step 4 — Commit
Review `git status --short` first. Stage **only the files belonging to this task** —
never `git add -A`. If the tree contains unrelated changes you did not make, leave
them unstaged and note them in `PROGRESS.md`.
```bash
git add <only the files you changed for this task>
git commit -m "feat: <concise description of what was done>"
```

### Step 5 — Update tracking
- In `backlog.md`: change `[ ]` to `[x]` for this task only
- In `PROGRESS.md`: append one sentence — what you learned or encountered, prefixed with the task ID

---
## Ground rules (all sessions)

- **Originals are immutable.** Never modify anything under `~/hap-frames/`.
  Copy or hardlink frames into the project workspace; all processing happens
  there.
- **Follow the guidelines.** `docs/fiducial-detection-guidelines.md` is the
  process definition: Stage 1–6 in order, convergence checklist before
  declaring a set done.
- **Nothing transfers without re-validation.** Templates or thresholds seeded
  from another film (or from the low-res preview work) must be re-tuned and
  re-validated at full resolution on the new set.
- **Outputs** go in `workspace/hap_eval_<FILM>/` (untracked; large artifacts
  stay out of git):
  - `templates/` — final template chips (standard + high-res)
  - `fiducial_coordinates.csv` — per-frame subpixel coordinates + match
    scores for every mark position
  - `qc/` — metric tables and plots (score distributions, opposing
    distances, angles, principal points, detection-crop grids)
  - `iteration_log.md` — see logging requirement below
- **Commit to git** (small files only): configs, final templates,
  per-set summary metrics, `iteration_log.md` copies if useful, and updates
  to `backlog.md` / `progress.md`. Push to Gitea only.
- **Logging requirement (critical for Session 5):** every template iteration
  must be recorded in the set's `iteration_log.md` at the time it happens:
  what was changed (template / preprocessing / window / threshold — one
  change per iteration), and the resulting median + spread of match scores
  per mark position. Session 5 cannot reconstruct this after the fact.
- Update `progress.md` at session end: status per set, blockers, and the
  convergence checklist state.

---

## Completion check

After completing and committing the task, check `backlog.md`.

If **every** task is marked `[x]` or `[b]` (blocked tasks are recorded in
`BLOCKERS.md` and need a human), output this exact phrase and nothing else:

```
<promise>COMPLETE</promise>
```

Otherwise, exit normally.
