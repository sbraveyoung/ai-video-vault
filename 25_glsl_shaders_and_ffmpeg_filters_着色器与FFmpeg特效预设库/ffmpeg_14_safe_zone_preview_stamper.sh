#!/usr/bin/env bash
set -euo pipefail
# Stamp Non-Destructive Translucent Safe-Zone Guides for QC Review (Douyin 9:16 or WeChat/YouTube 16:9)
# Usage: ./ffmpeg_14_safe_zone_preview_stamper.sh <input.mp4> <out_qc.mp4> [mode=9x16|16x9]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <out_qc.mp4> [mode=9x16|16x9]" >&2
  exit 1
fi
IN="$1"
OUT="$2"
MODE="${3:-9x16}"

if [[ "$MODE" == "9x16" ]]; then
  VF="drawbox=x=0:y=0:w=iw:h=ih*0.12:color=red@0.26:t=fill,\
drawbox=x=0:y=ih*0.76:w=iw:h=ih*0.24:color=red@0.26:t=fill,\
drawbox=x=iw*0.84:y=ih*0.36:w=iw*0.16:h=ih*0.40:color=yellow@0.26:t=fill,\
drawbox=x=iw*0.06:y=ih*0.12:w=iw*0.78:h=ih*0.64:color=lime@0.85:t=3"
else
  VF="drawbox=x=iw*0.05:y=ih*0.05:w=iw*0.90:h=ih*0.90:color=cyan@0.75:t=3,\
drawbox=x=iw*0.10:y=ih*0.10:w=iw*0.80:h=ih*0.80:color=lime@0.85:t=2,\
drawbox=x=0:y=ih*0.84:w=iw:h=ih*0.16:color=red@0.22:t=fill"
fi

"$FFMPEG" -y -hide_banner -i "$IN" -vf "$VF" \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
