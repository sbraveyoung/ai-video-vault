#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_45: Noir Rainy-Night Deep Shadow Crush & Specular Lift (雨夜黑色电影高光提亮)
# Description: Neo-noir nocturnal thriller color grade: crushes muddy low-mid
#              blacks into deep midnight indigo-slate, suppresses flat midtone
#              chroma while selectively blooming wet-pavement specular glints
#              via RGB screen glow, and adds subtle silver-nitrate contrast snap.
# Usage: ./ffpreset_45_noir_rainy_night_shadow_crush_specular.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, SPEC_OPACITY (0.46), SHADOW_CRUSH (0.14), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
SPEC_OPACITY="${SPEC_OPACITY:-0.46}"
SHADOW_CRUSH="${SHADOW_CRUSH:-0.14}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Deep midnight shadow toe + desaturated neo-noir slate + crisp wet specular reflection bloom
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp,split=2[base][spec_in];\
[base]eq=saturation=0.66:contrast=1.16:brightness=-0.04,\
curves=m='0/0 ${SHADOW_CRUSH}/0.03 0.48/0.40 0.78/0.82 1/1',\
colorbalance=rs=-0.08:gs=-0.02:bs=0.10:rm=-0.05:gm=0.00:bm=0.06:rh=0.04:gh=0.04:bh=0.06[noir_base];\
[spec_in]curves=m='0/0 0.62/0 0.84/0.72 1/1',\
gblur=sigma=14:steps=2,\
colorbalance=rh=-0.04:gh=0.06:bh=0.14[wet_spec];\
[noir_base][wet_spec]blend=all_mode=screen:all_opacity=${SPEC_OPACITY},\
unsharp=5:5:0.65:5:5:0.0,\
vignette=angle=PI/3.1:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
