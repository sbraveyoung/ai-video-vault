#!/usr/bin/env bash
set -euo pipefail
# Convert VP9 Alpha WebM (from HTML5 Canvas Studios) to NLE-Ready Apple ProRes 4444 with Alpha
# Usage: ./ffmpeg_13_alpha_webm_to_prores4444.sh <input_alpha.webm> <output_prores4444.mov>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input_alpha.webm> <output_prores4444.mov>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

"$FFMPEG" -y -hide_banner -c:v libvpx-vp9 -i "$IN" \
  -c:v prores_ks -profile:v 4 -vendor apl0 -bits_per_mb 8000 \
  -pix_fmt yuva444p10le -alpha_bits 16 -c:a pcm_s16le "$OUT"
