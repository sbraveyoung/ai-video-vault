#!/usr/bin/env python3
"""Convert 16:9 <-> 9:16 videos (single file or batch directory) with frosted-glass
blurred backdrop fill OR clean center-crop, plus optional transparent RGBA safe-zone overlay.
Enforces strict TV-range BT.709 yuv420p H.264 High +faststart.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

FFMPEG = "/opt/homebrew/bin/ffmpeg" if Path("/opt/homebrew/bin/ffmpeg").exists() else (shutil.which("ffmpeg") or "ffmpeg")
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm"}


def convert_one(
    inp: Path,
    out: Path,
    target_aspect: str,
    mode: str,
    blur_sigma: float,
    overlay_png: Path | None,
    crf: int,
) -> None:
    if not inp.exists():
        raise FileNotFoundError(f"Missing video: {inp}")
    w, h = (1080, 1920) if target_aspect == "9:16" else (1920, 1080)

    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(inp)]
    if overlay_png:
        if not overlay_png.exists():
            raise FileNotFoundError(f"Missing overlay PNG: {overlay_png}")
        cmd += ["-i", str(overlay_png)]

    fc: list[str] = []
    if mode == "frosted":
        fc.append(
            f"[0:v]split=2[bg0][fg0];"
            f"[bg0]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
            f"gblur=sigma={blur_sigma:.1f},eq=brightness=-0.10:saturation=0.88,setsar=1[bg];"
            f"[fg0]scale={w}:{h}:force_original_aspect_ratio=decrease,setsar=1[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2[comp]"
        )
    else:
        fc.append(f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1[comp]")

    if overlay_png:
        fc.append(f"[1:v]scale={w}:{h}:force_original_aspect_ratio=decrease,format=rgba[ov]")
        fc.append("[comp][ov]overlay=(W-w)/2:(H-h)/2:format=auto,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]")
    else:
        fc.append("[comp]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]")

    out.parent.mkdir(parents=True, exist_ok=True)
    cmd += [
        "-filter_complex", ";".join(fc),
        "-map", "[vout]",
        "-map", "0:a?",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-color_range", "tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-profile:v", "high", "-crf", str(crf), "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        str(out),
    ]
    subprocess.run(cmd, check=True)
    print(f"[OK] Converted ({target_aspect}, {mode}) -> {out} ({out.stat().st_size // 1024} KB)")


def main() -> int:
    ap = argparse.ArgumentParser(description="Convert 16:9 <-> 9:16 videos with frosted-glass backdrop or smart center-crop.")
    ap.add_argument("--input", type=Path, required=True, help="Input video file OR folder of videos")
    ap.add_argument("--output", type=Path, required=True, help="Output MP4 file OR output directory for batch mode")
    ap.add_argument("--target", choices=("9:16", "16:9"), required=True, help="Target aspect ratio")
    ap.add_argument("--mode", choices=("frosted", "crop"), default="frosted", help="Conversion mode (default frosted)")
    ap.add_argument("--blur", type=float, default=26.0, help="Gaussian blur sigma for frosted backdrop (default 26.0)")
    ap.add_argument("--overlay", type=Path, default=None, help="Optional transparent RGBA PNG overlay / safe-zone guide")
    ap.add_argument("--crf", type=int, default=18, help="H.264 CRF quality (default 18)")
    args = ap.parse_args()

    if args.input.is_dir():
        videos = sorted(p for p in args.input.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS)
        if not videos:
            raise FileNotFoundError(f"No video files found in {args.input}")
        args.output.mkdir(parents=True, exist_ok=True)
        tag = args.target.replace(":", "x")
        for vp in videos:
            convert_one(vp, args.output / f"{vp.stem}_{tag}_{args.mode}.mp4", args.target, args.mode, args.blur, args.overlay, args.crf)
    else:
        convert_one(args.input, args.output, args.target, args.mode, args.blur, args.overlay, args.crf)
    return 0


if __name__ == "__main__":
    sys.exit(main())
