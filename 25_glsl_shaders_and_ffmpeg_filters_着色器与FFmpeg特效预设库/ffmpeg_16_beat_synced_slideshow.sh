#!/usr/bin/env bash
set -euo pipefail
# Build a 1920x1080 30fps Beat-Synced Ken Burns Slideshow Locked to BPM
# Usage: ./ffmpeg_16_beat_synced_slideshow.sh <out.mp4> <bgm> <bpm=120> <beats=4> <img1> <img2> [...]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 6 ]]; then
  echo "Usage: $0 <out.mp4> <bgm_audio> <bpm> <beats_per_slide> <img1> <img2> [...]" >&2
  exit 1
fi
OUT="$1"; BGM="$2"; BPM="$3"; BEATS="$4"; shift 4
IMGS=("$@")
FRAMES=$(python3 -c "print(max(15, int(round(30.0 * (60.0 / float(${BPM})) * float(${BEATS})))))")

ARGS=()
for img in "${IMGS[@]}"; do ARGS+=(-loop 1 -i "$img"); done
ARGS+=(-i "$BGM")
AUD_IDX="${#IMGS[@]}"

FC=""
CONCAT=""
for i in "${!IMGS[@]}"; do
  FC+="[${i}:v]scale=2400:1350:force_original_aspect_ratio=increase,crop=2400:1350,"
  FC+="zoompan=z='min(zoom+0.0012,1.18)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${FRAMES}:s=1920x1080:fps=30,setsar=1[v${i}];"
  CONCAT+="[v${i}]"
done
FC+="${CONCAT}concat=n=${#IMGS[@]}:v=1:a=0[v]"

"$FFMPEG" -y -hide_banner "${ARGS[@]}" -filter_complex "$FC" \
  -map "[v]" -map "${AUD_IDX}:a" -shortest -c:v libx264 -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 256k -movflags +faststart "$OUT"
