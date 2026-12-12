#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_48: Retro 16mm 24fps Pull-Down & Subtle Film Flicker (复古16mm胶片24帧微闪)
# Description: Vintage Super-16mm photochemical aesthetic: conforms cadence to
#              24000/1001 cinema frame rate, imparts organic tungsten shutter
#              exposure flicker via frame-evaluated brightness modulation,
#              prints warm emulsion toe/shoulder curves with tactile 16mm
#              silver grain and soft optical gate vignette.
# Usage: ./ffpreset_48_retro_16mm_24fps_pulldown_film_flicker.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FLICKER_AMP (0.022), GRAIN_STR (9), OUT_FPS (24000/1001), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FLICKER_AMP="${FLICKER_AMP:-0.022}"
GRAIN_STR="${GRAIN_STR:-9}"
OUT_FPS="${OUT_FPS:-24000/1001}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Cinema 23.976fps pull-down + subtle shutter flicker + Kodak 16mm warm print curve + 16mm grain
FILTER_COMPLEX="[0:v]fps=${OUT_FPS},scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp,\
curves=r='0/0.035 0.25/0.24 0.72/0.77 1/0.96':g='0/0.030 0.25/0.23 0.72/0.74 1/0.94':b='0/0.042 0.25/0.22 0.72/0.68 1/0.87',\
colorbalance=rs=0.02:gs=0.01:bs=0.04:rm=0.04:gm=0.01:bm=-0.04:rh=0.06:gh=0.02:bh=-0.07,\
eq=saturation=0.90:contrast=1.06:brightness='${FLICKER_AMP}*(0.65*sin(2*PI*t*3.7)+0.35*cos(2*PI*t*9.1))':eval=frame,\
gblur=sigma=0.55:steps=1,\
noise=alls=${GRAIN_STR}:allf=t+u,\
vignette=angle=PI/3.4:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
