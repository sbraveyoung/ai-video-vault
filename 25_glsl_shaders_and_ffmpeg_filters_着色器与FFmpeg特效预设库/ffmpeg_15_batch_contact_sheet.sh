#!/usr/bin/env bash
set -euo pipefail
# Generate a Clean NxM Thumbnail Contact Sheet PNG Spanning Full Video Duration
# Usage: ./ffmpeg_15_batch_contact_sheet.sh <input.mp4> <out_sheet.png> [cols=4] [rows=4]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <out_sheet.png> [cols=4] [rows=4]" >&2
  exit 1
fi
IN="$1"
OUT="$2"
COLS="${3:-4}"
ROWS="${4:-4}"
TOTAL=$((COLS * ROWS))
DUR=$("$FFPROBE" -v error -show_entries format=duration -of csv=p=0 "$IN")
RATE=$(python3 -c "print(f'{${TOTAL}/max(0.2, float(${DUR})):.6f}')")

"$FFMPEG" -y -hide_banner -i "$IN" \
  -vf "fps=${RATE},scale=480:-1:flags=lanczos,tile=${COLS}x${ROWS}:padding=8:margin=12:color=0x0b0f19" \
  -frames:v 1 "$OUT"
