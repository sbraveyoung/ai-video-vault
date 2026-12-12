#!/usr/bin/env python3
"""Apply any .cube 3D LUT to a photo or video (strict BT.709 yuv420p) OR render a
multi-LUT visual comparison contact sheet across a directory of .cube files.
"""

from __future__ import annotations

import argparse
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

FFMPEG = "/opt/homebrew/bin/ffmpeg" if Path("/opt/homebrew/bin/ffmpeg").exists() else (shutil.which("ffmpeg") or "ffmpeg")
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm"}
FONT_PATH = "/System/Library/Fonts/STHeiti Medium.ttc"


def _esc_lut(p: Path) -> str:
    return str(p.resolve()).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def grade_single(inp: Path, lut: Path, out: Path, intensity: float, crf: int) -> None:
    if not inp.exists():
        raise FileNotFoundError(f"Missing input: {inp}")
    if not lut.exists():
        raise FileNotFoundError(f"Missing LUT: {lut}")
    intensity = max(0.0, min(1.0, intensity))
    out.parent.mkdir(parents=True, exist_ok=True)
    ext = inp.suffix.lower()

    if intensity >= 0.999:
        vf = f"format=rgb24,lut3d='{_esc_lut(lut)}'"
    else:
        vf = (
            f"split[orig][g];[g]format=rgb24,lut3d='{_esc_lut(lut)}',format=gbrp[lutted];"
            f"[orig]format=gbrp[origg];[origg][lutted]blend=all_expr='A*(1-{intensity:.3f})+B*{intensity:.3f}'"
        )

    if ext in IMAGE_EXTS:
        cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(inp), "-vf", f"{vf},format=rgb24", "-frames:v", "1", str(out)]
    elif ext in VIDEO_EXTS:
        cmd = [
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(inp),
            "-vf", f"{vf},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-color_range", "tv",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-profile:v", "high", "-crf", str(crf), "-movflags", "+faststart",
            "-c:a", "copy", str(out),
        ]
    else:
        raise ValueError(f"Unsupported input extension: {ext}")

    subprocess.run(cmd, check=True)
    print(f"[OK] Graded -> {out} (LUT={lut.name}, intensity={intensity:.2f})")


def render_contact_sheet(inp: Path, lut_dir: Path, out_png: Path, cols: int, limit: int, tile_w: int) -> None:
    if not inp.exists():
        raise FileNotFoundError(f"Missing input: {inp}")
    luts = sorted(lut_dir.glob("*.cube"))[:limit]
    if not luts:
        raise FileNotFoundError(f"No .cube LUTs found in {lut_dir}")

    with tempfile.TemporaryDirectory(prefix="lut_grid_") as td:
        tmp = Path(td)
        base_frame = tmp / "source.png"
        if inp.suffix.lower() in VIDEO_EXTS:
            subprocess.run(
                [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-ss", "1.0", "-i", str(inp), "-frames:v", "1", str(base_frame)],
                check=True,
            )
        else:
            with Image.open(inp) as im:
                im.convert("RGB").save(base_frame)

        with Image.open(base_frame) as im:
            bw, bh = im.size
        tile_h = max(120, int(round(tile_w * bh / bw)))
        cap_h = 30

        tiles: list[tuple[str, Path]] = [("Original 原片", base_frame)]
        for lut in luts:
            graded = tmp / f"{lut.stem}.png"
            subprocess.run(
                [
                    FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(base_frame),
                    "-vf", f"scale={tile_w}:{tile_h},format=rgb24,lut3d='{_esc_lut(lut)}',format=rgb24",
                    "-frames:v", "1", str(graded),
                ],
                check=True,
            )
            label = lut.stem[:26]
            tiles.append((label, graded))

        rows = math.ceil(len(tiles) / cols)
        pad, gap = 24, 14
        canvas_w = pad * 2 + cols * tile_w + (cols - 1) * gap
        canvas_h = pad * 2 + rows * (tile_h + cap_h) + (rows - 1) * gap
        sheet = Image.new("RGB", (canvas_w, canvas_h), (14, 17, 24))
        draw = ImageDraw.Draw(sheet)
        try:
            font = ImageFont.truetype(FONT_PATH, 16)
        except OSError:
            font = ImageFont.load_default()

        for idx, (label, path) in enumerate(tiles):
            r, c = divmod(idx, cols)
            x0 = pad + c * (tile_w + gap)
            y0 = pad + r * (tile_h + cap_h + gap)
            with Image.open(path) as tim:
                fitted = ImageOps.fit(tim.convert("RGB"), (tile_w, tile_h), Image.Resampling.LANCZOS)
            sheet.paste(fitted, (x0, y0))
            draw.rectangle((x0, y0 + tile_h, x0 + tile_w, y0 + tile_h + cap_h), fill=(24, 30, 44))
            draw.text((x0 + 8, y0 + tile_h + 6), label, font=font, fill=(235, 240, 250))

        out_png.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_png, format="PNG", optimize=True)
    print(f"[OK] LUT contact sheet ({len(luts)} LUTs + original) -> {out_png}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Grade a photo/video with a .cube LUT or build a multi-LUT comparison grid.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_grade = sub.add_parser("grade", help="Apply a single .cube LUT to an image or video")
    p_grade.add_argument("--input", type=Path, required=True, help="Source image or video path")
    p_grade.add_argument("--lut", type=Path, required=True, help="3D .cube LUT path")
    p_grade.add_argument("--output", type=Path, required=True, help="Output graded path")
    p_grade.add_argument("--intensity", type=float, default=0.85, help="Blend intensity 0.0..1.0 (default 0.85)")
    p_grade.add_argument("--crf", type=int, default=18, help="H.264 CRF for video output (default 18)")

    p_grid = sub.add_parser("grid", help="Render a visual multi-LUT contact sheet PNG")
    p_grid.add_argument("--input", type=Path, required=True, help="Source photo or video")
    p_grid.add_argument("--lut-dir", type=Path, required=True, help="Directory containing .cube files")
    p_grid.add_argument("--output", type=Path, required=True, help="Output contact sheet PNG")
    p_grid.add_argument("--cols", type=int, default=4, help="Grid columns (default 4)")
    p_grid.add_argument("--limit", type=int, default=11, help="Max LUTs to preview (default 11 + original = 12 tiles)")
    p_grid.add_argument("--tile-width", type=int, default=360, help="Width of each tile in px (default 360)")

    args = ap.parse_args()
    if args.cmd == "grade":
        grade_single(args.input, args.lut, args.output, args.intensity, args.crf)
    else:
        render_contact_sheet(args.input, args.lut_dir, args.output, args.cols, args.limit, args.tile_width)
    return 0


if __name__ == "__main__":
    sys.exit(main())
