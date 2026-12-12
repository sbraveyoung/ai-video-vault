#!/usr/bin/env python3
"""Two-pass FFmpeg EBU R128 loudness mastering CLI for AI short dramas and mid-length videos.
Defaults to -14.0 LUFS integrated loudness / -1.0 dBTP true peak (Douyin & WeChat Video Channels standard).
Preserves video streams losslessly (-c:v copy) when given MP4/MOV inputs, or outputs 48kHz stereo WAV/MP3 for audio.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

FFMPEG = "/opt/homebrew/bin/ffmpeg" if Path("/opt/homebrew/bin/ffmpeg").exists() else (shutil.which("ffmpeg") or "ffmpeg")

PLATFORM_PRESETS: dict[str, dict[str, float]] = {
    "douyin": {"i": -14.0, "tp": -1.0, "lra": 11.0},
    "wechat": {"i": -14.0, "tp": -1.0, "lra": 11.0},
    "bilibili": {"i": -14.0, "tp": -1.0, "lra": 10.0},
    "youtube": {"i": -14.0, "tp": -1.0, "lra": 11.0},
    "broadcast": {"i": -23.0, "tp": -1.0, "lra": 7.0},
}

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm"}
AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".aac", ".flac"}


def measure_loudness(input_path: Path, target_i: float, target_tp: float, target_lra: float) -> dict[str, str]:
    """Run Pass 1 FFmpeg loudnorm measurement and parse its JSON metrics block."""
    af = f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json"
    cmd = [FFMPEG, "-hide_banner", "-nostats", "-i", str(input_path), "-af", af, "-f", "null", "-"]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg pass-1 measurement failed for {input_path.name}:\n{proc.stderr[-800:]}")
    matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr, flags=re.S)
    if not matches:
        raise RuntimeError(f"Could not parse loudnorm JSON stats from FFmpeg stderr for {input_path.name}")
    return json.loads(matches[-1])


def build_pass2_cmd(
    input_path: Path,
    output_path: Path,
    stats: dict[str, str],
    target_i: float,
    target_tp: float,
    target_lra: float,
    audio_bitrate: str,
) -> list[str]:
    """Build Pass 2 linear EBU R128 normalization command."""
    measured_i = stats["input_i"]
    measured_tp = stats["input_tp"]
    measured_lra = stats["input_lra"]
    measured_thresh = stats["input_thresh"]
    offset = stats["target_offset"]
    af = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:"
        f"measured_I={measured_i}:measured_TP={measured_tp}:"
        f"measured_LRA={measured_lra}:measured_thresh={measured_thresh}:"
        f"offset={offset}:linear=true:print_format=summary"
    )
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(input_path)]
    out_ext = output_path.suffix.lower()
    in_ext = input_path.suffix.lower()
    if in_ext in VIDEO_EXTS and out_ext in VIDEO_EXTS:
        cmd += ["-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy", "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", audio_bitrate, "-movflags", "+faststart"]
    elif out_ext == ".wav":
        cmd += ["-vn", "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le"]
    elif out_ext == ".mp3":
        cmd += ["-vn", "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "libmp3lame", "-b:a", audio_bitrate]
    else:
        cmd += ["-vn", "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", audio_bitrate]
    cmd.append(str(output_path))
    return cmd


def process_file(
    input_path: Path,
    output_path: Path,
    target_i: float,
    target_tp: float,
    target_lra: float,
    audio_bitrate: str,
    dry_run: bool,
) -> dict:
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    stats = measure_loudness(input_path, target_i, target_tp, target_lra)
    cmd = build_pass2_cmd(input_path, output_path, stats, target_i, target_tp, target_lra, audio_bitrate)
    result = {
        "input": str(input_path),
        "output": str(output_path),
        "target_lufs": target_i,
        "target_tp_db": target_tp,
        "measured_i": stats["input_i"],
        "measured_tp": stats["input_tp"],
        "measured_lra": stats["input_lra"],
        "target_offset": stats["target_offset"],
        "dry_run": dry_run,
    }
    if dry_run:
        result["pass2_cmd"] = " ".join(cmd)
        return result
    output_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg pass-2 mastering failed for {input_path.name}:\n{proc.stderr[-800:]}")
    return result


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Two-pass FFmpeg EBU R128 loudness normalizer (-14 LUFS default for Douyin/WeChat Video Channels)."
    )
    p.add_argument("-i", "--input", required=True, help="Input audio/video file or directory for batch mastering.")
    p.add_argument("-o", "--output", required=True, help="Output mastered file path or output directory (in batch mode).")
    p.add_argument("--preset", choices=sorted(PLATFORM_PRESETS.keys()), default="douyin", help="Platform loudness preset (default: douyin = -14 LUFS / -1 dBTP).")
    p.add_argument("--lufs", type=float, default=None, help="Override integrated target loudness (LUFS), e.g. -14.0.")
    p.add_argument("--tp", type=float, default=None, help="Override true-peak ceiling (dBTP), e.g. -1.0.")
    p.add_argument("--lra", type=float, default=None, help="Override loudness range target (LU), e.g. 11.0.")
    p.add_argument("--bitrate", default="192k", help="Audio bitrate for AAC/MP3 outputs (default: 192k).")
    p.add_argument("--dry-run", action="store_true", help="Run Pass 1 loudness analysis and print Pass 2 FFmpeg command without writing files.")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    preset = PLATFORM_PRESETS[args.preset]
    target_i = args.lufs if args.lufs is not None else preset["i"]
    target_tp = args.tp if args.tp is not None else preset["tp"]
    target_lra = args.lra if args.lra is not None else preset["lra"]

    in_path = Path(args.input)
    out_path = Path(args.output)
    reports: list[dict] = []

    if in_path.is_dir():
        files = sorted(f for f in in_path.iterdir() if f.is_file() and f.suffix.lower() in (VIDEO_EXTS | AUDIO_EXTS))
        if not files:
            print(f"No supported audio/video files found in {in_path}", file=sys.stderr)
            return 1
        for f in files:
            dest = out_path / f"{f.stem}_r128{f.suffix}"
            reports.append(process_file(f, dest, target_i, target_tp, target_lra, args.bitrate, args.dry_run))
    else:
        reports.append(process_file(in_path, out_path, target_i, target_tp, target_lra, args.bitrate, args.dry_run))

    print(json.dumps({"ffmpeg": FFMPEG, "count": len(reports), "results": reports}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
