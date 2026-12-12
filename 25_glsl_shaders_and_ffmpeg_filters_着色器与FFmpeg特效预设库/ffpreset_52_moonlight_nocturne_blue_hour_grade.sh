#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_52: Moonlight Nocturne Blue-Hour Grade (月光夜曲蓝调时刻调色)
# Description: Photometric blue-hour & day-for-night moonlight finishing chain:
#              applies scotopic Purkinje channel weighting (cool cyan-indigo
#              rods response), splits deep shadows into Prussian navy while
#              keeping specular highlights cool silver-ice, blends a delicate
#              lunar mist veil in RGB gbrp, and outputs BT.709 TV yuv420p.
# Usage: ./ffpreset_52_moonlight_nocturne_blue_hour_grade.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, NIGHT_EXP (-0.08), MOON_MIST (0.24), BLUE_DEPTH (0.18), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
NIGHT_EXP="${NIGHT_EXP:--0.08}"
MOON_MIST="${MOON_MIST:-0.24}"
BLUE_DEPTH="${BLUE_DEPTH:-0.18}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Dual-branch nocturnal split grade + gentle silver-blue lunar atmospheric highlight veil in gbrp
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,format=gbrp,split=2[base_in][mist_in];\
[base_in]colorchannelmixer=rr=0.72:rg=0.14:rb=0.06:gr=0.04:gg=0.86:gb=0.10:br=0.04:bg=0.18:bb=1.02,\
curves=m='0/0.01 0.25/0.16 0.55/0.46 0.85/0.82 1/0.96':r='0/0.008 0.50/0.40 1/0.86':g='0/0.012 0.50/0.48 1/0.94':b='0/0.032 0.50/0.58 1/1.00',\
colorbalance=rs=-0.10:gs=-0.02:bs=${BLUE_DEPTH}:rm=-0.08:gm=0.01:bm=0.12:rh=-0.04:gh=0.03:bh=0.10,\
eq=brightness=${NIGHT_EXP}:contrast=1.10:saturation=0.78:gamma=0.92[graded];\
[mist_in]curves=m='0/0 0.55/0 0.82/0.52 1/1',\
gblur=sigma=22:steps=2,\
colorchannelmixer=0.68:0:0:0:0:0.88:0:0:0:0:1.14:0[lunar_halo];\
[graded][lunar_halo]blend=all_mode=screen:all_opacity=${MOON_MIST},\
vignette=angle=PI/3.8:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
