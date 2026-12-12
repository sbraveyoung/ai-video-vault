#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_30: Dreamy Pastel Soft-Focus Pro-Mist Halo (梦幻粉彩黑柔滤镜光晕)
# Description: Emulates a 1/2 Black Pro-Mist optical diffusion glass filter with
#              airy pastel lifted shadows, dual-radius highlight halation bloom
#              blended in planar RGB screen mode, and delicate rose-cream cast.
# Usage: ./ffpreset_30_dreamy_pastel_promist_halo.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, MIST_OPACITY (0.36), HALO_SIGMA (20), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
MIST_OPACITY="${MIST_OPACITY:-0.36}"
HALO_SIGMA="${HALO_SIGMA:-20}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Dual-stage Pro-Mist: wide highlight bloom + fine micro-haze veil over pastel-lifted base
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp,split=3[base][halo_in][veil_in];\
[halo_in]curves=m='0/0 0.50/0.02 0.78/0.60 1/1',gblur=sigma=${HALO_SIGMA}:steps=2[halo];\
[veil_in]gblur=sigma=4.5:steps=2[veil];\
[base][veil]blend=all_mode=lighten:all_opacity=0.18[soft_base];\
[soft_base][halo]blend=all_mode=screen:all_opacity=${MIST_OPACITY},\
curves=r='0/0.06 0.5/0.54 1/0.98':g='0/0.05 0.5/0.52 1/0.96':b='0/0.08 0.5/0.54 1/0.97',\
eq=contrast=0.92:saturation=0.90:gamma=1.04,\
colorbalance=rs=0.04:gs=0.01:bs=0.06:rh=0.05:gh=0.02:bh=0.01,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
