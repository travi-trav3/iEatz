#!/usr/bin/env bash
# Final render in chunks of about 40 frames, resumable: ./render.sh <script.py> <out folder> <width> <samples> <range> [range ...]
# Finished frames are skipped. If a chunk runs at more than double the pace of the first, the Mac rests for 4 minutes.
set -uo pipefail
cd "$(dirname "$0")"
PY=${BLENDER_PY:-$HOME/.venvs/blender/bin/python}
S=$1; OUT=$2; W=$3; N=$4; shift 4
first=""
for r in "$@"; do
  for try in 1 2 3; do
    log=$(caffeinate -i -s "$PY" "$S" "$OUT" --frames "$r" --w "$W" --samples "$N" 2>&1 | tee -a "$OUT.log" | grep -E '^FRAME|Error')
    n=$(echo "$log" | grep -c '^FRAME'); med=$(echo "$log" | awk '/^FRAME/{gsub("s","",$3);print $3}' | sort -n | awk '{a[NR]=$1}END{print NR?a[int((NR+1)/2)]:0}')
    missing=$("$PY" - "$OUT" "$r" <<'P'
import os,sys
o,r=sys.argv[1:]; m=0
for p in r.split(','):
    a=[int(v) for v in p.split(':')]
    m+=sum(not os.path.exists(f'{o}/{f:04d}.png') for f in (range(*a) if len(a)>1 else a))
print(m)
P
)
    echo "$(date +%H:%M:%S) chunk $r: $n rendered, median ${med}s, $missing missing"
    [ "$missing" = 0 ] && break
  done
  [ "$n" -gt 5 ] && [ -z "$first" ] && first=$med
  if [ -n "$first" ] && [ "$(awk "BEGIN{print ($med > 2*$first)}")" = 1 ]; then echo "resting"; sleep 240; fi
done
