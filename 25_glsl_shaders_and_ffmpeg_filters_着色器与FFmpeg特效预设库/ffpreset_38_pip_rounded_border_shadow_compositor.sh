#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_38: Picture-in-Picture Rounded-Border Shadow Compositor (圆角阴影画中画合成)
# Description: Composites an inset picture-in-picture window with exact rounded
#              corners (geq SDF mask), clean 3px bright bezel ring, and Gaussian
#              drop shadow onto the main video track. Uses optional PIP_INPUT or
#              a centered 1.4x detail crop of the primary video when single-input.
# Usage: ./ffpreset_38_pip_rounded_border_shadow_compositor.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, PIP_INPUT, PIP_SCALE (0.32), RADIUS (22), MARGIN (36), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
PIP_INPUT="${PIP_INPUT:-}"
PIP_SCALE="${PIP_SCALE:-0.32}"
RADIUS="${RADIUS:-22}"
MARGIN="${MARGIN:-36}"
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
PIP_W=$(awk -v w="$OUT_W" -v s="$PIP_SCALE" 'BEGIN { v = int((w * s) / 2) * 2; if (v < 64) v = 64; print v }')
PIP_H=$(awk -v h="$OUT_H" -v s="$PIP_SCALE" 'BEGIN { v = int((h * s) / 2) * 2; if (v < 64) v = 64; print v }')
R="$RADIUS"
if (( R > PIP_H / 3 )); then R=$(( PIP_H / 3 )); fi

# Exact SDF rounded-rectangle alpha mask + 3px light bezel border inside RGBA tile
ROUND_DIST="hypot(max(0,max(${R}-X,X-(W-1-${R}))),max(0,max(${R}-Y,Y-(H-1-${R}))))"
BORDER_EXPR="gt(${ROUND_DIST},${R}-3)*lte(${ROUND_DIST},${R})"
ALPHA_EXPR="if(gt(${ROUND_DIST},${R}),0,255)"

if [[ -n "$PIP_INPUT" ]]; then
  PIP_SRC="[1:v]scale=${PIP_W}:${PIP_H}:force_original_aspect_ratio=increase:flags=lanczos,crop=${PIP_W}:${PIP_H},setsar=1,format=rgba"
else
  # Single-input mode: create a zoomed 1.4x detail PiP inset from the center of input
  PIP_SRC="[0:v]crop=iw*0.7:ih*0.7:iw*0.15:ih*0.15,scale=${PIP_W}:${PIP_H}:flags=lanczos,setsar=1,format=rgba"
fi

# Build rounded RGBA foreground tile and matching soft-blurred black drop-shadow silhouette
FILTER_COMPLEX="[0:v]scale=${OUT_W}:${OUT_H}:flags=lanczos,setsar=1,format=rgba[bg];\
${PIP_SRC},\
geq=r='if(${BORDER_EXPR},242,r(X,Y))':g='if(${BORDER_EXPR},246,g(X,Y))':b='if(${BORDER_EXPR},252,b(X,Y))':a='${ALPHA_EXPR}',\
split=2[pip_fg][pip_for_shadow];\
[pip_for_shadow]geq=r='0':g='0':b='0':a='alpha(X,Y)*0.58',\
pad=w=iw+40:h=ih+40:x=20:y=20:color=black@0.0,\
gblur=sigma=10:steps=2[shadow];\
[bg][shadow]overlay=x=W-w-${MARGIN}+26:y=H-h-${MARGIN}+30:format=auto[with_shadow];\
[with_shadow][pip_fg]overlay=x=W-w-${MARGIN}:y=H-h-${MARGIN}:format=auto,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

if [[ -n "$PIP_INPUT" ]]; then
  "$FFMPEG" -y -hide_banner -i "$IN" -i "$PIP_INPUT" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "0:a?" -shortest \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 \
    -movflags +faststart "$OUT"
else
  "$FFMPEG" -y -hide_banner -i "$IN" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "0:a?" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 \
    -movflags +faststart "$OUT"
fi
