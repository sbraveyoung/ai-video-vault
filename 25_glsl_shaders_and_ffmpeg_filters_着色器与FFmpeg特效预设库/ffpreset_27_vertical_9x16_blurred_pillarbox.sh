#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_27: Vertical 9:16 Blurred-Pillarbox Auto-Reframer (9:16竖屏毛玻璃自适应重构)
# Description: Converts any horizontal or square video into 1080x1920 9:16
#              vertical social format by compositing the aspect-preserved sharp
#              foreground centered over a darkened Gaussian-blurred backdrop
#              with subtle hairline separator bars.
# Usage: ./ffpreset_27_vertical_9x16_blurred_pillarbox.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, OUT_W (1080), OUT_H (1920), BG_BLUR (34), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
OUT_W="${OUT_W:-1080}"
OUT_H="${OUT_H:-1920}"
BG_BLUR="${BG_BLUR:-34}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Background fills 9:16 canvas via scale+crop and blurs smoothly; foreground fits inside safely
FILTER_COMPLEX="[0:v]split=2[bg_in][fg_in];\
[bg_in]scale=${OUT_W}:${OUT_H}:force_original_aspect_ratio=increase:flags=lanczos,\
crop=${OUT_W}:${OUT_H},setsar=1,\
gblur=sigma=${BG_BLUR}:steps=2,\
eq=brightness=-0.10:saturation=0.86:contrast=0.95,\
vignette=angle=PI/4[bg];\
[fg_in]scale=${OUT_W}:${OUT_H}:force_original_aspect_ratio=decrease:flags=lanczos,setsar=1,\
pad=w=iw:h=ih+4:x=0:y=2:color=white@0.22[fg];\
[bg][fg]overlay=(W-w)/2:(H-h)/2:shortest=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
