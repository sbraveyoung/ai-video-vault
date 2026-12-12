#!/usr/bin/env python3
"""RGBA transparent foreground framing plates Part A (fg_01..fg_20): botanical bokeh, rain glass, candle, blinds, lattice, arches."""

from __future__ import annotations

import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _rot_pt(x: float, y: float, cx: float, cy: float, ang: float) -> tuple[float, float]:
    ca, sa = math.cos(ang), math.sin(ang)
    dx, dy = x - cx, y - cy
    return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca


def _draw_leaf(draw: ImageDraw.ImageDraw, x0: float, y0: float, length: float, width: float, ang: float, col: tuple[int, int, int, int]) -> None:
    pts = []
    for k in range(18):
        u = k / 17.0
        lx = length * u
        ly = width * math.sin(math.pi * u) ** 0.85
        pts.append(_rot_pt(x0 + lx, y0 + ly, x0, y0, ang))
    for k in range(17, -1, -1):
        u = k / 17.0
        lx = length * u
        ly = -width * math.sin(math.pi * u) ** 0.85
        pts.append(_rot_pt(x0 + lx, y0 + ly, x0, y0, ang))
    draw.polygon(pts, fill=col)


def _ensure_center_clear(img: Image.Image, rx_frac: float = 0.22, ry_frac: float = 0.22) -> Image.Image:
    """Guarantee clean alpha==0 in core subject area so optical foreground never muddies the center."""
    arr = np.asarray(img, dtype=np.float32).copy()
    h, w = arr.shape[:2]
    yy, xx = np.ogrid[:h, :w]
    d = np.sqrt(((xx - w * 0.5) / (w * rx_frac)) ** 2 + ((yy - h * 0.5) / (h * ry_frac)) ** 2)
    mask = np.clip((d - 0.72) / 0.55, 0.0, 1.0)
    arr[:, :, 3] *= mask
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")


def plate_bamboo_bokeh(w: int, h: int, frame_dense: bool = False, sway: float = 0.0) -> Image.Image:
    """Soft out-of-focus bamboo leaf corners/frame (strictly botanical)."""
    near = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dn, dm = ImageDraw.Draw(near), ImageDraw.Draw(mid)
    rng = np.random.default_rng(101 if not frame_dense else 102)
    s = min(w, h)

    anchors = [
        (0.0, 0.0, 0.45), (w, 0.0, math.pi - 0.45),
        (0.0, h, -0.45), (w, h, -math.pi + 0.45),
    ]
    if frame_dense:
        anchors += [(w * 0.25, 0.0, 1.25), (w * 0.75, 0.0, 1.85), (0.0, h * 0.45, 0.15), (w, h * 0.55, math.pi - 0.15)]

    for ax, ay, base_ang in anchors:
        # Stem stalk
        stem_len = s * 0.42
        a_st = base_ang + sway * 0.07
        ex, ey = ax + stem_len * math.cos(a_st), ay + stem_len * math.sin(a_st)
        dm.line([(ax, ay), (ex, ey)], fill=(22, 68, 38, 220), width=int(s * 0.012))
        for k in range(8 if not frame_dense else 10):
            u = 0.12 + 0.85 * (k / 9.0)
            bx = ax + (ex - ax) * u + rng.uniform(-20, 20)
            by = ay + (ey - ay) * u + rng.uniform(-20, 20)
            la = a_st + rng.uniform(-0.85, 0.85) + sway * 0.10
            llen = s * rng.uniform(0.16, 0.30)
            lw = llen * rng.uniform(0.11, 0.17)
            col = (int(rng.integers(18, 48)), int(rng.integers(78, 138)), int(rng.integers(38, 72)), int(rng.integers(185, 240)))
            _draw_leaf(dn if k % 2 == 0 else dm, bx, by, llen, lw, la, col)

    near = near.filter(ImageFilter.GaussianBlur(radius=18))
    mid = mid.filter(ImageFilter.GaussianBlur(radius=7))
    out = Image.alpha_composite(mid, near)
    return _ensure_center_clear(out, 0.28, 0.28)


def plate_sakura_bokeh(w: int, h: int, petals_mode: bool = False, sway: float = 0.0) -> Image.Image:
    """Blurred sakura branch & pastel pink blossom bokeh framing."""
    branch = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    blossom = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    db, dl = ImageDraw.Draw(branch), ImageDraw.Draw(blossom)
    rng = np.random.default_rng(201 if not petals_mode else 202)
    s = min(w, h)

    # Dark twigs arching from top-left and top-right
    twigs = [
        [(0, h * 0.06), (w * 0.18, h * 0.14 + sway * 14), (w * 0.32, h * 0.11 + sway * 24)],
        [(w, h * 0.09), (w * 0.82, h * 0.16 - sway * 12), (w * 0.68, h * 0.21 - sway * 20)],
        [(0, h * 0.92), (w * 0.16, h * 0.85 + sway * 10), (w * 0.26, h * 0.88 + sway * 16)],
        [(w, h * 0.88), (w * 0.85, h * 0.82 - sway * 10)],
    ]
    for pts in twigs:
        db.line(pts, fill=(46, 26, 32, 225), width=int(s * 0.015), joint="curve")
        for px, py in pts[1:]:
            for _ in range(11 if not petals_mode else 15):
                ox = px + rng.uniform(-s * 0.16, s * 0.16)
                oy = py + rng.uniform(-s * 0.12, s * 0.12)
                r = s * rng.uniform(0.022, 0.055)
                col = (255, int(rng.integers(182, 225)), int(rng.integers(205, 238)), int(rng.integers(165, 235)))
                for p in range(5):
                    pa = 2.0 * math.pi * p / 5.0 + rng.uniform(0, 0.3)
                    cx, cy = ox + r * 0.62 * math.cos(pa), oy + r * 0.62 * math.sin(pa)
                    dl.ellipse([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55], fill=col)
                dl.ellipse([ox - r * 0.24, oy - r * 0.24, ox + r * 0.24, oy + r * 0.24], fill=(255, 235, 175, 210))

    if petals_mode:
        # Soft floating out-of-focus pink bokeh discs near margins
        for _ in range(28):
            side = rng.integers(0, 4)
            px = rng.uniform(0, w * 0.24) if side == 0 else (rng.uniform(w * 0.76, w) if side == 1 else rng.uniform(0, w))
            py = rng.uniform(0, h) if side in (0, 1) else (rng.uniform(0, h * 0.22) if side == 2 else rng.uniform(h * 0.78, h))
            rr = s * rng.uniform(0.028, 0.075)
            dl.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(255, 195, 222, int(rng.integers(70, 145))))

    branch = branch.filter(ImageFilter.GaussianBlur(radius=9))
    blossom = blossom.filter(ImageFilter.GaussianBlur(radius=14 if not petals_mode else 19))
    return _ensure_center_clear(Image.alpha_composite(branch, blossom), 0.26, 0.26)


def plate_pine_or_foliage(w: int, h: int, kind: str = "frost_pine", sway: float = 0.0) -> Image.Image:
    """kind: 'frost_pine' | 'green_pine' | 'maple' | 'palm'."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng({"frost_pine": 301, "green_pine": 302, "maple": 303, "palm": 304}[kind])
    s = min(w, h)
    corners = [(0, 0, 0.55), (w, 0, math.pi - 0.55), (0, h, -0.55), (w, h, -math.pi + 0.55)]

    for ax, ay, ba in corners:
        if "pine" in kind:
            for b in range(4):
                ang = ba + (b - 1.5) * 0.34 + sway * 0.06
                blen = s * rng.uniform(0.28, 0.44)
                ex, ey = ax + blen * math.cos(ang), ay + blen * math.sin(ang)
                draw.line([(ax, ay), (ex, ey)], fill=(34, 42, 36, 225), width=int(s * 0.011))
                for k in range(28):
                    u = 0.1 + 0.9 * (k / 27.0)
                    nx, ny = ax + (ex - ax) * u, ay + (ey - ay) * u
                    for side in (-1, 1):
                        na = ang + side * rng.uniform(0.45, 1.05)
                        nlen = s * rng.uniform(0.055, 0.115)
                        col = (195, 228, 245, 200) if (kind == "frost_pine" and k % 3 == 0) else (24, int(rng.integers(64, 108)), int(rng.integers(48, 82)), 215)
                        draw.line([(nx, ny), (nx + nlen * math.cos(na), ny + nlen * math.sin(na))], fill=col, width=max(3, int(s * 0.005)))
        elif kind == "maple":
            for k in range(10):
                ang = ba + rng.uniform(-0.75, 0.75)
                dist = s * rng.uniform(0.05, 0.32)
                cx, cy = ax + dist * math.cos(ang), ay + dist * math.sin(ang)
                r = s * rng.uniform(0.06, 0.12)
                col = (int(rng.integers(175, 235)), int(rng.integers(45, 105)), int(rng.integers(18, 42)), int(rng.integers(185, 240)))
                for lobe in range(5):
                    la = ang + (lobe - 2) * 0.52
                    _draw_leaf(draw, cx, cy, r * (1.0 if lobe == 2 else 0.78), r * 0.26, la, col)
        else:  # palm silhouette
            for b in range(3):
                ang = ba + (b - 1) * 0.38
                blen = s * rng.uniform(0.36, 0.54)
                ex, ey = ax + blen * math.cos(ang), ay + blen * math.sin(ang)
                draw.line([(ax, ay), (ex, ey)], fill=(12, 24, 18, 235), width=int(s * 0.012))
                for k in range(16):
                    u = 0.15 + 0.82 * (k / 15.0)
                    bx, by = ax + (ex - ax) * u, ay + (ey - ay) * u
                    for side in (-1, 1):
                        _draw_leaf(draw, bx, by, s * 0.16 * (1.1 - 0.5 * u), s * 0.018, ang + side * 0.92, (10, 28, 20, 225))

    img = img.filter(ImageFilter.GaussianBlur(radius=13 if "pine" in kind else 15))
    return _ensure_center_clear(img, 0.27, 0.27)


def plate_rainy_window(w: int, h: int, with_sill: bool = True) -> Image.Image:
    """Rainy glass edge condensation + realistic water droplets & optional dark blurred sill."""
    arr = np.zeros((h, w, 4), dtype=np.float32)
    yy, xx = np.mgrid[:h, :w]
    d_edge = np.maximum(np.abs(xx / (w * 0.5) - 1.0), np.abs(yy / (h * 0.5) - 1.0))
    fog = np.clip((d_edge - 0.62) / 0.38, 0.0, 1.0) ** 1.7
    arr[:, :, 0] = 175
    arr[:, :, 1] = 205
    arr[:, :, 2] = 228
    arr[:, :, 3] = fog * 125.0
    img = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    draw = ImageDraw.Draw(img)

    if with_sill:
        sill_h = int(h * 0.085)
        draw.rectangle([0, h - sill_h, w, h], fill=(18, 22, 28, 235))
        draw.rectangle([0, h - sill_h, w, h - sill_h + 12], fill=(72, 92, 112, 180))

    # Realistic outer-border water droplets (glossy meniscus + lower specular highlight)
    rng = np.random.default_rng(401 if with_sill else 402)
    s = min(w, h)
    for _ in range(110):
        x = rng.uniform(0, w)
        y = rng.uniform(0, h)
        if abs(x / (w * 0.5) - 1.0) < 0.58 and abs(y / (h * 0.5) - 1.0) < 0.58:
            continue
        rx = rng.uniform(s * 0.005, s * 0.019)
        ry = rx * rng.uniform(1.05, 1.55)
        draw.ellipse([x - rx, y - ry, x + rx, y + ry], fill=(165, 200, 225, 115), outline=(230, 245, 255, 185), width=2)
        draw.ellipse([x - rx * 0.45, y - ry * 0.55, x - rx * 0.05, y - ry * 0.15], fill=(255, 255, 255, 235))
        draw.arc([x - rx * 0.78, y - ry * 0.78, x + rx * 0.78, y + ry * 0.78], 25, 155, fill=(215, 238, 255, 210), width=2)

    img = img.filter(ImageFilter.GaussianBlur(radius=2.2))
    return _ensure_center_clear(img, 0.28, 0.28)


def plate_candle_bokeh(w: int, h: int, amber: bool = False, phase: float = 0.0) -> Image.Image:
    """Warm golden/amber out-of-focus candle light bokeh foreground border."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(501 if not amber else 502)
    s = min(w, h)
    for k in range(38):
        band = k % 4
        if band == 0:
            x, y = rng.uniform(0, w), rng.uniform(h * 0.76, h * 1.02)
        elif band == 1:
            x, y = rng.uniform(-w * 0.02, w * 0.22), rng.uniform(h * 0.18, h * 0.95)
        elif band == 2:
            x, y = rng.uniform(w * 0.78, w * 1.02), rng.uniform(h * 0.18, h * 0.95)
        else:
            x, y = rng.uniform(0, w), rng.uniform(-h * 0.02, h * 0.18)
        flick = 0.85 + 0.18 * math.sin(phase + k * 1.7)
        r = s * rng.uniform(0.032, 0.095) * (0.94 + 0.06 * flick)
        col = (255, int(rng.integers(150, 215)) if amber else int(rng.integers(185, 232)), int(rng.integers(45, 110)), int(min(255, rng.integers(165, 245) * flick)))
        draw.ellipse([x - r, y - r, x + r, y + r], fill=col)
        draw.ellipse([x - r * 0.55, y - r * 0.55, x + r * 0.55, y + r * 0.55], fill=(255, 244, 195, int(min(255, 225 * flick))))
    img = img.filter(ImageFilter.GaussianBlur(radius=14))
    return _ensure_center_clear(img, 0.25, 0.25)


def plate_venetian_blinds(w: int, h: int) -> Image.Image:
    """Dark noir Venetian blind diagonal shadow slats with pure alpha==0 light gaps."""
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    # Tilted periodic slats
    period = min(w, h) * 0.115
    u = (yy + xx * 0.22) % period
    # Crisp shadow bar with soft penumbra edge; pure 0 in open slat gap
    slat = np.clip((u - period * 0.42) / (period * 0.14), 0.0, 1.0) * np.clip((period * 0.94 - u) / (period * 0.12), 0.0, 1.0)
    # Outer dark window frame vignette
    d = np.maximum(np.abs(xx / (w * 0.5) - 1.0), np.abs(yy / (h * 0.5) - 1.0))
    frame = np.clip((d - 0.88) / 0.10, 0.0, 1.0)
    alpha = np.clip(np.maximum(slat * 0.82, frame * 0.94), 0.0, 1.0)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0] = 8
    arr[:, :, 1] = 11
    arr[:, :, 2] = 18
    arr[:, :, 3] = (alpha * 255.0).astype(np.uint8)
    return Image.fromarray(arr, mode="RGBA")


def plate_chinese_lattice(w: int, h: int, style: str = "ice") -> Image.Image:
    """Ancient Chinese carved wooden lattice window frame (古风花窗前景) with crystal-clear center."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    wood_d = (42, 20, 14, 248)
    wood_m = (76, 38, 22, 245)
    gold_t = (158, 114, 52, 235)
    s = min(w, h)
    b = int(s * 0.075)
    # Outer frame border
    draw.rectangle([0, 0, w, b], fill=wood_d)
    draw.rectangle([0, h - b, w, h], fill=wood_d)
    draw.rectangle([0, 0, b, h], fill=wood_d)
    draw.rectangle([w - b, 0, w, h], fill=wood_d)
    # Carved inner bevel trim
    draw.rectangle([b, b, w - b, h - b], outline=wood_m, width=14)
    draw.rectangle([b + 14, b + 14, w - b - 14, h - b - 14], outline=gold_t, width=4)

    # Corner carved wooden fretwork / ice-crack lattice panels (leaving large central view open!)
    cw, ch = int(w * 0.22), int(h * 0.22)
    corners = [(b, b, 1, 1), (w - b, b, -1, 1), (b, h - b, 1, -1), (w - b, h - b, -1, -1)]
    for cx, cy, sx, sy in corners:
        if style == "ice":
            # Traditional geometric ice-crack mullion struts
            p1 = (cx, cy + sy * ch)
            p2 = (cx + sx * cw, cy)
            pm = (cx + sx * cw * 0.58, cy + sy * ch * 0.58)
            pa = (cx + sx * cw * 0.28, cy + sy * ch * 0.65)
            pb = (cx + sx * cw * 0.68, cy + sy * ch * 0.26)
            for seg in [(p1, pm), (p2, pm), ((cx, cy), pm), (p1, pa), (pa, pm), (p2, pb), (pb, pm), ((cx, cy + sy * ch * 0.45), pa), ((cx + sx * cw * 0.45, cy), pb)]:
                draw.line(seg, fill=wood_m, width=14)
                draw.line(seg, fill=gold_t, width=2)
        else:
            # Traditional Hui-wen (回纹) nested rectangular corner fretwork
            for lv, frac in enumerate([1.0, 0.72, 0.46]):
                x2, y2 = cx + sx * cw * frac, cy + sy * ch * frac
                draw.rectangle([min(cx, x2), min(cy, y2), max(cx, x2), max(cy, y2)], outline=wood_m, width=12 - lv * 2)
                draw.rectangle([min(cx, x2), min(cy, y2), max(cx, x2), max(cy, y2)], outline=gold_t, width=2)
    return img.filter(ImageFilter.GaussianBlur(radius=1.2))


def plate_architectural_cutout(w: int, h: int, kind: str = "moongate") -> Image.Image:
    """kind: 'moongate' | 'stone_arch' | 'door_crack'."""
    img = Image.new("RGBA", (w, h), (14, 17, 22, 248))
    draw = ImageDraw.Draw(img)
    s = min(w, h)
    # Subtle textured plaster/stone mottling on opaque wall
    rng = np.random.default_rng(601)
    for _ in range(90):
        rx, ry = rng.uniform(0, w), rng.uniform(0, h)
        rr = rng.uniform(s * 0.03, s * 0.14)
        c = int(rng.integers(16, 36))
        draw.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=(c, c + 3, c + 8, 248))

    if kind == "moongate":
        cx, cy = w * 0.5, h * 0.51
        r = min(w, h) * 0.41
        # Decorative carved stone coping ring around moon gate
        draw.ellipse([cx - r - 28, cy - r - 28, cx + r + 28, cy + r + 28], fill=(42, 46, 52, 250))
        # Cut pure transparent circular opening
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0, 0))
        # Stepped stone sill threshold at bottom
        draw.rectangle([cx - r * 0.65, cy + r * 0.80, cx + r * 0.65, h], fill=(22, 25, 30, 252))
        draw.rectangle([cx - r * 0.65, cy + r * 0.80, cx + r * 0.65, cy + r * 0.80 + 16], fill=(64, 68, 76, 252))
    elif kind == "stone_arch":
        aw = w * 0.68
        ax0, ax1 = (w - aw) * 0.5, (w + aw) * 0.5
        arch_cy = h * 0.44
        r = aw * 0.5
        # Cut arch opening
        draw.rectangle([ax0, arch_cy, ax1, h], fill=(0, 0, 0, 0))
        draw.ellipse([ax0, arch_cy - r, ax1, arch_cy + r], fill=(0, 0, 0, 0))
        # Carved arch voussoir trim & column capitals
        draw.arc([ax0 - 26, arch_cy - r - 26, ax1 + 26, arch_cy + r + 26], 180, 360, fill=(58, 62, 68, 252), width=26)
        draw.rectangle([ax0 - 44, arch_cy - 18, ax0 + 6, arch_cy + 18], fill=(56, 60, 66, 252))
        draw.rectangle([ax1 - 6, arch_cy - 18, ax1 + 44, arch_cy + 18], fill=(56, 60, 66, 252))
    else:  # dramatic vertical ajar doorway crack POV
        x0, x1 = w * 0.30, w * 0.70
        draw.polygon([(x0, 0), (x1, 0), (x1 - w * 0.04, h), (x0 + w * 0.02, h)], fill=(0, 0, 0, 0))
        # Edge door jamb rim highlight
        draw.line([(x0, 0), (x0 + w * 0.02, h)], fill=(58, 46, 36, 245), width=18)
        draw.line([(x1, 0), (x1 - w * 0.04, h)], fill=(42, 34, 28, 245), width=22)

    return img.filter(ImageFilter.GaussianBlur(radius=2.0))
