#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_24: Vintage 1970s Warm Sepia Vignette (1970年代怀旧暖褐暗角胶片)
# Description: Authentic 1970s Kodak-era faded warm sepia patina using lifted
#              milky shadow toe, colorchannelmixer warm amber-sepia matrix,
#              organic temporal emulsion grain, and classic optical vignette.
# Usage: ./ffpreset_24_vintage_1970s_sepia_vignette.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, SEPIA_BLEND (0.68), GRAIN (11), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
SEPIA_BLEND="${SEPIA_BLEND:-0.68}"
GRAIN="${GRAIN:-11}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Blend full sepia channel matrix with original frame to preserve warm 70s color memory
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp,split=2[orig][sep_in];\
[sep_in]colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131:0[sepia];\
[orig][sepia]blend=all_mode=normal:all_opacity=${SEPIA_BLEND},\
curves=r='0/0.05 0.5/0.53 1/0.97':g='0/0.03 0.5/0.49 1/0.92':b='0/0.02 0.5/0.41 1/0.82',\
eq=contrast=0.96:saturation=0.88:gamma=1.03,\
gblur=sigma=0.45,\
noise=alls=${GRAIN}:allf=t+u,\
vignette=angle=PI/3.6:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
