#!/usr/bin/env python3
"""Layer an instrumental BGM with smooth automatic volume ducking around timestamped
SFX hits (plus optional sidechain ambience bed) via FFmpeg, mastered cleanly with alimiter.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

FFMPEG = "/opt/homebrew/bin/ffmpeg" if Path("/opt/homebrew/bin/ffmpeg").exists() else (shutil.which("ffmpeg") or "ffmpeg")


def parse_cue(raw: str) -> tuple[float, Path]:
    if "@" not in raw:
        raise ValueError(f"Cue must be formatted as '<seconds>@<sfx_path>', got: {raw}")
    t_str, path_str = raw.split("@", 1)
    t_sec = float(t_str)
    if t_sec < 0:
        raise ValueError(f"Negative cue timestamp: {t_sec}")
    p = Path(path_str)
    if not p.exists():
        raise FileNotFoundError(f"Missing SFX cue file: {p}")
    return t_sec, p


def build_duck_expr(cues: list[tuple[float, Path]], duck_gain: float, duck_window: float) -> str:
    """Build a smooth FFmpeg volume expression that ducks BGM cleanly around each SFX cue."""
    if not cues:
        return "1.0"
    conds = [f"between(t,{max(0.0, t - 0.12):.3f},{t + duck_window:.3f})" for t, _ in cues]
    joined = "+".join(conds)
    return f"if(gt({joined},0),{duck_gain:.3f},1.0)"


def mix_audio(
    bgm: Path,
    cues: list[tuple[float, Path]],
    ambience: Path | None,
    output: Path,
    duration: float,
    bgm_vol: float,
    sfx_vol: float,
    amb_vol: float,
    duck_gain: float,
    duck_window: float,
) -> None:
    if not bgm.exists():
        raise FileNotFoundError(f"Missing BGM: {bgm}")

    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-stream_loop", "-1", "-i", str(bgm)]
    fc: list[str] = []
    mix_labels: list[str] = []

    duck_expr = build_duck_expr(cues, duck_gain, duck_window)
    fc.append(
        f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,"
        f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
        f"volume='{bgm_vol:.3f}*({duck_expr})':eval=frame,"
        f"afade=t=in:st=0:d=0.35,afade=t=out:st={max(0.1, duration - 0.70):.2f}:d=0.70[bgm]"
    )
    mix_labels.append("[bgm]")

    idx = 1
    if ambience:
        if not ambience.exists():
            raise FileNotFoundError(f"Missing ambience: {ambience}")
        cmd += ["-stream_loop", "-1", "-i", str(ambience)]
        fc.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
            f"volume={amb_vol:.3f},afade=t=in:st=0:d=0.35,afade=t=out:st={max(0.1, duration - 0.70):.2f}:d=0.70[amb]"
        )
        mix_labels.append("[amb]")
        idx += 1

    for c_i, (t_sec, sfx_path) in enumerate(cues):
        cmd += ["-i", str(sfx_path)]
        delay_ms = int(round(t_sec * 1000))
        lbl = f"sfx{c_i}"
        fc.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"volume={sfx_vol:.3f},adelay={delay_ms}|{delay_ms}[{lbl}]"
        )
        mix_labels.append(f"[{lbl}]")
        idx += 1

    fc.append(
        f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=longest:dropout_transition=0:normalize=0,"
        f"alimiter=limit=0.95:attack=3:release=40,"
        f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS[aout]"
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    cmd += ["-filter_complex", ";".join(fc), "-map", "[aout]", "-ar", "48000", "-ac", "2"]
    ext = output.suffix.lower()
    if ext == ".mp3":
        cmd += ["-c:a", "libmp3lame", "-b:a", "192k"]
    elif ext in (".m4a", ".aac"):
        cmd += ["-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-c:a", "pcm_s16le"]
    cmd.append(str(output))

    subprocess.run(cmd, check=True)
    print(f"[OK] Auto-ducked master mix ({len(cues)} SFX cue(s), {duration:.1f}s) -> {output}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Auto-duck instrumental BGM around timestamped SFX cues via FFmpeg.")
    ap.add_argument("--bgm", type=Path, required=True, help="Instrumental BGM WAV/MP3 path")
    ap.add_argument("--cue", action="append", default=[], help="SFX cue formatted as '<seconds>@<sfx_path>' (repeatable)")
    ap.add_argument("--ambience", type=Path, default=None, help="Optional stereo ambience WAV bed")
    ap.add_argument("--output", type=Path, required=True, help="Output master audio (.wav / .mp3 / .m4a)")
    ap.add_argument("--duration", type=float, default=16.0, help="Target mix duration in seconds (default 16.0)")
    ap.add_argument("--bgm-vol", type=float, default=0.82, help="Nominal BGM gain (default 0.82)")
    ap.add_argument("--sfx-vol", type=float, default=0.85, help="SFX hit gain (default 0.85)")
    ap.add_argument("--amb-vol", type=float, default=0.30, help="Ambience bed gain (default 0.30)")
    ap.add_argument("--duck-gain", type=float, default=0.42, help="BGM multiplier during duck window (default 0.42)")
    ap.add_argument("--duck-window", type=float, default=0.85, help="Duck duration after cue start in seconds (default 0.85)")
    args = ap.parse_args()

    cues = [parse_cue(c) for c in args.cue]
    mix_audio(args.bgm, cues, args.ambience, args.output, args.duration, args.bgm_vol, args.sfx_vol, args.amb_vol, args.duck_gain, args.duck_window)
    return 0


if __name__ == "__main__":
    sys.exit(main())
