#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_26: Dynamic Zoom-Beat Pulse (节拍卡点动态缩放脉冲)
# Description: BPM-synchronized rhythmic camera zoom-beat pulse using per-frame
#              evaluated Lanczos scale + centered fixed-viewport crop expression
#              so output resolution stays strictly constant for H.264 delivery.
# Usage: ./ffpreset_26_dynamic_zoom_beat_pulse.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, BPM (120), ZOOM_AMP (0.10), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
BPM="${BPM:-120}"
ZOOM_AMP="${ZOOM_AMP:-0.10}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

IFS=, read -r RAW_W RAW_H < <("$FFPROBE" -v error -select_streams v:0 \
  -show_entries stream=width,height -of csv=p=0 "$IN" | head -n 1)
OUT_W=$(( (RAW_W / 2) * 2 ))
OUT_H=$(( (RAW_H / 2) * 2 ))

# Half-wave rectified cubed sine creates a punchy beat attack & smooth release
SCALE_EXPR="1+${ZOOM_AMP}*pow(abs(sin(PI*t*${BPM}/120)),3)"
FILTER_COMPLEX="[0:v]scale=w='trunc((${OUT_W}*(${SCALE_EXPR}))/2)*2':h='trunc((${OUT_H}*(${SCALE_EXPR}))/2)*2':eval=frame:flags=lanczos,\
crop=w=${OUT_W}:h=${OUT_H}:x='(iw-${OUT_W})/2':y='(ih-${OUT_H})/2',\
setsar=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
