#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_37: Split-Screen Side-by-Side Before/After Comparator (左右分屏前后对比器)
# Description: Builds a crisp side-by-side split-screen A/B wipe comparator with
#              a clean 4px center divider rule. Works with either a single input
#              (left = original raw, right = cinema contrast/color grade demo) or
#              two explicit clips via COMPARE_INPUT=/path/after.mp4.
# Usage: ./ffpreset_37_split_screen_before_after_compare.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, COMPARE_INPUT, SPLIT_PCT (50), DIVIDER_PX (4), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
COMPARE_INPUT="${COMPARE_INPUT:-}"
SPLIT_PCT="${SPLIT_PCT:-50}"
DIVIDER_PX="${DIVIDER_PX:-4}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

IFS=, read -r RAW_W RAW_H < <("$FFPROBE" -v error -select_streams v:0 \
  -show_entries stream=width,height -of csv=p=0 "$IN" | head -n 1)
OUT_W=$(( (RAW_W / 2) * 2 ))
OUT_H=$(( (RAW_H / 2) * 2 ))
LEFT_W=$(( ((OUT_W * SPLIT_PCT / 100) / 2) * 2 ))
if (( LEFT_W < 4 )); then LEFT_W=4; fi
if (( LEFT_W > OUT_W - 4 )); then LEFT_W=$(( OUT_W - 4 )); fi
RIGHT_W=$(( OUT_W - LEFT_W ))

if [[ -n "$COMPARE_INPUT" ]]; then
  FILTER_COMPLEX="[0:v]scale=${OUT_W}:${OUT_H}:flags=lanczos,setsar=1,crop=${LEFT_W}:${OUT_H}:0:0[left];\
[1:v]scale=${OUT_W}:${OUT_H}:flags=lanczos,setsar=1,crop=${RIGHT_W}:${OUT_H}:${LEFT_W}:0[right];\
[left][right]hstack=inputs=2,\
drawbox=x=$((LEFT_W - DIVIDER_PX / 2)):y=0:w=${DIVIDER_PX}:h=${OUT_H}:color=white@0.92:t=fill,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

  "$FFMPEG" -y -hide_banner -i "$IN" -i "$COMPARE_INPUT" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "0:a?" -shortest \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 \
    -movflags +faststart "$OUT"
else
  # Single-clip demo mode: left half shows raw footage, right half shows filmic teal-amber grade
  FILTER_COMPLEX="[0:v]scale=${OUT_W}:${OUT_H}:flags=lanczos,setsar=1,split=2[raw_src][grade_src];\
[raw_src]crop=${LEFT_W}:${OUT_H}:0:0[left];\
[grade_src]eq=contrast=1.14:saturation=1.18:gamma=0.98,\
colorbalance=rs=-0.05:gs=0.01:bs=0.07:rh=0.07:gh=0.03:bh=-0.05,\
unsharp=5:5:0.45:3:3:0.0,\
crop=${RIGHT_W}:${OUT_H}:${LEFT_W}:0[right];\
[left][right]hstack=inputs=2,\
drawbox=x=$((LEFT_W - DIVIDER_PX / 2)):y=0:w=${DIVIDER_PX}:h=${OUT_H}:color=white@0.92:t=fill,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

  "$FFMPEG" -y -hide_banner -i "$IN" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "0:a?" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 \
    -movflags +faststart "$OUT"
fi
