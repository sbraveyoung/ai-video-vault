#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_40: EBU R128 Broadcast Dual-Pass Loudness + BT.709 Video Master
#              (广播级双遍EBU R128响度与BT.709成片母带管线)
# Description: Full delivery mastering pipeline combining strict Rec.709 TV
#              range H.264 High yuv420p +faststart video standardization with
#              true dual-pass linear EBU R128 loudness normalization (-14 LUFS /
#              -1.5 dBTP / LRA 11, 48kHz stereo AAC 256k). Gracefully handles
#              silent or video-only inputs without failing.
# Usage: ./ffpreset_40_ebu_r128_dualpass_bt709_master.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, PYTHON_BIN, TARGET_I (-14), TARGET_TP (-1.5), TARGET_LRA (11), CRF (17)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
PYTHON_BIN="${PYTHON_BIN:-/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python}"
if [[ ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="$(command -v python3)"
fi

TARGET_I="${TARGET_I:--14}"
TARGET_TP="${TARGET_TP:--1.5}"
TARGET_LRA="${TARGET_LRA:-11}"
CRF="${CRF:-17}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

VCHAIN="scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p"
HAS_AUDIO=$("$FFPROBE" -v error -select_streams a -show_entries stream=index -of csv=p=0 "$IN" | head -n 1 || true)

if [[ -z "$HAS_AUDIO" ]]; then
  "$FFMPEG" -y -hide_banner -i "$IN" \
    -vf "$VCHAIN" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -movflags +faststart "$OUT"
  exit 0
fi

# Pass 1: Measure integrated loudness, true peak, LRA, threshold, and offset
PASS1_LOG=$("$FFMPEG" -hide_banner -i "$IN" \
  -vn -af "loudnorm=I=${TARGET_I}:TP=${TARGET_TP}:LRA=${TARGET_LRA}:print_format=json" \
  -f null - 2>&1 || true)

AF_PASS2=$("$PYTHON_BIN" -B -c '
import json, math, re, sys
log = sys.stdin.read()
ti, ttp, tlra = sys.argv[1], sys.argv[2], sys.argv[3]
matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", log, flags=re.DOTALL)
if not matches:
    print(f"loudnorm=I={ti}:TP={ttp}:LRA={tlra}")
    raise SystemExit(0)
d = json.loads(matches[-1])
try:
    vals = [float(d[k]) for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")]
    if not all(math.isfinite(v) for v in vals):
        raise ValueError("non-finite")
    mi, mtp, mlra, mth, off = d["input_i"], d["input_tp"], d["input_lra"], d["input_thresh"], d["target_offset"]
    print(
        f"loudnorm=I={ti}:TP={ttp}:LRA={tlra}"
        f":measured_I={mi}:measured_TP={mtp}"
        f":measured_LRA={mlra}:measured_thresh={mth}"
        f":offset={off}:linear=true:print_format=summary"
    )
except Exception:
    print(f"loudnorm=I={ti}:TP={ttp}:LRA={tlra}")
' "$TARGET_I" "$TARGET_TP" "$TARGET_LRA" <<< "$PASS1_LOG")

# Pass 2: Linear broadcast loudness mastering + strict BT.709 TV H.264 High delivery encode
"$FFMPEG" -y -hide_banner -i "$IN" \
  -vf "$VCHAIN" \
  -af "$AF_PASS2" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -ar 48000 -ac 2 -c:a aac -b:a 256k \
  -movflags +faststart "$OUT"
