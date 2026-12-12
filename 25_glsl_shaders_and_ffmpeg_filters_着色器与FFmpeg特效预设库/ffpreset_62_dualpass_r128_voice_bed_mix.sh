#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_62: Dual-Pass EBU R128 -14 LUFS Voice + Music Bed Master
#              (双遍线性 EBU R128 -14 LUFS 旁白配乐混音母带)
# Description: True two-pass linear EBU R128 loudness normalization pipeline:
#              blends primary video/voice audio with an optional music bed
#              (carving a 1000-3500Hz -3.4 dB voice pocket + sidechain ducking),
#              runs Pass 1 loudnorm JSON measurement, parses measured I/TP/LRA/
#              threshold, and executes Pass 2 linear=true loudness mastering to
#              -14 LUFS / -1.5 dBTP alongside BT.709 TV yuv420p H.264 +faststart.
# Usage: ./ffpreset_62_dualpass_r128_voice_bed_mix.sh <input.mp4> [bed_audio.wav] <output.mp4>
# Env Overrides: FFMPEG_BIN, PYTHON_BIN, TARGET_I (-14), TARGET_TP (-1.5), TARGET_LRA (11), BED_DB (-12), POCKET_DB (-3.4), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
PYTHON="${PYTHON_BIN:-/usr/bin/python3}"
TARGET_I="${TARGET_I:--14}"
TARGET_TP="${TARGET_TP:--1.5}"
TARGET_LRA="${TARGET_LRA:-11}"
BED_DB="${BED_DB:--12}"
POCKET_DB="${POCKET_DB:--3.4}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> [bed_audio.wav] <output.mp4>" >&2
  exit 1
fi

IN="$1"
BED=""
if [[ $# -ge 3 ]]; then
  BED="$2"
  OUT="$3"
else
  OUT="$2"
fi

V_CHAIN="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

if [[ -n "$BED" && -f "$BED" ]]; then
  PRE_MIX="[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,highpass=f=80,asplit=2[vox][key];\
[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,equalizer=f=2250:t=h:w=2500:g=${POCKET_DB},volume=${BED_DB}dB[bed_eq];\
[bed_eq][key]sidechaincompress=threshold=0.04:ratio=4.5:attack=18:release=240:makeup=1[bed_duck];\
[vox][bed_duck]amix=inputs=2:duration=first:normalize=0:dropout_transition=0[premix]"
  INPUT_ARGS=(-i "$IN" -stream_loop -1 -i "$BED")
else
  PRE_MIX="[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[premix]"
  INPUT_ARGS=(-i "$IN")
fi

# Pass 1: Measure integrated loudness & true peak stats in JSON
PASS1_LOG=$("$FFMPEG" -hide_banner -nostats "${INPUT_ARGS[@]}" \
  -filter_complex "${PRE_MIX};[premix]loudnorm=I=${TARGET_I}:TP=${TARGET_TP}:LRA=${TARGET_LRA}:print_format=json[am]" \
  -map "[am]" -f null - 2>&1 || true)

read -r M_I M_TP M_LRA M_TH M_OFF < <("$PYTHON" -c '
import json, re, sys
txt = sys.stdin.read()
blocks = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", txt, re.S)
if not blocks:
    print("FALLBACK 0 0 0 0")
    sys.exit(0)
d = json.loads(blocks[-1])
vals = [d.get(k, "-inf") for k in ("input_i","input_tp","input_lra","input_thresh","target_offset")]
if any("inf" in str(v).lower() or "nan" in str(v).lower() for v in vals):
    print("FALLBACK 0 0 0 0")
else:
    print(" ".join(str(v) for v in vals))
' <<< "$PASS1_LOG")

if [[ "$M_I" == "FALLBACK" ]]; then
  LN_PASS2="loudnorm=I=${TARGET_I}:TP=${TARGET_TP}:LRA=${TARGET_LRA}"
else
  LN_PASS2="loudnorm=I=${TARGET_I}:TP=${TARGET_TP}:LRA=${TARGET_LRA}:measured_I=${M_I}:measured_TP=${M_TP}:measured_LRA=${M_LRA}:measured_thresh=${M_TH}:offset=${M_OFF}:linear=true"
fi

# Pass 2: Linear broadcast-grade loudness master + BT.709 TV video
"$FFMPEG" -y -hide_banner "${INPUT_ARGS[@]}" \
  -filter_complex "${V_CHAIN};${PRE_MIX};[premix]${LN_PASS2},alimiter=limit=0.841:attack=5:release=50[aout]" \
  -map "[vout]" -map "[aout]" \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 256k -ar 48000 -ac 2 \
  -movflags +faststart "$OUT"
