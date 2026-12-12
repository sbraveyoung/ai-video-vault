#!/usr/bin/env bash
set -euo pipefail
# Create a Seamless Looping Clip by Crossfading Tail into Head
# Usage: ./ffmpeg_11_seamless_crossfade_loop.sh <input.mp4> <out_loop.mp4> [overlap_sec=1.0]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <out_loop.mp4> [overlap_sec=1.0]" >&2
  exit 1
fi
IN="$1"
OUT="$2"
OV="${3:-1.0}"
DUR=$("$FFPROBE" -v error -show_entries format=duration -of csv=p=0 "$IN")
MID_DUR=$(python3 -c "print(f'{max(0.5, float(${DUR}) - float(${OV})*2.0):.3f}')")
TAIL_START=$(python3 -c "print(f'{max(0.0, float(${DUR}) - float(${OV})):.3f}')")

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "[0:v]trim=start=${OV}:duration=${MID_DUR},setpts=PTS-STARTPTS[mid];\
[0:v]trim=start=0:duration=${OV},setpts=PTS-STARTPTS[head];\
[0:v]trim=start=${TAIL_START}:duration=${OV},setpts=PTS-STARTPTS[tail];\
[tail][head]xfade=transition=fade:duration=${OV}:offset=0[seam];\
[mid][seam]concat=n=2:v=1:a=0[v]" \
  -map "[v]" -an -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$OUT"
