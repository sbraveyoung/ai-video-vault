#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_67: 34_ 35mm Film Grain & Warm Halation RGB Screen Chain
#              (34_ 35mm 电影胶片颗粒与暖红晕 RGB 滤色精修链)
# Description: Cinema 35mm photochemical finishing chain: isolates specular
#              highlights, tints warm red-orange emulsion scatter, applies wide
#              Gaussian diffusion, and composites via true RGB `format=gbrp`
#              `blend=all_mode=screen` (preventing YUV black-level lift). Adds
#              organic temporal 35mm film grain (or screens an optional 34_
#              black-bg film plate via `GRAIN_OVERLAY`) into BT.709 TV yuv420p.
# Usage: ./ffpreset_67_35mm_film_grain_warm_halation_chain.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, HALATION_OPACITY (0.38), HALATION_SIGMA (14), GRAIN_STR (7), GRAIN_OVERLAY, CRF (17)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
HALATION_OPACITY="${HALATION_OPACITY:-0.38}"
HALATION_SIGMA="${HALATION_SIGMA:-14}"
GRAIN_STR="${GRAIN_STR:-7}"
GRAIN_OVERLAY="${GRAIN_OVERLAY:-}"
CRF="${CRF:-17}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

BASE_HAL="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,split=2[main_in][hi_src];\
[hi_src]format=gbrp,lutrgb=r='clip((val-175)*3.2,0,255)':g='clip((val-195)*1.4,0,255)':b='clip((val-225)*0.4,0,255)',\
gblur=sigma=${HALATION_SIGMA}:steps=2[halo_rgb];\
[main_in]format=gbrp[main_rgb];\
[main_rgb][halo_rgb]blend=all_mode=screen:all_opacity=${HALATION_OPACITY}[hal_done]"

if [[ -n "$GRAIN_OVERLAY" && -f "$GRAIN_OVERLAY" ]]; then
  FILTER_COMPLEX="${BASE_HAL};\
[1:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp[pl_raw];\
[pl_raw][hal_done]scale2ref=iw:ih[pl_sz][hal_ref];\
[hal_ref][pl_sz]blend=all_mode=screen:all_opacity=0.45:shortest=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

  "$FFMPEG" -y -hide_banner -i "$IN" -stream_loop -1 -i "$GRAIN_OVERLAY" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "0:a?" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 -ac 2 \
    -movflags +faststart "$OUT"
else
  FILTER_COMPLEX="${BASE_HAL};\
[hal_done]scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
format=yuv420p,noise=alls=${GRAIN_STR}:allf=t+u,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[vout]"

  "$FFMPEG" -y -hide_banner -i "$IN" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "0:a?" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 192k -ar 48000 -ac 2 \
    -movflags +faststart "$OUT"
fi
