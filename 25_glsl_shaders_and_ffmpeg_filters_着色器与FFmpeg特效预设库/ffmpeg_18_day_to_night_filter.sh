#!/usr/bin/env bash
set -euo pipefail
# Transform Daylight Empty Scenery Footage into Cinematic Blue-Hour Moonlit Night
# Usage: ./ffmpeg_18_day_to_night_filter.sh <day_input.mp4> <night_output.mp4>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <day_input.mp4> <night_output.mp4>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -vf "eq=brightness=-0.16:contrast=1.18:saturation=0.58:gamma=0.78,\
colorbalance=rs=-0.22:gs=-0.06:bs=0.28:rm=-0.16:gm=-0.04:bm=0.22:rh=-0.08:gh=0.0:bh=0.14,\
vignette=PI/4.2" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
