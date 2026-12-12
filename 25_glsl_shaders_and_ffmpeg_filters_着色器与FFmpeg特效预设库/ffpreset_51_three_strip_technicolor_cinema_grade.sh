#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_51: 3-Strip Technicolor Rich Cinema Grade (三剥离特艺彩色胶片调色)
# Description: Classic 1940s-1950s Process 4 Technicolor imbibition dye look:
#              transforms footage in RGB gbrp via a 3-strip cross-coupled
#              colorchannelmixer (deep crimson reds, lush emerald-cyan greens,
#              rich cobalt skies), shapes Hurter-Driffield filmic contrast with
#              curves, adds silver-key print acutance via unsharp, and delivers
#              strict Rec.709 TV yuv420p H.264 High +faststart.
# Usage: ./ffpreset_51_three_strip_technicolor_cinema_grade.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, DYE_SAT (1.22), KEY_CONTRAST (1.08), WARM_HI (0.06), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
DYE_SAT="${DYE_SAT:-1.22}"
KEY_CONTRAST="${KEY_CONTRAST:-1.08}"
WARM_HI="${WARM_HI:-0.06}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Process 4 dye-transfer emulation in gbrp RGB space with Hurter-Driffield S-curve & key acutance
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,format=gbrp,\
colorchannelmixer=rr=1.14:rg=-0.08:rb=-0.06:gr=-0.06:gg=1.10:gb=-0.04:br=-0.08:bg=0.10:bb=0.98,\
curves=m='0/0.015 0.22/0.19 0.50/0.52 0.78/0.83 1/0.985':r='0/0.012 0.52/0.56 1/0.99':g='0/0.014 0.50/0.51 1/0.975':b='0/0.018 0.48/0.45 1/0.93',\
colorbalance=rs=0.02:gs=0.03:bs=-0.02:rm=0.04:gm=0.01:bm=-0.03:rh=${WARM_HI}:gh=0.02:bh=-0.05,\
eq=contrast=${KEY_CONTRAST}:saturation=${DYE_SAT}:gamma=0.98,\
unsharp=5:5:0.45:3:3:0.0,\
vignette=angle=PI/4.4:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
