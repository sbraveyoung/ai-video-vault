#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_35: Slow-Motion Optical Frame-Blend Dream (慢动作光流帧融合梦境)
# Description: Half-speed dreamy slow-motion (2x stretch) with successive frame
#              average blending (tblend=all_mode=average) for poetic step-print
#              motion trails, soft highlight veil, and synced audio tempo stretch.
# Usage: ./ffpreset_35_slowmo_optical_frame_blend_dream.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, SLOW_FACTOR (2.0), OUT_FPS (30), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
SLOW_FACTOR="${SLOW_FACTOR:-2.0}"
OUT_FPS="${OUT_FPS:-30}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

HAS_AUDIO=$("$FFPROBE" -v error -select_streams a -show_entries stream=index -of csv=p=0 "$IN" | head -n 1 || true)

# Stretch PTS by SLOW_FACTOR, resample frame cadence, then fuse adjacent frames via tblend
VFILTER="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,\
setpts=${SLOW_FACTOR}*PTS,\
fps=${OUT_FPS},\
tblend=all_mode=average,\
format=gbrp,split=2[b][g];\
[g]curves=m='0/0 0.55/0.05 0.85/0.65 1/1',gblur=sigma=12[halo];\
[b][halo]blend=all_mode=screen:all_opacity=0.22,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

if [[ -n "$HAS_AUDIO" ]]; then
  ATEMPO=$(awk -v s="$SLOW_FACTOR" 'BEGIN { v = 1.0 / s; if (v < 0.5) v = 0.5; if (v > 2.0) v = 2.0; printf "%.4f", v }')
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
