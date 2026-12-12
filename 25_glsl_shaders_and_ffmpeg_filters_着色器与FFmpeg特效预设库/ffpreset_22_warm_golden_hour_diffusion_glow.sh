#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_22: Warm Golden-Hour Diffusion Glow (黄金时刻暖金柔光扩散)
# Description: Optical golden-hour sun-kissed diffusion built by extracting
#              highlights, applying wide Gaussian blur (gblur), tinting warm
#              amber, and compositing via RGB screen blend + warm temperature.
# Usage: ./ffpreset_22_warm_golden_hour_diffusion_glow.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, GLOW_SIGMA (24), GLOW_OPACITY (0.42), TEMP_K (5100), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
GLOW_SIGMA="${GLOW_SIGMA:-24}"
GLOW_OPACITY="${GLOW_OPACITY:-0.42}"
TEMP_K="${TEMP_K:-5100}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# RGB screen blend prevents YUV black-level lift while adding warm sunset bloom
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,colortemperature=temperature=${TEMP_K},format=gbrp,split=2[main][hi_src];\
[hi_src]curves=m='0/0 0.45/0 0.72/0.52 1/1',\
gblur=sigma=${GLOW_SIGMA}:steps=2,\
colorbalance=rm=0.14:gm=0.05:bm=-0.12:rh=0.18:gh=0.07:bh=-0.14[glow];\
[main][glow]blend=all_mode=screen:all_opacity=${GLOW_OPACITY},\
colorbalance=rs=0.04:gs=0.01:bs=-0.04:rh=0.07:gh=0.03:bh=-0.05,\
eq=contrast=1.05:saturation=1.12:gamma=1.02,\
vignette=angle=PI/5:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
