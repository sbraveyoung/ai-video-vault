#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_29: Anamorphic 2.39:1 Cinema Scope Crop + Matte (2.39:1电影变形宽银幕遮幅)
# Description: Reframes footage to true 2.39:1 DCI Scope composition: supports
#              either full-container letterbox matte (MODE=matte, default, keeps
#              16:9 delivery frame with pure-black cinema bars) or native scope
#              crop (MODE=crop, outputs true 2.39:1 pixel dimensions).
# Usage: ./ffpreset_29_anamorphic_239_scope_crop_matte.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, MODE (matte|crop), Y_SHIFT_PCT (0), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
MODE="${MODE:-matte}"
Y_SHIFT_PCT="${Y_SHIFT_PCT:-0}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Compute 2.39:1 active window height (239/100 aspect) with even pixel rounding
if [[ "$MODE" == "crop" ]]; then
  FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,\
crop=w=iw:h='min(ih,trunc(iw/2.39/2)*2)':x=0:y='clip((ih-oh)/2+(ih*${Y_SHIFT_PCT}/100),0,ih-oh)',\
setsar=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"
else
  # Crop active 2.39:1 window (with optional vertical tilt reframing), then pad back into full frame
  FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,split=2[ref][act];\
[act]crop=w=iw:h='min(ih,trunc(iw/2.39/2)*2)':x=0:y='clip((ih-oh)/2+(ih*${Y_SHIFT_PCT}/100),0,ih-oh)'[scope];\
[ref]drawbox=x=0:y=0:w=iw:h=ih:color=black@1.0:t=fill[black_bg];\
[black_bg][scope]overlay=x=0:y='(H-h)/2':shortest=1,\
setsar=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"
fi

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
