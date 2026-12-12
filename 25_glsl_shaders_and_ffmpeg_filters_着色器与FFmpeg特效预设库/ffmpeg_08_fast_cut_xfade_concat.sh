#!/usr/bin/env bash
set -euo pipefail
# Concatenate 2+ Video Clips with Smooth xfade Transitions (fade, wipeleft, smoothleft, circleopen, dissolve)
# Usage: ./ffmpeg_08_fast_cut_xfade_concat.sh <out.mp4> <fade_sec=0.4> <xfade_type=fade> <clip1> <clip2> [...]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
if [[ $# -lt 5 ]]; then
  echo "Usage: $0 <out.mp4> <fade_sec> <transition> <clip1> <clip2> [clip3 ...]" >&2
  exit 1
fi
OUT="$1"; FADE="$2"; TRANS="$3"; shift 3
CLIPS=("$@")

ARGS=()
for c in "${CLIPS[@]}"; do ARGS+=(-i "$c"); done

FC=$(python3 - "$FFPROBE" "$FADE" "$TRANS" "${CLIPS[@]}" <<'PY'
import subprocess, sys
ffprobe, fade, trans, *clips = sys.argv[1:]
fade_f = float(fade)
durs = []
for c in clips:
    out = subprocess.check_output([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", c], text=True).strip()
    durs.append(float(out))
parts = []
for i in range(len(clips)):
    parts.append(f"[{i}:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p,settb=AVTB[v{i}]")
prev = "v0"
offset = durs[0] - fade_f
for i in range(1, len(clips)):
    nxt = f"x{i}" if i < len(clips) - 1 else "vout"
    parts.append(f"[{prev}][v{i}]xfade=transition={trans}:duration={fade_f:.3f}:offset={max(0.0, offset):.3f}[{nxt}]")
    prev = nxt
    offset += durs[i] - fade_f
print(";".join(parts))
PY
)

"$FFMPEG" -y -hide_banner "${ARGS[@]}" -filter_complex "$FC" \
  -map "[vout]" -an -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart "$OUT"
