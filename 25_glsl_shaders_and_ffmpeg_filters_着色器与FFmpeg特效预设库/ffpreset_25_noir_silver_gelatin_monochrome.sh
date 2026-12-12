#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_25: Noir Silver-Gelatin High-Key Monochrome (黑色电影明调银盐黑白)
# Description: Panchromatic red-filtered silver-gelatin monochrome pipeline:
#              darkens blue skies, boosts luminous ivory mid-highlights via
#              master sensitometric S-curve, subtle unsharp micro-acutance,
#              and deep noir optical corner vignette.
# Usage: ./ffpreset_25_noir_silver_gelatin_monochrome.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, CONTRAST (1.26), GRAIN (9), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
CONTRAST="${CONTRAST:-1.26}"
GRAIN="${GRAIN:-9}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Red-weighted panchromatic mix (0.46 R, 0.44 G, 0.10 B) emulates Wratten #23A filter
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp,\
colorchannelmixer=.46:.44:.10:0:.46:.44:.10:0:.46:.44:.10:0,\
curves=m='0/0 0.16/0.09 0.48/0.54 0.78/0.91 1/1',\
eq=contrast=${CONTRAST}:brightness=0.02,\
unsharp=3:3:0.55:3:3:0.0,\
noise=alls=${GRAIN}:allf=t+u,\
vignette=angle=PI/3.4:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
