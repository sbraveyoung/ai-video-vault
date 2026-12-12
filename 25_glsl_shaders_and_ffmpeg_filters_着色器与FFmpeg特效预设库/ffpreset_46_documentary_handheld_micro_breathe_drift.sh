#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_46: Documentary Handheld Micro-Breathe Camera Drift (纪实手持微呼吸运镜)
# Description: Organic cinéma-vérité handheld camera feel for static or locked
#              shots: upscales into an 8% overscan safety buffer, applies gentle
#              multi-harmonic micro-roll & horizontal/vertical breathing drift
#              with zero black edge reveal, and encodes strict BT.709 TV H.264.
# Usage: ./ffpreset_46_documentary_handheld_micro_breathe_drift.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, DRIFT_AMP (0.30), ROLL_RAD (0.0042), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
DRIFT_AMP="${DRIFT_AMP:-0.30}"
ROLL_RAD="${ROLL_RAD:-0.0042}"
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
# 8% overscan guarantees zero black corner exposure during micro-roll + breathing drift
OV_W=$(( ((OUT_W * 108) / 100 / 2) * 2 ))
OV_H=$(( ((OUT_H * 108) / 100 / 2) * 2 ))

FILTER_COMPLEX="[0:v]scale=${OV_W}:${OV_H}:flags=lanczos,setsar=1,\
rotate='${ROLL_RAD}*(0.65*sin(t*0.92)+0.35*cos(t*2.18))':ow=iw:oh=ih:fillcolor=black,\
crop=w=${OUT_W}:h=${OUT_H}:\
x='(in_w-out_w)/2+(in_w-out_w)*${DRIFT_AMP}*(0.62*sin(t*1.15)+0.38*cos(t*2.41))':\
y='(in_h-out_h)/2+(in_h-out_h)*${DRIFT_AMP}*(0.58*cos(t*0.87)+0.42*sin(t*1.94))',\
eq=contrast=1.03:saturation=0.98,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
