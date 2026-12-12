#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_58: Smooth Crossfade Seamless Loop Builder (任意片段无缝交叉淡化循环)
# Description: Transforms any 6s (or >=1.5s) video clip into a mathematically
#              seamless loop: probes exact duration & audio streams, moves the
#              clip seam inward by crossfading the tail `[D-F..D]` into the head
#              `[0..F]` via xfade (and matching acrossfade for audio when present)
#              so the final frame matches frame 0 identically with zero jump cut.
# Usage: ./ffpreset_58_smooth_crossfade_seamless_loop_builder.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, XFADE_DUR (1.0), XFADE_TYPE (fade), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
XFADE_DUR="${XFADE_DUR:-1.0}"
XFADE_TYPE="${XFADE_TYPE:-fade}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Probe total duration, FPS, and optional audio presence
DUR=$("$FFPROBE" -v error -show_entries format=duration -of csv=p=0 "$IN" | head -n 1)
HAS_AUDIO=$("$FFPROBE" -v error -select_streams a -show_entries stream=index -of csv=p=0 "$IN" | head -n 1 || true)

# Compute safe crossfade duration F <= 0.34 * D, offset = D - 2*F, loop_dur = D - F
read -r F_EFF OFFSET LOOP_DUR TAIL_END HEAD_END <<< "$(awk -v d="$DUR" -v f="$XFADE_DUR" 'BEGIN {
  if (d < 1.2) { d = 1.2 }
  maxf = d * 0.34
  if (f > maxf) f = maxf
  if (f < 0.25) f = 0.25
  offset = d - 2.0 * f
  if (offset < 0.1) offset = 0.1
  loop_dur = offset + f
  head_end = f + 0.08
  if (head_end > d) head_end = d
  printf "%.4f %.4f %.4f %.4f %.4f\n", f, offset, loop_dur, d, head_end
}')"

# Part A = [F..D] (starts at orig t=F), Part B = [0..F+eps] -> xfade blends tail into head so end == start
V_GRAPH="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,settb=AVTB,format=yuv420p,split=2[va_in][vb_in];\
[va_in]trim=start=${F_EFF}:end=${TAIL_END},setpts=PTS-STARTPTS[va];\
[vb_in]trim=start=0:end=${HEAD_END},setpts=PTS-STARTPTS[vb];\
[va][vb]xfade=transition=${XFADE_TYPE}:duration=${F_EFF}:offset=${OFFSET},\
trim=start=0:end=${LOOP_DUR},setpts=PTS-STARTPTS,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

if [[ -n "$HAS_AUDIO" ]]; then
  FILTER_COMPLEX="${V_GRAPH};\
[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asplit=2[aa_in][ab_in];\
[aa_in]atrim=start=${F_EFF}:end=${TAIL_END},asetpts=PTS-STARTPTS[aa];\
[ab_in]atrim=start=0:end=${HEAD_END},asetpts=PTS-STARTPTS[ab];\
[aa][ab]acrossfade=d=${F_EFF}:c1=tri:c2=tri,atrim=start=0:end=${LOOP_DUR},asetpts=PTS-STARTPTS[aout]"

  "$FFMPEG" -y -hide_banner -i "$IN" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "[aout]" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 \
    -movflags +faststart "$OUT"
else
  "$FFMPEG" -y -hide_banner -i "$IN" \
    -filter_complex "$V_GRAPH" \
    -map "[vout]" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -movflags +faststart "$OUT"
fi
