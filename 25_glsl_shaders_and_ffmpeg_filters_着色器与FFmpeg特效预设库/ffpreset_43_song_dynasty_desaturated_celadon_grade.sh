#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_43: Ancient Song-Dynasty Desaturated Celadon Grade (宋韵天青汝窑调色)
# Description: Refined Song-dynasty aesthetics inspired by Ru-ware celadon
#              porcelain and ink-silk landscape scrolls: gently lowers chroma,
#              lifts shadow floor to misty Xuan-paper ink, shifts midtones into
#              serene celadon jade-slate, softens harsh digital highlights with
#              fine micro-diffusion, and adds subtle mineral paper grain.
# Usage: ./ffpreset_43_song_dynasty_desaturated_celadon_grade.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, CELADON_MIX (0.82), GRAIN_STR (4), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
CELADON_MIX="${CELADON_MIX:-0.82}"
GRAIN_STR="${GRAIN_STR:-4}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Soft ink-scroll shadow toe + misty celadon midtones + porcelain highlight roll-off + fine organic paper grain
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp,split=2[dry][grade_in];\
[grade_in]eq=saturation=0.58:contrast=0.95:brightness=0.015,\
colorchannelmixer=.88:.08:.04:0:.04:.94:.06:0:.04:.10:.90:0,\
curves=r='0/0.045 0.35/0.36 0.75/0.74 1/0.93':g='0/0.055 0.35/0.39 0.75/0.77 1/0.95':b='0/0.058 0.35/0.40 0.75/0.76 1/0.94',\
colorbalance=rs=-0.04:gs=0.03:bs=0.05:rm=-0.03:gm=0.04:bm=0.02:rh=0.03:gh=0.02:bh=-0.02,\
split=2[celadon][silk_blur];\
[silk_blur]gblur=sigma=8:steps=1[mist];\
[celadon][mist]blend=all_mode=softlight:all_opacity=0.18[scroll];\
[dry][scroll]blend=all_mode=normal:all_opacity=${CELADON_MIX},\
noise=alls=${GRAIN_STR}:allf=t+u,\
vignette=angle=PI/4.6:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
