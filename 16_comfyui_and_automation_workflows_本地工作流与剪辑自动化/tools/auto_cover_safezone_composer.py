#!/usr/bin/env python3
"""Automated High-CTR Chinese Cover & Platform Safe-Zone Composer (PIL).
Renders crisp multi-stroke Chinese main title, subtitle, and corner badge onto any background image
(or built-in obsidian-gold procedural backdrop), exporting BOTH a clean release PNG and an optional
platform safe-zone verification preview (Douyin 9:16/3:4, WeChat 16:9/4:3, Xiaohongshu 3:4, Bilibili 16:9).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PIL import Image, ImageDraw, ImageFont


def _require_pil():
    try:
        from PIL import Image, ImageDraw, ImageFont
        return Image, ImageDraw, ImageFont
    except ImportError as exc:
        raise SystemExit(
            "Pillow (PIL) is required to render images. Run with an arm64 Python that has Pillow "
            "(e.g. /Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python) or pass --dry-run."
        ) from exc

PLATFORMS: dict[str, dict] = {
    "douyin_9x16": {
        "size": (1080, 1920),
        "safe": (64, 220, 900, 1500),
        "danger": [(0, 0, 1080, 220, "TOP BAR"), (0, 1500, 1080, 1920, "BOTTOM UI"), (900, 760, 1080, 1500, "RIGHT ICONS")],
        "crop_ref": (0, 240, 1080, 1680, "3:4 FEED COVER"),
    },
    "douyin_3x4": {
        "size": (1080, 1440),
        "safe": (72, 100, 1008, 1340),
        "danger": [(0, 1340, 1080, 1440, "BOTTOM MARGIN")],
        "crop_ref": (0, 180, 1080, 1260, "1:1 GRID CROP"),
    },
    "wechat_16x9": {
        "size": (1920, 1080),
        "safe": (144, 96, 1776, 920),
        "danger": [(0, 920, 1920, 1080, "PLAYER BAR")],
        "crop_ref": (240, 0, 1680, 1080, "4:3 FEED CARD"),
    },
    "wechat_4x3": {
        "size": (1440, 1080),
        "safe": (84, 84, 1356, 996),
        "danger": [],
        "crop_ref": (0, 135, 1440, 945, "16:9 BAND"),
    },
    "xiaohongshu_3x4": {
        "size": (1200, 1600),
        "safe": (84, 108, 1116, 1492),
        "danger": [(0, 1492, 1200, 1600, "TITLE OVERLAY")],
        "crop_ref": (0, 200, 1200, 1400, "1:1 SQUARE CROP"),
    },
    "bilibili_16x9": {
        "size": (1920, 1080),
        "safe": (120, 220, 1800, 940),
        "danger": [(0, 0, 1920, 220, "DANMAKU CORRIDOR"), (0, 940, 1920, 1080, "SEEKBAR")],
        "crop_ref": None,
    },
}

FONT_CANDIDATES = [
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/Library/Fonts/Arial Unicode.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
]


def load_font(size: int, explicit_path: str | None = None):
    _, _, ImageFont = _require_pil()
    candidates = ([explicit_path] if explicit_path else []) + FONT_CANDIDATES
    for fp in candidates:
        if fp and Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def make_procedural_backdrop(size: tuple[int, int]):
    Image, ImageDraw, _ = _require_pil()
    w, h = size
    img = Image.new("RGB", (w, h), (10, 14, 24))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(12 + 28 * (1 - abs(t - 0.35)))
        g = int(18 + 34 * (1 - abs(t - 0.45)))
        b = int(34 + 44 * (1 - t * 0.6))
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    # Subtle geometric gold rule & vignette bands
    draw.rectangle([int(w * 0.06), int(h * 0.06), int(w * 0.94), int(h * 0.94)], outline=(217, 165, 58), width=3)
    draw.line([(int(w * 0.12), int(h * 0.2)), (int(w * 0.88), int(h * 0.2))], fill=(56, 189, 248), width=2)
    return img


def fit_cover(img, target_size: tuple[int, int]):
    Image, _, _ = _require_pil()
    tw, th = target_size
    sw, sh = img.size
    scale = max(tw / sw, th / sh)
    nw, nh = max(1, int(round(sw * scale))), max(1, int(round(sh * scale)))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return resized.crop((left, top, left + tw, top + th)).convert("RGBA")


def draw_multistroke_text(
    draw,
    pos: tuple[int, int],
    text: str,
    font,
    fill: tuple[int, int, int, int],
    inner_stroke: tuple[int, int, int, int],
    outer_stroke: tuple[int, int, int, int],
    stroke_px: int,
) -> None:
    x, y = pos
    # Drop shadow
    draw.text((x + stroke_px, y + stroke_px + 4), text, font=font, fill=(0, 0, 0, 170), anchor="mm", stroke_width=stroke_px + 4, stroke_fill=(0, 0, 0, 170))
    # Outer stroke
    draw.text((x, y), text, font=font, fill=outer_stroke, anchor="mm", stroke_width=stroke_px + 5, stroke_fill=outer_stroke)
    # Inner stroke + main fill
    draw.text((x, y), text, font=font, fill=fill, anchor="mm", stroke_width=stroke_px, stroke_fill=inner_stroke)


def compose_cover(
    platform_key: str,
    title: str,
    subtitle: str,
    badge: str,
    input_path: Path | None,
    font_path: str | None,
    y_ratio: float,
):
    Image, ImageDraw, _ = _require_pil()
    spec = PLATFORMS[platform_key]
    w, h = spec["size"]
    base = fit_cover(Image.open(input_path), (w, h)) if input_path else make_procedural_backdrop((w, h)).convert("RGBA")

    # Subtle bottom-center legibility gradient scrim
    scrim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    cy = int(h * y_ratio)
    band_h = int(min(w, h) * 0.42)
    for dy in range(-band_h, band_h + 1):
        alpha = int(145 * max(0.0, 1.0 - abs(dy) / band_h) ** 1.4)
        yy = cy + dy
        if 0 <= yy < h:
            sd.line([(0, yy), (w, yy)], fill=(6, 10, 18, alpha))
    composed = Image.alpha_composite(base, scrim)
    draw = ImageDraw.Draw(composed)

    short_side = min(w, h)
    title_sz = max(48, int(short_side * 0.095))
    sub_sz = max(30, int(short_side * 0.048))
    badge_sz = max(24, int(short_side * 0.034))
    f_title = load_font(title_sz, font_path)
    f_sub = load_font(sub_sz, font_path)
    f_badge = load_font(badge_sz, font_path)

    sx1, sy1, sx2, sy2 = spec["safe"]
    safe_cx = (sx1 + sx2) // 2

    if badge:
        bx, by = sx1 + 24, sy1 + 28
        bbox = draw.textbbox((0, 0), badge, font=f_badge)
        bw, bh = bbox[2] - bbox[0] + 44, bbox[3] - bbox[1] + 24
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=12, fill=(245, 158, 11, 235), outline=(254, 243, 199, 255), width=3)
        draw.text((bx + bw // 2, by + bh // 2), badge, font=f_badge, fill=(15, 23, 42, 255), anchor="mm")

    lines = [ln.strip() for ln in title.split("\\n") if ln.strip()]
    line_gap = int(title_sz * 1.24)
    start_y = cy - (len(lines) - 1) * line_gap // 2
    for idx, line in enumerate(lines):
        draw_multistroke_text(
            draw,
            (safe_cx, start_y + idx * line_gap),
            line,
            f_title,
            fill=(255, 220, 64, 255),
            inner_stroke=(16, 18, 24, 255),
            outer_stroke=(255, 255, 255, 230),
            stroke_px=max(5, title_sz // 16),
        )

    if subtitle:
        sub_y = start_y + len(lines) * line_gap + int(sub_sz * 0.35)
        draw_multistroke_text(
            draw,
            (safe_cx, sub_y),
            subtitle,
            f_sub,
            fill=(248, 250, 252, 255),
            inner_stroke=(15, 23, 42, 255),
            outer_stroke=(56, 189, 248, 220),
            stroke_px=max(3, sub_sz // 16),
        )

    clean = composed.convert("RGB")

    # Safe-zone preview overlay
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    f_lbl = load_font(max(22, int(short_side * 0.026)), font_path)
    for dx1, dy1, dx2, dy2, label in spec["danger"]:
        od.rectangle([dx1, dy1, dx2, dy2], fill=(239, 68, 68, 72), outline=(248, 113, 113, 210), width=3)
        od.text(((dx1 + dx2) // 2, (dy1 + dy2) // 2), label, font=f_lbl, fill=(254, 202, 202, 240), anchor="mm")
    od.rectangle([sx1, sy1, sx2, sy2], outline=(34, 197, 94, 240), width=6)
    od.text((sx1 + 18, sy1 + 14), f"SAFE ZONE ({platform_key})", font=f_lbl, fill=(74, 222, 128, 255))
    if spec["crop_ref"]:
        cx1, cy1, cx2, cy2, clabel = spec["crop_ref"]
        od.rectangle([cx1, cy1, cx2, cy2], outline=(56, 189, 248, 220), width=4)
        od.text((cx2 - 18, cy1 + 14), clabel, font=f_lbl, fill=(125, 211, 252, 255), anchor="ra")
    preview = Image.alpha_composite(composed, overlay).convert("RGB")
    return clean, preview


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Automated multi-stroke Chinese cover & platform safe-zone composer.")
    p.add_argument("--input", default=None, help="Optional background image path (uses built-in procedural backdrop if omitted).")
    p.add_argument("--output", required=True, help="Output clean cover PNG path.")
    p.add_argument("--safezone-preview", default=None, help="Optional output path for safe-zone overlay inspection PNG.")
    p.add_argument("--platform", choices=sorted(PLATFORMS.keys()), default="douyin_9x16", help="Target platform safe-zone spec.")
    p.add_argument("--title", required=True, help="Main Chinese/English title (use '\\n' for multi-line break).")
    p.add_argument("--subtitle", default="", help="Secondary hook subtitle line.")
    p.add_argument("--badge", default="4K HDR", help="Corner category/series badge (empty string to hide).")
    p.add_argument("--y-ratio", type=float, default=0.46, help="Vertical anchor ratio for main title block (default: 0.46).")
    p.add_argument("--font", default=None, help="Optional explicit TrueType/TTC font path.")
    p.add_argument("--dry-run", action="store_true", help="Print resolved cover dimensions, safe-zone box, and exit without writing.")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    spec = PLATFORMS[args.platform]
    in_path = Path(args.input) if args.input else None
    if in_path and not in_path.exists():
        print(f"Input image not found: {in_path}", file=sys.stderr)
        return 1
    if args.dry_run:
        print(json.dumps({
            "platform": args.platform,
            "size": spec["size"],
            "safe_box": spec["safe"],
            "title": args.title,
            "output": args.output,
            "safezone_preview": args.safezone_preview,
            "dry_run": True,
        }, ensure_ascii=False, indent=2))
        return 0
    clean, preview = compose_cover(args.platform, args.title, args.subtitle, args.badge, in_path, args.font, args.y_ratio)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    clean.save(out, format="PNG", optimize=True)
    if args.safezone_preview:
        prev = Path(args.safezone_preview)
        prev.parent.mkdir(parents=True, exist_ok=True)
        preview.save(prev, format="PNG", optimize=True)
    print(json.dumps({
        "platform": args.platform,
        "size": list(clean.size),
        "clean_png": str(out),
        "safezone_preview": str(args.safezone_preview) if args.safezone_preview else None,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
