#!/usr/bin/env python3
"""Batch generate platform-safe 9:16, 16:9, or 3:4 covers from CSV/JSON lists using library stills, frames, and macOS fonts."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
DEFAULT_BG_DIR = ROOT / "01_images_图片素材/nature_scenery_自然风光与通用空镜"
DEFAULT_FRAME_DIR = ROOT / "21_cover_and_thumbnail_templates_高点击率封面模板与安全区"
FONTS = {
    "heiti": "/System/Library/Fonts/STHeiti Medium.ttc",
    "hiragino": "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "songti": "/System/Library/Fonts/Supplemental/Songti.ttc",
}
PROFILES: dict[str, dict[str, Any]] = {
    "douyin_9x16": {"size": (1080, 1920), "safe": (80, 320, 820, 1120)},
    "wechat_9x16": {"size": (1080, 1920), "safe": (80, 300, 920, 1160)},
    "xhs_3x4": {"size": (1242, 1656), "safe": (90, 140, 1062, 1340)},
    "bilibili_16x9": {"size": (1920, 1080), "safe": (120, 110, 1680, 820)},
    "wechat_16x9": {"size": (1920, 1080), "safe": (140, 120, 1640, 800)},
}


def load_font(font_key: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    fpath = FONTS.get(font_key, font_key)
    try:
        if Path(fpath).exists():
            return ImageFont.truetype(fpath, size=size)
    except Exception:
        pass
    for fallback in FONTS.values():
        if Path(fallback).exists():
            try:
                return ImageFont.truetype(fallback, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def parse_hex_rgb(hex_str: str) -> tuple[int, int, int]:
    s = hex_str.strip().lstrip("#")
    if len(s) != 6:
        return (245, 197, 66)
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def fit_cover(im: Image.Image, target_w: int, target_h: int) -> Image.Image:
    src_w, src_h = im.size
    scale = max(target_w / max(1, src_w), target_h / max(1, src_h))
    nw, nh = max(target_w, int(round(src_w * scale))), max(target_h, int(round(src_h * scale)))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - target_w) // 2
    top = (nh - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h)).convert("RGBA")


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_w: int) -> list[str]:
    lines: list[str] = []
    for para in text.splitlines():
        cur = ""
        for ch in para:
            cand = cur + ch
            bbox = draw.textbbox((0, 0), cand, font=font)
            if bbox[2] - bbox[0] <= max_w or not cur:
                cur = cand
            else:
                lines.append(cur)
                cur = ch
        if cur:
            lines.append(cur)
    return lines or [text]


def load_items(inp: Path) -> list[dict[str, Any]]:
    if inp.suffix.lower() == ".json":
        raw = json.loads(inp.read_text(encoding="utf-8"))
        return raw if isinstance(raw, list) else list(raw.get("items") or [])
    with inp.open("r", encoding="utf-8-sig", newline="") as fh:
        return [dict(row) for row in csv.DictReader(fh)]


def pick_pool(directory: Path, prefix: str = "") -> list[Path]:
    if not directory.exists():
        return []
    return [
        p for p in sorted(directory.iterdir())
        if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
        and (not prefix or p.name.startswith(prefix))
    ]


def resolve_asset(val: str | None, pool: list[Path], idx: int, root: Path) -> Path | None:
    if val:
        p = Path(val)
        if not p.is_absolute():
            p = root / p
        if p.exists():
            return p
    return pool[idx % len(pool)] if pool else None


def render_cover(
    item: dict[str, Any],
    out_path: Path,
    profile_name: str,
    bg_path: Path | None,
    frame_path: Path | None,
    font_key: str,
    show_safezone: bool,
) -> dict[str, Any]:
    prof = PROFILES.get(profile_name, PROFILES["douyin_9x16"])
    w, h = prof["size"]
    sx, sy, sw, sh = prof["safe"]

    if bg_path and bg_path.exists():
        with Image.open(bg_path) as im:
            canvas = fit_cover(im, w, h)
    else:
        canvas = Image.new("RGBA", (w, h), (18, 22, 34, 255))

    scrim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(h):
        t = y / max(1, h - 1)
        alpha = int(175 * (0.25 + 0.75 * abs(t - 0.35)))
        sd.line([(0, y), (w, y)], fill=(8, 12, 22, min(200, alpha)))
    canvas = Image.alpha_composite(canvas, scrim)

    if frame_path and frame_path.exists():
        with Image.open(frame_path) as fim:
            frame = fim.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
            canvas = Image.alpha_composite(canvas, frame)
        fmeta = Path(f"{frame_path}.meta.json")
        if fmeta.exists():
            try:
                vp = (json.loads(fmeta.read_text(encoding="utf-8")).get("measured_tech") or {}).get("transparent_viewport_bbox")
                if isinstance(vp, list) and len(vp) == 4 and vp[2] > 200 and vp[3] > 200:
                    sx, sy, sw, sh = int(vp[0]), int(vp[1]), int(vp[2]), int(vp[3])
            except Exception:
                pass

    draw = ImageDraw.Draw(canvas)
    accent = parse_hex_rgb(str(item.get("accent") or "#F5C542"))
    title = str(item.get("title") or "AI 视频封面模板").strip()
    subtitle = str(item.get("subtitle") or "").strip()
    badge = str(item.get("badge") or "").strip()

    pad = 42
    text_w = max(240, sw - pad * 2)
    title_sz = max(54, int(min(w, h) * 0.082))
    sub_sz = max(32, int(title_sz * 0.52))
    badge_sz = max(26, int(title_sz * 0.36))
    f_title = load_font(str(item.get("font") or font_key), title_sz)
    f_sub = load_font(str(item.get("font") or font_key), sub_sz)
    f_badge = load_font(str(item.get("font") or font_key), badge_sz)

    cursor_y = sy + int(sh * 0.16)
    if badge:
        bb = draw.textbbox((0, 0), badge, font=f_badge)
        bw, bh = (bb[2] - bb[0]) + 44, (bb[3] - bb[1]) + 22
        bx = sx + (sw - bw) // 2
        draw.rounded_rectangle([bx, cursor_y, bx + bw, cursor_y + bh], radius=bh // 2, fill=(*accent, 235))
        draw.text((bx + 22, cursor_y + 8), badge, font=f_badge, fill=(14, 16, 22, 255))
        cursor_y += bh + 34

    title_lines = wrap_text(draw, title, f_title, text_w)[:4]
    for ln in title_lines:
        bb = draw.textbbox((0, 0), ln, font=f_title)
        lw, lh = bb[2] - bb[0], bb[3] - bb[1]
        tx = sx + (sw - lw) // 2
        draw.text((tx, cursor_y), ln, font=f_title, fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=(10, 14, 24, 245))
        cursor_y += lh + 22

    if subtitle:
        cursor_y += 12
        sub_lines = wrap_text(draw, subtitle, f_sub, text_w)[:3]
        for ln in sub_lines:
            bb = draw.textbbox((0, 0), ln, font=f_sub)
            lw, lh = bb[2] - bb[0], bb[3] - bb[1]
            tx = sx + (sw - lw) // 2
            draw.rounded_rectangle([tx - 18, cursor_y - 8, tx + lw + 18, cursor_y + lh + 12], radius=12, fill=(10, 14, 24, 185))
            draw.text((tx, cursor_y), ln, font=f_sub, fill=(*accent, 255))
            cursor_y += lh + 22

    if show_safezone:
        draw.rectangle([sx, sy, sx + sw, sy + sh], outline=(0, 235, 175, 220), width=4)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, quality=95)
    return {"output": str(out_path), "size": [w, h], "profile": profile_name, "title": title}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Batch generate platform-safe 9:16/16:9/3:4 covers from a CSV or JSON title list."
    )
    ap.add_argument("-i", "--input", required=True, help="CSV or JSON file with title, subtitle, badge, bg, frame columns.")
    ap.add_argument("-o", "--out-dir", required=True, help="Output directory for generated cover PNGs.")
    ap.add_argument("--platform", choices=list(PROFILES.keys()), default="douyin_9x16", help="Default platform safe-zone profile.")
    ap.add_argument("--bg-dir", default=str(DEFAULT_BG_DIR), help="Fallback background still directory (01_/27_).")
    ap.add_argument("--frame-dir", default=str(DEFAULT_FRAME_DIR), help="Optional 21_ RGBA cover frame directory.")
    ap.add_argument("--use-frames", action="store_true", help="Auto-overlay matching aspect cover_*.png frames from --frame-dir.")
    ap.add_argument("--font", choices=list(FONTS.keys()), default="heiti", help="macOS system Chinese font preset.")
    ap.add_argument("--show-safezone", action="store_true", help="Draw safe-zone diagnostic bounding box.")
    ap.add_argument("--root", default=str(ROOT), help="Repository root for resolving relative asset paths.")
    ap.add_argument("--dry-run", action="store_true", help="Validate list and print planned covers without writing images.")
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    inp = Path(args.input)
    if not inp.exists():
        print(f"ERROR: input list not found: {inp}", file=sys.stderr)
        return 1
    root = Path(args.root)
    out_dir = Path(args.out_dir)
    items = load_items(inp)
    if not items:
        print("ERROR: input CSV/JSON contains 0 items.", file=sys.stderr)
        return 1

    bg_pool = pick_pool(Path(args.bg_dir))
    aspect_tag = "16x9" if "16x9" in args.platform else ("3x4" if "3x4" in args.platform else "9x16")
    frame_pool = [p for p in pick_pool(Path(args.frame_dir), "cover_") if aspect_tag in p.name] if args.use_frames else []

    results: list[dict[str, Any]] = []
    for idx, item in enumerate(items):
        prof = str(item.get("platform") or args.platform)
        name = str(item.get("output_name") or f"cover_{idx + 1:03d}_{prof}.png")
        if not name.lower().endswith((".png", ".jpg")):
            name += ".png"
        bg = resolve_asset(item.get("bg"), bg_pool, idx, root)
        frame = resolve_asset(item.get("frame"), frame_pool, idx, root)
        out_path = out_dir / name
        if args.dry_run:
            results.append({
                "index": idx + 1,
                "output": str(out_path),
                "profile": prof,
                "title": item.get("title", ""),
                "bg": str(bg) if bg else None,
                "frame": str(frame) if frame else None,
            })
        else:
            results.append(render_cover(item, out_path, prof, bg, frame, args.font, args.show_safezone))

    print(json.dumps({"dry_run": args.dry_run, "count": len(results), "covers": results}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
