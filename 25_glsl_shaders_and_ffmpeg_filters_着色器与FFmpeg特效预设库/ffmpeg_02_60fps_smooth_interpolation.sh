#!/usr/bin/env bash
set -euo pipefail
# Smooth 60fps Optical-Flow Motion Interpolation (MCI + AOBMC)
# Usage: ./ffmpeg_02_60fps_smooth_interpolation.sh <input.mp4> <output_60fps.mp4>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output_60fps.mp4>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff" \
  -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p \
  -c:a copy -movflags +faststart "$OUT"
