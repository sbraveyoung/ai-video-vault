#!/usr/bin/env python3
"""Generate transparent RGBA PNG UI overlays, 33^3 .cube 3D LUTs, and storyboard templates."""

from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
OVERLAY_DIR = ROOT / "01_images_图片素材" / "overlays_UI贴纸与字幕条_透明PNG"
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"
TPL_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "templates_爆款分镜与提示词模板"

FONT_HEITI = "/System/Library/Fonts/STHeiti Medium.ttc"
FONT_HIRAGINO = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FONT_SONGTI = "/System/Library/Fonts/Supplemental/Songti.ttc"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    stroke_width: int = 0,
    stroke_fill: tuple[int, int, int, int] | None = None,
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = xy[0] - tw / 2 - bbox[0]
    y = xy[1] - th / 2 - bbox[1]
    draw.text(
        (x, y),
        text,
        font=font,
        fill=fill,
        stroke_width=stroke_width,
        stroke_fill=stroke_fill,
    )


def make_gradient_rect(
    w: int,
    h: int,
    c1: tuple[int, int, int, int],
    c2: tuple[int, int, int, int],
    horizontal: bool = True,
) -> Image.Image:
    if horizontal:
        t = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :, None]
        t = np.repeat(t, h, axis=0)
    else:
        t = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
        t = np.repeat(t, w, axis=1)
    a = np.array(c1, dtype=np.float32)[None, None, :]
    b = np.array(c2, dtype=np.float32)[None, None, :]
    arr = np.clip(a * (1.0 - t) + b * t, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGBA")


def apply_rounded_mask(img: Image.Image, radius: int) -> Image.Image:
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    out = img.copy()
    alpha = np.array(out.getchannel("A"), dtype=np.float32)
    m = np.array(mask, dtype=np.float32) / 255.0
    out.putalpha(Image.fromarray(np.clip(alpha * m, 0, 255).astype(np.uint8), mode="L"))
    return out


def draw_star(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    fill: tuple[int, int, int, int],
) -> None:
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(pts, fill=fill)


def draw_heart(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    size: float,
    fill: tuple[int, int, int, int],
) -> None:
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        x = 16 * (math.sin(t) ** 3)
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 18.0, cy + y * size / 18.0))
    draw.polygon(pts, fill=fill)


def draw_plus_badge(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r: float,
    circle_fill: tuple[int, int, int, int],
    plus_fill: tuple[int, int, int, int],
) -> None:
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=circle_fill)
    arm = r * 0.52
    thick = max(3, int(r * 0.22))
    draw.rounded_rectangle((cx - arm, cy - thick / 2, cx + arm, cy + thick / 2), radius=thick // 2, fill=plus_fill)
    draw.rounded_rectangle((cx - thick / 2, cy - arm, cx + thick / 2, cy + arm), radius=thick // 2, fill=plus_fill)


def draw_warning_triangle(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    size: float,
    fill: tuple[int, int, int, int],
    mark_fill: tuple[int, int, int, int],
) -> None:
    h = size * math.sqrt(3) / 2
    pts = [(cx, cy - h * 0.58), (cx - size / 2, cy + h * 0.42), (cx + size / 2, cy + h * 0.42)]
    draw.polygon(pts, fill=fill)
    w_bar = max(4, size * 0.11)
    draw.rounded_rectangle(
        (cx - w_bar / 2, cy - h * 0.22, cx + w_bar / 2, cy + h * 0.14),
        radius=int(w_bar / 2),
        fill=mark_fill,
    )
    dot_r = w_bar * 0.62
    draw.ellipse((cx - dot_r, cy + h * 0.21, cx + dot_r, cy + h * 0.21 + 2 * dot_r), fill=mark_fill)


def build_ui_01_safe_zone() -> None:
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Top status / search danger zone (0..160)
    d.rectangle((0, 0, w, 160), fill=(255, 68, 88, 62))
    d.line((0, 160, w, 160), fill=(255, 92, 108, 220), width=3)

    # Right interaction column (avatar, like, comment, share: x=880..1080, y=820..1560)
    d.rounded_rectangle((880, 820, 1068, 1548), radius=24, fill=(255, 165, 0, 62), outline=(255, 188, 52, 225), width=3)

    # Bottom caption / music bar danger zone (y=1560..1920)
    d.rectangle((0, 1560, w, h), fill=(255, 68, 88, 68))
    d.line((0, 1560, w, 1560), fill=(255, 92, 108, 220), width=3)

    # Safe center frame (green dashed guide)
    safe = (48, 188, 856, 1532)
    d.rounded_rectangle(safe, radius=20, outline=(42, 232, 152, 225), width=4)

    # Rule-of-thirds light guide lines inside safe box
    sx0, sy0, sx1, sy1 = safe
    for frac in (1 / 3, 2 / 3):
        gx = int(sx0 + (sx1 - sx0) * frac)
        gy = int(sy0 + (sy1 - sy0) * frac)
        d.line((gx, sy0, gx, sy1), fill=(42, 232, 152, 95), width=2)
        d.line((sx0, gy, sx1, gy), fill=(42, 232, 152, 95), width=2)

    # Labels
    f_lg = load_font(FONT_HEITI, 34)
    f_md = load_font(FONT_HIRAGINO, 28)
    f_sm = load_font(FONT_HIRAGINO, 24)

    draw_centered_text(d, (w / 2, 82), "顶部状态栏 / 搜索栏遮挡区 (0-160px)", f_md, (255, 225, 228, 235))
    draw_centered_text(d, (452, 244), "核心安全构图区 · 字幕与主体放置于此", f_lg, (130, 255, 200, 240))
    draw_centered_text(d, (452, 1475), "建议字幕主视觉基线 (避开底部文案)", f_sm, (180, 255, 220, 230))
    draw_centered_text(d, (974, 1140), "右侧", f_md, (255, 236, 185, 240))
    draw_centered_text(d, (974, 1185), "互动", f_md, (255, 236, 185, 240))
    draw_centered_text(d, (974, 1230), "遮挡区", f_md, (255, 236, 185, 240))
    draw_centered_text(d, (w / 2, 1735), "底部账号名 / 标题文案 / 进度条遮挡区 (1560-1920px)", f_md, (255, 225, 228, 235))

    # Corner markers for safe zone
    c = (42, 232, 152, 255)
    L = 34
    for (x, y, dx, dy) in [
        (sx0, sy0, 1, 1),
        (sx1, sy0, -1, 1),
        (sx0, sy1, 1, -1),
        (sx1, sy1, -1, -1),
    ]:
        d.line((x, y, x + dx * L, y), fill=c, width=6)
        d.line((x, y, x, y + dy * L), fill=c, width=6)

    img.save(OVERLAY_DIR / "ui_01_抖音竖屏安全区参考网格_1080x1920.png")


def build_ui_02_cinema_letterbox() -> None:
    w, h = 1920, 1080
    bar = 132
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, bar), fill=(6, 7, 10, 255))
    d.rectangle((0, h - bar, w, h), fill=(6, 7, 10, 255))
    # Subtle warm gold cinematic hairlines
    d.line((0, bar, w, bar), fill=(214, 178, 102, 165), width=2)
    d.line((0, h - bar, w, h - bar), fill=(214, 178, 102, 165), width=2)
    # Subtle corner film marks in black bars
    f_xs = load_font(FONT_HIRAGINO, 18)
    d.text((48, 52), "CINEMASCOPE  2.35 : 1", font=f_xs, fill=(214, 178, 102, 125))
    d.text((w - 220, h - 78), "REC  24FPS  HQ", font=f_xs, fill=(214, 178, 102, 125))
    img.save(OVERLAY_DIR / "ui_02_视频号电影感235遮幅黑边_1920x1080.png")


def build_ui_03_lower_third_gold() -> None:
    w, h = 1920, 1080
    S = 2
    canvas = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))

    bx, by, bw, bh = 96 * S, 816 * S, 760 * S, 152 * S
    # Soft drop shadow
    shadow = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((bx + 8, by + 16, bx + bw + 8, by + bh + 16), radius=26, fill=(0, 0, 0, 155))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(shadow)

    # Glass dark gradient body
    plate = make_gradient_rect(bw, bh, (14, 17, 26, 224), (24, 29, 44, 190), horizontal=True)
    plate = apply_rounded_mask(plate, radius=26)
    canvas.alpha_composite(plate, (bx, by))

    # Top subtle glass highlight
    shine = make_gradient_rect(bw, bh // 2, (255, 255, 255, 26), (255, 255, 255, 0), horizontal=False)
    shine = apply_rounded_mask(shine, radius=26)
    canvas.alpha_composite(shine, (bx, by))

    d = ImageDraw.Draw(canvas)
    # Outer metallic gold border
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=26, outline=(228, 192, 118, 200), width=4)
    # Left solid warm-gold accent bar
    gold_bar = make_gradient_rect(18, bh - 36, (255, 226, 150, 255), (196, 144, 54, 255), horizontal=False)
    gold_bar = apply_rounded_mask(gold_bar, radius=9)
    canvas.alpha_composite(gold_bar, (bx + 26, by + 18))

    # Subtle separator line (clean blank plate ready for custom text in CapCut/PR)
    d.line((bx + 76, by + 172, bx + bw - 90, by + 172), fill=(228, 192, 118, 90), width=2)
    # Decorative right diamond accents
    for idx in range(3):
        cx = bx + bw - 54 - idx * 24
        cy = by + 48
        r = 6
        d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=(238, 200, 122, 190 - idx * 45))

    out = canvas.resize((w, h), Image.Resampling.LANCZOS)
    out.save(OVERLAY_DIR / "ui_03_毛玻璃人物名片字幕条_金黑_1920x1080.png")


def build_ui_04_neon_caption_plate() -> None:
    w, h = 1080, 320
    S = 2
    canvas = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))

    pad_x, pad_y = 68 * S, 48 * S
    bw, bh = (w - 136) * S, (h - 96) * S

    # Neon outer glow layer
    glow = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((pad_x, pad_y, pad_x + bw, pad_y + bh), radius=36, outline=(0, 240, 255, 200), width=14)
    gd.rounded_rectangle((pad_x + 16, pad_y + 16, pad_x + bw - 16, pad_y + bh - 16), radius=30, outline=(196, 72, 255, 175), width=10)
    glow = glow.filter(ImageFilter.GaussianBlur(24))
    canvas.alpha_composite(glow)

    # Translucent dark cyber fill
    body = make_gradient_rect(bw, bh, (10, 16, 36, 224), (32, 14, 52, 218), horizontal=True)
    body = apply_rounded_mask(body, radius=36)
    canvas.alpha_composite(body, (pad_x, pad_y))

    # Crisp gradient border stroke
    border_fill = make_gradient_rect(bw, bh, (0, 245, 255, 255), (208, 78, 255, 255), horizontal=True)
    bmask = Image.new("L", (bw, bh), 0)
    bd = ImageDraw.Draw(bmask)
    bd.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=36, outline=255, width=7)
    border_fill.putalpha(bmask)
    canvas.alpha_composite(border_fill, (pad_x, pad_y))

    # Cyber corner brackets & bottom scan accents
    d = ImageDraw.Draw(canvas)
    d.line((pad_x + 54, pad_y + 26, pad_x + 210, pad_y + 26), fill=(0, 245, 255, 230), width=5)
    d.line((pad_x + bw - 210, pad_y + bh - 26, pad_x + bw - 54, pad_y + bh - 26), fill=(214, 96, 255, 230), width=5)
    for i in range(5):
        x0 = pad_x + bw - 180 + i * 24
        d.rectangle((x0, pad_y + 22, x0 + 12, pad_y + 32), fill=(0, 245, 255, 190 - i * 25))

    out = canvas.resize((w, h), Image.Resampling.LANCZOS)
    out.save(OVERLAY_DIR / "ui_04_科技感霓虹字幕底板_青紫_1080x320.png")


def build_ui_05_drama_badge() -> None:
    w, h = 640, 220
    S = 2
    canvas = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    px, py = 36 * S, 42 * S
    bw, bh = (w - 72) * S, (h - 84) * S

    # Warm gold glow behind pill
    glow = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((px, py, px + bw, py + bh), radius=bh // 2, fill=(246, 178, 56, 110))
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    canvas.alpha_composite(glow)

    # Dark gold-black pill body
    body = make_gradient_rect(bw, bh, (18, 14, 12, 242), (46, 28, 12, 236), horizontal=True)
    body = apply_rounded_mask(body, radius=bh // 2)
    canvas.alpha_composite(body, (px, py))

    # Left crimson-gold tag pill
    tag_w = int(bw * 0.42)
    tag = make_gradient_rect(tag_w, bh - 20, (226, 46, 56, 255), (245, 134, 34, 255), horizontal=True)
    tag = apply_rounded_mask(tag, radius=(bh - 20) // 2)
    canvas.alpha_composite(tag, (px + 12, py + 10))

    # Outer bright gold ring
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((px, py, px + bw, py + bh), radius=bh // 2, outline=(252, 212, 116, 255), width=6)

    f_left = load_font(FONT_HEITI, 54 * S)
    f_right = load_font(FONT_HEITI, 46 * S)
    draw_centered_text(d, (px + 12 + tag_w / 2, py + bh / 2), "热播短剧", f_left, (255, 252, 242, 255))
    draw_centered_text(d, (px + tag_w + (bw - tag_w) / 2 + 4, py + bh / 2), "高能反转", f_right, (255, 224, 142, 255))

    out = canvas.resize((w, h), Image.Resampling.LANCZOS)
    out.save(OVERLAY_DIR / "ui_05_短剧角标_热播短剧高能剧情_640x220.png")


def build_ui_06_tbc_stamp() -> None:
    w, h = 840, 360
    S = 2
    canvas = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    px, py = 54 * S, 46 * S
    bw, bh = (w - 108) * S, (h - 92) * S

    # Crimson aura
    glow = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((px, py, px + bw, py + bh), radius=28, outline=(232, 42, 56, 210), width=18)
    glow = glow.filter(ImageFilter.GaussianBlur(26))
    canvas.alpha_composite(glow)

    # Dark filmic backdrop inside stamp
    bg = make_gradient_rect(bw, bh, (18, 6, 10, 216), (40, 10, 14, 210), horizontal=False)
    bg = apply_rounded_mask(bg, radius=24)
    canvas.alpha_composite(bg, (px, py))

    d = ImageDraw.Draw(canvas)
    # Double cinematic border (crimson + warm gold)
    d.rounded_rectangle((px, py, px + bw, py + bh), radius=24, outline=(235, 62, 72, 255), width=10)
    d.rounded_rectangle((px + 18, py + 18, px + bw - 18, py + bh - 18), radius=16, outline=(245, 200, 118, 225), width=4)

    f_main = load_font(FONT_SONGTI, 108 * S)
    f_sub = load_font(FONT_HEITI, 30 * S)
    draw_centered_text(
        d,
        (w * S / 2, py + bh * 0.41),
        "未 完 待 续",
        f_main,
        (255, 236, 198, 255),
        stroke_width=3,
        stroke_fill=(140, 18, 26, 255),
    )
    draw_centered_text(
        d,
        (w * S / 2, py + bh * 0.77),
        "TO BE CONTINUED  ·  下集更高能",
        f_sub,
        (246, 188, 112, 245),
    )

    # Slight dramatic tilt (-3.5 deg) for authentic cinema stamp energy
    rotated = canvas.rotate(3.5, resample=Image.Resampling.BICUBIC, expand=False)
    out = rotated.resize((w, h), Image.Resampling.LANCZOS)
    out.save(OVERLAY_DIR / "ui_06_短剧悬念印章_未完待续_840x360.png")


def build_ui_07_cta_bar() -> None:
    w, h = 1280, 280
    S = 2
    canvas = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    px, py = 48 * S, 44 * S
    bw, bh = (w - 96) * S, (h - 88) * S

    # Soft shadow
    shadow = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((px, py + 14, px + bw, py + bh + 14), radius=bh // 2, fill=(0, 0, 0, 145))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    canvas.alpha_composite(shadow)

    # Frosted dark capsule
    body = make_gradient_rect(bw, bh, (18, 22, 34, 232), (30, 36, 54, 226), horizontal=True)
    body = apply_rounded_mask(body, radius=bh // 2)
    canvas.alpha_composite(body, (px, py))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((px, py, px + bw, py + bh), radius=bh // 2, outline=(255, 255, 255, 90), width=4)

    cy = py + bh / 2
    f_txt = load_font(FONT_HEITI, 44 * S)

    # Item 1: 点赞 (Heart vector)
    x1 = px + bw * 0.14
    draw_heart(d, x1, cy, 38 * S, (255, 76, 102, 255))
    draw_centered_text(d, (x1 + 115 * S, cy), "点赞", f_txt, (255, 255, 255, 250))

    # Divider 1
    d.line((px + bw * 0.34, py + 44, px + bw * 0.34, py + bh - 44), fill=(255, 255, 255, 65), width=3)

    # Item 2: 收藏 (Star vector)
    x2 = px + bw * 0.44
    draw_star(d, x2, cy, 40 * S, 18 * S, (255, 206, 68, 255))
    draw_centered_text(d, (x2 + 115 * S, cy), "收藏", f_txt, (255, 255, 255, 250))

    # Divider 2
    d.line((px + bw * 0.64, py + 44, px + bw * 0.64, py + bh - 44), fill=(255, 255, 255, 65), width=3)

    # Item 3: 关注不迷路 (Highlighted gradient button)
    btn_x = int(px + bw * 0.675)
    btn_w = int(bw * 0.30)
    btn_h = bh - 44
    btn_y = py + 22
    btn = make_gradient_rect(btn_w, btn_h, (255, 74, 96, 255), (255, 146, 52, 255), horizontal=True)
    btn = apply_rounded_mask(btn, radius=btn_h // 2)
    canvas.alpha_composite(btn, (btn_x, btn_y))

    d = ImageDraw.Draw(canvas)
    draw_plus_badge(d, btn_x + 52 * S, cy, 26 * S, (255, 255, 255, 255), (255, 78, 92, 255))
    draw_centered_text(d, (btn_x + btn_w * 0.59, cy), "关注不迷路", load_font(FONT_HEITI, 38 * S), (255, 255, 255, 255))

    out = canvas.resize((w, h), Image.Resampling.LANCZOS)
    out.save(OVERLAY_DIR / "ui_07_视频号中视频_点赞关注收藏三连条_1280x280.png")


def build_ui_08_alert_frame() -> None:
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Subtle red perimeter glow
    edge = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge)
    ed.rectangle((0, 0, w - 1, h - 1), outline=(255, 36, 48, 220), width=36)
    edge = edge.filter(ImageFilter.GaussianBlur(28))
    img.alpha_composite(edge)

    # Hazard stripe bands top (y=168..264) & bottom (y=1472..1548) inside safe zone
    def draw_hazard_band(y0: int, y1: int, text: str) -> None:
        bh = y1 - y0
        band = Image.new("RGBA", (w, bh), (18, 12, 14, 232))
        bd = ImageDraw.Draw(band)
        # Yellow diagonal hazard stripes on both sides
        stripe_w = 24
        for sx in range(-bh, w + bh, stripe_w * 2):
            pts = [(sx, bh), (sx + stripe_w, bh), (sx + stripe_w + bh, 0), (sx + bh, 0)]
            bd.polygon(pts, fill=(255, 198, 24, 225))
        # Dark central label plaque
        plaque_w = 720
        px0 = (w - plaque_w) // 2
        bd.rounded_rectangle((px0, 8, px0 + plaque_w, bh - 8), radius=14, fill=(18, 10, 12, 245), outline=(255, 68, 68, 255), width=3)
        draw_warning_triangle(bd, px0 + 56, bh / 2, 42, (255, 206, 36, 255), (20, 12, 12, 255))
        draw_warning_triangle(bd, px0 + plaque_w - 56, bh / 2, 42, (255, 206, 36, 255), (20, 12, 12, 255))
        draw_centered_text(bd, (w / 2, bh / 2), text, load_font(FONT_HEITI, 36), (255, 238, 185, 255))
        # Top/bottom crisp red borders
        bd.line((0, 0, w, 0), fill=(255, 58, 58, 255), width=4)
        bd.line((0, bh - 1, w, bh - 1), fill=(255, 58, 58, 255), width=4)
        img.alpha_composite(band, (0, y0))

    draw_hazard_band(170, 260, "前方高能预警 · 建议全屏观看")
    draw_hazard_band(1456, 1536, "HIGH ENERGY CLIMAX · 剧情反转")

    # Sharp crimson frame corners
    d = ImageDraw.Draw(img)
    c = (255, 54, 62, 245)
    m = 30
    L = 64
    for (x, y, dx, dy) in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        d.line((x, y, x + dx * L, y), fill=c, width=8)
        d.line((x, y, x, y + dy * L), fill=c, width=8)

    img.save(OVERLAY_DIR / "ui_08_高能预警红黄警示边框_1080x1920.png")


def s_curve(x: np.ndarray, strength: float) -> np.ndarray:
    # Smooth photographic S-curve preserving [0, 1] endpoints
    mid = x - 0.5
    return np.clip(x + strength * mid * (1.0 - 4.0 * mid * mid), 0.0, 1.0)


def write_cube_lut(path: Path, title: str, transform_fn) -> None:
    size = 33
    axis = np.linspace(0.0, 1.0, size, dtype=np.float64)
    # Standard .cube ordering: R varies fastest, then G, then B
    b_grid, g_grid, r_grid = np.meshgrid(axis, axis, axis, indexing="ij")
    rgb = np.stack([r_grid.ravel(), g_grid.ravel(), b_grid.ravel()], axis=-1)
    out = np.clip(transform_fn(rgb), 0.0, 1.0)

    lines = [
        f'TITLE "{title}"',
        f"LUT_3D_SIZE {size}",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
    ]
    lines.extend(f"{r:.6f} {g:.6f} {b:.6f}" for r, g, b in out)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_all_luts() -> None:
    def lut_teal_orange(rgb: np.ndarray) -> np.ndarray:
        r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
        r = s_curve(r, 0.28)
        g = s_curve(g, 0.24)
        b = s_curve(b, 0.26)
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        shadow_w = np.clip((0.55 - luma) / 0.55, 0.0, 1.0) ** 1.4
        high_w = np.clip((luma - 0.35) / 0.65, 0.0, 1.0) ** 1.2
        # Push shadows toward cinema teal, highlights/skin toward warm amber-gold
        r2 = r - 0.075 * shadow_w + 0.085 * high_w
        g2 = g + 0.025 * shadow_w + 0.028 * high_w
        b2 = b + 0.095 * shadow_w - 0.075 * high_w
        res = np.stack([r2, g2, b2], axis=-1)
        # Slight vibrance boost
        lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
        return lum2 + (res - lum2) * 1.12

    def lut_guofeng_warm_jade(rgb: np.ndarray) -> np.ndarray:
        r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
        # Film matte black lift & gentle highlight roll-off
        r = 0.03 + 0.94 * s_curve(r, 0.14)
        g = 0.035 + 0.935 * s_curve(g, 0.14)
        b = 0.032 + 0.92 * s_curve(b, 0.12)
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        shadow_w = np.clip((0.5 - luma) / 0.5, 0.0, 1.0)
        high_w = np.clip((luma - 0.45) / 0.55, 0.0, 1.0)
        # Jade green-cyan tint in shadows, warm lantern cream in highlights
        r2 = r - 0.025 * shadow_w + 0.068 * high_w
        g2 = g + 0.042 * shadow_w + 0.035 * high_w
        b2 = b + 0.030 * shadow_w - 0.048 * high_w
        res = np.stack([r2, g2, b2], axis=-1)
        lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
        return lum2 + (res - lum2) * 0.96

    def lut_thriller_cold_noir(rgb: np.ndarray) -> np.ndarray:
        r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
        r = s_curve(r, 0.42)
        g = s_curve(g, 0.40)
        b = s_curve(b, 0.38)
        res = np.stack([r, g, b], axis=-1)
        luma = (0.2126 * r + 0.7152 * g + 0.0722 * b)[:, None]
        # Desaturate moody thriller tone + cool steel-blue push
        res = luma + (res - luma) * 0.68
        shadow_w = np.clip((0.65 - luma[:, 0]) / 0.65, 0.0, 1.0)
        res[:, 0] -= 0.055 * shadow_w
        res[:, 1] -= 0.008 * shadow_w
        res[:, 2] += 0.075 * shadow_w
        return res

    def lut_clean_editorial_skin(rgb: np.ndarray) -> np.ndarray:
        r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
        r = s_curve(r, 0.16)
        g = s_curve(g, 0.15)
        b = s_curve(b, 0.15)
        # Clean bright midtone lift + gentle skin warmth
        r2 = np.power(np.clip(r, 1e-6, 1.0), 0.94) + 0.014 * (1.0 - r)
        g2 = np.power(np.clip(g, 1e-6, 1.0), 0.95) + 0.010 * (1.0 - g)
        b2 = np.power(np.clip(b, 1e-6, 1.0), 0.97) + 0.004 * (1.0 - b)
        res = np.stack([r2, g2, b2], axis=-1)
        lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
        return lum2 + (res - lum2) * 1.06

    write_cube_lut(LUT_DIR / "lut_01_都市短剧青橙电影感_TealAndOrange.cube", "Urban Drama Teal and Orange", lut_teal_orange)
    write_cube_lut(LUT_DIR / "lut_02_古风仙侠温润胶片_GuofengWarmJade.cube", "Guofeng Warm Jade Film", lut_guofeng_warm_jade)
    write_cube_lut(LUT_DIR / "lut_03_悬疑冷调高反差_ThrillerColdNoir.cube", "Thriller Cold Noir", lut_thriller_cold_noir)
    write_cube_lut(LUT_DIR / "lut_04_视频号通透人像质感_CleanEditorialSkin.cube", "WeChat Clean Editorial Skin", lut_clean_editorial_skin)


def build_templates() -> None:
    tpl1 = """# AI短剧黄金前 3 秒与反转分镜表（实战模板）

本模板可直接配合本素材包内的 **图片、音效、转场、动画特效、3D 道具与调色 LUT** 使用，适配 Seedance 2.0 / MiniMax H3 / Wan 2.5 / ComfyUI 图生视频（I2V / Ref2V）及剪映（CapCut）后期合成。

---

## 模板一：都市逆袭霸总短剧（9:16 竖屏 · 单集 30 秒高能开场）

| 镜号 | 时长 | 景别与运镜 | 绑定本包参考底图 | AI 图生视频（I2V）提示词模板 | 配音 / 字幕与情绪 | 叠加特效 / 转场 / 音效 |
|---|---|---|---|---|---|---|
| Shot 1 | 0–3.5s | 中近景缓慢推镜（Dolly In） | `scene_01_霸总顶层落地窗夜景_9x16.png` | `Slow cinematic dolly-in through luxury penthouse office at night, warm desk lamp flickering subtly, city lights sparkling outside tall glass window, shallow depth of field, 24fps ARRI Alexa` | 钩子台词（可直用 `vo_01_短剧开场黄金3秒钩子_男低音.mp3`） | 开场卡点 `sfx_01_重低音卡点冲击` + `anim_02_流光金色粒子`（滤色）+ `ui_05_短剧角标` |
| Shot 2 | 3.5–7.5s | 半身定妆特写微推（Rim Light） | `char_01_都市冷峻男主定妆半身_9x16.png` | `East Asian male lead in dark tailored suit slowly turning head toward camera with composed sharp eyes, subtle coat movement, cinematic rim lighting, night bokeh background, photorealistic` | 字幕条底板：`ui_04_科技感霓虹字幕底板` | 接缝叠 `trans_01_胶片漏光烧灼闪白`（滤色）+ `sfx_08_相机快门闪光` |
| Shot 3 | 7.5–12s | 压迫感低机位仰拍 | `scene_04_悬疑审讯室冷调聚光_9x16.png` | `Overhead cold spotlight swaying slightly above dark metal table, floating dust particles illuminated in sharp volumetric beam, suspenseful thriller atmosphere, slow camera orbit` | 反转铺垫：“可他们不知道，那份股权协议早就签了我的名字。” | 铺底 `bgm_01_短剧悬疑反转心跳` + `sfx_03_悬疑情绪拉升_3s` |
| Shot 4 | 12–16s | 俯拍微距特写 | `prop_01_古风传世玉佩微距道具_1x1.png` | `Macro slow push-in on translucent celadon jade dragon pendant resting on dark silk, subtle mysterious cyan inner light pulsing across carved reliefs, cinematic luxury lighting` | 关键信物曝光特写 | `sfx_04_反转震惊重音_DramaHit` + `ui_08_高能预警红黄警示边框` |
| Shot 5 | 16–22s | 赛博/雨夜快切蒙太奇 | `scene_03_赛博霓虹雨夜暗巷_9x16.png` | `Raindrops splashing in neon-lit puddles, cyan and magenta reflections rippling, camera gliding fast down wet dark alley, dramatic thriller montage` | 节奏提速、情绪拉满 | `trans_02_赛博故障RGB撕裂`（滤色）+ `sfx_07_数字故障电流` |
| Shot 6 | 22–26s | 定格黑场悬念尾帧 | 任意高潮定格帧 + 暗场 | `Sudden freeze frame with subtle camera shake, dramatic shadow vignette closing in` | 结尾钩子 + 引导点击下集 | 叠 `ui_06_短剧悬念印章_未完待续` + `sfx_01_重低音卡点冲击` + `vo_04_短视频结尾互动引导` |

- **推荐统一调色 LUT**：全片调整层加载 `lut_01_都市短剧青橙电影感_TealAndOrange.cube`（强度 60%–75%）；回忆/审讯段切换 `lut_03_悬疑冷调高反差_ThrillerColdNoir.cube`。

---

## 模板二：古风仙侠逆天改命短剧（9:16 竖屏 · 意境开场）

1. **空镜定调（0–4s）**：底图 `scene_02_古风仙侠竹林庭院月夜_9x16.png` + `lut_02_古风仙侠温润胶片` + `anim_02_流光金色粒子`（滤色，不透明度 70%）+ `bgm_03_抖音国风电音卡点`。
2. **水墨转场切法宝（4–8s）**：用 `trans_03_水墨晕染扩散遮罩_InkSpread_LumaMatte` 切入 `prop_01_古风传世玉佩微距道具` 或 `model_02_古风仙侠灵石法宝水晶.glb`（在 Blender/剪映 3D 旋转展示）。
3. **悬念拉升（8–12s）**：叠 `vo_02_悬疑短剧旁白引子_女声.mp3` + `sfx_10_心跳加速悬念_4s.wav` + 末尾 `ui_06_短剧悬念印章_未完待续.png`。
"""

    tpl2 = """# 抖音短视频 & 微信视频号中视频 爆款脚本结构与后期速查手册

---

## 一、抖音短视频（9:16 竖屏 · 15–45 秒）黄金节奏结构

1. **0–3 秒（反常识 / 强冲突钩子）**
   - 画面：务必开启 `ui_01_抖音竖屏安全区参考网格_1080x1920.png` 校准字幕位置，确保大字标题全部落在绿色安全框内，不被右侧点赞栏与底部文案遮挡。
   - 声音：前 0.5 秒直接进 `sfx_01_重低音卡点冲击` 或 `sfx_05_清脆气泡弹窗`，立刻接人声开场（参考 `vo_01` / `vo_02` 语速节奏）。
2. **3–18 秒（高密信息 / 剧情推进）**
   - 每 3–5 秒换一次景别或信息卡片，使用 `trans_04_斜向极速光刃擦除`（滤色）或 `sfx_02_快速挥动转场` 维持注意力。
   - 重点金句弹出时叠加 `sfx_06_综艺叮咚提示` + `ui_04_科技感霓虹字幕底板`。
3. **18–35 秒（情绪高潮 / 反转 / 干货交付）**
   - 科技/AI/商业题材叠 `anim_03_赛博数字雨霓虹光斑`（滤色）+ `bgm_04_科技商业快节奏律动`。
   - 剧情冲突高潮叠 `ui_08_高能预警红黄警示边框` + `sfx_04_反转震惊重音`。
4. **最后 3–5 秒（自然转化不突兀）**
   - 叠入 `anim_05_点赞关注三连动态贴纸_绿幕抠图`（色度抠图吸取纯绿背景）+ `vo_04_短视频结尾互动引导`。

---

## 二、微信视频号中视频（16:9 横屏 · 3–8 分钟深度内容）四段式留存结构

1. **黄金片头（0–15 秒）**：用 `scene_05_质感书房知识博主背景_16x9.png`（虚拟绿幕/口播片头背景）+ `ui_02_视频号电影感235遮幅黑边_1920x1080.png` + `lut_04_视频号通透人像质感.cube` + `bgm_02_视频号温暖叙事电钢弦乐`，前 10 秒抛核心观点（参考 `vo_03`）。
2. **章节切换卡片（每 60–90 秒一次）**：用 `anim_01_电影级321倒计时开场` 或 `trans_05_中心圆形虹膜开合` / `trans_06_百叶窗律动切片遮罩` 做章节过渡，配 `ui_03_毛玻璃人物名片字幕条_金黑` 标注章节名或嘉宾头衔。
3. **口播/引用金句段落**：切空镜或产品展台（`scene_06_极简电商产品展台光影_16x9.png` / `model_04_电商极简多阶产品展台.glb`），底部叠 `anim_06_音频律动频谱波形条`（滤色）+ `sfx_09_键盘打字字幕音` 强化节奏感。
4. **收尾转发引导**：底部平滑淡入 `ui_07_视频号中视频_点赞关注收藏三连条_1280x280.png`，视频号算法极度看重「推荐/转发给朋友」，结语引导讨论而非硬讨赞。

---

## 三、剪映（CapCut）与 Premiere 零门槛调用速查

| 素材类型 | 推荐轨道 | 关键参数设置 |
|---|---|---|
| `01_images/.../overlays_UI.../*.png` | 贴纸/画中画轨 | 自带真 Alpha 透明通道，直接拖入缩放定位即可 |
| 黑底光效转场与粒子动画（`trans_01/02/04`、`anim_02/03/04/06`） | 画中画上层轨 | **混合模式 -> 滤色（Screen）或 变亮（Lighten）**，纯黑背景瞬间透明 |
| 黑白亮度遮罩转场（`trans_03/05/06_LumaMatte`） | 遮罩轨道 | PR 用「轨道遮罩键 -> 亮度遮罩」；AE 用 Luma Matte；剪映可用复合片段+蒙版 |
| 绿幕三连动画（`anim_05_..._绿幕抠图.mp4`） | 画中画上层轨 | **抠像 -> 色度抠图**，吸管点选绿色，强度调至 `25–35`、边缘羽化 `10` |
| 透明 WebM（`anim_05_..._透明通道.webm`） | 网页 / OBS / DaVinci | 原生 VP9 Alpha 透明通道，无需抠图 |
| `.cube` 电影调色预设（`06_luts_.../`） | 全局调节层 | 剪映「调节 -> LUT -> 导入本地 `.cube`」，建议强度 `50%–75%` |
| `.glb` / `.obj` 3D 模型（`05_3d_models_.../`） | Blender / C4D / AE / Three.js | 直接拖入 Blender（带 PBR 金属粗糙度与顶点着色），或在预览页实时 360° 检查 |
"""

    (TPL_DIR / "template_01_AI短剧黄金前3秒与反转分镜表.md").write_text(tpl1, encoding="utf-8")
    (TPL_DIR / "template_02_抖音短视频与微信视频号中视频脚本结构库.md").write_text(tpl2, encoding="utf-8")


def main() -> None:
    OVERLAY_DIR.mkdir(parents=True, exist_ok=True)
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    TPL_DIR.mkdir(parents=True, exist_ok=True)

    build_ui_01_safe_zone()
    build_ui_02_cinema_letterbox()
    build_ui_03_lower_third_gold()
    build_ui_04_neon_caption_plate()
    build_ui_05_drama_badge()
    build_ui_06_tbc_stamp()
    build_ui_07_cta_bar()
    build_ui_08_alert_frame()
    print("[OK] Generated 8 transparent RGBA UI PNG overlays.")

    build_all_luts()
    print("[OK] Generated 4 standard 33x33x33 .cube 3D LUT files.")

    build_templates()
    print("[OK] Generated 2 storyboard & creator guide Markdown templates.")


if __name__ == "__main__":
    main()
