#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_47: Luxury Skincare Pearl Highlight Roll-Off (奢品珍珠高光柔滑滚降)
# Description: High-key luxury product & botanical still-life finishing grade:
#              compresses harsh specular clipping into creamy opalescent pearl
#              highlights, blends dual-stage soft-light silk micro-diffusion
#              and rose-champagne upper-tone shimmer in linear gbrp, while
#              preserving crisp glass/droplet macro texture.
# Usage: ./ffpreset_47_luxury_skincare_pearl_highlight_rolloff.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, PEARL_OPACITY (0.28), SILK_SIGMA (14), CRF (17)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
PEARL_OPACITY="${PEARL_OPACITY:-0.28}"
SILK_SIGMA="${SILK_SIGMA:-14}"
CRF="${CRF:-17}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Smooth porcelain highlight shoulder + soft-light micro-silk + opalescent champagne upper-highlight bloom
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp,split=3[base][silk_in][pearl_in];\
[base]curves=r='0/0.02 0.45/0.49 0.78/0.83 1/0.97':g='0/0.018 0.45/0.48 0.78/0.82 1/0.965':b='0/0.022 0.45/0.485 0.78/0.825 1/0.975',\
colorbalance=rs=0.01:gs=0.00:bs=0.02:rm=0.03:gm=0.01:bm=0.00:rh=0.04:gh=0.02:bh=0.01,\
eq=contrast=0.98:brightness=0.02:saturation=0.94[clean_base];\
[silk_in]gblur=sigma=5:steps=1[silk];\
[clean_base][silk]blend=all_mode=softlight:all_opacity=0.16[silky];\
[pearl_in]curves=m='0/0 0.56/0 0.84/0.64 1/0.98',\
gblur=sigma=${SILK_SIGMA}:steps=2,\
colorbalance=rh=0.05:gh=0.02:bh=0.04[pearl_bloom];\
[silky][pearl_bloom]blend=all_mode=screen:all_opacity=${PEARL_OPACITY},\
unsharp=3:3:0.35:3:3:0.0,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
