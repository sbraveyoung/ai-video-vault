#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_34: Retro VHS Tracking Jitter & Chroma Lag (复古VHS磁带抖动与色度延迟)
# Description: Analog VHS tape emulation: soft horizontal bandwidth rolloff,
#              asymmetric U/V chromashift color bleed, subtle per-frame vertical
#              head-tracking jitter via crop expression, magnetic tape snow noise,
#              and warm-magenta vintage color drift.
# Usage: ./ffpreset_34_retro_vhs_tracking_chroma_lag.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, CHROMA_SHIFT (6), TAPE_NOISE (16), JITTER_PX (3), CRF (19)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
CHROMA_SHIFT="${CHROMA_SHIFT:-6}"
TAPE_NOISE="${TAPE_NOISE:-16}"
JITTER_PX="${JITTER_PX:-3}"
CRF="${CRF:-19}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

IFS=, read -r RAW_W RAW_H < <("$FFPROBE" -v error -select_streams v:0 \
  -show_entries stream=width,height -of csv=p=0 "$IN" | head -n 1)
OUT_W=$(( (RAW_W / 2) * 2 ))
OUT_H=$(( (RAW_H / 2) * 2 ))
PAD_X=$(( JITTER_PX * 2 ))
PAD_Y=$(( JITTER_PX * 2 ))

# Soften horizontal luma (VHS ~240 TVL), lag Cb/Cr chroma, add sinusoidal tape-head tracking jitter
FILTER_COMPLEX="[0:v]scale=${OUT_W}:${OUT_H}:flags=lanczos,setsar=1,\
scale='trunc(iw*0.55/2)*2':ih:flags=bilinear,scale=${OUT_W}:${OUT_H}:flags=bilinear,\
chromashift=cbh=-${CHROMA_SHIFT}:crh=${CHROMA_SHIFT}:cbv=1:crv=-1:edge=smear,\
pad=w=${OUT_W}+${PAD_X}:h=${OUT_H}+${PAD_Y}:x=${JITTER_PX}:y=${JITTER_PX}:color=black,\
crop=w=${OUT_W}:h=${OUT_H}:x='${JITTER_PX}+trunc(${JITTER_PX}*sin(n*1.9)*cos(n*0.43))':y='${JITTER_PX}+trunc((${JITTER_PX}/2)*sin(n*3.1))',\
eq=contrast=0.95:saturation=0.86:brightness=0.02,\
colorbalance=rs=0.04:gs=-0.02:bs=0.05:rh=0.03:gh=0.0:bh=-0.03,\
noise=c0s=${TAPE_NOISE}:c1s=10:c2s=10:allf=t+u,\
vignette=angle=PI/4.5,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
