#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_31: High-Tech Thermal False-Color Pseudocolor (高科技红外热成像伪彩)
# Description: FLIR-style infrared thermal imaging pipeline using luminance
#              normalization, FFmpeg built-in pseudocolor (inferno/magma/heat)
#              false-color mapping, micro sensor blur, and subtle thermal noise.
# Usage: ./ffpreset_31_hightech_thermal_pseudocolor.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, THERMAL_PRESET (inferno|magma|plasma|heat|turbo), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
THERMAL_PRESET="${THERMAL_PRESET:-inferno}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Pre-boost thermal contrast on luminance before applying FLIR pseudocolor LUT
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,\
format=yuv420p,\
eq=contrast=1.22:gamma=0.95,\
gblur=sigma=0.75,\
pseudocolor=preset=${THERMAL_PRESET},\
unsharp=3:3:0.35:3:3:0.0,\
noise=alls=4:allf=t,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
