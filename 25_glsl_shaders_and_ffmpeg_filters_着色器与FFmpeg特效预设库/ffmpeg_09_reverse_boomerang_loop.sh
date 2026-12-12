#!/usr/bin/env bash
set -euo pipefail
# Forward + Reverse Seamless Boomerang Loop Maker
# Usage: ./ffmpeg_09_reverse_boomerang_loop.sh <input.mp4> <out.mp4> [loop_count=2]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <out_boomerang.mp4> [repeats=2]" >&2
  exit 1
fi
IN="$1"
OUT="$2"
REPS="${3:-2}"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "[0:v]split=2[fwd][rev0];[rev0]reverse[rev];[fwd][rev]concat=n=2:v=1:a=0,loop=loop=$((REPS-1)):size=32767:start=0[v]" \
  -map "[v]" -an -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$OUT"
