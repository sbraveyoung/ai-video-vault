#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_54: High-Impact Action Whip-Blur Frame Blend (高燃动作甩镜残影融合)
# Description: Kinetic action-edit motion blur & frame-echo impact chain:
#              combines multi-frame temporal echo via tblend with directional
#              horizontal anisotropic whip-blur highlights in linear RGB gbrp,
#              restores crisp foreground edge punch via unsharp, adds bold
#              micro-contrast, and emits strict BT.709 TV yuv420p H.264 High.
# Usage: ./ffpreset_54_high_impact_action_whip_blur_blend.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, WHIP_SIGMA (18), ECHO_OPACITY (0.58), STREAK_MIX (0.34), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
WHIP_SIGMA="${WHIP_SIGMA:-18}"
ECHO_OPACITY="${ECHO_OPACITY:-0.58}"
STREAK_MIX="${STREAK_MIX:-0.34}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Dual-branch kinetic motion blend: temporal frame echo + horizontal directional whip streak
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,format=gbrp,split=2[echo_in][whip_in];\
[echo_in]tblend=all_mode=average:all_opacity=${ECHO_OPACITY},\
unsharp=5:5:0.72:3:3:0.0[echo_sharp];\
[whip_in]tblend=all_mode=lighten:all_opacity=0.65,\
gblur=sigma=${WHIP_SIGMA}:sigmaV=1.2:steps=2,\
curves=m='0/0 0.28/0.12 0.72/0.78 1/1'[whip_streak];\
[echo_sharp][whip_streak]blend=all_mode=lighten:all_opacity=${STREAK_MIX},\
eq=contrast=1.08:saturation=1.10,\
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
