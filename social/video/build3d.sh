#!/usr/bin/env bash
# Finish one Blender film on the Mac: frames to JPEG, type over picture, sound, mix to -14 LUFS, review frames.
#   ./build3d.sh <Composition> <sound script> <film id> <out name> "<review frames>" "<cue frames>"
# Expects the Blender frames in out/<film id>_frames. Uses the ffmpeg that ships with Remotion.
set -euo pipefail
cd "$(dirname "$0")"
COMP=$1; SOUND=$2; FILM=$3; NAME=$4; FRAMES=${5:-"0"}; CUES=${6:-""}
B=${CHROME:-$(ls -d ~/.cache/puppeteer/chrome-headless-shell/*/*/chrome-headless-shell | tail -1)}
PY=${BLENDER_PY:-$HOME/.venvs/blender/bin/python}
mkdir -p "out/$NAME" "public/frames/$FILM"
for p in out/${FILM}_frames/[0-9]*.png; do
  j="public/frames/$FILM/$(basename "${p%.png}").jpg"
  [ "$j" -nt "$p" ] || sips -s format jpeg -s formatOptions 95 "$p" --out "$j" >/dev/null
done
npx remotion render src/index.jsx "$COMP" "out/$NAME/silent.mp4" --browser-executable="$B" --concurrency=4 --crf=17 --pixel-format=yuv420p --color-space=bt709 --log=error
(cd audio && "$PY" "$SOUND" "../out/$NAME/raw.wav")
"$PY" audio/master.py "out/$NAME/raw.wav" "out/$NAME/sound.wav" "out/$NAME/spectrum.png" 24 "$CUES"
npx remotion ffmpeg -loglevel error -y -i "out/$NAME/silent.mp4" -i "out/$NAME/sound.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart "out/$NAME/$NAME.mp4"
npx remotion ffmpeg -hide_banner -nostats -i "out/$NAME/$NAME.mp4" -af loudnorm=print_format=json -f null - 2>&1 | grep -E '"input_(i|tp)"|Duration|Video: h264' || true
rm -f out/$NAME/f*.png
for fr in $FRAMES; do npx remotion ffmpeg -loglevel error -y -ss "$(python3 -c "print(($fr+0.5)/24)")" -i "out/$NAME/$NAME.mp4" -frames:v 1 "out/$NAME/f$(printf %03d "$fr").png" & done; wait
ls -la "out/$NAME/$NAME.mp4" | awk '{print $5, $9}'
