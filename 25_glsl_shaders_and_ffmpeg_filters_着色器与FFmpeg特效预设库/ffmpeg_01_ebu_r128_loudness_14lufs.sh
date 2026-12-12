#!/usr/bin/env bash
set -euo pipefail
# EBU R128 Two-Pass Loudness Normalization (-14 LUFS / -1.0 dBTP / LRA 11)
# Usage: ./ffmpeg_01_ebu_r128_loudness_14lufs.sh <input> <output>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input_media> <output_media>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

JSON=$("$FFMPEG" -hide_banner -i "$IN" \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json" \
  -f null - 2>&1 | awk '/\{/,/\}/')

eval "$(python3 -c '
import json, sys
d = json.loads(sys.stdin.read())
for k, v in [("MI","input_i"),("MTP","input_tp"),("MLRA","input_lra"),("MTH","input_thresh"),("OFF","target_offset")]:
    print(f"{k}={d[v]}")
' <<< "$JSON")"

"$FFMPEG" -y -hide_banner -i "$IN" -c:v copy \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11:measured_I=${MI}:measured_TP=${MTP}:measured_LRA=${MLRA}:measured_thresh=${MTH}:offset=${OFF}:linear=true:print_format=summary" \
  -ar 48000 -c:a aac -b:a 256k -movflags +faststart "$OUT"
