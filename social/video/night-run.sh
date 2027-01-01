#!/usr/bin/env bash
# The night run (social/video/ROUTINE.md, Stage 2): one fresh headless Claude Code session per
# film, one after another, each with a time limit. Run it on the Mac from anywhere in the repo.
#   social/video/night-run.sh [--dry-run] [--file <concept file>]
# Settings (environment): RENDER_MODEL (default opus), FILM_MINUTES (default 170),
# PERMISSION_MODE (default auto). Nothing here skips permission checks.
set -uo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
DRY=0; FILE_ARGS=()
while [ $# -gt 0 ]; do case "$1" in --dry-run) DRY=1;; --file) FILE_ARGS=(--file "$2"); shift;; esac; shift; done
MODEL=${RENDER_MODEL:-opus}; LIMIT=$(( ${FILM_MINUTES:-170} * 60 )); MODE=${PERMISSION_MODE:-auto}
DATE=$(TZ=America/Los_Angeles date +%F)
MISSING=""
for tool in claude node git caffeinate; do command -v "$tool" >/dev/null 2>&1 || MISSING="$MISSING $tool"; done
[ -x "${BLENDER_PY:-$HOME/.venvs/blender/bin/python}" ] || MISSING="$MISSING blender-python"
if [ -n "$MISSING" ]; then
  echo "preflight: not found on this machine:$MISSING"
  [ "$DRY" = 1 ] || { echo "stopping before any film starts"; exit 1; }
fi
PICK=$(node social/video/pick-cards.js ${FILE_ARGS[@]+"${FILE_ARGS[@]}"}) || { echo "$PICK"; exit 1; }
CARD_FILE=$(node -e 'console.log(JSON.parse(process.argv[1]).file)' "$PICK")
IDS=$(node social/video/pick-cards.js ${FILE_ARGS[@]+"${FILE_ARGS[@]}"} --ids)
mkdir -p social/video/out/night
echo "night run $DATE: cards $IDS from $CARD_FILE, model $MODEL, ${FILM_MINUTES:-170} min a film"

for ID in $IDS; do
  LOG="social/video/out/night/$DATE-$ID.json"
  PROMPT="You are building one photoreal short tonight, unattended. Travis is asleep: do not ask anything.
Pull the add-food-photography branch. Read social/video/BLENDER-BRIEF.md, social/video/OVERNIGHT-RUN.md
(the loop, the stop rule, the time budget and the machine notes apply; ignore its three old cards) and the
photoreal section of social/video/README.md. Then build exactly one film: card $ID in $CARD_FILE.
Finish it completely: picture, type, sound in code, two blind reviews, fixes. You have about $(( LIMIT / 60 - 15 )) minutes.
Then: put the MP4 in assets/social/animated/, add the film's entry to social/video/COVERAGE.json, write
social/video/night/$DATE-$ID.md (what finished, settings and frame time, decisions Travis might have made
differently, what you did not check), commit and push to add-food-photography. Do not write to Buffer or Slack.
If the film cannot be finished, write the note saying why, commit and push it, and stop."
  if [ "$DRY" = 1 ]; then echo "--- would run $ID: caffeinate -i claude -p <prompt> --model $MODEL --permission-mode $MODE --output-format json > $LOG"; continue; fi
  echo "--- $ID started $(date +%H:%M)"
  caffeinate -i claude -p "$PROMPT" --model "$MODEL" --permission-mode "$MODE" --output-format json > "$LOG" 2>&1 &
  PID=$!; START=$(date +%s)
  while kill -0 "$PID" 2>/dev/null; do
    if [ $(( $(date +%s) - START )) -gt "$LIMIT" ]; then
      echo "--- $ID hit the time limit, stopping it"; pkill -TERM -P "$PID" 2>/dev/null; kill -TERM "$PID" 2>/dev/null; sleep 20; kill -KILL "$PID" 2>/dev/null; break
    fi
    sleep 30
  done
  wait "$PID" 2>/dev/null; echo "--- $ID ended $(date +%H:%M), exit $?"
  git pull --ff-only origin add-food-photography >/dev/null 2>&1 || true
done
echo "night run done. Film notes are in social/video/night/, logs in social/video/out/night/"
