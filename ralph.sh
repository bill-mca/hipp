#!/usr/bin/env bash
# ralph.sh — autonomous development loop for hipp
#
# Usage:
#   ./ralph.sh                     # run up to 50 iterations (default)
#   ./ralph.sh 100                 # run up to 100 iterations (positional arg)
#   MAX_ITER=100 ./ralph.sh        # same, via env var
#
# Ralph commits to the currently checked-out branch. Check out the branch
# you want Ralph's work to land on before invoking this script.
#
# Ralph reads PROMPT.md each iteration and feeds it to Claude Code in
# non-interactive (-p) mode. Each iteration picks one task from
# IMPLEMENTATION_PLAN.md, implements it, runs quality gates, commits,
# and exits. The loop continues until the completion promise is output
# or MAX_ITER is reached.
#
# Failure handling:
#   - A failed claude invocation (transient API error, rate limit) is logged
#     and the loop continues — it must not kill an unattended overnight run.
#   - An iteration that produces no new commit counts as a stall (the agent
#     spun without landing work). 3 consecutive stalls abort the loop.
#   - The completion promise is only honoured if IMPLEMENTATION_PLAN.md
#     actually has no `[ ]` tasks left.
#
# Prerequisites:
#   - Claude Code CLI installed and authenticated (`claude --version`)
#   - uv installed (`uv --version`)
#   - Docker available (`docker info`)
#   - Running on hectar (GPU + full Docker stack available)

set -euo pipefail

MAX_ITER="${1:-${MAX_ITER:-50}}"
PROMISE="SPURIOUS_COMPLETE"
ITER=0
STALLS=0
LOG_FILE="ralph-$(date +%Y%m%d-%H%M%S).log"

echo "=== Ralph starting: max ${MAX_ITER} iterations ===" | tee -a "$LOG_FILE"
echo "=== Log: ${LOG_FILE} ===" | tee -a "$LOG_FILE"
echo "" | tee -a "$LOG_FILE"

while [ "$ITER" -lt "$MAX_ITER" ]; do
    ITER=$((ITER + 1))
    TIMESTAMP=$(date +%H:%M:%S)
    echo "=== Iteration ${ITER}/${MAX_ITER} at ${TIMESTAMP} ===" | tee -a "$LOG_FILE"

    HEAD_BEFORE=$(git rev-parse HEAD)

    # Feed PROMPT.md to Claude in non-interactive mode; capture output.
    # A non-zero exit must not abort the loop (set -e), so catch it.
    CLAUDE_OK=true
    OUTPUT=$(claude -p --model claude-opus-4-8 "$(cat PROMPT.md)" 2>&1 | tee -a "$LOG_FILE") || CLAUDE_OK=false

    # Print the latest commit message
    COMMIT_MSG=$(git log -1 --pretty=format:"%s")
    echo "--- commit: ${COMMIT_MSG}" | tee -a "$LOG_FILE"

    # Completion promise: trust, but verify against the plan
    if echo "$OUTPUT" | grep -qF "<promise>${PROMISE}</promise>"; then
        if grep -qE '^\s*- \[ \]' IMPLEMENTATION_PLAN.md; then
            echo "--- promise emitted but unchecked tasks remain in plan; ignoring" | tee -a "$LOG_FILE"
        else
            echo "" | tee -a "$LOG_FILE"
            echo "=== COMPLETE after ${ITER} iteration(s) ===" | tee -a "$LOG_FILE"
            exit 0
        fi
    fi

    # Stall detection: failed invocation, or no new commit this iteration
    if [ "$CLAUDE_OK" = false ] || [ "$(git rev-parse HEAD)" = "$HEAD_BEFORE" ]; then
        STALLS=$((STALLS + 1))
        echo "--- stall ${STALLS}/3 (claude_ok=${CLAUDE_OK}, new_commit=$([ "$(git rev-parse HEAD)" != "$HEAD_BEFORE" ] && echo yes || echo no))" | tee -a "$LOG_FILE"
        if [ "$STALLS" -ge 3 ]; then
            echo "" | tee -a "$LOG_FILE"
            echo "=== ABORTING: 3 consecutive stalled iterations ===" | tee -a "$LOG_FILE"
            echo "=== Check ${LOG_FILE} and BLOCKERS.md ===" | tee -a "$LOG_FILE"
            exit 1
        fi
    else
        STALLS=0
    fi

    echo "" | tee -a "$LOG_FILE"
done

echo "=== Ralph reached max iterations (${MAX_ITER}) without completing ===" | tee -a "$LOG_FILE"
echo "=== Check IMPLEMENTATION_PLAN.md for remaining tasks ===" | tee -a "$LOG_FILE"
exit 1
