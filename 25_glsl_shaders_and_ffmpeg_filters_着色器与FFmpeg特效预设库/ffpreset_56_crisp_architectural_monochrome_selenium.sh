#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_56: Crisp Architectural Monochrome Selenium Tone
#              (锐利建筑黑白硒调暗房印相)
# Description: Fine-art architectural monochrome selenium-toned darkroom finish:
#              converts footage in RGB gbrp using an orange/red architectural
#              luminance mix (darkens skies, lifts sunlit stone & concrete),
#              applies crisp local acutance via unsharp, adds deep eggplant-plum
#              selenium toning in shadows with warm silver-ivory highlights,
#              and emits strict BT.709 TV yuv420p H.264 High +faststart.
# Usage: ./ffpreset_56_crisp_architectural_monochrome_selenium.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, SHARP_AMT (0.85), SELENIUM_STR (0.07), CONTRAST (1.14), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
SHARP_AMT="${SHARP_AMT:-0.85}"
SELENIUM_STR="${SELENIUM_STR:-0.07}"
CONTRAST="${CONTRAST:-1.14}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Architectural red-filtered monochrome matrix + darkroom selenium shadow split + crisp stone micro-acutance
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,format=gbrp,\
colorchannelmixer=rr=0.40:rg=0.50:rb=0.10:gr=0.40:gg=0.50:gb=0.10:br=0.40:bg=0.50:bb=0.10,\
curves=m='0/0.012 0.20/0.14 0.50/0.50 0.80/0.86 1/0.985':r='0/0.022 0.35/0.35 1/0.99':g='0/0.010 0.50/0.49 1/0.98':b='0/0.028 0.32/0.33 0.72/0.71 1/0.95',\
colorbalance=rs=${SELENIUM_STR}:gs=-0.03:bs=${SELENIUM_STR}:rm=0.02:gm=0.00:bm=0.01:rh=0.03:gh=0.02:bh=-0.02,\
eq=contrast=${CONTRAST}:gamma=0.98,\
unsharp=7:7:${SHARP_AMT}:3:3:0.0,\
vignette=angle=PI/4.2:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
