#!/usr/bin/env bash
# Render the artwork for the paper props into blender/prints. Usage: ./prints.sh [id ...]
set -euo pipefail
cd "$(dirname "$0")"
B=${CHROME:-$(ls -d ~/.cache/puppeteer/chrome-headless-shell/*/*/chrome-headless-shell | tail -1)}
IDS=${*:-"p1-print p1-card p2-planner p2-receipt p2-menu p2-sheet p2-note-pizza p2-note-leftovers p2-note-cereal p2-note-tired p2-note-toast p2-note-eggs p3-receipt p3-photo p3-tape c2-card-tomato c2-card-potato c2-label c2-stamp c3-card c3-label c5-box-front c5-box-side c5-tag c5-card"}
for id in $IDS; do npx remotion still src/Prints.jsx "$id" "blender/prints/$id.png" --browser-executable="$B" --log=error; done
