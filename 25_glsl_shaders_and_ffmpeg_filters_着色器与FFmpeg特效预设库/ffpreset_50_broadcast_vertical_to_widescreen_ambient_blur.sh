#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_50: Broadcast Vertical-to-Widescreen Smart Ambient-Blur Converter
#              (广播级竖屏转16:9智能环境虚化背景封装)
# Description: Converts 9:16 portrait, 4:5, or 1:1 mobile clips into broadcast
#              16:9 widescreen (1920x1080 default) without distortion: fills
#              outer pillarbox margins with a deeply blurred, softly darkened,
#              desaturated ambient mirror of the video, centers the razor-sharp
#              original foreground with subtle edge framing, and emits strict
#              Rec.709 TV yuv420p H.264 High +faststart.
# Usage: ./ffpreset_50_broadcast_vertical_to_widescreen_ambient_blur.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, OUT_W (1920), OUT_H (1080), BG_BLUR (34), BG_DIM (-0.18), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
OUT_W="${OUT_W:-1920}"
OUT_H="${OUT_H:-1080}"
BG_BLUR="${BG_BLUR:-34}"
BG_DIM="${BG_DIM:--0.18}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Dual-branch ambient fill: blurred darkened widescreen canvas + crisp centered aspect-locked foreground
FILTER_COMPLEX="[0:v]setsar=1,split=2[bg_in][fg_in];\
[bg_in]scale=${OUT_W}:${OUT_H}:force_original_aspect_ratio=increase:flags=bicubic,\
crop=${OUT_W}:${OUT_H},\
gblur=sigma=${BG_BLUR}:steps=2,\
eq=brightness=${BG_DIM}:saturation=0.72:contrast=0.92,\
vignette=angle=PI/3.6:mode=forward[bg_ambient];\
[fg_in]scale=w=${OUT_W}:h=${OUT_H}:force_original_aspect_ratio=decrease:flags=lanczos,\
scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,\
unsharp=3:3:0.35:3:3:0.0[fg_sharp];\
[bg_ambient][fg_sharp]overlay=x=(W-w)/2:y=(H-h)/2:shortest=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
