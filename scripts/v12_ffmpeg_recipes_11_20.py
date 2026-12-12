#!/usr/bin/env python3
"""Generate executable macOS FFmpeg recipes ffmpeg_11..ffmpeg_20.sh + ffmpeg_recipes_catalog.json."""
from __future__ import annotations

import json
import os
from pathlib import Path

from v12_ffmpeg_recipes_01_10 import OUT_DIR, RECIPES_01_10, write_recipes

RECIPES_11_20: list[dict] = [
    {
        "id": "ffmpeg_11",
        "file": "ffmpeg_11_seamless_crossfade_loop.sh",
        "title_zh": "首尾叠化无缝循环背景制作器",
        "title_en": "Seamless Head-Tail Crossfade Loop Maker",
        "category": "Loops & Motion",
        "filters": ["trim", "xfade"],
        "usage": "./ffmpeg_11_seamless_crossfade_loop.sh <input.mp4> <out_loop.mp4> [overlap_sec=1.0]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Create a Seamless Looping Clip by Crossfading Tail into Head
# Usage: ./ffmpeg_11_seamless_crossfade_loop.sh <input.mp4> <out_loop.mp4> [overlap_sec=1.0]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <out_loop.mp4> [overlap_sec=1.0]" >&2
  exit 1
fi
IN="$1"
OUT="$2"
OV="${3:-1.0}"
DUR=$("$FFPROBE" -v error -show_entries format=duration -of csv=p=0 "$IN")
MID_DUR=$(python3 -c "print(f'{max(0.5, float(${DUR}) - float(${OV})*2.0):.3f}')")
TAIL_START=$(python3 -c "print(f'{max(0.0, float(${DUR}) - float(${OV})):.3f}')")

"$FFMPEG" -y -hide_banner -i "$IN" \\
  -filter_complex "[0:v]trim=start=${OV}:duration=${MID_DUR},setpts=PTS-STARTPTS[mid];\\
[0:v]trim=start=0:duration=${OV},setpts=PTS-STARTPTS[head];\\
[0:v]trim=start=${TAIL_START}:duration=${OV},setpts=PTS-STARTPTS[tail];\\
[tail][head]xfade=transition=fade:duration=${OV}:offset=0[seam];\\
[mid][seam]concat=n=2:v=1:a=0[v]" \\
  -map "[v]" -an -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_12",
        "file": "ffmpeg_12_black_screen_transition_overlay.sh",
        "title_zh": "黑底特效滤色 Screen 叠加合成",
        "title_en": "Black-Screen Light/Particle Screen Blend Overlay",
        "category": "Layout & Compositing",
        "filters": ["scale", "blend"],
        "usage": "./ffmpeg_12_black_screen_transition_overlay.sh <base.mp4> <black_fx.mp4> <out.mp4> [opacity=0.95]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Overlay Black-Background Light Leaks / Sparks / Transitions via Screen Blend Mode
# Usage: ./ffmpeg_12_black_screen_transition_overlay.sh <base.mp4> <fx_black_bg.mp4> <out.mp4> [opacity=0.95]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <base.mp4> <black_bg_fx.mp4> <out.mp4> [opacity=0.95]" >&2
  exit 1
fi
BASE="$1"
FX="$2"
OUT="$3"
OP="${4:-0.95}"

"$FFMPEG" -y -hide_banner -i "$BASE" -i "$FX" \\
  -filter_complex "[1:v][0:v]scale2ref=flags=lanczos[fx][base];\\
[base][fx]blend=all_mode=screen:all_opacity=${OP}:shortest=1[v]" \\
  -map "[v]" -map "0:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_13",
        "file": "ffmpeg_13_alpha_webm_to_prores4444.sh",
        "title_zh": "透明通道 WebM 转苹果 ProRes 4444 MOV",
        "title_en": "Alpha-Channel WebM to Apple ProRes 4444 (.mov)",
        "category": "Format & NLE Interchange",
        "filters": ["format"],
        "usage": "./ffmpeg_13_alpha_webm_to_prores4444.sh <alpha_input.webm> <output_prores4444.mov>",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Convert VP9 Alpha WebM (from HTML5 Canvas Studios) to NLE-Ready Apple ProRes 4444 with Alpha
# Usage: ./ffmpeg_13_alpha_webm_to_prores4444.sh <input_alpha.webm> <output_prores4444.mov>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input_alpha.webm> <output_prores4444.mov>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

"$FFMPEG" -y -hide_banner -c:v libvpx-vp9 -i "$IN" \\
  -c:v prores_ks -profile:v 4 -vendor apl0 -bits_per_mb 8000 \\
  -pix_fmt yuva444p10le -alpha_bits 16 -c:a pcm_s16le "$OUT"
""",
    },
    {
        "id": "ffmpeg_14",
        "file": "ffmpeg_14_safe_zone_preview_stamper.sh",
        "title_zh": "抖音/视频号安全区红线质检预览叠印",
        "title_en": "Platform Safe-Zone QC Guide Overlay Stamper",
        "category": "Aspect & Platform Delivery",
        "filters": ["drawbox"],
        "usage": "./ffmpeg_14_safe_zone_preview_stamper.sh <input.mp4> <out_qc.mp4> [mode=9x16|16x9]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Stamp Non-Destructive Translucent Safe-Zone Guides for QC Review (Douyin 9:16 or WeChat/YouTube 16:9)
# Usage: ./ffmpeg_14_safe_zone_preview_stamper.sh <input.mp4> <out_qc.mp4> [mode=9x16|16x9]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <out_qc.mp4> [mode=9x16|16x9]" >&2
  exit 1
fi
IN="$1"
OUT="$2"
MODE="${3:-9x16}"

if [[ "$MODE" == "9x16" ]]; then
  VF="drawbox=x=0:y=0:w=iw:h=ih*0.12:color=red@0.26:t=fill,\\
drawbox=x=0:y=ih*0.76:w=iw:h=ih*0.24:color=red@0.26:t=fill,\\
drawbox=x=iw*0.84:y=ih*0.36:w=iw*0.16:h=ih*0.40:color=yellow@0.26:t=fill,\\
drawbox=x=iw*0.06:y=ih*0.12:w=iw*0.78:h=ih*0.64:color=lime@0.85:t=3"
else
  VF="drawbox=x=iw*0.05:y=ih*0.05:w=iw*0.90:h=ih*0.90:color=cyan@0.75:t=3,\\
drawbox=x=iw*0.10:y=ih*0.10:w=iw*0.80:h=ih*0.80:color=lime@0.85:t=2,\\
drawbox=x=0:y=ih*0.84:w=iw:h=ih*0.16:color=red@0.22:t=fill"
fi

"$FFMPEG" -y -hide_banner -i "$IN" -vf "$VF" \\
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_15",
        "file": "ffmpeg_15_batch_contact_sheet.sh",
        "title_zh": "4x4 视频抽帧预览拼图 Contact Sheet",
        "title_en": "4x4 Video Thumbnail Contact Sheet Generator",
        "category": "QC & Inspection",
        "filters": ["fps", "scale", "tile"],
        "usage": "./ffmpeg_15_batch_contact_sheet.sh <input.mp4> <contact_sheet.png> [cols=4] [rows=4]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Generate a Clean NxM Thumbnail Contact Sheet PNG Spanning Full Video Duration
# Usage: ./ffmpeg_15_batch_contact_sheet.sh <input.mp4> <out_sheet.png> [cols=4] [rows=4]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <out_sheet.png> [cols=4] [rows=4]" >&2
  exit 1
fi
IN="$1"
OUT="$2"
COLS="${3:-4}"
ROWS="${4:-4}"
TOTAL=$((COLS * ROWS))
DUR=$("$FFPROBE" -v error -show_entries format=duration -of csv=p=0 "$IN")
RATE=$(python3 -c "print(f'{${TOTAL}/max(0.2, float(${DUR})):.6f}')")

"$FFMPEG" -y -hide_banner -i "$IN" \\
  -vf "fps=${RATE},scale=480:-1:flags=lanczos,tile=${COLS}x${ROWS}:padding=8:margin=12:color=0x0b0f19" \\
  -frames:v 1 "$OUT"
""",
    },
    {
        "id": "ffmpeg_16",
        "file": "ffmpeg_16_beat_synced_slideshow.sh",
        "title_zh": "BPM 节拍卡点图片慢推轮播合成",
        "title_en": "BPM Beat-Synced Ken Burns Slideshow Builder",
        "category": "Editing & Transitions",
        "filters": ["zoompan", "scale", "concat"],
        "usage": "./ffmpeg_16_beat_synced_slideshow.sh <out.mp4> <bgm.wav|mp3> <bpm=120> <beats_per_slide=4> <img1> <img2> [...]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Build a 1920x1080 30fps Beat-Synced Ken Burns Slideshow Locked to BPM
# Usage: ./ffmpeg_16_beat_synced_slideshow.sh <out.mp4> <bgm> <bpm=120> <beats=4> <img1> <img2> [...]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 6 ]]; then
  echo "Usage: $0 <out.mp4> <bgm_audio> <bpm> <beats_per_slide> <img1> <img2> [...]" >&2
  exit 1
fi
OUT="$1"; BGM="$2"; BPM="$3"; BEATS="$4"; shift 4
IMGS=("$@")
FRAMES=$(python3 -c "print(max(15, int(round(30.0 * (60.0 / float(${BPM})) * float(${BEATS})))))")

ARGS=()
for img in "${IMGS[@]}"; do ARGS+=(-loop 1 -i "$img"); done
ARGS+=(-i "$BGM")
AUD_IDX="${#IMGS[@]}"

FC=""
CONCAT=""
for i in "${!IMGS[@]}"; do
  FC+="[${i}:v]scale=2400:1350:force_original_aspect_ratio=increase,crop=2400:1350,"
  FC+="zoompan=z='min(zoom+0.0012,1.18)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${FRAMES}:s=1920x1080:fps=30,setsar=1[v${i}];"
  CONCAT+="[v${i}]"
done
FC+="${CONCAT}concat=n=${#IMGS[@]}:v=1:a=0[v]"

"$FFMPEG" -y -hide_banner "${ARGS[@]}" -filter_complex "$FC" \\
  -map "[v]" -map "${AUD_IDX}:a" -shortest -c:v libx264 -crf 18 -pix_fmt yuv420p \\
  -c:a aac -b:a 256k -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_17",
        "file": "ffmpeg_17_ass_subtitle_burn_in.sh",
        "title_zh": "ASS 样式化字幕硬压制 (macOS 字体支持)",
        "title_en": "Styled ASS Subtitle Hard Burn-In (macOS Fonts)",
        "category": "Subtitles & Graphics",
        "filters": ["ass"],
        "usage": "./ffmpeg_17_ass_subtitle_burn_in.sh <input.mp4> <subs.ass> <out.mp4> [fonts_dir=/System/Library/Fonts]",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Hard-Burn Styled .ass Subtitles with macOS System/Custom Font Directory Support
# Usage: ./ffmpeg_17_ass_subtitle_burn_in.sh <input.mp4> <subtitles.ass> <output.mp4> [fonts_dir]

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <input.mp4> <subtitles.ass> <output.mp4> [fonts_dir=/System/Library/Fonts]" >&2
  exit 1
fi
IN="$1"
ASS="$2"
OUT="$3"
FDIR="${4:-/System/Library/Fonts}"

"$FFMPEG" -y -hide_banner -i "$IN" \\
  -vf "ass=filename='${ASS}':fontsdir='${FDIR}'" \\
  -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_18",
        "file": "ffmpeg_18_day_to_night_filter.sh",
        "title_zh": "电影级日转夜月光冷蓝调滤镜",
        "title_en": "Cinematic Day-for-Night Moonlit Filter",
        "category": "Color & Film Look",
        "filters": ["eq", "colorbalance", "curves", "vignette"],
        "usage": "./ffmpeg_18_day_to_night_filter.sh <day_input.mp4> <night_output.mp4>",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Transform Daylight Empty Scenery Footage into Cinematic Blue-Hour Moonlit Night
# Usage: ./ffmpeg_18_day_to_night_filter.sh <day_input.mp4> <night_output.mp4>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <day_input.mp4> <night_output.mp4>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

"$FFMPEG" -y -hide_banner -i "$IN" \\
  -vf "eq=brightness=-0.16:contrast=1.18:saturation=0.58:gamma=0.78,\\
colorbalance=rs=-0.22:gs=-0.06:bs=0.28:rm=-0.16:gm=-0.04:bm=0.22:rh=-0.08:gh=0.0:bh=0.14,\\
vignette=PI/4.2" \\
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
""",
    },
    {
        "id": "ffmpeg_19",
        "file": "ffmpeg_19_sidechain_audio_ducking.sh",
        "title_zh": "BGM 侧链自动闪避混音 (Sidechain Ducking)",
        "title_en": "Sidechain Audio Ducking Mixer (BGM under Lead Stem)",
        "category": "Audio Mastering",
        "filters": ["sidechaincompress", "amix", "alimiter"],
        "usage": "./ffmpeg_19_sidechain_audio_ducking.sh <bgm.wav|mp3> <lead_stem.wav> <out_mix.wav>",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# Automatically Duck Background Music Whenever Primary Stem / Foley Cue Plays
# Usage: ./ffmpeg_19_sidechain_audio_ducking.sh <bgm_audio> <lead_stem_audio> <output_mix.wav>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <bgm_audio> <lead_stem_audio> <output_mix.wav>" >&2
  exit 1
fi
BGM="$1"
LEAD="$2"
OUT="$3"

"$FFMPEG" -y -hide_banner -i "$BGM" -i "$LEAD" \\
  -filter_complex "[1:a]asplit=2[sc][lead];\\
[0:a]volume=0.65[bgv];\\
[bgv][sc]sidechaincompress=threshold=0.03:ratio=8:attack=25:release=380:makeup=1[ducked];\\
[ducked][lead]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.94[mix]" \\
  -map "[mix]" -ar 48000 -c:a pcm_s24le "$OUT"
""",
    },
    {
        "id": "ffmpeg_20",
        "file": "ffmpeg_20_4k_lanczos_upscale.sh",
        "title_zh": "4K UHD Lanczos 高精度超分锐化母版",
        "title_en": "4K UHD Lanczos Upscale + Detail Unsharp Master",
        "category": "Format & NLE Interchange",
        "filters": ["scale", "unsharp", "noise"],
        "usage": "./ffmpeg_20_4k_lanczos_upscale.sh <input_1080p.mp4> <out_4k_uhd.mp4>",
        "script": """#!/usr/bin/env bash
set -euo pipefail
# High-Precision 4K UHD (3840x2160) Lanczos Upscale with Subtle Unsharp & Micro-Grain Anti-Banding
# Usage: ./ffmpeg_20_4k_lanczos_upscale.sh <input.mp4> <output_4k.mp4>

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output_4k.mp4>" >&2
  exit 1
fi
IN="$1"
OUT="$2"

"$FFMPEG" -y -hide_banner -i "$IN" \\
  -vf "scale=3840:2160:flags=lanczos+accurate_rnd+full_chroma_int:force_original_aspect_ratio=decrease,\\
pad=3840:2160:(ow-iw)/2:(oh-ih)/2,unsharp=5:5:0.45:3:3:0.15,noise=alls=2:allf=t" \\
  -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \\
  -c:a copy -movflags +faststart "$OUT"
""",
    },
]


def main() -> None:
    write_recipes(RECIPES_01_10)
    write_recipes(RECIPES_11_20)
    all_recipes = RECIPES_01_10 + RECIPES_11_20
    catalog = {
        "schema_version": "1.0",
        "platform": "macOS (Apple Silicon / Homebrew)",
        "default_ffmpeg_bin": "/opt/homebrew/bin/ffmpeg",
        "total_recipes": len(all_recipes),
        "recipes": [
            {
                "id": r["id"],
                "script_file": r["file"],
                "title_zh": r["title_zh"],
                "title_en": r["title_en"],
                "category": r["category"],
                "ffmpeg_filters": r["filters"],
                "usage": r["usage"],
            }
            for r in all_recipes
        ],
    }
    cat_path = OUT_DIR / "ffmpeg_recipes_catalog.json"
    cat_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(all_recipes)} FFmpeg recipes + catalog at {cat_path}")


if __name__ == "__main__":
    main()
