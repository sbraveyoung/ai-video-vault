#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_66: 9:16 Vertical Blurred-Pillarbox Smart Reframer
#              (横屏转 9:16 竖屏柔焦背景智能适配重构)
# Description: Converts horizontal 16:9 (or arbitrary aspect) video into a
#              polished 1080x1920 vertical deliverable without losing horizontal
#              framing: builds a dimmed Gaussian-blurred ambient fill backdrop
#              and centers the crisp full-width foreground with subtle 4px dark
#              cinema hairline borders, outputting BT.709 TV yuv420p +faststart.
# Usage: ./ffpreset_66_vertical_9x16_blurred_pillarbox_reframer.sh <input.mp4> <output_9x16.mp4>
# Env Overrides: FFMPEG_BIN, OUT_W (1080), OUT_H (1920), BLUR_SIGMA (26), BG_BRIGHT (-0.12), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
OUT_W="${OUT_W:-1080}"
OUT_H="${OUT_H:-1920}"
BLUR_SIGMA="${BLUR_SIGMA:-26}"
BG_BRIGHT="${BG_BRIGHT:--0.12}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output_9x16.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

FILTER_COMPLEX="[0:v]split=2[bg_src][fg_src];\
[bg_src]scale=${OUT_W}:${OUT_H}:force_original_aspect_ratio=increase:flags=lanczos,\
crop=${OUT_W}:${OUT_H},gblur=sigma=${BLUR_SIGMA}:steps=2,\
eq=brightness=${BG_BRIGHT}:saturation=0.85[bg];\
[fg_src]scale=${OUT_W}:${OUT_H}:force_original_aspect_ratio=decrease:flags=lanczos,\
pad=iw:ih+8:0:4:color=black@0.95[fg];\
[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart "$OUT"
