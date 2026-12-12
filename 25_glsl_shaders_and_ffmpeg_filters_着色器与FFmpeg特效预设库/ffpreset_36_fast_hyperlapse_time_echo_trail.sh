#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_36: Fast-Forward Hyperlapse Time-Echo Trail (高速延时残影拖尾)
# Description: Cinematic hyperlapse acceleration (default 2x speed) fused with
#              an exponentially weighted 5-frame temporal echo trail (tmix) so
#              moving lights and clouds smear into silky long-exposure streaks.
# Usage: ./ffpreset_36_fast_hyperlapse_time_echo_trail.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, SPEED_X (2.0), ECHO_FRAMES (5), OUT_FPS (30), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
SPEED_X="${SPEED_X:-2.0}"
ECHO_FRAMES="${ECHO_FRAMES:-5}"
OUT_FPS="${OUT_FPS:-30}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

HAS_AUDIO=$("$FFPROBE" -v error -select_streams a -show_entries stream=index -of csv=p=0 "$IN" | head -n 1 || true)
PTS_MUL=$(awk -v s="$SPEED_X" 'BEGIN { printf "%.5f", 1.0 / s }')

# Blend consecutive source frames via tmix BEFORE dropping frames at accelerated PTS
VFILTER="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,\
tmix=frames=${ECHO_FRAMES}:weights='1 2 4 7 12',\
setpts=${PTS_MUL}*PTS,\
fps=${OUT_FPS},\
eq=contrast=1.08:saturation=1.10,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

if [[ -n "$HAS_AUDIO" ]]; then
  ATEMPO=$(awk -v s="$SPEED_X" 'BEGIN { if (s < 0.5) s = 0.5; if (s > 2.0) s = 2.0; printf "%.4f", s }')
  "$FFMPEG" -y -hide_banner -i "$IN" \
    -filter_complex "${VFILTER};[0:a]atempo=${ATEMPO}[aout]" \
    -map "[vout]" -map "[aout]" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 \
    -movflags +faststart "$OUT"
else
  "$FFMPEG" -y -hide_banner -i "$IN" \
    -filter_complex "$VFILTER" \
    -map "[vout]" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -movflags +faststart "$OUT"
fi
