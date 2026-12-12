#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_53: Vintage Polaroid Matte Shadow Lift (复古拍立得褪黑暖调胶片)
# Description: Instant SX-70 / 600 integral-film visual grade: lifts shadow toe
#              into a velvety matte slate-cyan floor, rolls off highlights into
#              creamy warm ivory, subtly desaturates midtones, sprinkles organic
#              instant-emulsion micro-grain, and emits strict BT.709 TV yuv420p.
# Usage: ./ffpreset_53_vintage_polaroid_matte_shadow_lift.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, MATTE_LIFT (0.09), GRAIN_STR (6), WARM_MID (0.07), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
MATTE_LIFT="${MATTE_LIFT:-0.09}"
GRAIN_STR="${GRAIN_STR:-6}"
WARM_MID="${WARM_MID:-0.07}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Lifted matte shadow floor + oxidized cool shadows + creamy warm highlights + organic micro-grain
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,format=gbrp,\
curves=m='0/${MATTE_LIFT} 0.22/0.24 0.50/0.52 0.80/0.82 1/0.95':r='0/0.075 0.50/0.54 1/0.97':g='0/0.090 0.50/0.52 1/0.95':b='0/0.118 0.50/0.47 1/0.86',\
colorbalance=rs=-0.04:gs=0.02:bs=0.06:rm=${WARM_MID}:gm=0.03:bm=-0.06:rh=0.06:gh=0.03:bh=-0.07,\
eq=contrast=0.96:saturation=0.84:gamma=1.02,\
vignette=angle=PI/4.0:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
format=yuv420p,\
noise=alls=${GRAIN_STR}:allf=t+u,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
