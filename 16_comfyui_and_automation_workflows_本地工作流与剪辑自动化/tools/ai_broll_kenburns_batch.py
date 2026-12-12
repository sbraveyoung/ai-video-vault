#!/usr/bin/env python3
"""Batch convert still images into BT.709 TV yuv420p H.264 High 1080p dynamic B-rolls with Ken Burns or 32_ camcurve presets."""

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any

DEFAULT_FFMPEG = "/opt/homebrew/bin/ffmpeg"
STILL_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
CLASSIC_MOTIONS = ("zoom_in", "zoom_out", "pan_right", "pan_left", "pan_up", "pan_down")


def build_classic_filter(motion: str, w: int, h: int, fps: int, dur: float, zoom_max: float) -> str:
    frames = max(1, int(round(dur * fps)))
    dz = max(0.02, zoom_max - 1.0)
    if motion == "zoom_out":
        z = f"{zoom_max:.4f}-{dz:.4f}*on/{frames}"
        x = "iw/2-(iw/zoom/2)"
        y = "ih/2-(ih/zoom/2)"
    elif motion == "pan_right":
        z = f"{zoom_max:.4f}"
        x = f"(iw-iw/zoom)*on/{frames}"
        y = "ih/2-(ih/zoom/2)"
    elif motion == "pan_left":
        z = f"{zoom_max:.4f}"
        x = f"(iw-iw/zoom)*(1-on/{frames})"
        y = "ih/2-(ih/zoom/2)"
    elif motion == "pan_up":
        z = f"{zoom_max:.4f}"
        x = "iw/2-(iw/zoom/2)"
        y = f"(ih-ih/zoom)*(1-on/{frames})"
    elif motion == "pan_down":
        z = f"{zoom_max:.4f}"
        x = "iw/2-(iw/zoom/2)"
        y = f"(ih-ih/zoom)*on/{frames}"
    else:
        z = f"1+{dz:.4f}*on/{frames}"
        x = "iw/2-(iw/zoom/2)"
        y = "ih/2-(ih/zoom/2)"
    return (
        f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase,"
        f"crop={w * 2}:{h * 2},setsar=1,"
        f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={w}x{h}:fps={fps},"
        f"format=yuv420p"
    )


def load_camcurve_filter(curve_path: Path, aspect: str, w: int, h: int, fps: int, dur: float) -> str:
    data: dict[str, Any] = json.loads(curve_path.read_text(encoding="utf-8"))
    key = "ffmpeg_ready_filter_chain_9x16" if aspect == "9:16" else "ffmpeg_ready_filter_chain"
    chain = data.get(key) or data.get("ffmpeg_zoompan_expr")
    if not chain:
        raise ValueError(f"Camcurve JSON missing filter chain: {curve_path}")
    frames = max(1, int(round(dur * fps)))
    chain_str = str(chain).replace(":d=1:", f":d={frames}:").replace(":fps=60", f":fps={fps}")
    return (
        f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase,"
        f"crop={w * 2}:{h * 2},setsar=1,{chain_str},trim=duration={dur:.3f},setpts=PTS-STARTPTS,format=yuv420p"
    )


def build_cmd(
    img: Path,
    out_mp4: Path,
    vf: str,
    dur: float,
    ambience: Path | None,
    ambience_db: float,
    crf: int,
    ffmpeg_bin: str,
) -> list[str]:
    cmd = [ffmpeg_bin, "-y", "-hide_banner", "-loop", "1", "-t", f"{dur:.3f}", "-i", str(img)]
    if ambience is not None:
        cmd.extend(["-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", str(ambience)])
        af = (
            f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"volume={ambience_db:.2f}dB,afade=t=in:d=0.25,afade=t=out:st={max(0.0, dur - 0.5):.3f}:d=0.5[aout]"
        )
    else:
        af = f"anullsrc=r=48000:cl=stereo:d={dur:.3f}[aout]"

    cmd.extend([
        "-filter_complex", f"[0:v]{vf}[vout];{af}",
        "-map", "[vout]", "-map", "[aout]",
        "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", str(crf),
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(out_mp4),
    ])
    return cmd


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Batch convert still images into BT.709 TV yuv420p H.264 1080p B-rolls using Ken Burns or 32_ camcurve_*.json."
    )
    ap.add_argument("-i", "--input-dir", required=True, help="Directory of still PNG/JPG/WebP images.")
    ap.add_argument("-o", "--out-dir", required=True, help="Output directory for encoded .mp4 B-rolls.")
    ap.add_argument("--aspect", choices=["9:16", "16:9"], default="9:16", help="Output aspect ratio.")
    ap.add_argument("--duration", type=float, default=5.0, help="Clip duration in seconds (default: 5.0).")
    ap.add_argument("--fps", type=int, choices=[24, 25, 30, 60], default=30, help="Output FPS (default: 30).")
    ap.add_argument("--motion", choices=[*CLASSIC_MOTIONS, "cycle"], default="cycle", help="Ken Burns motion preset.")
    ap.add_argument("--zoom", type=float, default=1.12, help="Peak zoom factor for classic Ken Burns (default: 1.12).")
    ap.add_argument("--camcurve", default=None, help="Optional 32_ camcurve_*.json file or folder to override classic motion.")
    ap.add_argument("--ambience", default=None, help="Optional stereo WAV ambience/roomtone bed.")
    ap.add_argument("--ambience-db", type=float, default=-22.0, help="Ambience bed gain in dB (default: -22.0).")
    ap.add_argument("--crf", type=int, default=18, help="H.264 CRF quality (default: 18).")
    ap.add_argument("--limit", type=int, default=0, help="Optional max number of images to process (0 = all).")
    ap.add_argument("--ffmpeg", default=DEFAULT_FFMPEG, help="FFmpeg binary path.")
    ap.add_argument("--dry-run", action="store_true", help="Print planned FFmpeg commands without encoding.")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    in_dir = Path(args.input_dir)
    out_dir = Path(args.out_dir)
    if not in_dir.is_dir():
        print(f"ERROR: input directory not found: {in_dir}", file=sys.stderr)
        return 1

    stills = [p for p in sorted(in_dir.iterdir()) if p.is_file() and p.suffix.lower() in STILL_EXTS]
    if args.limit > 0:
        stills = stills[: args.limit]
    if not stills:
        print(f"ERROR: no still images found in {in_dir}", file=sys.stderr)
        return 1

    curves: list[Path] = []
    if args.camcurve:
        cp = Path(args.camcurve)
        if cp.is_dir():
            curves = [p for p in sorted(cp.glob("camcurve_*.json")) if not p.name.endswith(".meta.json")]
        elif cp.is_file():
            curves = [cp]
        else:
            print(f"ERROR: camcurve path not found: {cp}", file=sys.stderr)
            return 1

    amb = Path(args.ambience) if args.ambience else None
    if amb is not None and not amb.exists():
        print(f"ERROR: ambience file not found: {amb}", file=sys.stderr)
        return 1

    w, h = (1080, 1920) if args.aspect == "9:16" else (1920, 1080)
    plan: list[dict[str, Any]] = []

    for idx, img in enumerate(stills):
        if curves:
            curve = curves[idx % len(curves)]
            vf = load_camcurve_filter(curve, args.aspect, w, h, args.fps, args.duration)
            tag = curve.stem
        else:
            mot = CLASSIC_MOTIONS[idx % len(CLASSIC_MOTIONS)] if args.motion == "cycle" else args.motion
            vf = build_classic_filter(mot, w, h, args.fps, args.duration, args.zoom)
            tag = mot

        out_mp4 = out_dir / f"{img.stem}_{args.aspect.replace(':', 'x')}_{tag}.mp4"
        cmd = build_cmd(img, out_mp4, vf, args.duration, amb, args.ambience_db, args.crf, args.ffmpeg)
        plan.append({"source": str(img), "output": str(out_mp4), "motion": tag, "cmd": " ".join(shlex.quote(c) for c in cmd)})
        if not args.dry_run:
            out_dir.mkdir(parents=True, exist_ok=True)
            proc = subprocess.run(cmd)
            if proc.returncode != 0:
                return proc.returncode

    print(json.dumps({"dry_run": args.dry_run, "count": len(plan), "items": plan}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
