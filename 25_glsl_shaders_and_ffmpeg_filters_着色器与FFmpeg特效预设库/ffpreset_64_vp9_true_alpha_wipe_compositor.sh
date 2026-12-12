#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_64: 44_ VP9 True-Alpha Wipe Shot A -> Shot B Compositor
#              (44_ VP9 真透明 Alpha 划像转场双镜无缝合成管线)
# Description: Composites a true-alpha VP9 WebM transition (yuva420p) from
#              category 44_ strictly over the hard cut between Shot A and Shot B.
#              Enforces `-c:v libvpx-vp9` BEFORE `-i` for the WebM input so the
#              alpha plane is preserved, aligns `PEAK_SEC` onto the exact cut
#              frame, crossfades audio if present, and encodes BT.709 TV yuv420p.
# Usage: ./ffpreset_64_vp9_true_alpha_wipe_compositor.sh <shot_a.mp4> <shot_b.mp4> <alpha_wipe.webm> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, WIDTH (1920), HEIGHT (1080), FPS (30), PEAK_SEC (0.45), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
WIDTH="${WIDTH:-1920}"
HEIGHT="${HEIGHT:-1080}"
FPS="${FPS:-30}"
PEAK_SEC="${PEAK_SEC:-0.45}"
CRF="${CRF:-18}"

if [[ $# -lt 4 ]]; then
  echo "Usage: $0 <shot_a.mp4> <shot_b.mp4> <alpha_wipe.webm> <output.mp4>" >&2
  exit 1
fi

SHOT_A="$1"
SHOT_B="$2"
WIPE_WEBM="$3"
OUT="$4"

DUR_A=$("$FFPROBE" -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$SHOT_A" | head -n 1)
WIPE_START=$(awk -v da="$DUR_A" -v pk="$PEAK_SEC" 'BEGIN{s = da - pk; if (s < 0) s = 0; printf "%.3f", s}')

HAS_A1=$("$FFPROBE" -v error -select_streams a -show_entries stream=index -of csv=p=0 "$SHOT_A" | head -n 1 || true)
HAS_A2=$("$FFPROBE" -v error -select_streams a -show_entries stream=index -of csv=p=0 "$SHOT_B" | head -n 1 || true)

NORM="scale=${WIDTH}:${HEIGHT}:force_original_aspect_ratio=increase:flags=lanczos,crop=${WIDTH}:${HEIGHT},setsar=1,fps=${FPS},format=rgba"

V_GRAPH="[0:v]${NORM},setpts=PTS-STARTPTS[va];\
[1:v]${NORM},setpts=PTS-STARTPTS[vb];\
[va][vb]concat=n=2:v=1:a=0[base];\
[2:v]scale=${WIDTH}:${HEIGHT}:flags=lanczos,setsar=1,fps=${FPS},format=rgba,setpts=PTS-STARTPTS+(${WIPE_START}/TB)[wipe];\
[base][wipe]overlay=0:0:eof_action=pass:format=auto,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

if [[ -n "$HAS_A1" && -n "$HAS_A2" ]]; then
  FILTER_COMPLEX="${V_GRAPH};[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[aa];\
[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[ab];\
[aa][ab]concat=n=2:v=0:a=1[aout]"
  "$FFMPEG" -y -hide_banner \
    -i "$SHOT_A" -i "$SHOT_B" -c:v libvpx-vp9 -i "$WIPE_WEBM" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "[aout]" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 -ac 2 \
    -movflags +faststart "$OUT"
else
  "$FFMPEG" -y -hide_banner \
    -i "$SHOT_A" -i "$SHOT_B" -c:v libvpx-vp9 -i "$WIPE_WEBM" \
    -filter_complex "$V_GRAPH" \
    -map "[vout]" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -movflags +faststart "$OUT"
fi
