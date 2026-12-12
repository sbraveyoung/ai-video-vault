#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_21: Cinema Bleach-Bypass High-Contrast (电影留银高反差调色管线)
# Description: Photochemical skip-bleach look via RGB-domain overlay silver
#              retention, desaturated dye layer, cool steel shadow tint,
#              and subtle 35mm fine luminance grain.
# Usage: ./ffpreset_21_cinema_bleach_bypass_contrast.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, SILVER_OPACITY (0.65), DESAT (0.48), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
SILVER_OPACITY="${SILVER_OPACITY:-0.65}"
DESAT="${DESAT:-0.48}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Split into base dye track & silver-luma track in planar RGB, blend via overlay,
# pull saturation, add steel-blue shadow cast & fine 35mm silver halide grain.
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp,split=2[base][luma_src];\
[luma_src]colorchannelmixer=.24:.64:.12:0:.24:.64:.12:0:.24:.64:.12:0,eq=contrast=1.18:brightness=-0.02[silver];\
[base][silver]blend=all_mode=overlay:all_opacity=${SILVER_OPACITY},\
hue=s=${DESAT},\
colorbalance=rs=-0.06:gs=-0.01:bs=0.08:rh=0.04:gh=0.02:bh=-0.02,\
curves=m='0/0 0.18/0.11 0.5/0.51 0.85/0.91 1/1',\
noise=alls=7:allf=t+u,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
