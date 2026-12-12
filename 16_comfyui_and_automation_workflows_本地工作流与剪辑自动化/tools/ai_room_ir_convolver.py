#!/usr/bin/env python3
"""Apply 36_ convolution reverb IRs via FFmpeg afir with pre-delay and optional 36_ roomtone underlay."""

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path

DEFAULT_FFMPEG = "/opt/homebrew/bin/ffmpeg"
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm"}


def load_ir_defaults(ir_path: Path) -> tuple[float, float, float]:
    wet, dry, predelay = 0.25, 0.75, 0.0
    meta = Path(f"{ir_path}.meta.json")
    if meta.exists():
        try:
            data = json.loads(meta.read_text(encoding="utf-8"))
            comp = data.get("compositing") or {}
            mt = data.get("measured_tech") or {}
            if comp.get("recommended_wet_ratio") is not None:
                wet = float(comp["recommended_wet_ratio"])
            if comp.get("recommended_dry_ratio") is not None:
                dry = float(comp["recommended_dry_ratio"])
            elif comp.get("recommended_wet_ratio") is not None:
                dry = max(0.0, round(1.0 - wet, 4))
            if mt.get("predelay_ms") is not None:
                predelay = float(mt["predelay_ms"])
        except Exception:
            pass
    return wet, dry, predelay


def build_convolve_cmd(
    inp: Path,
    ir: Path,
    out: Path,
    wet: float,
    dry: float,
    pre_delay_ms: float,
    roomtone: Path | None,
    roomtone_db: float,
    ir_norm: int,
    ffmpeg_bin: str,
) -> list[str]:
    cmd = [ffmpeg_bin, "-y", "-hide_banner", "-i", str(inp), "-i", str(ir)]
    if roomtone is not None:
        cmd.extend(["-stream_loop", "-1", "-i", str(roomtone)])

    wet_pre = f"adelay={pre_delay_ms:.2f}|{pre_delay_ms:.2f}," if pre_delay_ms > 0.01 else ""
    filters = [
        "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[dry_in][rev_in]",
        f"[rev_in]{wet_pre}aformat=sample_rates=48000:channel_layouts=stereo[rev_ready]",
        f"[rev_ready][1:a]afir=dry=1:wet=1:gtype=none:irnorm={ir_norm}:irfmt=input[wet_raw]",
        f"[dry_in]volume={dry:.4f}[dry_mix]",
        f"[wet_raw]volume={wet:.4f}[wet_mix]",
        "[dry_mix][wet_mix]amix=inputs=2:duration=longest:normalize=0[conv_mix]",
    ]
    if roomtone is not None:
        filters.extend([
            f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={roomtone_db:.2f}dB[rt_bed]",
            "[conv_mix][rt_bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]",
        ])
    else:
        filters.append("[conv_mix]alimiter=limit=0.95[aout]")

    cmd.extend(["-filter_complex", ";".join(filters)])
    keep_video = inp.suffix.lower() in VIDEO_EXTS and out.suffix.lower() in VIDEO_EXTS
    if keep_video:
        cmd.extend([
            "-map", "0:v:0", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", str(out),
        ])
    else:
        codec = "pcm_s16le" if out.suffix.lower() == ".wav" else "aac"
        cmd.extend(["-map", "[aout]", "-ar", "48000", "-ac", "2", "-c:a", codec])
        if codec == "aac":
            cmd.extend(["-b:a", "192k"])
        cmd.append(str(out))
    return cmd


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Convolve dry dialogue/SFX with any 36_ ir_*.wav via FFmpeg afir and optional 36_ scape_*.wav roomtone."
    )
    ap.add_argument("-i", "--input", required=True, help="Input dry audio (.wav/.mp3) or video (.mp4/.mov) file.")
    ap.add_argument("--ir", required=True, help="Path to 36_ true-stereo impulse response .wav file.")
    ap.add_argument("-o", "--output", required=True, help="Output audio (.wav/.m4a) or muxed video (.mp4) file.")
    ap.add_argument("--wet", type=float, default=None, help="Wet reverb gain ratio 0.0-1.0 (default: read from IR .meta.json).")
    ap.add_argument("--dry", type=float, default=None, help="Dry signal gain ratio 0.0-1.0 (default: read from IR .meta.json).")
    ap.add_argument("--pre-delay-ms", type=float, default=None, help="Pre-delay before reverb in milliseconds (default: IR sidecar or 0).")
    ap.add_argument("--roomtone", default=None, help="Optional 36_ scape_*.wav roomtone underlay looped to match duration.")
    ap.add_argument("--roomtone-db", type=float, default=-24.0, help="Roomtone bed gain in dB (default: -24.0).")
    ap.add_argument("--ir-norm", type=int, default=2, choices=[0, 1, 2], help="FFmpeg afir irnorm mode (default: 2 L2-norm).")
    ap.add_argument("--ffmpeg", default=DEFAULT_FFMPEG, help="FFmpeg binary path.")
    ap.add_argument("--dry-run", action="store_true", help="Print resolved parameters and FFmpeg command without executing.")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    inp = Path(args.input)
    ir = Path(args.ir)
    out = Path(args.output)
    roomtone = Path(args.roomtone) if args.roomtone else None

    for label, p in (("input", inp), ("ir", ir)):
        if not p.exists():
            print(f"ERROR: {label} file not found: {p}", file=sys.stderr)
            return 1
    if roomtone is not None and not roomtone.exists():
        print(f"ERROR: roomtone file not found: {roomtone}", file=sys.stderr)
        return 1

    def_wet, def_dry, def_pre = load_ir_defaults(ir)
    wet = max(0.0, min(2.0, def_wet if args.wet is None else args.wet))
    dry = max(0.0, min(2.0, def_dry if args.dry is None else args.dry))
    pre_ms = max(0.0, def_pre if args.pre_delay_ms is None else args.pre_delay_ms)

    cmd = build_convolve_cmd(
        inp=inp,
        ir=ir,
        out=out,
        wet=wet,
        dry=dry,
        pre_delay_ms=pre_ms,
        roomtone=roomtone,
        roomtone_db=args.roomtone_db,
        ir_norm=args.ir_norm,
        ffmpeg_bin=args.ffmpeg,
    )
    plan = {
        "input": str(inp),
        "ir": str(ir),
        "roomtone": str(roomtone) if roomtone else None,
        "wet": wet,
        "dry": dry,
        "pre_delay_ms": pre_ms,
        "roomtone_db": args.roomtone_db if roomtone else None,
        "output": str(out),
        "dry_run": args.dry_run,
        "command": " ".join(shlex.quote(c) for c in cmd),
    }
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    if args.dry_run:
        return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(cmd)
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
