#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_60: Broadcast Safe Legal-Range Clamp (广播级合法电平硬钳位规范)
# Description: EBU R103 / ITU-R BT.709 strict broadcast-safe legalizer:
#              converts footage to limited TV range Rec.709 yuv420p, applies
#              hard pixel-plane clamping via FFmpeg `limiter` (Luma Y strictly
#              16..235, Chroma Cb/Cr strictly 16..240) to eliminate illegal
#              super-black / super-white spikes, guards chroma saturation, and
#              stamps authoritative BT.709 TV bitstream metadata +faststart.
# Usage: ./ffpreset_60_broadcast_safe_legal_range_clamp.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, LUMA_MIN (16), LUMA_MAX (235), CHROMA_MAX (240), MAX_SAT (0.98), CRF (17)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
LUMA_MIN="${LUMA_MIN:-16}"
LUMA_MAX="${LUMA_MAX:-235}"
CHROMA_MIN="${CHROMA_MIN:-16}"
CHROMA_MAX="${CHROMA_MAX:-240}"
MAX_SAT="${MAX_SAT:-0.98}"
CRF="${CRF:-17}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Hard broadcast-safe clamp: Plane 1 = Y [16..235], Planes 2+4 (bitmask 6) = U/V [16..240] + BT.709 TV setparams
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,\
eq=saturation=${MAX_SAT},\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
format=yuv420p,\
limiter=min=${LUMA_MIN}:max=${LUMA_MAX}:planes=1,\
limiter=min=${CHROMA_MIN}:max=${CHROMA_MAX}:planes=6,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
