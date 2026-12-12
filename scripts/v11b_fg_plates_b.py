#!/usr/bin/env python3
"""RGBA transparent optical POV & HUD framing plates Part B (fg_21..fg_36)."""

from __future__ import annotations

import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from v11_common import bloom_rgba, draw_text_centered, get_font


def plate_cinema_viewfinder(w: int, h: int, phase: float = 0.0, rec_on: bool = True) -> Image.Image:
    """Cinema camera viewfinder HUD overlay (16:9 or 9:16)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    m = int(min(w, h) * 0.055)
    bl = int(min(w, h) * 0.07)
    wh = (242, 248, 255, 228)
    dim = (210, 225, 240, 140)
    # 4 viewfinder corner L-brackets
    for cx, cy, sx, sy in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        draw.line([(cx, cy + sy * bl), (cx, cy), (cx + sx * bl, cy)], fill=wh, width=4)
    # Center focus reticle crosshair + breathing focus box
    cx, cy = w * 0.5, h * 0.5
    fr = int(min(w, h) * (0.09 + 0.012 * math.sin(phase)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = cx + sx * fr, cy + sy * fr
            draw.line([(px, py - sy * 22), (px, py), (px - sx * 22, py)], fill=wh, width=3)
    draw.line([(cx - 14, cy), (cx + 14, cy)], fill=dim, width=2)
    draw.line([(cx, cy - 14), (cx, cy + 14)], fill=dim, width=2)

    # Top REC badge & technical camera telemetry
    f_mono = get_font(int(min(w, h) * 0.028), "mono")
    if rec_on:
        draw.ellipse([m + 18, m + 16, m + 42, m + 40], fill=(245, 45, 55, 245))
    draw.text((m + 52, m + 14), "REC  00:04:18:24", font=f_mono, fill=wh)
    draw.text((w - m - 255, m + 14), "RAW 4K  60FPS", font=f_mono, fill=wh)
    # Bottom exposure meter ticks + lens specs
    draw.text((m + 18, h - m - 44), "F1.8   1/120   ISO 800   5600K", font=f_mono, fill=wh)
    # Battery icon bottom-right
    bx, by = w - m - 84, h - m - 40
    draw.rectangle([bx, by, bx + 56, by + 26], outline=wh, width=3)
    draw.rectangle([bx + 56, by + 7, bx + 63, by + 19], fill=wh)
    draw.rectangle([bx + 6, by + 5, bx + 44, by + 21], fill=(80, 235, 130, 230))
    # Subtle bottom-center exposure scale
    for k in range(-6, 7):
        tx = cx + k * 24
        th = 16 if k % 3 == 0 else 9
        draw.line([(tx, h - m - 14), (tx, h - m - 14 - th)], fill=dim, width=2)
    return img


def plate_cctv_pov(w: int, h: int, phase: float = 0.0, grid_mode: bool = False) -> Image.Image:
    """CCTV night-vision scanline POV frame with subtle green border vignette & alpha==0 center."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    r = np.sqrt(((xx / (w * 0.5)) - 1.0) ** 2 + ((yy / (h * 0.5)) - 1.0) ** 2)
    vig = np.clip((r - 0.72) / 0.65, 0.0, 1.0) ** 1.5
    # Periodic horizontal scanlines ONLY outside core transparency zone (ensures alpha==0 center)
    scan = ((np.arange(h) + int(phase * 12)) % 6 == 0).astype(np.float32)[:, None]
    edge_mask = np.clip((r - 0.52) / 0.45, 0.0, 1.0)
    alpha = np.clip(vig * 0.72 + scan * edge_mask * 0.28, 0.0, 0.88)
    arr[:, :, 0] = 28
    arr[:, :, 1] = 215
    arr[:, :, 2] = 95
    arr[:, :, 3] = (alpha * 255.0).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGBA")
    draw = ImageDraw.Draw(img)

    m = int(min(w, h) * 0.05)
    g_col = (115, 255, 145, 235)
    for cx, cy, sx, sy in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        draw.line([(cx, cy + sy * 64), (cx, cy), (cx + sx * 64, cy)], fill=g_col, width=4)
    if grid_mode:
        for f in (0.33, 0.67):
            draw.line([(m, h * f), (m + 44, h * f)], fill=(115, 255, 145, 160), width=2)
            draw.line([(w - m - 44, h * f), (w - m, h * f)], fill=(115, 255, 145, 160), width=2)
    f_mono = get_font(int(min(w, h) * 0.030), "mono")
    blink = (int(phase * 2.0) % 2) == 0
    if blink:
        draw.ellipse([m + 16, m + 16, m + 38, m + 38], fill=(255, 55, 55, 245))
    draw.text((m + 48, m + 14), "CAM-04  LIVE", font=f_mono, fill=g_col)
    sec = 10 + int(phase * 1.5) % 50
    draw.text((m + 16, h - m - 44), f"2026-12-11  23:41:{sec:02d}", font=f_mono, fill=g_col)
    draw.text((w - m - 190, h - m - 44), "IR-NV  CH04", font=f_mono, fill=g_col)
    return img


def plate_drone_hud(w: int, h: int, phase: float = 0.0, fpv: bool = False) -> Image.Image:
    """Drone gimbal / FPV tactical telemetry HUD overlay."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    col = (70, 238, 255, 225) if not fpv else (255, 210, 75, 225)
    dim = (col[0], col[1], col[2], 130)
    cx, cy = w * 0.5, h * 0.5
    m = int(min(w, h) * 0.06)
    f_mono = get_font(int(min(w, h) * 0.026), "mono")

    # Top compass heading tape
    comp_y = m + 28
    draw.line([(cx - 240, comp_y), (cx + 240, comp_y)], fill=dim, width=2)
    shift = int(math.sin(phase) * 35)
    for k in range(-6, 7):
        tx = cx + k * 36 + shift * 0.3
        if abs(tx - cx) <= 235:
            th = 16 if k % 3 == 0 else 8
            draw.line([(tx, comp_y), (tx, comp_y - th)], fill=col, width=2)
    draw.polygon([(cx, comp_y + 4), (cx - 9, comp_y + 18), (cx + 9, comp_y + 18)], fill=col)

    # Artificial horizon pitch ladder (tilts slightly with phase)
    roll = 0.07 * math.sin(phase)
    cr, sr = math.cos(roll), math.sin(roll)
    for lvl in (-2, -1, 0, 1, 2):
        dy = lvl * 54
        span = 115 if lvl == 0 else 65
        gap = 34
        for side in (-1, 1):
            x_a, x_b = side * gap, side * span
            p1 = (cx + x_a * cr - dy * sr, cy + x_a * sr + dy * cr)
            p2 = (cx + x_b * cr - dy * sr, cy + x_b * sr + dy * cr)
            draw.line([p1, p2], fill=col if lvl == 0 else dim, width=3 if lvl == 0 else 2)
    draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=col, width=3)

    # Left speed & right altitude vertical telemetry ladders
    lx, rx = m + 36, w - m - 36
    for k in range(-5, 6):
        yy = cy + k * 46
        draw.line([(lx, yy), (lx + (24 if k % 2 == 0 else 12), yy)], fill=col, width=2)
        draw.line([(rx - (24 if k % 2 == 0 else 12), yy), (rx, yy)], fill=col, width=2)
    alt = 128 + int(6 * math.sin(phase))
    spd = 14.2 + 1.8 * math.cos(phase)
    draw.text((lx + 32, cy - 14), f"SPD {spd:.1f}m/s", font=f_mono, fill=col)
    draw.text((rx - 190, cy - 14), f"ALT {alt}m", font=f_mono, fill=col)
    draw.text((m, h - m - 36), "GPS 18SAT   GIMBAL -15 DEG", font=f_mono, fill=col)
    draw.text((w - m - 190, h - m - 36), "BAT 88%   4K60", font=f_mono, fill=col)
    return bloom_rgba(img, radius=6.0, intensity=0.45)


def plate_optical_matte(w: int, h: int, kind: str = "binocular") -> Image.Image:
    """kind: 'binocular' | 'telescope' | 'microscope'."""
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    cx, cy = w * 0.5, h * 0.5
    s = min(w, h)
    if kind == "binocular":
        r = s * (0.40 if w > h else 0.36)
        dx = r * 0.64
        d1 = np.sqrt((xx - (cx - dx)) ** 2 + (yy - cy) ** 2)
        d2 = np.sqrt((xx - (cx + dx)) ** 2 + (yy - cy) ** 2)
        d = np.minimum(d1, d2)
    else:
        r = s * (0.43 if kind == "telescope" else 0.40)
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)

    alpha = np.clip((d - r * 0.90) / (r * 0.13), 0.0, 1.0)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    # Subtle chromatic lens edge ring
    rim = np.exp(-((d - r * 0.96) / (r * 0.04)) ** 2)
    arr[:, :, 0] = np.clip(rim * 55, 0, 255).astype(np.uint8)
    arr[:, :, 1] = np.clip(rim * 75, 0, 255).astype(np.uint8)
    arr[:, :, 2] = np.clip(rim * 110, 0, 255).astype(np.uint8)
    arr[:, :, 3] = (alpha * 255.0).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGBA")
    draw = ImageDraw.Draw(img)

    # Precision optical reticle ticks
    ret = (210, 235, 245, 175)
    if kind == "telescope":
        draw.line([(cx - r * 0.85, cy), (cx - 24, cy)], fill=ret, width=2)
        draw.line([(cx + 24, cy), (cx + r * 0.85, cy)], fill=ret, width=2)
        draw.line([(cx, cy - r * 0.85), (cx, cy - 24)], fill=ret, width=2)
        draw.line([(cx, cy + 24), (cx, cy + r * 0.85)], fill=ret, width=2)
        for k in range(-6, 7):
            if k == 0:
                continue
            p = k * (r * 0.11)
            draw.line([(cx + p, cy - 10), (cx + p, cy + 10)], fill=ret, width=2)
            draw.line([(cx - 10, cy + p), (cx + 10, cy + p)], fill=ret, width=2)
    elif kind == "microscope":
        for k in range(36):
            a = 2.0 * math.pi * k / 36.0
            r0, r1 = r * 0.84, r * (0.91 if k % 3 == 0 else 0.88)
            draw.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], fill=ret, width=2)
        draw.line([(cx - r * 0.55, cy), (cx + r * 0.55, cy)], fill=(210, 235, 245, 120), width=2)
        for k in range(-10, 11):
            tx = cx + k * (r * 0.05)
            draw.line([(tx, cy - (14 if k % 5 == 0 else 7)), (tx, cy + (14 if k % 5 == 0 else 7))], fill=ret, width=2)
    else:  # binocular stadia rangefinder marks
        draw.line([(cx - 120, cy), (cx + 120, cy)], fill=(200, 225, 240, 130), width=2)
        for k in range(-4, 5):
            tx = cx + k * 28
            draw.line([(tx, cy - 8), (tx, cy + 8)], fill=ret, width=2)
    return img


def plate_cracked_or_frost(w: int, h: int, kind: str = "cracked") -> Image.Image:
    """Cracked glass lens edge OR frosted ice rim vignette (pure transparent center)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(701 if kind == "cracked" else 702)
    s = min(w, h)

    if kind == "cracked":
        # Two corner impact origins radiating realistic spiderweb fractures
        impacts = [(w * 0.91, h * 0.12), (w * 0.08, h * 0.89)]
        for ix, iy in impacts:
            n_rays = 15
            ray_pts = []
            for k in range(n_rays):
                a = 2.0 * math.pi * k / n_rays + rng.uniform(-0.14, 0.14)
                pts = [(ix, iy)]
                dist = 0.0
                for seg in range(5):
                    dist += s * rng.uniform(0.055, 0.11)
                    a += rng.uniform(-0.18, 0.18)
                    pts.append((ix + dist * math.cos(a), iy + dist * math.sin(a)))
                ray_pts.append(pts)
                draw.line(pts, fill=(230, 245, 255, 235), width=3)
                draw.line([(p[0] + 2, p[1] + 2) for p in pts], fill=(90, 125, 155, 155), width=2)
            # Concentric spiderweb cross-fractures & glossy translucent shard facets
            for ring in (1, 2, 3):
                for k in range(n_rays):
                    p1 = ray_pts[k][ring]
                    p2 = ray_pts[(k + 1) % n_rays][ring]
                    draw.line([p1, p2], fill=(220, 240, 255, 200), width=2)
                    if k % 3 == 0 and ring == 1:
                        draw.polygon([(ix, iy), p1, p2], fill=(210, 235, 255, 58))
            draw.ellipse([ix - 18, iy - 18, ix + 18, iy + 18], fill=(240, 250, 255, 235))
    else:  # frosted ice rim vignette
        yy, xx = np.mgrid[:h, :w].astype(np.float32)
        d = np.sqrt(((xx / (w * 0.5)) - 1.0) ** 2 + ((yy / (h * 0.5)) - 1.0) ** 2)
        ang = np.arctan2(yy - h * 0.5, xx - w * 0.5)
        jagged = 0.08 * np.sin(ang * 13.0) + 0.05 * np.cos(ang * 29.0) + 0.03 * np.sin(ang * 47.0)
        ice = np.clip((d + jagged - 0.78) / 0.36, 0.0, 1.0) ** 1.35
        arr = np.zeros((h, w, 4), dtype=np.uint8)
        arr[:, :, 0] = 205
        arr[:, :, 1] = 232
        arr[:, :, 2] = 252
        arr[:, :, 3] = (ice * 235.0).astype(np.uint8)
        img = Image.fromarray(arr, mode="RGBA")
        draw = ImageDraw.Draw(img)
        # Ice crystal needles poking inward along rim
        for _ in range(95):
            a = rng.uniform(0, 2.0 * math.pi)
            rx = w * 0.5 + w * 0.50 * math.cos(a)
            ry = h * 0.5 + h * 0.50 * math.sin(a)
            in_a = a + math.pi + rng.uniform(-0.4, 0.4)
            clen = s * rng.uniform(0.06, 0.16)
            ex, ey = rx + clen * math.cos(in_a), ry + clen * math.sin(in_a)
            draw.line([(rx, ry), (ex, ey)], fill=(235, 248, 255, 210), width=3)
            for sgn in (-1, 1):
                mx, my = (rx + ex) * 0.5, (ry + ey) * 0.5
                draw.line([(mx, my), (mx + clen * 0.35 * math.cos(in_a + sgn * 0.7), my + clen * 0.35 * math.sin(in_a + sgn * 0.7))], fill=(215, 240, 255, 185), width=2)
        img = img.filter(ImageFilter.GaussianBlur(radius=2.5))
    return img


def plate_vintage_film(w: int, h: int, sprocket: bool = False) -> Image.Image:
    """Vintage slide mount border (16:9) OR 35mm film sprocket border (9:16)."""
    img = Image.new("RGBA", (w, h), (22, 20, 18, 250))
    draw = ImageDraw.Draw(img)
    if not sprocket:
        # Authentic vintage cardboard slide mount with rounded inner frame
        mx, my = int(w * 0.08), int(h * 0.09)
        draw.rounded_rectangle([mx, my, w - mx, h - my], radius=38, fill=(0, 0, 0, 0), outline=(48, 44, 38, 252), width=10)
        f_mono = get_font(24, "mono")
        draw.text((mx + 24, my - 46), "KODACHROME  35MM  SLIDE   #24A", font=f_mono, fill=(195, 175, 145, 225))
        draw.text((w - mx - 230, h - my + 16), "PROCESS E-6   1978", font=f_mono, fill=(185, 165, 138, 210))
    else:
        # 35mm vertical cinema film strip with authentic side sprocket holes
        mx, my = int(w * 0.115), int(h * 0.04)
        draw.rounded_rectangle([mx, my, w - mx, h - my], radius=24, fill=(0, 0, 0, 0), outline=(44, 40, 36, 252), width=6)
        n_holes = 14
        step = h / n_holes
        for k in range(n_holes):
            hy = k * step + step * 0.22
            hh = step * 0.56
            draw.rounded_rectangle([24, hy, mx - 26, hy + hh], radius=10, fill=(0, 0, 0, 0), outline=(72, 65, 58, 220), width=3)
            draw.rounded_rectangle([w - mx + 26, hy, w - 24, hy + hh], radius=10, fill=(0, 0, 0, 0), outline=(72, 65, 58, 220), width=3)
    return img


def plate_neon_bokeh(w: int, h: int, cyber: bool = False, phase: float = 0.0) -> Image.Image:
    """Neon light-bokeh corner occluders (cyan/pink/violet/gold shallow-DOF orbs)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(801 if not cyber else 802)
    s = min(w, h)
    pal = [(35, 225, 255), (255, 65, 175), (145, 85, 255)] if not cyber else [(185, 65, 255), (255, 195, 65), (45, 235, 220)]
    for k in range(34):
        corner = k % 4
        dx = rng.uniform(-0.04, 0.26)
        dy = rng.uniform(-0.04, 0.26)
        x = w * (dx if corner in (0, 2) else 1.0 - dx) + 22 * math.sin(phase + k)
        y = h * (dy if corner in (0, 1) else 1.0 - dy) + 18 * math.cos(phase + k * 1.3)
        r = s * rng.uniform(0.04, 0.125)
        col = pal[k % len(pal)]
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(*col, int(rng.integers(175, 245))))
        draw.ellipse([x - r * 0.88, y - r * 0.88, x + r * 0.88, y + r * 0.88], outline=(255, 255, 255, 195), width=5)
    img = img.filter(ImageFilter.GaussianBlur(radius=15))
    # Ensure center is pure alpha==0
    arr = np.asarray(img, dtype=np.float32).copy()
    yy, xx = np.ogrid[:h, :w]
    d = np.sqrt(((xx - w * 0.5) / (w * 0.27)) ** 2 + ((yy - h * 0.5) / (h * 0.27)) ** 2)
    arr[:, :, 3] *= np.clip((d - 0.72) / 0.55, 0.0, 1.0)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")
