#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_57: Dynamic Picture-in-Picture Corner Slide-In Compositor
#              (动态画中画角标滑入合成管线)
# Description: Smooth cubic ease-out corner Picture-in-Picture compositor with
#              crisp framed border and dark backing shadow. Works standalone
#              with `<input.mp4> <output.mp4>` (auto-generates a 1.35x detail
#              inset zoom PiP from the input) OR composites an external inset
#              clip supplied via optional 3rd arg `<pip.mp4>` or `PIP_INPUT`.
# Usage: ./ffpreset_57_dynamic_pip_corner_slide_in_compositor.sh <input.mp4> <output.mp4> [pip.mp4]
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, PIP_INPUT, PIP_SCALE (0.34), SLIDE_DUR (0.75), MARGIN_PX (36), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
PIP_INPUT="${PIP_INPUT:-${3:-}}"
PIP_SCALE="${PIP_SCALE:-0.34}"
SLIDE_DUR="${SLIDE_DUR:-0.75}"
MARGIN_PX="${MARGIN_PX:-36}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4> [pip.mp4]" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Probe native base dimensions so PiP card & border scale cleanly across 9:16 and 16:9
PROBE_LINE=$("$FFPROBE" -v error -select_streams v:0 \
  -show_entries stream=width,height \
  -of csv=p=0 "$IN" | head -n 1)
IFS=',' read -r RAW_W RAW_H <<< "$PROBE_LINE"
BASE_W=$(( (RAW_W / 2) * 2 ))
BASE_H=$(( (RAW_H / 2) * 2 ))

PIP_W=$(awk -v w="$BASE_W" -v s="$PIP_SCALE" 'BEGIN { v = int((w * s) / 2) * 2; if (v < 160) v = 160; print v }')
PIP_H=$(awk -v h="$BASE_H" -v s="$PIP_SCALE" 'BEGIN { v = int((h * s) / 2) * 2; if (v < 90) v = 90; print v }')
BORDER=4
SHADOW_PAD=8

# Cubic ease-out slide-in from right edge into bottom-right broadcast safe corner
SLIDE_X="W-w-${MARGIN_PX}+(w+${MARGIN_PX}+24)*pow(max(0\\,1-t/${SLIDE_DUR})\\,3)"
SLIDE_Y="H-h-${MARGIN_PX}"

if [[ -n "$PIP_INPUT" && -f "$PIP_INPUT" ]]; then
  FILTER_COMPLEX="[0:v]scale=${BASE_W}:${BASE_H}:flags=lanczos,setsar=1,format=rgba[bg];\
[1:v]scale=${PIP_W}:${PIP_H}:force_original_aspect_ratio=increase:flags=lanczos,\
crop=${PIP_W}:${PIP_H},setsar=1,unsharp=3:3:0.45:3:3:0.0,format=rgba,\
pad=iw+${BORDER}*2:ih+${BORDER}*2:${BORDER}:${BORDER}:color=0xF5F7FAFF,\
pad=iw+${SHADOW_PAD}:ih+${SHADOW_PAD}:0:0:color=0x0A0E1499[pip_card];\
[bg][pip_card]overlay=x='${SLIDE_X}':y='${SLIDE_Y}':shortest=1:eof_action=pass,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

  "$FFMPEG" -y -hide_banner -i "$IN" -i "$PIP_INPUT" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "0:a?" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 \
    -movflags +faststart "$OUT"
else
  # Standalone mode: gently dims main canvas & slides in a sharp 1.35x detail PiP inset card
  FILTER_COMPLEX="[0:v]scale=${BASE_W}:${BASE_H}:flags=lanczos,setsar=1,split=2[bg_src][pip_src];\
[bg_src]eq=brightness=-0.04:saturation=0.92,format=rgba[bg];\
[pip_src]crop=iw*0.74:ih*0.74:(iw-iw*0.74)/2:(ih-ih*0.74)/2,\
scale=${PIP_W}:${PIP_H}:flags=lanczos,unsharp=5:5:0.65:3:3:0.0,format=rgba,\
pad=iw+${BORDER}*2:ih+${BORDER}*2:${BORDER}:${BORDER}:color=0xF5F7FAFF,\
pad=iw+${SHADOW_PAD}:ih+${SHADOW_PAD}:0:0:color=0x0A0E1499[pip_card];\
[bg][pip_card]overlay=x='${SLIDE_X}':y='${SLIDE_Y}':shortest=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

  "$FFMPEG" -y -hide_banner -i "$IN" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "0:a?" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 \
    -movflags +faststart "$OUT"
fi
