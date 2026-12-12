#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_55: Soft-Glow Dreamy Romantic Highlights (梦幻柔光浪漫高光晕染)
# Description: Ethereal Pro-Mist / Orton dreamy highlight glow pipeline:
#              splits the frame in RGB gbrp, isolates upper-mid and highlight
#              luminance via soft-knee curves, applies wide multi-step Gaussian
#              diffusion (gblur) with delicate rose-champagne bloom tint, and
#              composites via screen blend so shadow blacks remain velvety clean.
# Usage: ./ffpreset_55_soft_glow_dreamy_romantic_highlights.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, GLOW_SIGMA (26), GLOW_OPACITY (0.44), ROSE_TINT (0.06), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
GLOW_SIGMA="${GLOW_SIGMA:-26}"
GLOW_OPACITY="${GLOW_OPACITY:-0.44}"
ROSE_TINT="${ROSE_TINT:-0.06}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# True RGB gbrp highlight extraction + gblur + screen blend prevents YUV shadow haze
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,format=gbrp,split=2[base_in][glow_in];\
[glow_in]curves=m='0/0 0.38/0 0.68/0.54 1/1',\
gblur=sigma=${GLOW_SIGMA}:steps=2,\
colorbalance=rh=${ROSE_TINT}:gh=0.02:bh=0.03:rm=0.04:gm=0.01:bm=0.02[dream_bloom];\
[base_in]colorbalance=rs=0.01:gs=-0.01:bs=0.02:rm=0.03:gm=0.01:bm=0.00:rh=0.04:gh=0.02:bh=0.00,\
eq=contrast=0.98:saturation=1.04:gamma=1.02[base_grade];\
[base_grade][dream_bloom]blend=all_mode=screen:all_opacity=${GLOW_OPACITY},\
vignette=angle=PI/4.6:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
