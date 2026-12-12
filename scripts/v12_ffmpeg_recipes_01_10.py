#!/usr/bin/env python3
"""Generate executable macOS FFmpeg recipes ffmpeg_01..ffmpeg_10.sh."""
from __future__ import annotations

import os
from pathlib import Path

OUT_DIR = Path("/Users/sbraveyoung/Downloads/AI/video/25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库")

RECIPES_01_10: list[dict] = [
    {
        "id": "ffmpeg_01",
        "file": "ffmpeg_01_ebu_r128_loudness_14lufs.sh",
        "title_zh": "EBU R128 双遍响度标准化 (-14 LUFS)",
        "title_en": "EBU R128 Two-Pass Loudness Normalization (-14 LUFS)",
        "category": "Audio Mastering",
        "filters": ["loudnorm"],
        "usage": "./ffmpeg_01_ebu_r128_loudness_14lufs.sh <input.mp4|wav> <output.mp4|wav>",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# EBU R128 Two-Pass Loudness Normalization (-14 LUFS / -1.0 dBTP / LRA 11)
# Usage: ./ffmpeg_01_ebu_r128_loudness_14lufs.sh <input> <output>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input_media> <output_media>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

JSON=$("$FFMPEG" -hide_banner -i "$IN" \\
  -af "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json" \\
  -f null - 2>&1 | awk '/\\{/,/\\}/')

eval "$(python3 -c '
import json, sys
d = json.loads(sys.stdin.read())
for k, v in [("MI","input_i"),("MTP","input_tp"),("MLRA","input_lra"),("MTH","input_thresh"),("OFF","target_offset")]:
    print(f"{k}={d[v]}")
' <<< "$JSON")"

"$FFMPEG" -y -hide_banner -i "$IN" -c:v copy \\
  -af "loudnorm=I=-14:TP=-1.0:LRA=11:measured_I=${MI}:measured_TP=${MTP}:measured_LRA=${MLRA}:measured_thresh=${MTH}:offset=${OFF}:linear=true:print_format=summary" \\
  -ar 48000 -c:a aac -b:a 256k -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_02",
        "file": "ffmpeg_02_60fps_smooth_interpolation.sh",
        "title_zh": "60fps 光流丝滑补帧插值",
        "title_en": "60fps Smooth Motion-Compensated Interpolation",
        "category": "Frame Rate & Time",
        "filters": ["minterpolate"],
        "usage": "./ffmpeg_02_60fps_smooth_interpolation.sh <input.mp4> <output_60fps.mp4>",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Smooth 60fps Optical-Flow Motion Interpolation (MCI + AOBMC)
# Usage: ./ffmpeg_02_60fps_smooth_interpolation.sh <input.mp4> <output_60fps.mp4>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output_60fps.mp4>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

"$FFMPEG" -y -hide_banner -i "$IN" \\
  -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff" \\
  -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p \\
  -c:a copy -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_03",
        "file": "ffmpeg_03_lut_grain_halation_chain.sh",
        "title_zh": "3D LUT + 红橙光晕 Halation + 胶片颗粒链",
        "title_en": "3D LUT + Film Halation + Organic Grain Chain",
        "category": "Color & Film Look",
        "filters": ["lut3d", "gblur", "colorchannelmixer", "blend", "noise"],
        "usage": "./ffmpeg_03_lut_grain_halation_chain.sh <input.mp4> <grade.cube> <output.mp4> [grain_strength=8]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Cinema 3D LUT + Highlight Red-Orange Halation Bloom + 35mm Grain Finishing Chain
# Usage: ./ffmpeg_03_lut_grain_halation_chain.sh <input.mp4> <lut.cube> <output.mp4> [grain=8]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <input.mp4> <lut.cube> <output.mp4> [grain_strength=8]" >&2
  exit 1
fi
IN="$1"
LUT="$2"
OUT="$3"
GRAIN="${4:-8}"

"$FFMPEG" -y -hide_banner -i "$IN" \\
  -filter_complex "[0:v]lut3d=file='${LUT}':interp=tetrahedral,split=2[base][hi];\\
[hi]lutyuv=y='if(gt(val,205),val,0)',gblur=sigma=14,colorchannelmixer=rr=1.0:gg=0.28:bb=0.06[halo];\\
[base][halo]blend=all_mode=screen:all_opacity=0.38,noise=alls=${GRAIN}:allf=t+u[v]" \\
  -map "[v]" -map "0:a?" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_04",
        "file": "ffmpeg_04_split_screen_montage_2_4panel.sh",
        "title_zh": "2分屏 / 4宫格蒙太奇动态拼接",
        "title_en": "2-Panel or 4-Panel Split-Screen Montage",
        "category": "Layout & Compositing",
        "filters": ["scale", "crop", "hstack", "xstack"],
        "usage": "./ffmpeg_04_split_screen_montage_2_4panel.sh <out.mp4> <clip1> <clip2> [clip3 clip4]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# 2-Panel Side-by-Side (2 inputs) or 4-Panel 2x2 Grid (4 inputs) at 1920x1080
# Usage: ./ffmpeg_04_split_screen_montage_2_4panel.sh <out.mp4> <c1> <c2> [c3 c4]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -ne 3 && $# -ne 5 ]]; then
  echo "Usage (2-panel): $0 <out.mp4> <clip1> <clip2>" >&2
  echo "Usage (4-panel): $0 <out.mp4> <clip1> <clip2> <clip3> <clip4>" >&2
  exit 1
fi
OUT="$1"

if [[ $# -eq 3 ]]; then
  "$FFMPEG" -y -hide_banner -i "$2" -i "$3" \\
    -filter_complex "[0:v]scale=960:1080:force_original_aspect_ratio=increase,crop=960:1080,setsar=1[v0];\\
[1:v]scale=960:1080:force_original_aspect_ratio=increase,crop=960:1080,setsar=1[v1];\\
[v0][v1]hstack=inputs=2:shortest=1[v]" \\
    -map "[v]" -map "0:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUT"
else
  "$FFMPEG" -y -hide_banner -i "$2" -i "$3" -i "$4" -i "$5" \\
    -filter_complex "[0:v]scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1[v0];\\
[1:v]scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1[v1];\\
[2:v]scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1[v2];\\
[3:v]scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1[v3];\\
[v0][v1][v2][v3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0:shortest=1[v]" \\
    -map "[v]" -map "0:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUT"
fi
""",
    },
    {
        "id": "ffmpeg_05",
        "file": "ffmpeg_05_rounded_pip_overlay.sh",
        "title_zh": "圆角画中画 PIP 悬浮叠层",
        "title_en": "Rounded-Corner Picture-in-Picture (PIP) Overlay",
        "category": "Layout & Compositing",
        "filters": ["scale", "format", "geq", "overlay"],
        "usage": "./ffmpeg_05_rounded_pip_overlay.sh <main.mp4> <pip.mp4> <out.mp4> [pip_w=480] [radius=28]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Rounded-Corner Picture-in-Picture Overlay (bottom-right with 40px margin)
# Usage: ./ffmpeg_05_rounded_pip_overlay.sh <main.mp4> <pip.mp4> <out.mp4> [pip_w=480] [radius=28]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <main.mp4> <pip.mp4> <out.mp4> [pip_width=480] [corner_radius=28]" >&2
  exit 1
fi
MAIN="$1"
PIP="$2"
OUT="$3"
PW="${4:-480}"
R="${5:-28}"

"$FFMPEG" -y -hide_banner -i "$MAIN" -i "$PIP" \\
  -filter_complex "[1:v]scale=${PW}:-2,format=rgba,geq=lum='p(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='if(gt(abs(W/2-X),W/2-${R})*gt(abs(H/2-Y),H/2-${R}),if(lte(hypot(${R}-(W/2-abs(W/2-X)),${R}-(H/2-abs(H/2-Y))),${R}),255,0),255)'[pip];\\
[0:v][pip]overlay=W-w-40:H-h-40:shortest=1[v]" \\
  -map "[v]" -map "0:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_06",
        "file": "ffmpeg_06_audio_waveform_overlay.sh",
        "title_zh": "透明音频动态波形条叠加",
        "title_en": "Dynamic Audio Waveform Strip Overlay",
        "category": "Audio Visualization",
        "filters": ["showwaves", "colorkey", "overlay"],
        "usage": "./ffmpeg_06_audio_waveform_overlay.sh <video.mp4> <audio_or_same> <out.mp4> [hex_color=0x38bdf8]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Composite Real-Time Audio Waveform Strip at Bottom of Video
# Usage: ./ffmpeg_06_audio_waveform_overlay.sh <video.mp4> <audio.wav|mp4> <out.mp4> [color=0x38bdf8]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <video.mp4> <audio_source> <out.mp4> [hex_color=0x38bdf8]" >&2
  exit 1
fi
VID="$1"
AUD="$2"
OUT="$3"
COL="${4:-0x38bdf8}"

"$FFMPEG" -y -hide_banner -i "$VID" -i "$AUD" \\
  -filter_complex "[1:a]showwaves=s=1600x180:mode=cline:rate=30:colors=${COL}|0xf59e0b:scale=sqrt,format=rgba[wave];\\
[0:v][wave]overlay=(W-w)/2:H-h-48:shortest=1[v]" \\
  -map "[v]" -map "1:a" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_07",
        "file": "ffmpeg_07_reframe_9x16_frosted_blur.sh",
        "title_zh": "横屏转9比16竖屏毛玻璃背景重构",
        "title_en": "Landscape to 9:16 Vertical Frosted-Blur Reframe",
        "category": "Aspect & Platform Delivery",
        "filters": ["split", "scale", "crop", "gblur", "overlay"],
        "usage": "./ffmpeg_07_reframe_9x16_frosted_blur.sh <landscape_16x9.mp4> <vertical_9x16.mp4>",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Convert 16:9 Landscape Video to 1080x1920 (9:16) with Frosted Blurred Background
# Usage: ./ffmpeg_07_reframe_9x16_frosted_blur.sh <input_16x9.mp4> <output_9x16.mp4>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input_landscape.mp4> <output_9x16.mp4>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

"$FFMPEG" -y -hide_banner -i "$IN" \\
  -filter_complex "[0:v]split=2[bg][fg];\\
[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=32,eq=brightness=-0.08:saturation=0.88[bgb];\\
[fg]scale=1080:-2:flags=lanczos[fgs];\\
[bgb][fgs]overlay=(W-w)/2:(H-h)/2,setsar=1[v]" \\
  -map "[v]" -map "0:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_08",
        "file": "ffmpeg_08_fast_cut_xfade_concat.sh",
        "title_zh": "多段快剪平滑 xfade 转场拼接",
        "title_en": "Fast-Cut Multi-Clip xfade Transition Concat",
        "category": "Editing & Transitions",
        "filters": ["xfade", "acrossfade", "scale"],
        "usage": "./ffmpeg_08_fast_cut_xfade_concat.sh <out.mp4> <fade_sec> <transition> <clip1> <clip2> [clip3 ...]",
        "script": """#!/usr/bin/env bash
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

"$FFMPEG" -y -hide_banner "${ARGS[@]}" -filter_complex "$FC" \\
  -map "[vout]" -an -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_09",
        "file": "ffmpeg_09_reverse_boomerang_loop.sh",
        "title_zh": "正放倒放无缝回旋 Boomerang 循环",
        "title_en": "Forward-Reverse Seamless Boomerang Loop",
        "category": "Loops & Motion",
        "filters": ["split", "reverse", "concat"],
        "usage": "./ffmpeg_09_reverse_boomerang_loop.sh <input.mp4> <out_boomerang.mp4> [repeats=2]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Forward + Reverse Seamless Boomerang Loop Maker
# Usage: ./ffmpeg_09_reverse_boomerang_loop.sh <input.mp4> <out.mp4> [loop_count=2]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <out_boomerang.mp4> [repeats=2]" >&2
  exit 1
fi
IN="$1"
OUT="$2"
REPS="${3:-2}"

"$FFMPEG" -y -hide_banner -i "$IN" \\
  -filter_complex "[0:v]split=2[fwd][rev0];[rev0]reverse[rev];[fwd][rev]concat=n=2:v=1:a=0,loop=loop=$((REPS-1)):size=32767:start=0[v]" \\
  -map "[v]" -an -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_10",
        "file": "ffmpeg_10_speed_ramp_slowmo.sh",
        "title_zh": "分段变速慢动作 Speed-Ramp 曲线",
        "title_en": "Piecewise Speed-Ramp Slow-Motion Curve",
        "category": "Frame Rate & Time",
        "filters": ["trim", "setpts", "minterpolate", "concat"],
        "usage": "./ffmpeg_10_speed_ramp_slowmo.sh <input.mp4> <out.mp4> [slow_start=2.0] [slow_end=4.0] [slow_factor=0.35]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Three-Segment Speed Ramp: Fast Intro (2.0x) -> Optical-Flow Slow-Mo Middle -> Fast Outro (2.0x)
# Usage: ./ffmpeg_10_speed_ramp_slowmo.sh <in.mp4> <out.mp4> [slow_start=2.0] [slow_end=4.0] [slow_speed=0.35]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4> [slow_start_sec=2.0] [slow_end_sec=4.0] [slow_speed=0.35]" >&2
  exit 1
fi
IN="$1"
OUT="$2"
S1="${3:-2.0}"
S2="${4:-4.0}"
SPD="${5:-0.35}"
PTS_SLOW=$(python3 -c "print(f'{1.0/float(${SPD}):.4f}')")

"$FFMPEG" -y -hide_banner -i "$IN" \\
  -filter_complex "[0:v]trim=start=0:end=${S1},setpts=0.5*(PTS-STARTPTS)[v1];\\
[0:v]trim=start=${S1}:end=${S2},setpts=${PTS_SLOW}*(PTS-STARTPTS),minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc[v2];\\
[0:v]trim=start=${S2},setpts=0.5*(PTS-STARTPTS)[v3];\\
[v1][v2][v3]concat=n=3:v=1:a=0,fps=60[v]" \\
  -map "[v]" -an -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$OUT"
""",
    },
]


def write_recipes(recipes: list[dict]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for r in recipes:
        p = OUT_DIR / r["file"]
        p.write_text(r["script"].lstrip("\n"), encoding="utf-8")
        os.chmod(p, 0o755)


if __name__ == "__main__":
    write_recipes(RECIPES_01_10)
    print(f"Generated {len(RECIPES_01_10)} FFmpeg recipes (01..10) in {OUT_DIR}")
