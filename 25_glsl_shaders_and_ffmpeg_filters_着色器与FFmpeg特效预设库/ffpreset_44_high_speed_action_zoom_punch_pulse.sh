#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_44: High-Speed Action Dynamic Zoom-Punch Pulse (动作燃点动态冲击推镜)
# Description: Energetic beat-synchronized zoom-punch motion filter for action
#              edits, music promos, and short-drama impact hits: probes native
#              dimensions & frame rate, drives a sharp exponential zoom-in pulse
#              every PULSE_BEAT_SEC seconds via zoompan, adds punchy midtone
#              micro-contrast, and delivers strict BT.709 TV H.264 High output.
# Usage: ./ffpreset_44_high_speed_action_zoom_punch_pulse.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, ZOOM_DEPTH (0.14), PULSE_FRAMES (18), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
ZOOM_DEPTH="${ZOOM_DEPTH:-0.14}"
PULSE_FRAMES="${PULSE_FRAMES:-18}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Probe native stream dimensions & frame rate so zoompan locks exact aspect & cadence
PROBE_LINE=$("$FFPROBE" -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate \
  -of csv=p=0 "$IN" | head -n 1)
IFS=',' read -r RAW_W RAW_H RAW_FPS <<< "$PROBE_LINE"
OUT_W=$(( (RAW_W / 2) * 2 ))
OUT_H=$(( (RAW_H / 2) * 2 ))
OUT_FPS="${RAW_FPS:-30}"

# Sharp 6th-power sine pulse mimics kinetic action zoom-punch with smooth return to 1.0x
FILTER_COMPLEX="[0:v]scale=${OUT_W}:${OUT_H}:flags=lanczos,setsar=1,\
zoompan=z='1+${ZOOM_DEPTH}*pow(abs(sin(PI*in/${PULSE_FRAMES})),6)':\
x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':\
d=1:s=${OUT_W}x${OUT_H}:fps=${OUT_FPS},\
unsharp=5:5:0.75:5:5:0.0,\
eq=contrast=1.08:saturation=1.06,\
vignette=angle=PI/4.0:mode=forward,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
