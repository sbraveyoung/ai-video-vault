#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_49: Financial News Crisp Clean Sharpen + Bottom Contrast Scrim
#              (财经资讯锐利清晰增强+底部字幕暗角渐变遮罩)
# Description: Broadcast financial & business news packaging plate: enhances
#              mid-frequency luminance crispness without ringing, calibrates
#              clean neutral-cool editorial clarity, and composites a smooth
#              lower-third navy gradient scrim with a 2px cyan rule line so
#              subtitles, stock tickers, and data callouts remain 100% legible.
# Usage: ./ffpreset_49_financial_news_crisp_sharpen_bottom_scrim.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, SCRIM_RATIO (0.28), SCRIM_OPACITY (0.76), SHARP_AMT (0.85), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
SCRIM_RATIO="${SCRIM_RATIO:-0.28}"
SCRIM_OPACITY="${SCRIM_OPACITY:-0.76}"
SHARP_AMT="${SHARP_AMT:-0.85}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

PROBE_LINE=$("$FFPROBE" -v error -select_streams v:0 \
  -show_entries stream=width,height \
  -of csv=p=0 "$IN" | head -n 1)
IFS=',' read -r RAW_W RAW_H <<< "$PROBE_LINE"
OUT_W=$(( (RAW_W / 2) * 2 ))
OUT_H=$(( (RAW_H / 2) * 2 ))
SCRIM_H=$(awk -v h="$OUT_H" -v r="$SCRIM_RATIO" 'BEGIN{v=int(h*r/2)*2; if(v<64) v=64; print v}')

# Fast 2px-wide vertical alpha gradient scaled horizontally across full width + clean broadcast sharpen
FILTER_COMPLEX="[0:v]scale=${OUT_W}:${OUT_H}:flags=lanczos,setsar=1,\
unsharp=5:5:${SHARP_AMT}:5:5:0.0,\
eq=contrast=1.05:saturation=1.03:brightness=0.005,\
colorbalance=rs=-0.01:gs=0.00:bs=0.02:rh=0.00:gh=0.01:bh=0.02[crisp];\
color=c=0x071120:s=2x${SCRIM_H}:r=30,format=rgba,\
geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*${SCRIM_OPACITY}*pow(Y/H,1.45)',\
scale=${OUT_W}:${SCRIM_H}:flags=bilinear[scrim];\
[crisp][scrim]overlay=x=0:y=H-h:shortest=1,\
drawbox=x=0:y=ih-${SCRIM_H}:w=iw:h=2:color=0x38BDF8@0.55:t=fill,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
