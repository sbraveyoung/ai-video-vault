#!/usr/bin/env bash
set -euo pipefail
# High-Precision 4K UHD (3840x2160) Lanczos Upscale with Subtle Unsharp & Micro-Grain Anti-Banding
# Usage: ./ffmpeg_20_4k_lanczos_upscale.sh <input.mp4> <output_4k.mp4>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output_4k.mp4>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -vf "scale=3840:2160:flags=lanczos+accurate_rnd+full_chroma_int:force_original_aspect_ratio=decrease,\
pad=3840:2160:(ow-iw)/2:(oh-ih)/2,unsharp=5:5:0.45:3:3:0.15,noise=alls=2:allf=t" \
  -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a copy -movflags +faststart "$OUT"
