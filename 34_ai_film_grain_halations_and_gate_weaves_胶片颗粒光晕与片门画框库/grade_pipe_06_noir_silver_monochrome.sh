#!/usr/bin/env bash
set -euo pipefail
# Classic Noir Silver-Halide Monochrome + Silver Highlight Bloom + 16mm Mono Grain
# Usage: ./grade_pipe_06_noir_silver_monochrome.sh <input.mp4> <output.mp4>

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

LUT_REL="06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_95_卤化银经典黑白黑色电影调_SilverHalideNoir.cube"
LUT_PATH="$ROOT_DIR/$LUT_REL"
GRAIN_9X16="film_07_16mm粗犷黑白纪实银盐颗粒_16mmGrittyMono_9x16_4s.mp4"
GRAIN_16X9="film_08_16mm粗犷黑白纪实银盐颗粒_16mmGrittyMono_16x9_4s.mp4"
HALATION_OPACITY="${HALATION_OPACITY:-0.30}"
GRAIN_OPACITY="${GRAIN_OPACITY:-0.42}"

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
[hi_src]lutrgb=r='if(gt(val,205),(val-205)*3.4,0)':g='if(gt(val,205),(val-205)*3.4,0)':b='if(gt(val,205),(val-205)*3.4,0)',extractplanes=r+g+b[hr][hg][hb];\
[hr]gblur=sigma=16:steps=2[hr_b];\
[hg]gblur=sigma=16:steps=2[hg_b];\
[hb]gblur=sigma=16:steps=2[hb_b];\
[hr_b][hg_b][hb_b]mergeplanes=0x102000:gbrp[halo_rgb];\
[base_rgb][halo_rgb]blend=all_mode=screen:all_opacity=${HALATION_OPACITY}[halated];\
[1:v]fps=${FPS},scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},format=gbrp,setpts=PTS-STARTPTS[grain_rgb];\
[halated][grain_rgb]blend=all_mode=overlay:all_opacity=${GRAIN_OPACITY}:shortest=1[grained];\
[grained]scale=${PW}:${PH}:flags=lanczos,\
crop=${W}:${H}:'(in_w-out_w)/2+1.5*sin(2*PI*t*1.6+0.1)+0.6*cos(2*PI*t*4.9)':'(in_h-out_h)/2+1.3*cos(2*PI*t*1.4+0.7)+0.5*sin(2*PI*t*4.4)',\
scale=in_color_matrix=bt709:out_color_matrix=bt709:in_range=full:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -loglevel error \
  -i "$IN" \
  -stream_loop -1 -i "$GRAIN_PATH" \
  -filter_complex "$FILTER" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a copy -movflags +faststart "$OUT"
