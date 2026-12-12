#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_28: Widescreen 16:9 Blurred-Letterbox Reframer (16:9横屏毛玻璃背景适配)
# Description: Adapts vertical 9:16 or 4:3 footage cleanly into broadcast
#              1920x1080 16:9 widescreen using an ambient blurred mirror-filled
#              backdrop, soft lateral vignette, and crisp centered foreground.
# Usage: ./ffpreset_28_widescreen_16x9_blurred_letterbox.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, OUT_W (1920), OUT_H (1080), BG_BLUR (38), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
OUT_W="${OUT_W:-1920}"
OUT_H="${OUT_H:-1080}"
BG_BLUR="${BG_BLUR:-38}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Fill 16:9 frame with softly blurred ambient pillar backdrop and frame foreground cleanly
FILTER_COMPLEX="[0:v]split=2[bg_in][fg_in];\
[bg_in]scale=${OUT_W}:${OUT_H}:force_original_aspect_ratio=increase:flags=lanczos,\
crop=${OUT_W}:${OUT_H},setsar=1,\
gblur=sigma=${BG_BLUR}:steps=2,\
eq=brightness=-0.12:saturation=0.82:contrast=0.94,\
vignette=angle=PI/3.8[bg];\
[fg_in]scale=${OUT_W}:${OUT_H}:force_original_aspect_ratio=decrease:flags=lanczos,setsar=1,\
pad=w=iw+4:h=ih:x=2:y=0:color=white@0.20[fg];\
[bg][fg]overlay=(W-w)/2:(H-h)/2:shortest=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
