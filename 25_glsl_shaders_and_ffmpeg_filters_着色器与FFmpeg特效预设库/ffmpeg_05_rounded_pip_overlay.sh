#!/usr/bin/env bash
set -euo pipefail
# Rounded-Corner Picture-in-Picture Overlay (bottom-right with 40px margin)
# Usage: ./ffmpeg_05_rounded_pip_overlay.sh <main.mp4> <pip.mp4> <out.mp4> [pip_w=480] [radius=28]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <main.mp4> <pip.mp4> <out.mp4> [pip_width=480] [corner_radius=28]" >&2
  exit 1
fi
MAIN="$1"
PIP="$2"
OUT="$3"
PW="${4:-480}"
R="${5:-28}"

"$FFMPEG" -y -hide_banner -i "$MAIN" -i "$PIP" \
  -filter_complex "[1:v]scale=${PW}:-2,format=rgba,geq=lum='p(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='if(gt(abs(W/2-X),W/2-${R})*gt(abs(H/2-Y),H/2-${R}),if(lte(hypot(${R}-(W/2-abs(W/2-X)),${R}-(H/2-abs(H/2-Y))),${R}),255,0),255)'[pip];\
[0:v][pip]overlay=W-w-40:H-h-40:shortest=1[v]" \
  -map "[v]" -map "0:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
