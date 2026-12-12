#!/usr/bin/env bash
set -euo pipefail
# Hard-Burn Styled .ass Subtitles with macOS System/Custom Font Directory Support
# Usage: ./ffmpeg_17_ass_subtitle_burn_in.sh <input.mp4> <subtitles.ass> <output.mp4> [fonts_dir]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <input.mp4> <subtitles.ass> <output.mp4> [fonts_dir=/System/Library/Fonts]" >&2
  exit 1
fi
IN="$1"
ASS="$2"
OUT="$3"
FDIR="${4:-/System/Library/Fonts}"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -vf "ass=filename='${ASS}':fontsdir='${FDIR}'" \
  -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
