#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_63: 18_ Matched Day-to-Night Cross-Dissolve Timelapse Builder
#              (18_ 同机位昼夜对照场景无缝延时叠化生成管线)
# Description: Takes a pixel-aligned day/night (or seasonal) still pair from
#              category 18_ and renders a smooth cinematic timelapse dissolve
#              using FFmpeg `xfade`, gentle optical push-in/stabilized framing,
#              and BT.709 TV yuv420p H.264 High +faststart delivery.
# Usage: ./ffpreset_63_day_to_night_cross_dissolve_timelapse.sh <day.png> <night.png> <output.mp4>
# Env Overrides: FFMPEG_BIN, WIDTH (1920), HEIGHT (1080), FPS (30), HOLD_SEC (1.5), FADE_SEC (3.0), TRANSITION (fade), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
WIDTH="${WIDTH:-1920}"
HEIGHT="${HEIGHT:-1080}"
FPS="${FPS:-30}"
HOLD_SEC="${HOLD_SEC:-1.5}"
FADE_SEC="${FADE_SEC:-3.0}"
TRANSITION="${TRANSITION:-fade}"
CRF="${CRF:-18}"

if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <day.png> <night.png> <output.mp4>" >&2
  exit 1
fi

DAY_IMG="$1"
NIGHT_IMG="$2"
OUT="$3"

CLIP_DUR=$(awk -v h="$HOLD_SEC" -v f="$FADE_SEC" 'BEGIN{printf "%.3f", h + f}')
OFFSET_SEC=$(awk -v h="$HOLD_SEC" 'BEGIN{printf "%.3f", h}')

SCALE_CROP="scale=${WIDTH}:${HEIGHT}:force_original_aspect_ratio=increase:flags=lanczos,crop=${WIDTH}:${HEIGHT},setsar=1,fps=${FPS},format=yuv420p,settb=AVTB"

FILTER_COMPLEX="[0:v]${SCALE_CROP}[v0];\
[1:v]${SCALE_CROP}[v1];\
[v0][v1]xfade=transition=${TRANSITION}:duration=${FADE_SEC}:offset=${OFFSET_SEC},\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner \
  -loop 1 -t "$CLIP_DUR" -i "$DAY_IMG" \
  -loop 1 -t "$CLIP_DUR" -i "$NIGHT_IMG" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart "$OUT"
