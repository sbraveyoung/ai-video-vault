#!/usr/bin/env bash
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

"$FFMPEG" -y -hide_banner -i "$BGM" -i "$LEAD" \
  -filter_complex "[1:a]asplit=2[sc][lead];\
[0:a]volume=0.65[bgv];\
[bgv][sc]sidechaincompress=threshold=0.03:ratio=8:attack=25:release=380:makeup=1[ducked];\
[ducked][lead]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.94[mix]" \
  -map "[mix]" -ar 48000 -c:a pcm_s24le "$OUT"
