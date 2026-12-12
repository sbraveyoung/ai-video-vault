#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_42: Cyber Matrix Scanline & Teal Edge Boost (赛博矩阵扫描青刃)
# Description: Futuristic cyberpunk CRT/HUD styling: isolates sharp structural
#              edges via Sobel edge detection, tints edges neon cyan-teal with
#              phosphor bloom, grades base shadows deep matrix-emerald, and
#              superimposes subtle fine horizontal scanlines in RGB gbrp.
# Usage: ./ffpreset_42_cyber_matrix_scanline_teal_edge_boost.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, EDGE_OPACITY (0.34), SCAN_STR (0.14), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
EDGE_OPACITY="${EDGE_OPACITY:-0.34}"
SCAN_STR="${SCAN_STR:-0.14}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

# Dual-path: cyber teal-emerald base grade + glowing Sobel teal wireframe edge boost + fine CRT scanlines
FILTER_COMPLEX="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,format=gbrp,split=2[base_in][edge_in];\
[base_in]colorchannelmixer=.72:.10:.05:0:.04:1.06:.10:0:.02:.18:1.12:0,\
curves=r='0/0 0.5/0.40 1/0.92':g='0/0.015 0.5/0.54 1/0.99':b='0/0.025 0.5/0.56 1/1',\
eq=contrast=1.10:saturation=1.06[cyber_base];\
[edge_in]edgedetect=low=0.09:high=0.22:mode=wires,format=gbrp,\
colorchannelmixer=0.10:0.12:0.08:0:0.42:0.96:0.42:0:0.45:0.88:1.00:0,\
gblur=sigma=1.6:steps=1[teal_edges];\
[cyber_base][teal_edges]blend=all_mode=screen:all_opacity=${EDGE_OPACITY},\
format=yuv420p,\
geq=lum='lum(X,Y)*(1-${SCAN_STR}*mod(Y,2))':cb='cb(X,Y)':cr='cr(X,Y)',\
unsharp=3:3:0.55:3:3:0.0,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[vout]" -map "0:a?" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart "$OUT"
