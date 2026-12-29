#!/usr/bin/env bash
# Build one short: render the picture, synthesise its sound, mix to -14 LUFS, pull review frames.
#   ./build.sh <CompositionId> <audio script> <out name> "<frame numbers for review>"
set -euo pipefail
cd "$(dirname "$0")"
COMP=$1; SOUND=$2; NAME=$3; FRAMES=${4:-"0 100 200 300 380"}
B=${CHROME:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
mkdir -p out/$NAME
npx remotion render src/index.jsx "$COMP" out/$NAME/silent.mp4 --browser-executable="$B" --concurrency=4 --crf=18 --log=error
(cd audio && python3 "$SOUND" ../out/$NAME/sound.wav)
I=$(ffmpeg -hide_banner -nostats -i out/$NAME/sound.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/^ +I:/{print $2}' | tail -1)
GAIN=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -loglevel error -y -i out/$NAME/silent.mp4 -i out/$NAME/sound.wav -map 0:v -map 1:a -c:v copy \
  -af "volume=${GAIN}dB,alimiter=limit=0.84:level=false" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out/$NAME/$NAME.mp4
ffmpeg -hide_banner -nostats -i out/$NAME/$NAME.mp4 -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "^ +I:|Peak:" | tr -s ' ' | tr '\n' ' '; echo
for fr in $FRAMES; do ffmpeg -loglevel error -y -i out/$NAME/silent.mp4 -vf "select=eq(n\,$fr)" -vframes 1 out/$NAME/f$(printf %03d $fr).png; done
ffmpeg -loglevel error -y -i out/$NAME/sound.wav -lavfi "showspectrumpic=s=1300x360:legend=0:scale=log:fscale=log" out/$NAME/spectrum.png
ls -la out/$NAME/$NAME.mp4 | awk '{print $5, $9}'
