#!/usr/bin/env bash
set -euo pipefail
# Three-Segment Speed Ramp: Fast Intro (2.0x) -> Optical-Flow Slow-Mo Middle -> Fast Outro (2.0x)
# Usage: ./ffmpeg_10_speed_ramp_slowmo.sh <in.mp4> <out.mp4> [slow_start=2.0] [slow_end=4.0] [slow_speed=0.35]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4> [slow_start_sec=2.0] [slow_end_sec=4.0] [slow_speed=0.35]" >&2
  exit 1
fi
IN="$1"
OUT="$2"
S1="${3:-2.0}"
S2="${4:-4.0}"
SPD="${5:-0.35}"
PTS_SLOW=$(python3 -c "print(f'{1.0/float(${SPD}):.4f}')")

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "[0:v]trim=start=0:end=${S1},setpts=0.5*(PTS-STARTPTS)[v1];\
[0:v]trim=start=${S1}:end=${S2},setpts=${PTS_SLOW}*(PTS-STARTPTS),minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc[v2];\
[0:v]trim=start=${S2},setpts=0.5*(PTS-STARTPTS)[v3];\
[v1][v2][v3]concat=n=3:v=1:a=0,fps=60[v]" \
  -map "[v]" -an -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$OUT"
