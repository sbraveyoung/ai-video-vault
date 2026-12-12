#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_33: Sharp Micro-Contrast Commercial Crisp (商业级锐利微反差增强)
# Description: High-impact commercial & tech-product finishing pass combining
#              dual-radius unsharp (wide local clarity + fine edge crispness),
#              eq dynamic punch, clean vibrance protection, and crisp highlight roll.
# Usage: ./ffpreset_33_commercial_crisp_micro_contrast.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, SHARP_AMT (0.85), CONTRAST (1.09), VIBRANCE (0.16), CRF (17)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
SHARP_AMT="${SHARP_AMT:-0.85}"
CONTRAST="${CONTRAST:-1.09}"
VIBRANCE="${VIBRANCE:-0.16}"
CRF="${CRF:-17}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Two-stage unsharp: wide 13x13 local micro-contrast + tight 5x5 edge acutance without chroma halo
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,\
unsharp=luma_msize_x=13:luma_msize_y=13:luma_amount=0.28:chroma_amount=0.0,\
unsharp=luma_msize_x=5:luma_msize_y=5:luma_amount=${SHARP_AMT}:chroma_amount=0.0,\
eq=contrast=${CONTRAST}:brightness=0.01:saturation=1.06:gamma=0.98,\
vibrance=intensity=${VIBRANCE}:rbal=1.0:gbal=1.0:bbal=1.04,\
curves=m='0/0 0.08/0.06 0.5/0.51 0.92/0.95 1/1',\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
