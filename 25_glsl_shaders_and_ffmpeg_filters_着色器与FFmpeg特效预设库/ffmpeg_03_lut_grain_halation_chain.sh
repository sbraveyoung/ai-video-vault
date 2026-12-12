#!/usr/bin/env bash
set -euo pipefail
# Cinema 3D LUT + Highlight Red-Orange Halation Bloom + 35mm Grain Finishing Chain
# Usage: ./ffmpeg_03_lut_grain_halation_chain.sh <input.mp4> <lut.cube> <output.mp4> [grain=8]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <input.mp4> <lut.cube> <output.mp4> [grain_strength=8]" >&2
  exit 1
fi
IN="$1"
LUT="$2"
OUT="$3"
GRAIN="${4:-8}"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "[0:v]lut3d=file='${LUT}':interp=tetrahedral,split=2[base][hi];\
[hi]lutyuv=y='if(gt(val,205),val,0)',gblur=sigma=14,colorchannelmixer=rr=1.0:gg=0.28:bb=0.06[halo];\
[base][halo]blend=all_mode=screen:all_opacity=0.38,noise=alls=${GRAIN}:allf=t+u[v]" \
  -map "[v]" -map "0:a?" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
