#!/usr/bin/env bash
set -euo pipefail
# 2-Panel Side-by-Side (2 inputs) or 4-Panel 2x2 Grid (4 inputs) at 1920x1080
# Usage: ./ffmpeg_04_split_screen_montage_2_4panel.sh <out.mp4> <c1> <c2> [c3 c4]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -ne 3 && $# -ne 5 ]]; then
  echo "Usage (2-panel): $0 <out.mp4> <clip1> <clip2>" >&2
  echo "Usage (4-panel): $0 <out.mp4> <clip1> <clip2> <clip3> <clip4>" >&2
  exit 1
fi
OUT="$1"

if [[ $# -eq 3 ]]; then
  "$FFMPEG" -y -hide_banner -i "$2" -i "$3" \
    -filter_complex "[0:v]scale=960:1080:force_original_aspect_ratio=increase,crop=960:1080,setsar=1[v0];\
[1:v]scale=960:1080:force_original_aspect_ratio=increase,crop=960:1080,setsar=1[v1];\
[v0][v1]hstack=inputs=2:shortest=1[v]" \
    -map "[v]" -map "0:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUT"
else
  "$FFMPEG" -y -hide_banner -i "$2" -i "$3" -i "$4" -i "$5" \
    -filter_complex "[0:v]scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1[v0];\
[1:v]scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1[v1];\
[2:v]scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1[v2];\
[3:v]scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1[v3];\
[v0][v1][v2][v3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0:shortest=1[v]" \
    -map "[v]" -map "0:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUT"
fi
