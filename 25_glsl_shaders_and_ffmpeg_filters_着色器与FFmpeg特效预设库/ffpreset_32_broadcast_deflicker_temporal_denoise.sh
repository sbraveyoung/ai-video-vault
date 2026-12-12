#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_32: Broadcast De-Flicker & Temporal Denoise (广播级去频闪时域降噪)
# Description: Broadcast restoration chain combining rolling-window luminance
#              deflicker (for LED/timelapse exposure pump), 3D spatiotemporal
#              hqdn3d noise reduction, adaptive temporal averaging (atadenoise),
#              and gentle micro-detail recovery.
# Usage: ./ffpreset_32_broadcast_deflicker_temporal_denoise.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, DEFLICKER_SIZE (7), LUMA_SPATIAL (3.5), LUMA_TMP (5.0), CRF (17)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
DEFLICKER_SIZE="${DEFLICKER_SIZE:-7}"
LUMA_SPATIAL="${LUMA_SPATIAL:-3.5}"
LUMA_TMP="${LUMA_TMP:-5.0}"
CRF="${CRF:-17}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Deflicker smooths frame-to-frame luminance pump; hqdn3d + atadenoise clean chroma & luma noise
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,\
deflicker=mode=am:size=${DEFLICKER_SIZE},\
hqdn3d=luma_spatial=${LUMA_SPATIAL}:chroma_spatial=2.5:luma_tmp=${LUMA_TMP}:chroma_tmp=4.0,\
atadenoise=0a=0.018:0b=0.036:1a=0.018:1b=0.036:2a=0.018:2b=0.036:s=5,\
unsharp=3:3:0.32:3:3:0.0,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
