#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_65: 36_ afir Stereo Convolution Room Reverb Processor
#              (36_ 立体声脉冲响应 afir 空间卷积混响渲染管线)
# Description: Applies real stereo impulse-response (IR) convolution reverb from
#              category 36_ onto audio or video+audio footage using FFmpeg
#              `afir` with independent dry/wet gain control, sub-85Hz rumble
#              highpass cleanup, and peak-safe `alimiter`. Auto-detects audio-
#              only WAV output vs MP4 BT.709 TV video+audio delivery.
# Usage: ./ffpreset_65_afir_stereo_convolution_room_reverb.sh <input_media> <ir_stereo.wav> <output_media>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, DRY_GAIN (1.0), WET_GAIN (0.45), HP_HZ (85), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
DRY_GAIN="${DRY_GAIN:-1.0}"
WET_GAIN="${WET_GAIN:-0.45}"
HP_HZ="${HP_HZ:-85}"
CRF="${CRF:-18}"

if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <input_media> <ir_stereo.wav> <output_media>" >&2
  exit 1
fi

IN="$1"
IR_WAV="$2"
OUT="$3"

HAS_VIDEO=$("$FFPROBE" -v error -select_streams v -show_entries stream=index -of csv=p=0 "$IN" | head -n 1 || true)

A_GRAPH="[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,highpass=f=${HP_HZ},asplit=2[dry_src][wet_in];\
[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[ir_st];\
[wet_in][ir_st]afir=dry=0:wet=10[wet_conv];\
[dry_src]volume=${DRY_GAIN}[dry_g];\
[wet_conv]volume=${WET_GAIN}[wet_g];\
[dry_g][wet_g]amix=inputs=2:duration=first:normalize=0:dropout_transition=0,\
alimiter=limit=0.89:attack=5:release=50[aout]"

if [[ -n "$HAS_VIDEO" && "${OUT##*.}" != "wav" ]]; then
  V_GRAPH="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"
  "$FFMPEG" -y -hide_banner -i "$IN" -i "$IR_WAV" \
    -filter_complex "${V_GRAPH};${A_GRAPH}" \
    -map "[vout]" -map "[aout]" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 256k -ar 48000 -ac 2 \
    -movflags +faststart "$OUT"
else
  "$FFMPEG" -y -hide_banner -i "$IN" -i "$IR_WAV" \
    -filter_complex "$A_GRAPH" \
    -map "[aout]" -ar 48000 -ac 2 "$OUT"
fi
