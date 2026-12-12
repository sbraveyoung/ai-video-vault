#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_23: Cyber RGB Channel-Split Glitch (赛博RGB通道分离故障特效)
# Description: High-voltage cyberpunk RGB prism split using rgbashift horizontal
#              + vertical channel divergence, subtle cyan/magenta neon color
#              push, crisp unsharp scan edge accent, and micro digital noise.
# Usage: ./ffpreset_23_cyber_rgb_channel_split_glitch.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, SHIFT_PX (9), VSHIFT_PX (2), NOISE_STR (10), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
SHIFT_PX="${SHIFT_PX:-9}"
VSHIFT_PX="${VSHIFT_PX:-2}"
NOISE_STR="${NOISE_STR:-10}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Convert to RGBA for exact per-channel rgbashift, blend subtle neon glow & scan grain
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=rgba,\
rgbashift=rh=-${SHIFT_PX}:rv=${VSHIFT_PX}:bh=${SHIFT_PX}:bv=-${VSHIFT_PX}:edge=smear,\
format=gbrp,split=2[rgb_base][neon_src];\
[neon_src]curves=m='0/0 0.55/0 0.85/0.65 1/1',gblur=sigma=8,colorbalance=rh=-0.05:gh=0.08:bh=0.14[neon_glow];\
[rgb_base][neon_glow]blend=all_mode=screen:all_opacity=0.28,\
eq=contrast=1.14:saturation=1.24,\
unsharp=5:5:0.75:3:3:0.0,\
noise=alls=${NOISE_STR}:allf=t,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
