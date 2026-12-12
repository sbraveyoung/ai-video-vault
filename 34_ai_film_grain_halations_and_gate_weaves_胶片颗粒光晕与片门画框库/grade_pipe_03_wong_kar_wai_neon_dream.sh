#!/usr/bin/env bash
set -euo pipefail
# Wong Kar-Wai Neon Dream + Lush Crimson-Amber Halation + High-ISO Chroma Grain
# Usage: ./grade_pipe_03_wong_kar_wai_neon_dream.sh <input.mp4> <output.mp4>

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

LUT_REL="06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_23_王家卫霓虹绿黄港风_WKW_NeonGreen.cube"
LUT_PATH="$ROOT_DIR/$LUT_REL"
GRAIN_9X16="film_09_高感电影彩色乳剂噪点颗粒_HighISOChromaGrain_9x16_4s.mp4"
GRAIN_16X9="film_10_高感电影彩色乳剂噪点颗粒_HighISOChromaGrain_16x9_4s.mp4"
HALATION_OPACITY="${HALATION_OPACITY:-0.44}"
GRAIN_OPACITY="${GRAIN_OPACITY:-0.35}"

IFS=, read -r W H FPS < <("$FFPROBE" -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$IN")
PW=$((W + 10))
PH=$((H + 10))

if [[ "$H" -gt "$W" ]]; then
  GRAIN_PATH="$SCRIPT_DIR/$GRAIN_9X16"
else
  GRAIN_PATH="$SCRIPT_DIR/$GRAIN_16X9"
fi

FILTER="[0:v]setpts=PTS-STARTPTS,lut3d=file='${LUT_PATH}':interp=tetrahedral,format=gbrp,split=2[base_rgb][hi_src];\
[hi_src]lutrgb=r='if(gt(val,185),(val-185)*3.6,0)':g='if(gt(val,210),(val-210)*1.9,0)':b=0,extractplanes=r+g+b[hr][hg][hb];\
[hr]gblur=sigma=24:steps=2[hr_b];\
[hg]gblur=sigma=15:steps=2[hg_b];\
[hb]null[hb_b];\
[hr_b][hg_b][hb_b]mergeplanes=0x102000:gbrp[halo_rgb];\
[base_rgb][halo_rgb]blend=all_mode=screen:all_opacity=${HALATION_OPACITY}[halated];\
[1:v]fps=${FPS},scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},format=gbrp,setpts=PTS-STARTPTS[grain_rgb];\
[halated][grain_rgb]blend=all_mode=overlay:all_opacity=${GRAIN_OPACITY}:shortest=1[grained];\
[grained]scale=${PW}:${PH}:flags=lanczos,\
crop=${W}:${H}:'(in_w-out_w)/2+1.8*sin(2*PI*t*1.2+0.5)+0.7*cos(2*PI*t*3.9)':'(in_h-out_h)/2+1.6*cos(2*PI*t*1.1+0.9)+0.6*sin(2*PI*t*4.3)',\
scale=in_color_matrix=bt709:out_color_matrix=bt709:in_range=full:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -loglevel error \
  -i "$IN" \
  -stream_loop -1 -i "$GRAIN_PATH" \
  -filter_complex "$FILTER" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a copy -movflags +faststart "$OUT"
