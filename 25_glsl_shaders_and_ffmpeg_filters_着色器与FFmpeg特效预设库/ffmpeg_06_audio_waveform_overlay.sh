#!/usr/bin/env bash
set -euo pipefail
# Composite Real-Time Audio Waveform Strip at Bottom of Video
# Usage: ./ffmpeg_06_audio_waveform_overlay.sh <video.mp4> <audio.wav|mp4> <out.mp4> [color=0x38bdf8]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <video.mp4> <audio_source> <out.mp4> [hex_color=0x38bdf8]" >&2
  exit 1
fi
VID="$1"
AUD="$2"
OUT="$3"
COL="${4:-0x38bdf8}"

"$FFMPEG" -y -hide_banner -i "$VID" -i "$AUD" \
  -filter_complex "[1:a]showwaves=s=1600x180:mode=cline:rate=30:colors=${COL}|0xf59e0b:scale=sqrt,format=rgba[wave];\
[0:v][wave]overlay=(W-w)/2:H-h-48:shortest=1[v]" \
  -map "[v]" -map "1:a" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart "$OUT"
