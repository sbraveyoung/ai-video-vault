#!/usr/bin/env python3
"""Generate V2 universal text-free RGBA PNG overlays (ui_09..ui_18), 6 cinema/nature LUTs (lut_05..lut_10), and 5 scenic/prop 3D models (model_06..model_10)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_overlays_and_luts import apply_rounded_mask, make_gradient_rect, s_curve, write_cube_lut
from build_3d_models import MeshBuilder, export_glb, export_obj_mtl, render_preview_png

OVERLAY_DIR = ROOT / "01_images_图片素材" / "overlays_UI贴纸与字幕条_透明PNG"
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"
MODEL_DIR = ROOT / "05_3d_models_3D模型"


# ==================== 10 UNIVERSAL TEXT-FREE RGBA PNG OVERLAYS ====================


def build_ui_09_blank_danmu_pills() -> None:
    """4 blank frosted-glass bullet-screen/comment capsule plates (Gold, Cyan, Rose, White)."""
    w, h = 1080, 600
    S = 2
    canvas = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    styles = [
        ((28, 22, 10, 220), (54, 38, 12, 200), (248, 204, 104, 255), (255, 214, 110, 255)),  # Gold
        ((8, 24, 36, 220), (14, 42, 60, 200), (56, 224, 255, 255), (56, 224, 255, 255)),     # Cyan
        ((38, 12, 22, 220), (62, 18, 34, 200), (255, 92, 134, 255), (255, 92, 134, 255)),    # Rose
        ((22, 26, 36, 208), (36, 42, 58, 192), (235, 242, 255, 220), (255, 255, 255, 255)),  # Clean White/Glass
    ]
    pw, ph = 920 * S, 102 * S
    px = (w * S - pw) // 2
    for idx, (c1, c2, border, dot_c) in enumerate(styles):
        py = (44 + idx * 134) * S
        plate = make_gradient_rect(pw, ph, c1, c2, horizontal=True)
        plate = apply_rounded_mask(plate, radius=ph // 2)
        canvas.alpha_composite(plate, (px, py))
        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle((px, py, px + pw, py + ph), radius=ph // 2, outline=border, width=5)
        # Left decorative glowing indicator dot
        dcx, dcy = px + 56 * S, py + ph // 2
        dr = 16 * S
        d.ellipse((dcx - dr, dcy - dr, dcx + dr, dcy + dr), fill=dot_c)
        # Subtle inner top glass shine
        d.line((px + 96 * S, py + 12, px + pw - 96 * S, py + 12), fill=(255, 255, 255, 65), width=3)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_09_通用空白毛玻璃弹幕气泡组_四色套版_1080x600.png")


def build_ui_10_dual_split_9x16() -> None:
    """9:16 dual split-screen metallic divider mask (top & bottom transparent viewports)."""
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (10, 12, 18, 255))
    d = ImageDraw.Draw(img)
    pad = 36
    gap = 28
    vp_h = (h - pad * 2 - gap) // 2
    top_box = (pad, pad, w - pad, pad + vp_h)
    bot_box = (pad, pad + vp_h + gap, w - pad, h - pad)

    # Punch transparent rounded windows
    mask = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle(top_box, radius=28, fill=0)
    md.rounded_rectangle(bot_box, radius=28, fill=0)
    img.putalpha(mask)

    # Metallic gold-champagne hairline borders around both viewports
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(top_box, radius=28, outline=(232, 198, 124, 240), width=4)
    d.rounded_rectangle(bot_box, radius=28, outline=(232, 198, 124, 240), width=4)
    # Center divider luminous pill accent
    cy = pad + vp_h + gap // 2
    d.rounded_rectangle((w // 2 - 90, cy - 4, w // 2 + 90, cy + 4), radius=4, fill=(246, 214, 138, 245))
    img.save(OVERLAY_DIR / "ui_10_通用双分屏上下对比遮罩框_1080x1920.png")


def build_ui_11_triple_split_16x9() -> None:
    """16:9 3-panel cinema collage mask with clean transparent viewports."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (10, 12, 18, 255))
    pad, gap = 36, 24
    pw = (w - pad * 2 - gap * 2) // 3
    boxes = [
        (pad + i * (pw + gap), pad, pad + i * (pw + gap) + pw, h - pad)
        for i in range(3)
    ]
    mask = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(mask)
    for b in boxes:
        md.rounded_rectangle(b, radius=24, fill=0)
    img.putalpha(mask)
    d = ImageDraw.Draw(img)
    for b in boxes:
        d.rounded_rectangle(b, radius=24, outline=(220, 232, 248, 215), width=3)
    img.save(OVERLAY_DIR / "ui_11_通用三分屏多机位网格遮罩_1920x1080.png")


def build_ui_12_viewfinder_hud() -> None:
    """Clean text-free camera viewfinder corner brackets, focus reticle & exposure ticks (1920x1080 RGBA)."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    white = (245, 248, 255, 220)
    dim = (245, 248, 255, 130)
    red = (255, 56, 68, 240)

    # Outer cinema brackets
    m, L = 64, 72
    for (x, y, dx, dy) in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        d.line((x, y, x + dx * L, y), fill=white, width=4)
        d.line((x, y, x, y + dy * L), fill=white, width=4)

    # Center autofocus crosshair + clean reticle brackets
    cx, cy = w // 2, h // 2
    d.line((cx - 26, cy, cx - 8, cy), fill=white, width=2)
    d.line((cx + 8, cy, cx + 26, cy), fill=white, width=2)
    d.line((cx, cy - 26, cx, cy - 8), fill=white, width=2)
    d.line((cx, cy + 8, cx, cy + 26), fill=white, width=2)
    for (dx, dy) in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        bx, by = cx + dx * 130, cy + dy * 86
        d.line((bx, by, bx - dx * 28, by), fill=dim, width=3)
        d.line((bx, by, bx, by - dy * 28), fill=dim, width=3)

    # Top-left pure red REC dot (text-free universal icon)
    d.ellipse((110, 100, 134, 124), fill=red)
    # Top-right battery icon (pure geometry)
    d.rounded_rectangle((w - 178, 98, w - 114, 128), radius=4, outline=white, width=3)
    d.rectangle((w - 114, 106, w - 107, 120), fill=white)
    for k in range(3):
        bx0 = w - 171 + k * 18
        d.rectangle((bx0, 104, bx0 + 13, 122), fill=(62, 232, 140, 235))

    # Bottom exposure scale ticks
    for k in range(-10, 11):
        tx = cx + k * 24
        th = 18 if k % 5 == 0 else 10
        col = (255, 206, 72, 235) if k == 0 else dim
        d.line((tx, h - 92, tx, h - 92 - th), fill=col, width=3 if k % 5 == 0 else 2)

    img.save(OVERLAY_DIR / "ui_12_相机取景器线框对焦标_无字通用版_1920x1080.png")


def build_ui_13_cinema_vignette() -> None:
    """Smooth radial optical vignette RGBA overlay (1920x1080)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = (xx - w * 0.5) / (w * 0.52)
    yn = (yy - h * 0.5) / (h * 0.54)
    r = np.sqrt(xn * xn + yn * yn)
    alpha = np.clip((r - 0.52) / 0.82, 0.0, 1.0) ** 1.85
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 3] = np.clip(alpha * 225.0, 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGBA").save(OVERLAY_DIR / "ui_13_电影四周柔和暗角渐变层_Vignette_1920x1080.png")


def build_ui_14_bottom_scrim_9x16() -> None:
    """9:16 smooth bottom-third dark gradient scrim so white subtitles pop over bright landscapes."""
    w, h = 1080, 1920
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)
    # Completely clear top 58%, smoothly ramps to 78% opacity near bottom
    alpha = np.clip((y - 0.56) / 0.44, 0.0, 1.0) ** 1.55
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0] = 6
    arr[:, :, 1] = 8
    arr[:, :, 2] = 14
    arr[:, :, 3] = np.repeat((alpha * 212.0).astype(np.uint8)[:, None], w, axis=1)
    Image.fromarray(arr, mode="RGBA").save(OVERLAY_DIR / "ui_14_竖屏底部字幕防撞暗场渐变遮罩_1080x1920.png")


def build_ui_15_comic_speed_lines() -> None:
    """9:16 high-impact radial anime/comic action speed lines around border with transparent center."""
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = w / 2, h / 2
    rng = np.random.default_rng(77)
    for k in range(130):
        ang = 2 * math.pi * k / 130.0 + float(rng.uniform(-0.015, 0.015))
        r_in = float(rng.uniform(370, 560))
        r_out = 1280.0
        half_w = float(rng.uniform(0.004, 0.013))
        p_in = (cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in * 1.42)
        p_out1 = (cx + math.cos(ang - half_w) * r_out, cy + math.sin(ang - half_w) * r_out * 1.42)
        p_out2 = (cx + math.cos(ang + half_w) * r_out, cy + math.sin(ang + half_w) * r_out * 1.42)
        alpha = int(rng.integers(175, 245))
        col = (255, 255, 255, alpha) if k % 3 != 0 else (255, 232, 165, alpha)
        d.polygon([p_in, p_out1, p_out2], fill=col)
    img.save(OVERLAY_DIR / "ui_15_漫画高能放射速度线框_透明中心_1080x1920.png")


def build_ui_16_gold_guofeng_frame() -> None:
    """9:16 elegant Guofeng/Luxury golden filigree hairline corner frame (RGBA)."""
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    g1 = (242, 202, 118, 240)
    g2 = (212, 164, 78, 165)

    # Double hairline border
    d.rectangle((42, 42, w - 42, h - 42), outline=g1, width=3)
    d.rectangle((56, 56, w - 56, h - 56), outline=g2, width=2)

    # Classical Chinese corner fretwork motifs
    for (sx, sy, dx, dy) in [(42, 42, 1, 1), (w - 42, 42, -1, 1), (42, h - 42, 1, -1), (w - 42, h - 42, -1, -1)]:
        pts = [
            (sx, sy + dy * 110),
            (sx + dx * 32, sy + dy * 110),
            (sx + dx * 32, sy + dy * 32),
            (sx + dx * 110, sy + dy * 32),
            (sx + dx * 110, sy),
        ]
        d.line(pts, fill=g1, width=5)
        d.rectangle(
            (min(sx + dx * 12, sx + dx * 52), min(sy + dy * 12, sy + dy * 52),
             max(sx + dx * 12, sx + dx * 52), max(sy + dy * 12, sy + dy * 52)),
            outline=g1,
            width=3,
        )
    # Top & bottom diamond filigree accents
    for cy_pos in (42, h - 42):
        cx = w // 2
        d.polygon([(cx, cy_pos - 12), (cx + 22, cy_pos), (cx, cy_pos + 12), (cx - 22, cy_pos)], fill=g1)
    img.save(OVERLAY_DIR / "ui_16_金色流光国风奢华边角框_1080x1920.png")


def build_ui_17_polaroid_frame() -> None:
    """9:16 vintage cream Polaroid instant-film frame with transparent photo window."""
    w, h = 1080, 1920
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Outer white/cream card inside safe frame
    card = (82, 230, w - 82, h - 250)
    win = (132, 286, w - 132, h - 460)

    # Soft drop shadow
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((card[0] + 10, card[1] + 18, card[2] + 10, card[3] + 18), radius=18, fill=(0, 0, 0, 140))
    shadow = shadow.filter(ImageFilter.GaussianBlur(20))

    frame = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle(card, radius=16, fill=(246, 243, 235, 252), outline=(222, 216, 204, 255), width=3)
    # Cut out transparent photo window
    a = np.array(frame.getchannel("A"))
    a[win[1] : win[3], win[0] : win[2]] = 0
    frame.putalpha(Image.fromarray(a, mode="L"))
    # Also ensure shadow inside photo window is cleared
    sa = np.array(shadow.getchannel("A"))
    sa[win[1] : win[3], win[0] : win[2]] = 0
    shadow.putalpha(Image.fromarray(sa, mode="L"))

    img.alpha_composite(shadow)
    img.alpha_composite(frame)
    d = ImageDraw.Draw(img)
    d.rectangle(win, outline=(198, 192, 180, 220), width=3)
    img.save(OVERLAY_DIR / "ui_17_复古胶片拍立得白边相框遮罩_1080x1920.png")


def build_ui_18_angled_title_plate() -> None:
    """High-contrast blank dual-tone angled title backing plate (1200x360 RGBA)."""
    w, h = 1200, 360
    S = 2
    canvas = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    # Shadow parallelogram
    skew = 56 * S
    x0, y0, x1, y1 = 80 * S, 58 * S, (w - 80) * S, (h - 58) * S
    poly_shadow = [(x0 + skew + 18, y0 + 22), (x1 + 18, y0 + 22), (x1 - skew + 18, y1 + 22), (x0 + 18, y1 + 22)]
    d.polygon(poly_shadow, fill=(0, 0, 0, 150))
    canvas = canvas.filter(ImageFilter.GaussianBlur(14))

    d = ImageDraw.Draw(canvas)
    # Top bright crimson/gold accent bar
    poly_top = [(x0 + skew, y0), (x1, y0), (x1 - int(skew * 0.36), y0 + 88 * S), (x0 + int(skew * 0.64), y0 + 88 * S)]
    d.polygon(poly_top, fill=(224, 52, 62, 245))
    # Main obsidian dark lower plate
    poly_bot = [(x0 + int(skew * 0.64), y0 + 88 * S), (x1 - int(skew * 0.36), y0 + 88 * S), (x1 - skew, y1), (x0, y1)]
    d.polygon(poly_bot, fill=(14, 17, 26, 240))
    # Outer crisp gold outline
    poly_all = [(x0 + skew, y0), (x1, y0), (x1 - skew, y1), (x0, y1)]
    d.polygon(poly_all, outline=(248, 206, 112, 255), width=6)

    canvas.resize((w, h), Image.Resampling.LANCZOS).save(OVERLAY_DIR / "ui_18_通用双行大标题撞色斜切底板_空白版_1200x360.png")


# ==================== 6 NEW UNIVERSAL NATURE & CINEMA .CUBE 3D LUTS ====================


def build_v2_luts() -> None:
    def lut_golden_sunset(rgb: np.ndarray) -> np.ndarray:
        r, g, b = s_curve(rgb[:, 0], 0.22), s_curve(rgb[:, 1], 0.20), s_curve(rgb[:, 2], 0.18)
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        warm_w = np.clip(luma, 0.0, 1.0) ** 0.85
        r2 = r + 0.095 * warm_w
        g2 = g + 0.032 * warm_w
        b2 = b - 0.072 * warm_w + 0.025 * (1.0 - warm_w)
        res = np.stack([r2, g2, b2], axis=-1)
        lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
        return lum2 + (res - lum2) * 1.15

    def lut_emerald_forest(rgb: np.ndarray) -> np.ndarray:
        r, g, b = s_curve(rgb[:, 0], 0.26), s_curve(rgb[:, 1], 0.24), s_curve(rgb[:, 2], 0.26)
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        sh = np.clip((0.6 - luma) / 0.6, 0.0, 1.0)
        r2 = 0.02 + 0.94 * r - 0.045 * sh
        g2 = 0.028 + 0.95 * g + 0.038 * sh
        b2 = 0.025 + 0.92 * b + 0.020 * sh
        res = np.stack([r2, g2, b2], axis=-1)
        lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
        return lum2 + (res - lum2) * 0.92

    def lut_cyber_neon(rgb: np.ndarray) -> np.ndarray:
        r, g, b = s_curve(rgb[:, 0], 0.36), s_curve(rgb[:, 1], 0.32), s_curve(rgb[:, 2], 0.38)
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        sh = np.clip((0.5 - luma) / 0.5, 0.0, 1.0)
        hi = np.clip((luma - 0.45) / 0.55, 0.0, 1.0)
        r2 = r + 0.065 * hi - 0.03 * sh
        g2 = g + 0.040 * sh - 0.025 * hi
        b2 = b + 0.110 * sh + 0.055 * hi
        res = np.stack([r2, g2, b2], axis=-1)
        lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
        return lum2 + (res - lum2) * 1.24

    def lut_crisp_daylight(rgb: np.ndarray) -> np.ndarray:
        r, g, b = s_curve(rgb[:, 0], 0.18), s_curve(rgb[:, 1], 0.18), s_curve(rgb[:, 2], 0.20)
        # Clean sky blue clarity & balanced white
        res = np.stack([r * 1.01, g * 1.015, np.power(np.clip(b, 1e-6, 1.0), 0.94)], axis=-1)
        lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
        return lum2 + (res - lum2) * 1.12

    def lut_kodak_2383(rgb: np.ndarray) -> np.ndarray:
        r, g, b = s_curve(rgb[:, 0], 0.32), s_curve(rgb[:, 1], 0.30), s_curve(rgb[:, 2], 0.28)
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        sh = np.clip((0.45 - luma) / 0.45, 0.0, 1.0)
        hi = np.clip((luma - 0.5) / 0.5, 0.0, 1.0)
        # Classic print film: lifted matte blacks, cool cyan-teal shadows, creamy warm highlights
        r2 = 0.024 + 0.945 * r - 0.035 * sh + 0.055 * hi
        g2 = 0.026 + 0.945 * g + 0.012 * sh + 0.022 * hi
        b2 = 0.032 + 0.930 * b + 0.048 * sh - 0.045 * hi
        return np.stack([r2, g2, b2], axis=-1)

    def lut_nordic_glacier(rgb: np.ndarray) -> np.ndarray:
        r, g, b = s_curve(rgb[:, 0], 0.24), s_curve(rgb[:, 1], 0.24), s_curve(rgb[:, 2], 0.26)
        res = np.stack([r * 0.94, g * 0.99, np.clip(b * 1.08 + 0.02, 0.0, 1.0)], axis=-1)
        lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
        return lum2 + (res - lum2) * 0.88

    write_cube_lut(LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube", "Golden Hour Sunset", lut_golden_sunset)
    write_cube_lut(LUT_DIR / "lut_06_森系雨林苍翠胶片_MoodyEmeraldForest.cube", "Moody Emerald Forest", lut_emerald_forest)
    write_cube_lut(LUT_DIR / "lut_07_赛博夜景霓虹增强_CyberNeonNight.cube", "Cyber Neon Night", lut_cyber_neon)
    write_cube_lut(LUT_DIR / "lut_08_纪录片清澈蓝天高透_CrispNatureDaylight.cube", "Crisp Nature Daylight", lut_crisp_daylight)
    write_cube_lut(LUT_DIR / "lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube", "Kodak 2383 Warm Film", lut_kodak_2383)
    write_cube_lut(LUT_DIR / "lut_10_雪山冰川清冷极境_NordicGlacierClean.cube", "Nordic Glacier Clean", lut_nordic_glacier)


# ==================== 5 NEW UNIVERSAL SCENIC & PROP 3D MODELS ====================


def build_model_06_floating_island() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    # Inverted faceted rocky floating mountain underside
    mb.add_cylinder((0.0, -0.45, 0.0), 0.14, 0.92, 0.92, (0.44, 0.40, 0.36), segs=9, smooth=False)
    mb.add_cylinder((0.28, -0.35, 0.20), 0.06, 0.36, 0.56, (0.38, 0.35, 0.32), segs=7, smooth=False)
    mb.add_cylinder((-0.34, -0.32, -0.18), 0.08, 0.32, 0.48, (0.40, 0.37, 0.34), segs=7, smooth=False)
    # Lush emerald grass plateau cap
    mb.add_cylinder((0.0, 0.08, 0.0), 0.95, 0.88, 0.16, (0.24, 0.64, 0.34), segs=12, smooth=False)
    # Stylized low-poly pine trees on island
    trees = [(-0.36, 0.28, -0.16, 1.0), (0.32, 0.25, -0.22, 0.82), (-0.08, 0.26, -0.42, 0.74)]
    for tx, ty, tz, sc in trees:
        mb.add_cylinder((tx, ty, tz), 0.05 * sc, 0.04 * sc, 0.22 * sc, (0.42, 0.28, 0.18), segs=8, smooth=False)
        mb.add_cylinder((tx, ty + 0.24 * sc, tz), 0.24 * sc, 0.02, 0.38 * sc, (0.14, 0.48, 0.28), segs=7, smooth=False)
        mb.add_cylinder((tx, ty + 0.46 * sc, tz), 0.17 * sc, 0.01, 0.30 * sc, (0.18, 0.58, 0.34), segs=7, smooth=False)
    # Turquoise waterfall ribbon cascading over front cliff
    mb.add_box((0.18, 0.17, 0.35), (0.26, 0.04, 0.55), (0.22, 0.82, 0.95))
    mb.add_box((0.18, -0.32, 0.66), (0.24, 0.96, 0.05), (0.32, 0.88, 0.98))
    # Floating cloud rings below
    mb.add_torus((0.0, -0.52, 0.0), major_r=0.95, minor_r=0.045, color=(0.92, 0.95, 0.99), u_segs=32, v_segs=10, rot_xyz=(0.12, 0.0, 0.08))
    return mb, 0.15, 0.68, (-0.28, 0.52, 0.0)


def build_model_07_hourglass() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    brass = (0.86, 0.68, 0.28)
    wood = (0.34, 0.20, 0.12)
    glass = (0.76, 0.92, 0.98)
    sand = (0.94, 0.78, 0.42)
    # Top & bottom ornate circular bases
    mb.add_cylinder((0.0, -0.84, 0.0), 0.66, 0.60, 0.12, wood, segs=36)
    mb.add_cylinder((0.0, -0.75, 0.0), 0.56, 0.54, 0.06, brass, segs=36)
    mb.add_cylinder((0.0, 0.84, 0.0), 0.60, 0.66, 0.12, wood, segs=36)
    mb.add_cylinder((0.0, 0.75, 0.0), 0.54, 0.56, 0.06, brass, segs=36)
    # Four slender brass support pillars
    for k in range(4):
        ang = k * math.pi / 2 + math.pi / 4
        mb.add_cylinder((0.46 * math.cos(ang), 0.0, 0.46 * math.sin(ang)), 0.036, 0.036, 1.50, brass, segs=16)
    # Dual glass cones + center brass waist collar
    mb.add_cylinder((0.0, 0.36, 0.0), 0.06, 0.42, 0.72, glass, segs=32)
    mb.add_cylinder((0.0, -0.36, 0.0), 0.42, 0.06, 0.72, glass, segs=32)
    mb.add_torus((0.0, 0.0, 0.0), major_r=0.09, minor_r=0.025, color=brass, u_segs=28, v_segs=10)
    # Inner golden sand mound & trickling sand stream
    mb.add_cylinder((0.0, -0.56, 0.0), 0.34, 0.04, 0.30, sand, segs=24)
    mb.add_cylinder((0.0, -0.22, 0.0), 0.018, 0.018, 0.48, sand, segs=12)
    return mb, 0.65, 0.25, (-0.20, 0.48, 0.0)


def build_model_08_treasure_chest() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    oak = (0.42, 0.24, 0.12)
    gold = (0.94, 0.74, 0.26)
    ruby = (0.86, 0.16, 0.24)
    # Main wooden chest body
    mb.add_box((0.0, -0.24, 0.0), (1.36, 0.74, 0.88), oak)
    # Gold corner & horizontal binding bands
    for x in (-0.64, 0.0, 0.64):
        mb.add_box((x, -0.24, 0.0), (0.10, 0.77, 0.92), gold)
    mb.add_box((0.0, -0.58, 0.0), (1.40, 0.08, 0.92), gold)
    mb.add_box((0.0, 0.10, 0.0), (1.40, 0.08, 0.92), gold)
    # Rounded barrel lid (half cylinder rotated along X axis)
    mb.add_cylinder((0.0, 0.14, 0.0), 0.44, 0.44, 1.36, oak, segs=24, rot_xyz=(0.0, 0.0, math.pi / 2))
    for x in (-0.64, 0.0, 0.64):
        mb.add_cylinder((x, 0.14, 0.0), 0.46, 0.46, 0.10, gold, segs=24, rot_xyz=(0.0, 0.0, math.pi / 2))
    # Front ornate lock plate & ruby gem clasp
    mb.add_box((0.0, 0.05, 0.46), (0.28, 0.30, 0.08), gold)
    mb.add_crystal_prism((0.0, 0.05, 0.51), radius=0.07, body_h=0.02, tip_h=0.05, color=ruby, sides=6, rot_xyz=(math.pi / 2, 0.0, 0.0))
    return mb, 0.52, 0.36, (-0.22, 0.54, 0.0)


def build_model_09_scifi_portal() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    steel = (0.22, 0.26, 0.34)
    cyan = (0.06, 0.92, 1.0)
    violet = (0.68, 0.24, 0.98)
    # Stepped platform ramp base
    mb.add_box((0.0, -0.84, 0.0), (1.72, 0.16, 0.78), steel)
    mb.add_box((0.0, -0.72, 0.12), (1.16, 0.10, 0.92), (0.28, 0.33, 0.42))
    # Outer metallic stargate ring + inner glowing energy ring
    mb.add_torus((0.0, 0.08, 0.0), major_r=0.82, minor_r=0.11, color=steel, u_segs=48, v_segs=16, rot_xyz=(math.pi / 2, 0.0, 0.0))
    mb.add_torus((0.0, 0.08, 0.0), major_r=0.69, minor_r=0.036, color=cyan, u_segs=48, v_segs=12, rot_xyz=(math.pi / 2, 0.0, 0.0))
    # 8 radial glowing chevron nodes around ring
    for k in range(8):
        ang = k * math.pi / 4
        nx = 0.85 * math.cos(ang)
        ny = 0.08 + 0.85 * math.sin(ang)
        col = cyan if k % 2 == 0 else violet
        mb.add_box((nx, ny, 0.0), (0.14, 0.18, 0.26), col, rot_xyz=(0.0, 0.0, ang))
    # Thin shimmering central energy disc
    mb.add_cylinder((0.0, 0.08, 0.0), 0.66, 0.66, 0.02, (0.14, 0.65, 0.95), segs=36, rot_xyz=(math.pi / 2, 0.0, 0.0))
    return mb, 0.76, 0.22, (-0.16, 0.42, 0.0)


def build_model_10_alpine_peak() -> tuple[MeshBuilder, float, float, tuple[float, float, float]]:
    mb = MeshBuilder()
    rock = (0.36, 0.40, 0.46)
    rock_dark = (0.28, 0.32, 0.38)
    snow = (0.94, 0.97, 1.0)
    meadow = (0.26, 0.56, 0.34)
    # Hexagonal diorama base
    mb.add_cylinder((0.0, -0.58, 0.0), 1.18, 1.12, 0.18, meadow, segs=6, smooth=False)
    # Main towering alpine peak + snow cap
    mb.add_cylinder((-0.14, -0.02, -0.10), 0.72, 0.24, 0.94, rock, segs=7, smooth=False)
    mb.add_cylinder((-0.14, 0.64, -0.10), 0.26, 0.02, 0.42, snow, segs=7, smooth=False)
    # Secondary flanking ridge peak + snow cap
    mb.add_cylinder((0.46, -0.14, 0.08), 0.48, 0.16, 0.70, rock_dark, segs=6, smooth=False)
    mb.add_cylinder((0.46, 0.34, 0.08), 0.18, 0.02, 0.28, snow, segs=6, smooth=False)
    # Mini evergreen forest cluster at foothills
    pines = [(-0.56, -0.34, 0.42, 0.9), (-0.34, -0.36, 0.56, 0.75), (0.14, -0.36, 0.54, 0.85), (0.48, -0.38, 0.48, 0.7)]
    for px, py, pz, sc in pines:
        mb.add_cylinder((px, py, pz), 0.14 * sc, 0.01, 0.34 * sc, (0.12, 0.44, 0.28), segs=6, smooth=False)
    # Crisp glacial blue alpine lake slice at front base
    mb.add_cylinder((-0.12, -0.48, 0.52), 0.30, 0.30, 0.03, (0.22, 0.76, 0.94), segs=16)
    return mb, 0.18, 0.65, (-0.26, 0.50, 0.0)


def build_v2_3d_models() -> None:
    specs = [
        ("model_06_悬浮仙山云岛微缩底座_FloatingIslandPlinth", build_model_06_floating_island),
        ("model_07_时光流逝复古沙漏道具_VintageHourglass", build_model_07_hourglass),
        ("model_08_古风鎏金宝箱道具_TreasureChest", build_model_08_treasure_chest),
        ("model_09_科幻时空传送星门环_SciFiPortalGate", build_model_09_scifi_portal),
        ("model_10_低多边形松林雪山微缩景观_LowPolyAlpinePeak", build_model_10_alpine_peak),
    ]
    for stem, fn in specs:
        mb, metallic, roughness, cam_rot = fn()
        pos, nrm, col, idx = mb.build()
        glb_p = MODEL_DIR / f"{stem}.glb"
        obj_p = MODEL_DIR / f"{stem}.obj"
        mtl_p = MODEL_DIR / f"{stem}.mtl"
        png_p = MODEL_DIR / f"{stem}_preview.png"
        export_glb(glb_p, pos, nrm, col, idx, metallic=metallic, roughness=roughness, name=stem)
        export_obj_mtl(obj_p, mtl_p, pos, nrm, col, idx, name=stem)
        render_preview_png(png_p, pos, nrm, col, idx, cam_rot=cam_rot)
        print(f"[OK] {stem}: {len(pos)} verts, {len(idx)//3} tris -> .glb ({glb_p.stat().st_size//1024} KB)")


def main() -> None:
    build_ui_09_blank_danmu_pills()
    build_ui_10_dual_split_9x16()
    build_ui_11_triple_split_16x9()
    build_ui_12_viewfinder_hud()
    build_ui_13_cinema_vignette()
    build_ui_14_bottom_scrim_9x16()
    build_ui_15_comic_speed_lines()
    build_ui_16_gold_guofeng_frame()
    build_ui_17_polaroid_frame()
    build_ui_18_angled_title_plate()
    print("[OK] Generated 10 new universal text-free RGBA PNG overlays (ui_09..ui_18).")

    build_v2_luts()
    print("[OK] Generated 6 new universal nature & cinema .cube 3D LUTs (lut_05..lut_10).")

    build_v2_3d_models()
    print("[OK] Generated 5 new universal 3D models (model_06..model_10).")


if __name__ == "__main__":
    main()
