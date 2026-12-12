#!/usr/bin/env bash
set -euo pipefail
# ============================================================================
# FFPRESET_59: 4-Channel Audio Ducking & Voice-Pocket EQ Master (1000-3500Hz)
#              (四通道侧链闪避与1000-3500Hz人声槽母带)
# Description: Broadcast 4-bus audio mastering & voice-pocket EQ pipeline:
#              carves a clean -3.4 dB voice pocket across 1000-3500 Hz via
#              parametric equalizer + sidechaincompress ducking, balances 4
#              parallel stems/bands (Voice/Key, Carved Music Bed, Low Sub/Amb,
#              Air/SFX), masters to EBU R128 -14 LUFS / -1.5 dBTP with alimiter,
#              and standardizes video to BT.709 TV yuv420p H.264 High +faststart.
#              Works standalone with `<input.mp4> <output.mp4>` or with optional
#              external stems via VOICE_STEM / AMB_STEM / SFX_STEM env overrides.
# Usage: ./ffpreset_59_four_channel_ducking_voice_pocket_eq.sh <input.mp4> <output.mp4>
# Env Overrides: FFMPEG_BIN, FFPROBE_BIN, VOICE_STEM, AMB_STEM, SFX_STEM, POCKET_DB (-3.4), TARGET_I (-14), CRF (18)
# ============================================================================

FFMPEG="${FFMPEG_BIN:-/opt/homebrew/bin/ffmpeg}"
FFPROBE="${FFPROBE_BIN:-/opt/homebrew/bin/ffprobe}"
VOICE_STEM="${VOICE_STEM:-}"
AMB_STEM="${AMB_STEM:-}"
SFX_STEM="${SFX_STEM:-}"
POCKET_DB="${POCKET_DB:--3.4}"
TARGET_I="${TARGET_I:--14}"
CRF="${CRF:-18}"

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <input.mp4> <output.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"

V_CHAIN="[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos,setsar=1,\
scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,\
setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p[vout]"

HAS_AUDIO=$("$FFPROBE" -v error -select_streams a -show_entries stream=index -of csv=p=0 "$IN" | head -n 1 || true)

if [[ -n "$VOICE_STEM" && -f "$VOICE_STEM" && -n "$HAS_AUDIO" ]]; then
  # Multi-stem 4-channel mode: Ch1 Voice + Ch2 Pocket-EQ Ducked BGM + Ch3 Ambience + Ch4 SFX
  EXTRA_ARGS=(-i "$VOICE_STEM")
  CH3_EXPR="anullsrc=r=48000:cl=stereo[ch3]"
  CH4_EXPR="anullsrc=r=48000:cl=stereo[ch4]"
  NEXT_IDX=2
  if [[ -n "$AMB_STEM" && -f "$AMB_STEM" ]]; then
    EXTRA_ARGS+=(-stream_loop -1 -i "$AMB_STEM")
    CH3_EXPR="[${NEXT_IDX}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,highpass=f=85,equalizer=f=2200:t=h:w=2400:g=-4.0,volume=-22dB[ch3]"
    NEXT_IDX=$((NEXT_IDX + 1))
  fi
  if [[ -n "$SFX_STEM" && -f "$SFX_STEM" ]]; then
    EXTRA_ARGS+=(-i "$SFX_STEM")
    CH4_EXPR="[${NEXT_IDX}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,volume=-10dB[ch4]"
  fi

  FILTER_COMPLEX="${V_CHAIN};\
[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,highpass=f=80,equalizer=f=2600:t=h:w=1400:g=1.8,asplit=2[ch1][sc_key];\
[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,equalizer=f=2250:t=h:w=2500:g=${POCKET_DB},volume=-10dB[bgm_eq];\
[bgm_eq][sc_key]sidechaincompress=threshold=0.04:ratio=5:attack=18:release=260:makeup=1[ch2];\
${CH3_EXPR};${CH4_EXPR};\
[ch1][ch2][ch3][ch4]amix=inputs=4:duration=first:normalize=0:dropout_transition=0,\
loudnorm=I=${TARGET_I}:TP=-1.5:LRA=11,alimiter=limit=0.841:attack=5:release=50[aout]"

  "$FFMPEG" -y -hide_banner -i "$IN" "${EXTRA_ARGS[@]}" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "[aout]" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 256k -ar 48000 -ac 2 \
    -movflags +faststart "$OUT"
elif [[ -n "$HAS_AUDIO" ]]; then
  # Standalone 4-channel bus architecture from single input audio:
  # Ch1 = Voice-band presence (1000-3500Hz key), Ch2 = Pocket-carved mid bed (-3.4dB + sidechain ducked),
  # Ch3 = Controlled sub-bass warmth (<220Hz), Ch4 = Silky top-air shelf (>4500Hz)
  FILTER_COMPLEX="${V_CHAIN};\
[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asplit=5[a_key][a_vox][a_bed][a_low][a_air];\
[a_key]highpass=f=1000,lowpass=f=3500[sc_key];\
[a_vox]highpass=f=950,lowpass=f=3600,equalizer=f=2250:t=h:w=1800:g=1.2,volume=-3.5dB[ch1];\
[a_bed]equalizer=f=2250:t=h:w=2500:g=${POCKET_DB},volume=-3.0dB[bed_carved];\
[bed_carved][sc_key]sidechaincompress=threshold=0.06:ratio=3.5:attack=20:release=240:makeup=1[ch2];\
[a_low]highpass=f=35,lowpass=f=220,volume=-6.0dB[ch3];\
[a_air]highpass=f=4500,volume=-7.5dB[ch4];\
[ch1][ch2][ch3][ch4]amix=inputs=4:duration=first:normalize=0:dropout_transition=0,\
loudnorm=I=${TARGET_I}:TP=-1.5:LRA=11,alimiter=limit=0.841:attack=5:release=50[aout]"

  "$FFMPEG" -y -hide_banner -i "$IN" \
    -filter_complex "$FILTER_COMPLEX" \
    -map "[vout]" -map "[aout]" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 256k -ar 48000 -ac 2 \
    -movflags +faststart "$OUT"
else
  # Video-only fallback: emit clean BT.709 TV standard video without error
  "$FFMPEG" -y -hide_banner -i "$IN" \
    -filter_complex "$V_CHAIN" \
    -map "[vout]" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -crf "$CRF" -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -movflags +faststart "$OUT"
fi
