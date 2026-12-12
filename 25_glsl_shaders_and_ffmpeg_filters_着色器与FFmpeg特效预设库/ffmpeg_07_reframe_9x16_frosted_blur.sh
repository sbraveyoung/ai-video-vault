#!/usr/bin/env bash
set -euo pipefail
# Convert 16:9 Landscape Video to 1080x1920 (9:16) with Frosted Blurred Background
# Usage: ./ffmpeg_07_reframe_9x16_frosted_blur.sh <input_16x9.mp4> <output_9x16.mp4>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input_landscape.mp4> <output_9x16.mp4>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "[0:v]split=2[bg][fg];\
[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=32,eq=brightness=-0.08:saturation=0.88[bgb];\
[fg]scale=1080:-2:flags=lanczos[fgs];\
[bgb][fgs]overlay=(W-w)/2:(H-h)/2,setsar=1[v]" \
  -map "[v]" -map "0:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
