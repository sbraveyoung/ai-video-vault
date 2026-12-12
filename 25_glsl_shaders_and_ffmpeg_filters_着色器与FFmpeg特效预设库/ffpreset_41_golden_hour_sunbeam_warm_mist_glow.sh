#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_41: Golden-Hour Sunbeam Warm Mist Glow (黄金时刻日光柔雾暖晕)
# Description: Cinematic late-afternoon golden-hour optical look: extracts upper
#              highlights via soft-knee luminance curves, applies anisotropic
#              directional sunbeam diffusion (horizontal + wide Gaussian mist),
#              warms midtones/highlights into rich honey-amber while keeping
#              shadows velvety warm-slate, and screen-blends in linear gbrp.
# Usage: ./ffpreset_41_golden_hour_sunbeam_warm_mist_glow.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, MIST_OPACITY (0.42), BEAM_SIGMA (24), WARMTH (0.14), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
MIST_OPACITY="${MIST_OPACITY:-0.42}"
BEAM_SIGMA="${BEAM_SIGMA:-24}"
WARMTH="${WARMTH:-0.14}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# RGB gbrp screen diffusion prevents YUV black-level lift while carving directional golden sunbeams
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp,split=3[base][mist_in][beam_in];\
[mist_in]curves=m='0/0 0.42/0 0.72/0.55 1/1',\
gblur=sigma=${BEAM_SIGMA}:steps=2,\
colorbalance=rh=${WARMTH}:gh=0.06:bh=-0.14:rm=0.10:gm=0.04:bm=-0.08[warm_mist];\
[beam_in]curves=m='0/0 0.58/0 0.85/0.68 1/1',\
gblur=sigma=38:sigmaV=8:steps=2,\
colorchannelmixer=1.18:0.08:0:0:0.04:0.96:0:0:0:0:0.68:0[sun_streak];\
[base]colorbalance=rs=0.03:gs=0.00:bs=-0.04:rm=0.08:gm=0.03:bm=-0.09:rh=0.11:gh=0.05:bh=-0.10,\
curves=r='0/0.015 0.5/0.54 1/0.99':g='0/0.01 0.5/0.50 1/0.96':b='0/0.01 0.5/0.44 1/0.88'[graded];\
[graded][warm_mist]blend=all_mode=screen:all_opacity=${MIST_OPACITY}[step1];\
[step1][sun_streak]blend=all_mode=screen:all_opacity=0.22,\
eq=contrast=1.04:saturation=1.08,\
vignette=angle=PI/4.2:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
