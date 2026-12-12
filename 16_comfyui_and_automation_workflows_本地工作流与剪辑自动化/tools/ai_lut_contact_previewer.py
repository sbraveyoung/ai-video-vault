#!/usr/bin/env python3
"""Render a 3x3 or 4x4 labeled contact sheet comparing multiple 06_ .cube 3D LUTs via FFmpeg lut3d + PIL."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
DEFAULT_LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE"
DEFAULT_FFMPEG = "/opt/homebrew/bin/ffmpeg"
DEFAULT_FONT = "/System/Library/Fonts/STHeiti Medium.ttc"
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm"}


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in (DEFAULT_FONT, "/System/Library/Fonts/Hiragino Sans GB.ttc"):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def parse_grid(spec: str) -> tuple[int, int]:
    parts = spec.lower().split("x")
    if len(parts) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
        raise ValueError(f"Invalid --grid '{spec}', expected e.g. 3x3 or 4x4")
    return max(1, int(parts[0])), max(1, int(parts[1]))


def extract_base_frame(inp: Path, dst_png: Path, timestamp: float, tile_w: int, ffmpeg_bin: str) -> None:
    cmd = [ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error"]
    if inp.suffix.lower() in VIDEO_EXTS:
        cmd.extend(["-ss", f"{timestamp:.3f}"])
    cmd.extend([
        "-i", str(inp),
        "-vf", f"scale={tile_w}:-2:flags=lanczos",
        "-frames:v", "1", str(dst_png),
    ])
    subprocess.run(cmd, check=True)


def apply_lut(base_png: Path, lut_path: Path, dst_png: Path, intensity: float, ffmpeg_bin: str) -> None:
    lut_esc = str(lut_path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    if intensity >= 0.999:
        vf = f"lut3d='{lut_esc}'"
        cmd = [ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error", "-i", str(base_png), "-vf", vf, "-frames:v", "1", str(dst_png)]
    else:
        fc = (
            f"[0:v]split=2[raw][g];"
            f"[g]lut3d='{lut_esc}',format=rgba,colorchannelmixer=aa={intensity:.3f}[ga];"
            f"[raw]format=rgba[ra];[ra][ga]overlay=0:0,format=rgb24[out]"
        )
        cmd = [
            ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(base_png), "-filter_complex", fc, "-map", "[out]", "-frames:v", "1", str(dst_png),
        ]
    subprocess.run(cmd, check=True)


def discover_luts(lut_dir: Path, explicit: list[str], pattern: str, max_count: int) -> list[Path]:
    if explicit:
        found = [Path(p) for p in explicit if Path(p).exists()]
    else:
        found = sorted(lut_dir.rglob("*.cube"))
        if pattern:
            low = pattern.lower()
            found = [p for p in found if low in p.name.lower()]
    return found[:max_count]


def build_contact_sheet(
    base_png: Path,
    luts: list[Path],
    cols: int,
    rows: int,
    intensity: float,
    include_raw: bool,
    out_path: Path,
    ffmpeg_bin: str,
) -> dict[str, object]:
    with Image.open(base_png) as b_im:
        tile_w, tile_h = b_im.size
        raw_img = b_im.convert("RGB")

    header_h = 64
    label_h = 34
    pad = 12
    cell_w = tile_w
    cell_h = tile_h + label_h
    sheet_w = pad + cols * (cell_w + pad)
    sheet_h = header_h + pad + rows * (cell_h + pad)

    sheet = Image.new("RGB", (sheet_w, sheet_h), (14, 17, 24))
    draw = ImageDraw.Draw(sheet)
    f_hdr = load_font(26)
    f_lbl = load_font(17)
    draw.text(
        (pad, 18),
        f"LUT Contact Sheet · {cols}x{rows} · Intensity {int(round(intensity * 100))}%",
        font=f_hdr,
        fill=(240, 244, 250),
    )

    tiles: list[tuple[str, Image.Image]] = []
    if include_raw:
        tiles.append(("00 · RAW / Original", raw_img))

    with tempfile.TemporaryDirectory() as td:
        for idx, lp in enumerate(luts):
            graded_png = Path(td) / f"g_{idx:02d}.png"
            apply_lut(base_png, lp, graded_png, intensity, ffmpeg_bin)
            with Image.open(graded_png) as gim:
                label = lp.stem[:34] + ("…" if len(lp.stem) > 34 else "")
                tiles.append((f"{idx + 1:02d} · {label}", gim.convert("RGB")))

    for idx, (label, tile_im) in enumerate(tiles[: cols * rows]):
        r, c = divmod(idx, cols)
        x = pad + c * (cell_w + pad)
        y = header_h + pad + r * (cell_h + pad)
        sheet.paste(tile_im, (x, y))
        draw.rectangle([x, y + tile_h, x + cell_w, y + cell_h], fill=(24, 29, 40))
        color = (120, 230, 190) if idx == 0 and include_raw else (232, 236, 244)
        draw.text((x + 10, y + tile_h + 7), label, font=f_lbl, fill=color)
        draw.rectangle([x, y, x + cell_w - 1, y + cell_h - 1], outline=(52, 62, 82), width=1)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=95)
    return {
        "output": str(out_path),
        "sheet_size": [sheet_w, sheet_h],
        "tile_size": [tile_w, tile_h],
        "tiles_rendered": min(len(tiles), cols * rows),
        "luts": [p.name for p in luts],
    }


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Render a labeled 3x3 or 4x4 contact sheet comparing multiple 06_ .cube LUTs on any frame."
    )
    ap.add_argument("-i", "--input", required=True, help="Source image (.png/.jpg) or video (.mp4/.mov) frame.")
    ap.add_argument("-o", "--output", required=True, help="Output contact sheet image path (.png/.jpg).")
    ap.add_argument("--lut-dir", default=str(DEFAULT_LUT_DIR), help="Directory containing .cube 3D LUT files.")
    ap.add_argument("--luts", nargs="*", default=[], help="Optional explicit list of .cube paths.")
    ap.add_argument("--pattern", default="", help="Optional substring filter on .cube filenames.")
    ap.add_argument("--grid", default="3x3", help="Grid layout ColsxRows (e.g. 3x3, 4x4, 2x2).")
    ap.add_argument("--tile-width", type=int, default=420, help="Tile width in pixels (default: 420).")
    ap.add_argument("--intensity", type=float, default=0.85, help="LUT blend intensity 0.0-1.0 (default: 0.85).")
    ap.add_argument("--timestamp", type=float, default=0.5, help="Frame timestamp in seconds if input is video.")
    ap.add_argument("--no-raw", action="store_true", help="Omit slot 0 RAW reference tile.")
    ap.add_argument("--ffmpeg", default=DEFAULT_FFMPEG, help="FFmpeg binary path.")
    ap.add_argument("--dry-run", action="store_true", help="Print selected LUTs and sheet plan without rendering.")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    inp = Path(args.input)
    if not inp.exists():
        print(f"ERROR: input not found: {inp}", file=sys.stderr)
        return 1

    cols, rows = parse_grid(args.grid)
    include_raw = not args.no_raw
    lut_slots = max(1, cols * rows - (1 if include_raw else 0))
    luts = discover_luts(Path(args.lut_dir), args.luts, args.pattern, lut_slots)
    if not luts:
        print(f"ERROR: no .cube LUTs matched in {args.lut_dir}", file=sys.stderr)
        return 1

    intensity = max(0.0, min(1.0, args.intensity))
    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "input": str(inp),
            "output": args.output,
            "grid": f"{cols}x{rows}",
            "include_raw": include_raw,
            "intensity": intensity,
            "lut_count": len(luts),
            "luts": [p.name for p in luts],
        }, ensure_ascii=False, indent=2))
        return 0

    with tempfile.TemporaryDirectory() as td:
        base_png = Path(td) / "base.png"
        extract_base_frame(inp, base_png, args.timestamp, args.tile_width, args.ffmpeg)
        res = build_contact_sheet(
            base_png=base_png,
            luts=luts,
            cols=cols,
            rows=rows,
            intensity=intensity,
            include_raw=include_raw,
            out_path=Path(args.output),
            ffmpeg_bin=args.ffmpeg,
        )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
