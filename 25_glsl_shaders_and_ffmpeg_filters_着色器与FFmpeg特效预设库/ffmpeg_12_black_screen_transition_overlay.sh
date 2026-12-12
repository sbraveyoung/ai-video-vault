#!/usr/bin/env bash
set -euo pipefail
# Overlay Black-Background Light Leaks / Sparks / Transitions via Screen Blend Mode
# Usage: ./ffmpeg_12_black_screen_transition_overlay.sh <base.mp4> <fx_black_bg.mp4> <out.mp4> [opacity=0.95]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <base.mp4> <black_bg_fx.mp4> <out.mp4> [opacity=0.95]" >&2
  exit 1
fi
BASE="$1"
FX="$2"
OUT="$3"
OP="${4:-0.95}"

"$FFMPEG" -y -hide_banner -i "$BASE" -i "$FX" \
  -filter_complex "[1:v][0:v]scale2ref=flags=lanczos[fx][base];\
[base][fx]blend=all_mode=screen:all_opacity=${OP}:shortest=1[v]" \
  -map "[v]" -map "0:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
