#!/usr/bin/env bash
set -euo pipefail
# Golden Hour Warm 35mm 250D Daylight + Peach-Amber Halation + Smooth Gate Weave
# Usage: ./grade_pipe_07_golden_hour_warm_35mm.sh <input.mp4> <output.mp4>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

LUT_REL="06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_05_自然风光落日流金_GoldenHourSunset.cube"
LUT_PATH="$ROOT_DIR/$LUT_REL"
GRAIN_9X16="film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4"
GRAIN_16X9="film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4"
HALATION_OPACITY="${HALATION_OPACITY:-0.35}"
GRAIN_OPACITY="${GRAIN_OPACITY:-0.31}"

IFS=, read -r W H FPS < <("$FFPROBE" -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$IN")
PW=$((W + 8))
PH=$((H + 8))

if [[ "$H" -gt "$W" ]]; then
  GRAIN_PATH="$SCRIPT_DIR/$GRAIN_9X16"
else
  GRAIN_PATH="$SCRIPT_DIR/$GRAIN_16X9"
fi

FILTER="[0:v]setpts=PTS-STARTPTS,lut3d=file='${LUT_PATH}':interp=tetrahedral,format=gbrp,split=2[base_rgb][hi_src];\
[hi_src]lutrgb=r='if(gt(val,198),(val-198)*3.8,0)':g='if(gt(val,214),(val-214)*2.4,0)':b=0,extractplanes=r+g+b[hr][hg][hb];\
[hr]gblur=sigma=20:steps=2[hr_b];\
[hg]gblur=sigma=14:steps=2[hg_b];\
[hb]null[hb_b];\
[hr_b][hg_b][hb_b]mergeplanes=0x102000:gbrp[halo_rgb];\
[base_rgb][halo_rgb]blend=all_mode=screen:all_opacity=${HALATION_OPACITY}[halated];\
[1:v]fps=${FPS},scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},format=gbrp,setpts=PTS-STARTPTS[grain_rgb];\
[halated][grain_rgb]blend=all_mode=overlay:all_opacity=${GRAIN_OPACITY}:shortest=1[grained];\
[grained]scale=${PW}:${PH}:flags=lanczos,\
crop=${W}:${H}:'(in_w-out_w)/2+1.1*sin(2*PI*t*1.3+0.4)+0.4*cos(2*PI*t*4.2)':'(in_h-out_h)/2+0.9*cos(2*PI*t*1.1+0.9)+0.3*sin(2*PI*t*3.7)',\
scale=in_color_matrix=bt709:out_color_matrix=bt709:in_range=full:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -loglevel error \
  -i "$IN" \
  -stream_loop -1 -i "$GRAIN_PATH" \
  -filter_complex "$FILTER" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a copy -movflags +faststart "$OUT"
