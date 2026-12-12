#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_61: Cinema 2.39:1 Anamorphic Letterbox & Optical Vignette
#              (2.39:1 宽银幕电影遮幅与光学暗角规范)
# Description: Frames any 16:9 or standard horizontal footage into authentic
#              2.39:1 DCI Scope letterbox bars with subtle optical lens corner
#              vignetting, preserving source canvas height with clean Rec.709
#              video-black mattes, and outputs BT.709 TV yuv420p H.264 High
#              +faststart with 48kHz stereo audio.
# Usage: ./ffpreset_61_cinema_239_letterbox_vignette.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, SCOPE_RATIO (2.39), VIGNETTE_ANGLE (0.36), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
SCOPE_RATIO="${SCOPE_RATIO:-2.39}"
VIGNETTE_ANGLE="${VIGNETTE_ANGLE:-0.36}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

IFS=',' read -r IN_W IN_H < <("$FFPROBE" -v error -select_streams v:0 \
  -show_entries stream=width,height -of csv=p=0 "$IN" | head -n 1)
EVEN_W=$(( (IN_W / 2) * 2 ))
EVEN_H=$(( (IN_H / 2) * 2 ))

BAR_H=$(awk -v w="$EVEN_W" -v h="$EVEN_H" -v r="$SCOPE_RATIO" 'BEGIN{
  active = int((w / r) / 2) * 2;
  bar = (h > active) ? int((h - active) / 2) : 0;
  print bar;
}')

BAR_FILTER=""
if [[ "$BAR_H" -gt 0 ]]; then
  BOT_Y=$(( EVEN_H - BAR_H ))
  BAR_FILTER=",drawbox=x=0:y=0:w=${EVEN_W}:h=${BAR_H}:color=black@1.0:t=fill,drawbox=x=0:y=${BOT_Y}:w=${EVEN_W}:h=${BAR_H}:color=black@1.0:t=fill"
fi

FILTER_COMPLEX="[0:v]scale=${EVEN_W}:${EVEN_H}:flags=lanczos,setsar=1,\
vignette=angle=${VIGNETTE_ANGLE}:mode=forward:eval=init${BAR_FILTER},\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart "$OUT"
