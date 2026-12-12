#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_68: Multi-Aspect 16:9 -> 16:9 + 9:16 + 1:1 Batch Delivery Encoder
#              (全平台多画幅 16:9 / 9:16 / 1:1 单遍并行母带分发管线)
# Description: Decodes one master source once via FFmpeg `split=3` and encodes
#              three platform-ready deliverables in parallel:
#                1) `<base>_16x9_1920x1080.mp4` (YouTube / Bilibili widescreen)
#                2) `<base>_9x16_1080x1920.mp4` (Douyin / Reels vertical)
#                3) `<base>_1x1_1080x1080.mp4`  (Xiaohongshu / Feed square)
#              All outputs enforce BT.709 TV yuv420p H.264 High +faststart.
# Usage: ./ffpreset_68_multi_aspect_batch_delivery_encoder.sh <input.mp4> <output_dir> [base_name]
# Env Overrides: FFMPEG_BIN, VERT_MODE (crop|blurpad), CRF (18), PRESET (medium)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
VERT_MODE="${VERT_MODE:-crop}"
CRF="${CRF:-18}"
PRESET="${PRESET:-medium}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output_dir> [base_name]" >&2
  exit 1
fi

IN="$1"
OUT_DIR="$2"
BASE="${3:-$(basename "${IN%.*}")}"
mkdir -p "$OUT_DIR"

BT709_TAIL="setsar=1,scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p"

if [[ "$VERT_MODE" == "blurpad" ]]; then
  VERT_CHAIN="[s2]split=2[vb_src][vf_src];\
[vb_src]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,gblur=sigma=24,eq=brightness=-0.1[vb];\
[vf_src]scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos[vf];\
[vb][vf]overlay=(W-w)/2:(H-h)/2,${BT709_TAIL}[v9x16]"
else
  VERT_CHAIN="[s2]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,${BT709_TAIL}[v9x16]"
fi

FILTER_COMPLEX="[0:v]split=3[s1][s2][s3];\
[s1]scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,${BT709_TAIL}[v16x9];\
${VERT_CHAIN};\
[s3]scale=1080:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1080,${BT709_TAIL}[v1x1]"

COMMON_ENC=(-c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset "$PRESET"
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv
  -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart)

"$FFMPEG" -y -hide_banner -i "$IN" \
  -filter_complex "$FILTER_COMPLEX" \
  -map "[v16x9]" -map "0:a?" "${COMMON_ENC[@]}" "${OUT_DIR}/${BASE}_16x9_1920x1080.mp4" \
  -map "[v9x16]" -map "0:a?" "${COMMON_ENC[@]}" "${OUT_DIR}/${BASE}_9x16_1080x1920.mp4" \
  -map "[v1x1]"  -map "0:a?" "${COMMON_ENC[@]}" "${OUT_DIR}/${BASE}_1x1_1080x1080.mp4"
