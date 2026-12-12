#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_39: Underwater Emerald Caustic Color Shift (深海翡翠焦散水下色调)
# Description: Physically inspired underwater depth attenuation: absorbs red
#              wavelengths via Beer-Lambert channel mixing, shifts palette into
#              luminous emerald-teal, overlays soft turquoise scatter haze glow,
#              and adds deep oceanic corner falloff.
# Usage: ./ffpreset_39_underwater_emerald_caustic_shift.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, DEPTH_STR (0.75), HAZE_OPACITY (0.30), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
DEPTH_STR="${DEPTH_STR:-0.75}"
HAZE_OPACITY="${HAZE_OPACITY:-0.30}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Attenuate red strongly, preserve emerald-cyan midtones, add soft volumetric water scatter glow
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp,split=2[dry][wet_in];\
[wet_in]colorchannelmixer=.38:.18:.06:0:.04:.86:.18:0:.02:.28:.92:0,\
curves=r='0/0 0.5/0.34 1/0.76':g='0/0.02 0.5/0.54 1/0.96':b='0/0.04 0.5/0.58 1/0.98',\
colorbalance=rs=-0.10:gs=0.06:bs=0.10:rm=-0.08:gm=0.07:bm=0.06:rh=-0.04:gh=0.08:bh=0.08[emerald];\
[dry][emerald]blend=all_mode=normal:all_opacity=${DEPTH_STR},split=2[base][caust_in];\
[caust_in]curves=m='0/0 0.48/0 0.80/0.62 1/1',\
gblur=sigma=18:steps=2,\
colorbalance=rh=-0.12:gh=0.14:bh=0.16[aqua_haze];\
[base][aqua_haze]blend=all_mode=screen:all_opacity=${HAZE_OPACITY},\
eq=contrast=1.06:saturation=1.10,\
vignette=angle=PI/3.5:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
