#!/usr/bin/env python3
"""Generate 8 Cinema & Broadcast Calibration Test Assets (cal_01..06.png + cal_07..08.mp4)
in 20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库/.
Strictly technical/optical calibration charts — ZERO humans, faces, or animals.
"""

from __future__ import annotations

import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from v11_common import FFMPEG, ROOT, get_font, write_stereo_wav

OUT_DIR = ROOT / "20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _c_text(draw: ImageDraw.ImageDraw, cx: float, cy: float, txt: str, font, fill) -> None:
    bb = draw.textbbox((0, 0), txt, font=font)
    draw.text((cx - (bb[2] - bb[0]) * 0.5 - bb[0], cy - (bb[3] - bb[1]) * 0.5 - bb[1]), txt, font=font, fill=fill)


def build_cal_01_smpte() -> Path:
    """Standard SMPTE RP 219 HD Color Bars (1920x1080, BT.709 RGB levels)."""
    w, h = 1920, 1080
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    s_l, s_r = 240, 1680  # 1/8 left + 6/8 active (1440px, 7 bars) + 1/8 right
    y1, y2, y3 = 630, 720, 810  # 7/12, 8/12, 9/12, 12/12

    g40 = (104, 104, 104)
    arr[:y1, :s_l] = g40
    arr[:y1, s_r:] = g40
    bars75 = [
        (191, 191, 191), (191, 191, 0), (0, 191, 191), (0, 191, 0),
        (191, 0, 191), (191, 0, 0), (0, 0, 191),
    ]
    xs = [s_l + round(1440 * i / 7) for i in range(8)]
    for i, col in enumerate(bars75):
        arr[:y1, xs[i]:xs[i + 1]] = col

    # Strip 2 (y1..y2): 100% Cyan | +I | 75% White | +Q | 100% Blue
    arr[y1:y2, :s_l] = (0, 235, 235)
    arr[y1:y2, s_r:] = (0, 0, 235)
    arr[y1:y2, xs[0]:xs[1]] = (0, 68, 130)    # -I / deep cyan-blue
    arr[y1:y2, xs[1]:xs[6]] = (191, 191, 191)  # 75% white
    arr[y1:y2, xs[6]:xs[7]] = (64, 0, 130)    # +Q / deep violet

    # Strip 3 (y2..y3): 100% Yellow | smooth Y-ramp 0->100% | 100% Red
    arr[y2:y3, :s_l] = (235, 235, 0)
    arr[y2:y3, s_r:] = (235, 0, 0)
    arr[y2:y3, xs[0]:xs[1]] = (24, 24, 24)
    ramp = np.linspace(16, 235, xs[7] - xs[1], dtype=np.float32)
    arr[y2:y3, xs[1]:xs[7], :] = ramp[None, :, None].astype(np.uint8)

    # Strip 4 (y3..h): PLUGE & black/white reference
    arr[y3:, :s_l] = (48, 48, 48)
    arr[y3:, s_r:] = (48, 48, 48)
    arr[y3:, s_l:s_r] = (16, 16, 16)  # 0% reference black (legal video 16)
    p_x0 = s_l + int(1440 * 1.5 / 7)
    p_x1 = s_l + int(1440 * 3.5 / 7)
    arr[y3:, p_x0:p_x1] = (235, 235, 235)  # 100% reference white
    # PLUGE sub-bars (-2%, 0%, +2%, 0%, +4%)
    pluge_x0 = s_l + int(1440 * 4.5 / 7)
    pw = int(1440 * 1.5 / 7) // 5
    for k, lv in enumerate([11, 16, 21, 16, 26]):
        arr[y3:, pluge_x0 + k * pw : pluge_x0 + (k + 1) * pw] = (lv, lv, lv)

    img = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(img)
    f_sm = get_font(18, "mono")
    f_xs = get_font(15, "mono")
    _c_text(draw, 120, 44, "SMPTE RP 219", f_sm, (230, 230, 230))
    _c_text(draw, 120, 70, "HD 1920x1080", f_xs, (205, 205, 205))
    _c_text(draw, 1800, 44, "ITU-R BT.709", f_sm, (230, 230, 230))
    _c_text(draw, 1800, 70, "75% / PLUGE", f_xs, (205, 205, 205))
    _c_text(draw, 120, 945, "15% GRAY", f_xs, (165, 165, 165))
    _c_text(draw, 1800, 945, "15% GRAY", f_xs, (165, 165, 165))
    _c_text(draw, (p_x0 + p_x1) * 0.5, 1045, "100% WHITE", f_xs, (40, 40, 40))
    _c_text(draw, pluge_x0 + pw * 2.5, 1045, "-2%  0%  +2%  0%  +4% PLUGE", f_xs, (145, 145, 145))

    out = OUT_DIR / "cal_01_SMPTE_HD高清彩条基准图_1920x1080.png"
    img.save(out, optimize=True)
    return out


def build_cal_02_colorchecker24() -> Path:
    """Accurate 24-Patch Macbeth / ColorChecker sRGB Reference Chart (1920x1080)."""
    w, h = 1920, 1080
    img = Image.new("RGB", (w, h), (26, 26, 28))
    draw = ImageDraw.Draw(img)
    patches = [
        ("01 Deep Umber", (115, 82, 68)), ("02 Warm Sand", (194, 150, 130)),
        ("03 Blue Sky", (98, 122, 157)), ("04 Foliage", (87, 108, 67)),
        ("05 Blue Flower", (133, 128, 177)), ("06 Bluish Green", (103, 189, 170)),
        ("07 Orange", (214, 126, 44)), ("08 Purplish Blue", (80, 91, 166)),
        ("09 Moderate Red", (193, 90, 99)), ("10 Purple", (94, 60, 108)),
        ("11 Yellow Green", (157, 188, 64)), ("12 Orange Yellow", (224, 163, 46)),
        ("13 Blue", (56, 61, 150)), ("14 Green", (70, 148, 73)),
        ("15 Red", (175, 54, 60)), ("16 Yellow", (231, 199, 31)),
        ("17 Magenta", (187, 86, 149)), ("18 Cyan", (8, 133, 161)),
        ("19 White 9.5", (243, 243, 242)), ("20 Neutral 8", (200, 200, 200)),
        ("21 Neutral 6.5", (160, 160, 160)), ("22 Neutral 5", (122, 122, 121)),
        ("23 Neutral 3.5", (85, 85, 85)), ("24 Black 2", (52, 52, 52)),
    ]
    # Matte black calibration board housing
    bx0, by0, bx1, by1 = 150, 95, 1770, 995
    draw.rounded_rectangle((bx0, by0, bx1, by1), radius=24, fill=(16, 16, 18), outline=(72, 72, 78), width=3)
    # Corner registration fiducials
    for fx, fy in [(bx0 + 36, by0 + 36), (bx1 - 36, by0 + 36), (bx0 + 36, by1 - 36), (bx1 - 36, by1 - 36)]:
        draw.line((fx - 16, fy, fx + 16, fy), fill=(210, 210, 210), width=2)
        draw.line((fx, fy - 16, fx, fy + 16), fill=(210, 210, 210), width=2)
        draw.ellipse((fx - 8, fy - 8, fx + 8, fy + 8), outline=(210, 210, 210), width=2)

    f_hdr = get_font(24, "mono")
    f_cjk = get_font(22, "cjk")
    f_lbl = get_font(15, "mono")
    _c_text(draw, w * 0.5, 48, "COLORCHECKER 24 · sRGB / REC.709 D65 REFERENCE · 1920×1080", f_hdr, (215, 215, 220))
    _c_text(draw, w * 0.5, 1036, "24色标准校色基准卡 · 精准 sRGB D65 色块 · 白平衡与色彩还原校准", f_cjk, (165, 165, 172))

    cols, rows = 6, 4
    pw, ph, gap_x, gap_y = 226, 174, 28, 36
    start_x = (w - (cols * pw + (cols - 1) * gap_x)) // 2
    start_y = 148
    for idx, (name, rgb) in enumerate(patches):
        r, c = divmod(idx, cols)
        x0 = start_x + c * (pw + gap_x)
        y0 = start_y + r * (ph + gap_y)
        draw.rectangle((x0, y0, x0 + pw, y0 + ph), fill=rgb, outline=(8, 8, 10), width=2)
        _c_text(draw, x0 + pw * 0.5, y0 + ph + 16, f"{name} ({rgb[0]},{rgb[1]},{rgb[2]})", f_lbl, (150, 150, 158))

    out = OUT_DIR / "cal_02_24色经典校色基准卡_ColorChecker24_1920x1080.png"
    img.save(out, optimize=True)
    return out


def build_cal_03_grayscale() -> Path:
    """16-Step Grayscale Exposure & Dynamic Range Chart (1920x1080)."""
    w, h = 1920, 1080
    img = Image.new("RGB", (w, h), (118, 118, 118))  # 18% sRGB middle gray surround (~118)
    draw = ImageDraw.Draw(img)
    f_hdr = get_font(26, "mono")
    f_cjk = get_font(22, "cjk")
    f_sm = get_font(16, "mono")

    draw.rectangle((0, 0, w, 92), fill=(22, 22, 24))
    _c_text(draw, w * 0.5, 34, "16-STEP GRAYSCALE EXPOSURE & DYNAMIC RANGE CHART · 1920×1080", f_hdr, (235, 235, 235))
    _c_text(draw, w * 0.5, 68, "16级灰阶曝光动态范围校准卡 · 18%中灰背景 · 暗部与高光宽容度测试", f_cjk, (175, 175, 182))

    # Row 1: 16 discrete linear sRGB steps (0..255)
    mx = 96
    bar_w = w - 2 * mx
    sw = bar_w / 16.0
    y_r1_0, y_r1_1 = 148, 418
    for i in range(16):
        val = round(i * 255 / 15)
        x0, x1 = int(mx + i * sw), int(mx + (i + 1) * sw)
        draw.rectangle((x0, y_r1_0, x1, y_r1_1), fill=(val, val, val), outline=(45, 45, 48), width=1)
        tc = (235, 235, 235) if val < 128 else (24, 24, 24)
        ire = round(i * 100 / 15)
        _c_text(draw, (x0 + x1) * 0.5, y_r1_0 + 36, f"S{i + 1:02d}", f_sm, tc)
        _c_text(draw, (x0 + x1) * 0.5, y_r1_1 - 54, f"{ire}%", f_sm, tc)
        _c_text(draw, (x0 + x1) * 0.5, y_r1_1 - 28, f"RGB {val}", f_sm, tc)

    # Row 2: Continuous smooth luminance ramp 0 -> 255 + reverse ramp 255 -> 0
    arr = np.asarray(img).copy()
    ramp = np.linspace(0, 255, bar_w, dtype=np.float32).astype(np.uint8)
    arr[462:572, mx:mx + bar_w, :] = ramp[None, :, None]
    arr[584:694, mx:mx + bar_w, :] = ramp[::-1][None, :, None]
    img = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(img)
    draw.rectangle((mx, 462, mx + bar_w, 572), outline=(28, 28, 30), width=2)
    draw.rectangle((mx, 584, mx + bar_w, 694), outline=(28, 28, 30), width=2)
    _c_text(draw, w * 0.5, 444, "CONTINUOUS 8-BIT GRADIENT (BANDING / BIT-DEPTH CHECK)", f_sm, (24, 24, 26))

    # Row 3: Shadow detail (RGB 0..15) on left + 18% Middle Gray target center + Highlight detail (RGB 240..255) on right
    y_b0, y_b1 = 758, 972
    draw.rectangle((mx, y_b0 - 30, mx + 680, y_b1 + 26), fill=(10, 10, 10), outline=(48, 48, 52), width=2)
    _c_text(draw, mx + 340, y_b0 - 14, "NEAR-BLACK SHADOW DETAIL (RGB 0–15)", f_sm, (175, 175, 180))
    for k in range(16):
        r, c = divmod(k, 8)
        px0 = mx + 20 + c * 80
        py0 = y_b0 + 16 + r * 92
        draw.rectangle((px0, py0, px0 + 68, py0 + 68), fill=(k, k, k), outline=(36, 36, 40), width=1)
        _c_text(draw, px0 + 34, py0 + 78, str(k), f_sm, (130, 130, 138))

    # Center 18% reflectance reference patch
    cx = w // 2
    draw.rectangle((cx - 124, y_b0 - 30, cx + 124, y_b1 + 26), fill=(118, 118, 118), outline=(28, 28, 30), width=3)
    draw.line((cx - 50, (y_b0 + y_b1) // 2, cx + 50, (y_b0 + y_b1) // 2), fill=(28, 28, 30), width=2)
    draw.line((cx, (y_b0 + y_b1) // 2 - 50, cx, (y_b0 + y_b1) // 2 + 50), fill=(28, 28, 30), width=2)
    draw.ellipse((cx - 28, (y_b0 + y_b1) // 2 - 28, cx + 28, (y_b0 + y_b1) // 2 + 28), outline=(28, 28, 30), width=2)
    _c_text(draw, cx, y_b0 - 10, "18% MID GRAY", f_sm, (24, 24, 26))
    _c_text(draw, cx, y_b1 + 6, "RGB 118 / 46% IRE", f_sm, (24, 24, 26))

    # Right highlight clipping patches (240..255)
    hx = w - mx - 680
    draw.rectangle((hx, y_b0 - 30, hx + 680, y_b1 + 26), fill=(248, 248, 248), outline=(48, 48, 52), width=2)
    _c_text(draw, hx + 340, y_b0 - 14, "NEAR-WHITE HIGHLIGHT DETAIL (RGB 240–255)", f_sm, (40, 40, 44))
    for k in range(16):
        val = 240 + k
        r, c = divmod(k, 8)
        px0 = hx + 20 + c * 80
        py0 = y_b0 + 16 + r * 92
        draw.rectangle((px0, py0, px0 + 68, py0 + 68), fill=(val, val, val), outline=(205, 205, 210), width=1)
        _c_text(draw, px0 + 34, py0 + 78, str(val), f_sm, (65, 65, 70))

    out = OUT_DIR / "cal_03_16级灰阶曝光动态范围卡_GrayscaleRamp_1920x1080.png"
    img.save(out, optimize=True)
    return out


def _draw_siemens_star(arr: np.ndarray, cx: float, cy: float, r_out: float, spokes: int) -> None:
    h, w, _ = arr.shape
    x0, x1 = max(0, int(cx - r_out - 2)), min(w, int(cx + r_out + 3))
    y0, y1 = max(0, int(cy - r_out - 2)), min(h, int(cy + r_out + 3))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    dx, dy = xx - cx, yy - cy
    dist = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)
    mask = dist <= r_out
    # Anti-aliased sinusoidally sharpened Siemens spokes
    val = np.clip(0.5 + 4.0 * np.sin(spokes * ang), 0.0, 1.0)
    gray = (val * 245.0 + 5.0).astype(np.uint8)
    inner = dist < max(4.0, r_out * 0.05)
    gray[inner] = 128
    sub = arr[y0:y1, x0:x1]
    for c in range(3):
        sub[:, :, c] = np.where(mask, gray, sub[:, :, c])


def build_cal_04_resolution() -> Path:
    """Optical Sharpness Siemens Star & ISO-12233-Style Resolution Chart (1920x1080)."""
    w, h = 1920, 1080
    img = Image.new("RGB", (w, h), (242, 242, 240))
    draw = ImageDraw.Draw(img)

    # Fine rectilinear geometry & distortion check grid (every 60px)
    for x in range(0, w, 60):
        draw.line((x, 0, x, h), fill=(214, 214, 210), width=1)
    for y in range(0, h, 60):
        draw.line((0, y, w, y), fill=(214, 214, 210), width=1)

    # Aspect ratio & framing guides (16:9 outer, 2.39:1, 4:3, central circle)
    draw.rectangle((16, 16, w - 16, h - 16), outline=(22, 22, 24), width=4)
    draw.rectangle((0, 138, w - 1, h - 138), outline=(140, 140, 148), width=2)  # 2.39:1
    draw.rectangle((240, 16, w - 240, h - 16), outline=(110, 110, 118), width=2)  # 4:3
    cx, cy = w // 2, h // 2
    for rad in (260, 440, 520):
        draw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=(42, 42, 46), width=2)
    draw.line((16, cy, w - 16, cy), fill=(36, 36, 40), width=2)
    draw.line((cx, 16, cx, h - 16), fill=(36, 36, 40), width=2)

    # Slanted-edge MTF50 boxes (5 deg tilt)
    for sx, sy in [(cx - 350, cy - 290), (cx + 350, cy - 290), (cx - 350, cy + 290), (cx + 350, cy + 290)]:
        pts = []
        ang = math.radians(5.0)
        for dx, dy in [(-64, -52), (64, -52), (64, 52), (-64, 52)]:
            rx = dx * math.cos(ang) - dy * math.sin(ang)
            ry = dx * math.sin(ang) + dy * math.cos(ang)
            pts.append((sx + rx, sy + ry))
        draw.polygon(pts, fill=(18, 18, 20))

    # Horizontal & vertical line-pair frequency burst blocks (1px, 2px, 3px, 4px, 6px)
    f_xs = get_font(15, "mono")
    for idx, pitch in enumerate([2, 3, 4, 6, 8]):
        bx = 310 + idx * 105
        by = 66
        draw.rectangle((bx, by, bx + 84, by + 64), fill=(250, 250, 250), outline=(24, 24, 24), width=1)
        for px in range(bx + 2, bx + 82, pitch * 2):
            draw.rectangle((px, by + 2, min(px + pitch - 1, bx + 82), by + 62), fill=(12, 12, 14))
        _c_text(draw, bx + 42, by + 76, f"{1080 // (pitch * 2)} LP", f_xs, (30, 30, 34))

        bx2 = w - 310 - 84 - idx * 105
        by2 = h - 134
        draw.rectangle((bx2, by2, bx2 + 84, by2 + 64), fill=(250, 250, 250), outline=(24, 24, 24), width=1)
        for py in range(by2 + 2, by2 + 62, pitch * 2):
            draw.rectangle((bx2 + 2, py, bx2 + 82, min(py + pitch - 1, by2 + 62)), fill=(12, 12, 14))
        _c_text(draw, bx2 + 42, by2 - 14, f"{1080 // (pitch * 2)} LP", f_xs, (30, 30, 34))

    arr = np.asarray(img).copy()
    _draw_siemens_star(arr, cx, cy, 215.0, 72)
    for sx, sy in [(140, 140), (w - 140, 140), (140, h - 140), (w - 140, h - 140)]:
        _draw_siemens_star(arr, sx, sy, 98.0, 36)

    img = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(img)
    f_hdr = get_font(22, "mono")
    f_cjk = get_font(20, "cjk")
    draw.rectangle((cx - 290, 24, cx + 290, 62), fill=(20, 20, 22))
    _c_text(draw, cx, 43, "SIEMENS STAR & MTF RESOLUTION · 1920×1080", f_hdr, (242, 242, 242))
    draw.rectangle((cx - 245, h - 62, cx + 245, h - 24), fill=(20, 20, 22))
    _c_text(draw, cx, h - 43, "镜头锐度西门子星与分辨率测试图 · 4:3 / 16:9 / 2.39:1", f_cjk, (235, 235, 238))

    out = OUT_DIR / "cal_04_镜头锐度西门子星与分辨率测试图_ResolutionChart_1920x1080.png"
    img.save(out, optimize=True)
    return out


def build_cal_05_vectorscope() -> Path:
    """Broadcast Vectorscope Hue & Saturation Calibration Wheel (1920x1080)."""
    w, h = 1920, 1080
    cx, cy, rad = w // 2, h // 2 + 12, 405
    arr = np.full((h, w, 3), 18, dtype=np.uint8)

    # Vectorized smooth Rec.709-aligned HSV chroma wheel inside circle
    yy, xx = np.mgrid[0:h, 0:w]
    dx = (xx - cx) / float(rad)
    dy = (cy - yy) / float(rad)  # +Y up like broadcast vectorscope (Pr/Cr up, Pb/Cb right)
    r = np.hypot(dx, dy)
    # Broadcast vectorscope angle convention: R≈103.5°, Mg≈60.7°, B≈347.1°, Cy≈283.5°, G≈240.7°, Yl≈167.1°
    ang_deg = (np.degrees(np.arctan2(dy, dx)) + 360.0) % 360.0
    # Convert Cr/Cb plane (with Rec.709 Y=0.58 mid-luma) cleanly to RGB
    cb = dx * 0.50
    cr = dy * 0.50
    y_luma = 0.54
    rf = y_luma + 1.5748 * cr
    gf = y_luma - 0.1873 * cb - 0.4681 * cr
    bf = y_luma + 1.8556 * cb
    wheel = np.clip(np.stack([rf, gf, bf], axis=-1), 0.0, 1.0)
    mask = r <= 1.0
    arr[mask] = (wheel[mask] * 255.0).astype(np.uint8)

    img = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(img)
    f_hdr = get_font(24, "mono")
    f_cjk = get_font(21, "cjk")
    f_sm = get_font(16, "mono")
    _c_text(draw, w * 0.5, 34, "REC.709 VECTORSCOPE HUE & SATURATION REFERENCE WHEEL · 1920×1080", f_hdr, (230, 232, 238))
    _c_text(draw, w * 0.5, 68, "矢量示波器色相饱和度基准轮 · I/Q轴与75%/100%六色矢量靶标", f_cjk, (168, 174, 184))

    # Concentric saturation graticule rings (25%, 50%, 75%, 100%) + crosshairs + 10° perimeter ticks
    for frac in (0.25, 0.50, 0.75, 1.0):
        rr = int(rad * frac)
        draw.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(235, 240, 245) if frac == 1.0 else (200, 208, 215), width=2 if frac == 1.0 else 1)
    draw.line((cx - rad - 18, cy, cx + rad + 18, cy), fill=(210, 216, 224), width=1)
    draw.line((cx, cy - rad - 18, cx, cy + rad + 18), fill=(210, 216, 224), width=1)

    for deg in range(0, 360, 10):
        a = math.radians(deg)
        r0 = rad - (14 if deg % 30 == 0 else 7)
        r1 = rad + (10 if deg % 30 == 0 else 4)
        draw.line((cx + r0 * math.cos(a), cy - r0 * math.sin(a), cx + r1 * math.cos(a), cy - r1 * math.sin(a)), fill=(225, 230, 236), width=2 if deg % 30 == 0 else 1)

    # Official I-line (123°) and Q-line (33°) axes
    for deg, lbl in [(123.0, "I-AXIS 123°"), (33.0, "Q-AXIS 33°")]:
        a = math.radians(deg)
        draw.line((cx - rad * math.cos(a), cy + rad * math.sin(a), cx + rad * math.cos(a), cy - rad * math.sin(a)), fill=(255, 220, 120), width=2)
        _c_text(draw, cx + (rad + 68) * math.cos(a), cy - (rad + 36) * math.sin(a), lbl, f_sm, (255, 220, 120))

    # BT.709 75% target vector boxes for R, Mg, B, Cy, G, Yl
    targets = [
        ("R", (1.0, 0.0, 0.0)), ("Mg", (1.0, 0.0, 1.0)), ("B", (0.0, 0.0, 1.0)),
        ("Cy", (0.0, 1.0, 1.0)), ("G", (0.0, 1.0, 0.0)), ("Yl", (1.0, 1.0, 0.0)),
    ]
    for name, (tr, tg, tb) in targets:
        y7 = 0.2126 * tr + 0.7152 * tg + 0.0722 * tb
        cb7 = (tb - y7) / 1.8556 * 0.75
        cr7 = (tr - y7) / 1.5748 * 0.75
        tx = cx + (cb7 / 0.50) * rad
        ty = cy - (cr7 / 0.50) * rad
        draw.rectangle((tx - 16, ty - 16, tx + 16, ty + 16), outline=(255, 255, 255), width=2)
        draw.rectangle((tx - 6, ty - 6, tx + 6, ty + 6), outline=(18, 18, 22), width=2)
        _c_text(draw, tx + 28, ty - 18, f"{name} 75%", f_sm, (250, 250, 255))

    # Side calibration primary/secondary swatches (Left: 75%, Right: 100%)
    for side, mult, sx, hdr in [(0, 0.75, 92, "75% REC.709"), (1, 1.0, w - 312, "100% REC.709")]:
        _c_text(draw, sx + 110, 152, hdr, f_sm, (215, 220, 228))
        for k, (name, (tr, tg, tb)) in enumerate(targets):
            y0 = 186 + k * 124
            col = (int(tr * mult * 255), int(tg * mult * 255), int(tb * mult * 255))
            draw.rectangle((sx, y0, sx + 220, y0 + 96), fill=col, outline=(220, 220, 228), width=2)
            tc = (20, 20, 24) if (0.2126 * col[0] + 0.7152 * col[1] + 0.0722 * col[2]) > 130 else (245, 245, 248)
            _c_text(draw, sx + 110, y0 + 48, f"{name} ({col[0]},{col[1]},{col[2]})", f_sm, tc)

    out = OUT_DIR / "cal_05_矢量示波器色相饱和度基准轮_VectorscopeWheel_1920x1080.png"
    img.save(out, optimize=True)
    return out


def build_cal_06_vertical() -> Path:
    """9:16 Vertical Mobile Screen Color & Safe-Zone Calibration Card (1080x1920)."""
    w, h = 1080, 1920
    img = Image.new("RGB", (w, h), (22, 24, 30))
    draw = ImageDraw.Draw(img)
    f_hdr = get_font(26, "mono")
    f_cjk = get_font(24, "cjk")
    f_sm = get_font(17, "mono")

    # Subtle 60px alignment grid
    for x in range(0, w, 60):
        draw.line((x, 0, x, h), fill=(34, 38, 46), width=1)
    for y in range(0, h, 60):
        draw.line((0, y, w, y), fill=(34, 38, 46), width=1)

    # Platform UI Danger Zones (Top status/search, Right buttons, Bottom caption/tab)
    draw.rectangle((0, 0, w, 240), fill=(52, 28, 34))
    draw.rectangle((w - 170, 820, w, 1540), fill=(52, 28, 34))
    draw.rectangle((0, 1540, w, h), fill=(52, 28, 34))
    _c_text(draw, w * 0.5, 96, "TOP UI OVERLAY / NOTCH ZONE (240px)", f_sm, (255, 160, 170))
    _c_text(draw, w * 0.5, 144, "顶部状态栏与搜索框遮挡警戒区", f_cjk, (235, 170, 178))
    _c_text(draw, w - 85, 1180, "UI\nBTNS\n170px", f_sm, (255, 160, 170))
    _c_text(draw, w * 0.5, 1680, "BOTTOM CAPTION / NAV BAR ZONE (380px)", f_sm, (255, 160, 170))
    _c_text(draw, w * 0.5, 1742, "底部文案 / 进度条 / 导航栏安全避让区", f_cjk, (235, 170, 178))

    # Safe Title & Safe Action Rectangles
    draw.rectangle((54, 240, w - 170, 1540), outline=(72, 232, 168), width=4)
    draw.rectangle((36, 96, w - 36, h - 96), outline=(100, 180, 255), width=2)
    _c_text(draw, 482, 278, "9:16 VERTICAL SAFE ACTION & TITLE ZONE", f_hdr, (92, 242, 180))
    _c_text(draw, 482, 320, "竖屏核心安全区 · 抖音 / 视频号 / 小红书 / Reels 通用", f_cjk, (215, 224, 235))

    # 12-patch compact color bar strip inside safe area
    swatches = [
        (235, 235, 235), (235, 235, 0), (0, 235, 235), (0, 235, 0),
        (235, 0, 235), (235, 0, 0), (0, 0, 235), (214, 126, 44),
        (194, 150, 130), (115, 82, 68), (118, 118, 118), (16, 16, 16),
    ]
    sx0, sy0, sw_w, sw_h = 84, 384, 124, 96
    for i, col in enumerate(swatches):
        r, c = divmod(i, 6)
        x0 = sx0 + c * (sw_w + 10)
        y0 = sy0 + r * (sw_h + 12)
        draw.rectangle((x0, y0, x0 + sw_w, y0 + sw_h), fill=col, outline=(220, 220, 225), width=2)

    # 11-step grayscale wedge
    gy0, gy1 = 632, 742
    gw = (w - 170 - 84 - 30) / 11.0
    for i in range(11):
        v = round(i * 255 / 10)
        draw.rectangle((int(84 + i * gw), gy0, int(84 + (i + 1) * gw), gy1), fill=(v, v, v), outline=(60, 60, 66), width=1)
        tc = (235, 235, 235) if v < 128 else (24, 24, 24)
        _c_text(draw, 84 + (i + 0.5) * gw, (gy0 + gy1) * 0.5, f"{i * 10}", f_sm, tc)

    # Center Siemens Star + Crosshair + 4:3 / 1:1 crop guides
    arr = np.asarray(img).copy()
    _draw_siemens_star(arr, 482, 1080, 175.0, 48)
    img = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(img)
    draw.ellipse((482 - 196, 1080 - 196, 482 + 196, 1080 + 196), outline=(235, 240, 246), width=2)
    draw.line((94, 1080, 870, 1080), fill=(92, 242, 180), width=2)
    draw.line((482, 790, 482, 1370), fill=(92, 242, 180), width=2)
    _c_text(draw, 482, 1425, "1080×1920 · BT.709 · sRGB · CENTER SHARP TARGET", f_sm, (205, 215, 225))
    _c_text(draw, 482, 1470, "手机屏幕色彩还原 / 清晰度 / 构图安全区一键基准卡", f_cjk, (175, 188, 200))

    out = OUT_DIR / "cal_06_竖屏手机屏幕色彩与安全区校准卡_VerticalCal_1080x1920.png"
    img.save(out, optimize=True)
    return out


def build_sync_leader(out_path: Path, size: tuple[int, int]) -> Path:
    """5.00s 30fps BT.709 H.264 + 48kHz stereo AAC Sync Leader with exact 1-frame 1kHz 2-pop at t=3.000s (frame 90)."""
    w, h = size
    fps, n_frames, sr = 30, 150, 48000
    n_samples = int(sr * (n_frames / fps))  # 240,000 samples exact
    tone = np.zeros(n_samples, dtype=np.float64)
    # Exact 1-frame (1/30s = 1600 samples) 1000 Hz 2-pop at frame 90 (t = 3.000s -> 3.0333s)
    s0 = 90 * (sr // fps)
    s1 = s0 + (sr // fps)
    t_seg = np.arange(s1 - s0, dtype=np.float64) / sr
    env = np.ones_like(t_seg)
    fade = 48  # 1ms anti-click taper
    env[:fade] = np.linspace(0.0, 1.0, fade)
    env[-fade:] = np.linspace(1.0, 0.0, fade)
    tone[s0:s1] = 0.28 * np.sin(2.0 * math.pi * 1000.0 * t_seg) * env

    with tempfile.TemporaryDirectory() as td:
        wav_path = Path(td) / "sync_2pop.wav"
        write_stereo_wav(wav_path, tone, tone, sr=sr)
        cmd = [
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
            "-i", str(wav_path),
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "17",
            "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-shortest", "-movflags", "+faststart", str(out_path),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None

        cx, cy = w // 2, h // 2
        rad = int(min(w, h) * 0.36)
        f_num = get_font(int(min(w, h) * 0.34), "bold")
        f_hdr = get_font(28 if w > h else 24, "mono")
        f_cjk = get_font(24 if w > h else 22, "cjk")
        f_tc = get_font(26, "mono")

        for f in range(n_frames):
            sec_idx = f // fps           # 0, 1, 2, 3, 4
            sub_f = f % fps              # 0..29
            count_num = 5 - sec_idx      # 5, 4, 3, 2, 1
            is_pop = (f == 90)           # Exact 1-frame 2-pop flash on frame 90!

            bg = (232, 232, 232) if is_pop else (46, 48, 52)
            img = Image.new("RGB", (w, h), bg)
            draw = ImageDraw.Draw(img)

            # Radar sweep wedge for current second
            sweep_deg = (sub_f / float(fps)) * 360.0
            if not is_pop:
                draw.pieslice((cx - rad * 1.45, cy - rad * 1.45, cx + rad * 1.45, cy + rad * 1.45),
                              start=-90, end=-90 + sweep_deg, fill=(68, 72, 78))

            # Crosshairs & concentric target rings
            line_c = (20, 20, 24) if is_pop else (210, 214, 220)
            draw.line((0, cy, w, cy), fill=line_c, width=3)
            draw.line((cx, 0, cx, h), fill=line_c, width=3)
            draw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=line_c, width=6)
            draw.ellipse((cx - int(rad * 0.84), cy - int(rad * 0.84), cx + int(rad * 0.84), cy + int(rad * 0.84)), outline=line_c, width=3)

            # Rotating sweep arm
            arm_a = math.radians(-90.0 + sweep_deg)
            draw.line((cx, cy, cx + rad * 1.15 * math.cos(arm_a), cy + rad * 1.15 * math.sin(arm_a)),
                      fill=(255, 70, 60) if is_pop else (255, 205, 65), width=6)

            # Giant countdown numeral
            _c_text(draw, cx, cy - 8, str(count_num), f_num, (16, 16, 20) if is_pop else (244, 246, 250))

            # Header / Footer technical telemetry & 2-POP sync badge
            bar_bg = (22, 22, 26)
            draw.rectangle((0, 0, w, 96), fill=bar_bg)
            draw.rectangle((0, h - 96, w, h), fill=bar_bg)
            _c_text(draw, w * 0.5, 32, f"SYNC LEADER · {w}×{h} 30fps BT.709 · 1kHz 2-POP @ 00:00:03:00", f_hdr, (238, 240, 245))
            _c_text(draw, w * 0.5, 68, "声画同步打板倒计时片头 · 第90帧精确1帧1kHz声画基准脉冲", f_cjk, (172, 182, 196))

            tc_str = f"TC 00:00:{sec_idx:02d}:{sub_f:02d}  |  FRAME {f:03d}/150"
            _c_text(draw, w * 0.5, h - 50, tc_str, f_tc, (255, 210, 75) if is_pop else (218, 222, 230))
            if is_pop:
                draw.rounded_rectangle((cx - 210, cy + rad + 26, cx + 210, cy + rad + 82), radius=10, fill=(235, 45, 45))
                _c_text(draw, cx, cy + rad + 54, "★ 1kHz 2-POP SYNC FLASH ★", f_hdr, (255, 255, 255))

            proc.stdin.write(img.tobytes())

        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg sync leader failed for {out_path.name} (code {ret})")
    return out_path


def main() -> None:
    print("[v12_cal_charts] Generating 6 calibration PNGs + 2 sync leader MP4s...")
    for fn in [
        build_cal_01_smpte, build_cal_02_colorchecker24, build_cal_03_grayscale,
        build_cal_04_resolution, build_cal_05_vectorscope, build_cal_06_vertical,
    ]:
        p = fn()
        print(f"  [OK PNG] {p.name} ({p.stat().st_size // 1024} KB)")

    p7 = build_sync_leader(OUT_DIR / "cal_07_声画同步1kHz打板倒计时片头_SyncLeader_16x9_5s.mp4", (1920, 1080))
    print(f"  [OK MP4] {p7.name} ({p7.stat().st_size // 1024} KB)")
    p8 = build_sync_leader(OUT_DIR / "cal_08_竖屏声画同步1kHz打板倒计时_SyncLeader_9x16_5s.mp4", (1080, 1920))
    print(f"  [OK MP4] {p8.name} ({p8.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
