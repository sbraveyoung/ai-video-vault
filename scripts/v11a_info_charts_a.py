#!/usr/bin/env python3
"""Renderers (Part A) for 22_infographic_and_data_videos: bars, curves, candlesticks, ring gauges, 5-axis radars."""

from __future__ import annotations

import math
from PIL import Image, ImageDraw

from v11_common import (
    bloom_rgba,
    clamp01,
    draw_text_centered,
    ease_in_out_cubic,
    ease_out_back,
    ease_out_cubic,
    ease_out_quint,
    envelope,
    get_font,
)


def _chart_box(w: int, h: int) -> tuple[int, int, int, int]:
    if w > h:
        return int(w * 0.13), int(h * 0.16), int(w * 0.87), int(h * 0.84)
    return int(w * 0.11), int(h * 0.24), int(w * 0.89), int(h * 0.76)


def _draw_axes(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, n_y: int, col: tuple[int, int, int], alpha: float) -> None:
    a_grid = int(48 * alpha)
    a_axis = int(200 * alpha)
    for k in range(n_y + 1):
        yy = y1 - (y1 - y0) * k / n_y
        draw.line([(x0, yy), (x1, yy)], fill=(*col, a_grid), width=2)
        draw.line([(x0 - 14, yy), (x0, yy)], fill=(*col, a_axis), width=3)
    draw.line([(x0, y0 - 12), (x0, y1)], fill=(*col, a_axis), width=4)
    draw.line([(x0, y1), (x1 + 12, y1)], fill=(*col, a_axis), width=4)


def render_rising_bars(w: int, h: int, t: float, dur: float, mode: str, pal: tuple) -> Image.Image:
    """mode: 'single' | 'gold' | 'grouped' | 'stacked'."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.35, dur - 0.50, dur)
    if env <= 0.005:
        return img
    x0, y0, x1, y1 = _chart_box(w, h)
    c1, c2, c3 = pal
    _draw_axes(draw, x0, y0, x1, y1, 5, (170, 210, 240), env)

    ch = y1 - y0
    cw = x1 - x0
    if mode in ("single", "gold"):
        vals = [0.22, 0.34, 0.45, 0.56, 0.68, 0.79, 0.93]
        n = len(vals)
        slot = cw / (n + 0.6)
        bw = slot * 0.58
        for i, v in enumerate(vals):
            p = ease_out_quint((t - 0.25 - i * 0.14) / 1.05) * env
            bh = ch * v * p
            bx0 = x0 + slot * (i + 0.55)
            bx1 = bx0 + bw
            by0 = y1 - bh
            # Bottom-to-top layered glow fill
            steps = 5
            if bh > 2:
                for s in range(steps):
                    f0, f1 = s / steps, (s + 1) / steps
                    rc = tuple(int(c1[k] * (1.0 - f1) + c2[k] * f1) for k in range(3))
                    sy0 = y1 - bh * f1
                    sy1 = y1 - bh * f0
                    if sy1 >= sy0:
                        draw.rectangle([bx0, sy0, bx1, sy1], fill=(*rc, int(235 * env)))
            # Glowing bright top cap + x-axis tick
            if bh > 6:
                draw.rectangle([bx0 - 2, by0 - 5, bx1 + 2, by0 + 4], fill=(*c3, int(255 * env)))
            cx = (bx0 + bx1) * 0.5
            draw.line([(cx, y1), (cx, y1 + 12)], fill=(190, 220, 245, int(190 * env)), width=3)
    elif mode == "grouped":
        vals_a = [0.32, 0.48, 0.58, 0.70, 0.84]
        vals_b = [0.42, 0.38, 0.68, 0.62, 0.94]
        n = len(vals_a)
        slot = cw / (n + 0.4)
        bw = slot * 0.31
        for i in range(n):
            pa = ease_out_cubic((t - 0.25 - i * 0.15) / 1.0) * env
            pb = ease_out_cubic((t - 0.38 - i * 0.15) / 1.0) * env
            gx = x0 + slot * (i + 0.35)
            ha = ch * vals_a[i] * pa
            hb = ch * vals_b[i] * pb
            if ha > 3:
                draw.rounded_rectangle([gx, y1 - ha, gx + bw, y1], radius=8, fill=(*c1, int(235 * env)))
            if hb > 3:
                draw.rounded_rectangle([gx + bw + 10, y1 - hb, gx + 2 * bw + 10, y1], radius=8, fill=(*c2, int(235 * env)))
            if ha > 8:
                draw.rectangle([gx, y1 - ha, gx + bw, y1 - ha + 6], fill=(235, 252, 255, int(255 * env)))
            if hb > 8:
                draw.rectangle([gx + bw + 10, y1 - hb, gx + 2 * bw + 10, y1 - hb + 6], fill=(255, 248, 220, int(255 * env)))
            cx = gx + bw + 5
            draw.line([(cx, y1), (cx, y1 + 12)], fill=(180, 210, 240, int(185 * env)), width=3)
    else:  # stacked
        tiers = [
            (0.18, 0.14, 0.12),
            (0.24, 0.19, 0.16),
            (0.28, 0.24, 0.20),
            (0.32, 0.28, 0.24),
            (0.35, 0.30, 0.28),
        ]
        n = len(tiers)
        slot = cw / (n + 0.5)
        bw = slot * 0.55
        cols = [c1, c2, c3]
        for i, segs in enumerate(tiers):
            bx = x0 + slot * (i + 0.48)
            acc = y1
            for j, sv in enumerate(segs):
                p = ease_out_cubic((t - 0.22 - i * 0.13 - j * 0.18) / 0.85) * env
                sh = ch * sv * p
                if sh > 6:
                    draw.rectangle([bx, acc - sh + 3, bx + bw, acc - 2], fill=(*cols[j], int(235 * env)))
                acc -= sh
            draw.line([(bx + bw * 0.5, y1), (bx + bw * 0.5, y1 + 12)], fill=(190, 220, 245, int(185 * env)), width=3)

    return bloom_rgba(img, radius=10.0, intensity=0.58)


def render_trend_curve(w: int, h: int, t: float, dur: float, mode: str, pal: tuple) -> Image.Image:
    """mode: 'bull' | 'dual' | 'candle'."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.30, dur - 0.50, dur)
    if env <= 0.005:
        return img
    x0, y0, x1, y1 = _chart_box(w, h)
    c1, c2, c3 = pal
    _draw_axes(draw, x0, y0, x1, y1, 5, (150, 200, 230), env)
    cw, ch = x1 - x0, y1 - y0

    if mode == "bull":
        prog = ease_in_out_cubic((t - 0.25) / (dur - 1.45))
        n_pts = 110
        xs, ys = [], []
        for k in range(n_pts):
            u = k / (n_pts - 1)
            # Bullish breakout curve: consolidation -> dip -> explosive rally
            val = 0.16 + 0.14 * u + 0.05 * math.sin(u * 14.0) + 0.62 * max(0.0, (u - 0.36) / 0.64) ** 1.75
            val = min(0.95, max(0.08, val))
            xs.append(x0 + cw * u)
            ys.append(y1 - ch * val)
        # Subtle breakout resistance dashed line
        ry = y1 - ch * 0.42
        for dx in range(int(x0), int(x1), 28):
            draw.line([(dx, ry), (min(dx + 14, x1), ry)], fill=(255, 220, 110, int(130 * env)), width=2)
        m = max(2, int(prog * (n_pts - 1)) + 1)
        pts = list(zip(xs[:m], ys[:m]))
        # Soft translucent area polygon beneath curve
        poly = pts + [(pts[-1][0], y1), (pts[0][0], y1)]
        draw.polygon(poly, fill=(*c1, int(48 * env)))
        # Thick neon trend ribbon + white-hot core
        draw.line(pts, fill=(*c1, int(245 * env)), width=10, joint="curve")
        draw.line(pts, fill=(*c3, int(255 * env)), width=4, joint="curve")
        # Leading glowing spark head + pulsing breakout ring
        hx, hy = pts[-1]
        pr = 16 + 10 * math.sin(t * 14.0)
        draw.ellipse([hx - pr, hy - pr, hx + pr, hy + pr], outline=(*c2, int(210 * env)), width=3)
        draw.ellipse([hx - 10, hy - 10, hx + 10, hy + 10], fill=(255, 255, 255, int(255 * env)))
    elif mode == "dual":
        prog = ease_in_out_cubic((t - 0.25) / (dur - 1.45))
        n_pts = 96
        m = max(2, int(prog * (n_pts - 1)) + 1)
        for idx, (col, phase, base_slope, amp) in enumerate([(c1, 0.0, 0.72, 0.11), (c2, 1.4, 0.46, 0.14)]):
            pts = []
            for k in range(m):
                u = k / (n_pts - 1)
                val = 0.14 + base_slope * (u ** 1.25) + amp * math.sin(u * 9.0 + phase)
                val = min(0.94, max(0.08, val))
                pts.append((x0 + cw * u, y1 - ch * val))
            draw.line(pts, fill=(*col, int(240 * env)), width=8, joint="curve")
            draw.line(pts, fill=(255, 255, 255, int(200 * env)), width=3, joint="curve")
            # Milestone node dots along curve
            for k in range(0, m, 18):
                nx, ny = pts[k]
                draw.ellipse([nx - 8, ny - 8, nx + 8, ny + 8], fill=(*col, int(255 * env)), outline=(255, 255, 255, int(240 * env)), width=2)
            hx, hy = pts[-1]
            draw.ellipse([hx - 12, hy - 12, hx + 12, hy + 12], fill=(255, 255, 255, int(255 * env)), outline=(*col, int(255 * env)), width=3)
    else:  # candlestick + moving average
        candles = [
            (0.20, 0.28, 0.16, 0.31), (0.28, 0.24, 0.20, 0.31), (0.24, 0.36, 0.22, 0.40),
            (0.36, 0.33, 0.29, 0.41), (0.33, 0.45, 0.30, 0.49), (0.45, 0.41, 0.38, 0.48),
            (0.41, 0.56, 0.39, 0.61), (0.56, 0.64, 0.52, 0.68), (0.64, 0.59, 0.54, 0.69),
            (0.59, 0.74, 0.57, 0.79), (0.74, 0.85, 0.70, 0.90), (0.85, 0.92, 0.81, 0.96),
        ]
        n = len(candles)
        slot = cw / (n + 0.6)
        bw = slot * 0.48
        ma_pts = []
        for i, (op, cl, lo, hi) in enumerate(candles):
            p = ease_out_back((t - 0.22 - i * 0.16) / 0.55, s=1.1)
            p = clamp01(p) * env
            if p <= 0.01:
                continue
            cx = x0 + slot * (i + 0.65)
            up = cl >= op
            col = c1 if up else c2
            ymid = y1 - ch * ((op + cl) * 0.5)
            yhi = ymid - (ymid - (y1 - ch * hi)) * p
            ylo = ymid + ((y1 - ch * lo) - ymid) * p
            yo = ymid + ((y1 - ch * op) - ymid) * p
            yc = ymid + ((y1 - ch * cl) - ymid) * p
            draw.line([(cx, yhi), (cx, ylo)], fill=(*col, int(230 * env)), width=4)
            top, bot = min(yo, yc), max(yo, yc)
            draw.rounded_rectangle([cx - bw * 0.5, top, cx + bw * 0.5, max(top + 6, bot)], radius=4, fill=(*col, int(245 * env)))
            ma_pts.append((cx, y1 - ch * (0.14 + 0.72 * ((i / (n - 1)) ** 1.15))))
        if len(ma_pts) >= 2:
            draw.line(ma_pts, fill=(*c3, int(235 * env)), width=5, joint="curve")

    return bloom_rgba(img, radius=11.0, intensity=0.66)


def _draw_ring_gauge_one(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    thick: int,
    pct: int,
    prog: float,
    env: float,
    col_main: tuple[int, int, int],
    col_hi: tuple[int, int, int],
    t: float,
) -> None:
    # Subtle outer segmented dial ticks
    n_ticks = 48
    r_t0 = radius + thick * 0.68
    r_t1 = r_t0 + 16
    for k in range(n_ticks):
        a = -math.pi * 0.5 + 2.0 * math.pi * k / n_ticks
        is_maj = (k % 4 == 0)
        tl = r_t1 + (8 if is_maj else 0)
        al = int((160 if is_maj else 75) * env)
        draw.line(
            [(cx + r_t0 * math.cos(a), cy + r_t0 * math.sin(a)), (cx + tl * math.cos(a), cy + tl * math.sin(a))],
            fill=(170, 210, 235, al),
            width=3 if is_maj else 2,
        )

    # Track ring
    box = [cx - radius, cy - radius, cx + radius, cy + radius]
    draw.arc(box, 0, 360, fill=(55, 78, 102, int(115 * env)), width=thick)

    # Sweeping illuminated percentage arc
    cur_pct = pct * prog
    sweep = 360.0 * (cur_pct / 100.0)
    if sweep > 0.5:
        draw.arc(box, -90.0, -90.0 + sweep, fill=(*col_main, int(245 * env)), width=thick)
        inner_box = [cx - radius + thick * 0.32, cy - radius + thick * 0.32, cx + radius - thick * 0.32, cy + radius - thick * 0.32]
        draw.arc(inner_box, -90.0, -90.0 + sweep, fill=(*col_hi, int(200 * env)), width=max(4, thick // 5))
        # Luminous leading cap orb
        end_a = math.radians(-90.0 + sweep)
        r_mid = radius - thick * 0.5
        ex, ey = cx + r_mid * math.cos(end_a), cy + r_mid * math.sin(end_a)
        cap_r = thick * 0.56
        draw.ellipse([ex - cap_r, ey - cap_r, ex + cap_r, ey + cap_r], fill=(255, 255, 255, int(255 * env)), outline=(*col_main, int(255 * env)), width=3)

    # Completion burst pulse for 100%
    if pct == 100 and prog > 0.96:
        pulse = (t * 2.2) % 1.0
        pr = radius + 24 + pulse * 70
        draw.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=(*col_hi, int(210 * (1.0 - pulse) * env)), width=5)

    # Crisp centered live percentage number
    f_num = get_font(int(radius * 0.44), "bold")
    draw_text_centered(draw, cx, cy, f"{int(round(cur_pct))}%", f_num, (245, 252, 255, int(255 * env)))


def render_ring_gauge(w: int, h: int, t: float, dur: float, pct: int, pal: tuple, triple: bool = False) -> Image.Image:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.30, dur - 0.50, dur)
    if env <= 0.005:
        return img
    c1, c2, c3 = pal
    if not triple:
        prog = ease_out_quint((t - 0.25) / (dur - 1.55))
        r = min(w, h) * 0.31
        _draw_ring_gauge_one(draw, w * 0.5, h * 0.5, r, int(r * 0.14), pct, prog, env, c1, c2, t)
    else:
        specs = [(38, c1, -0.30), (72, c2, 0.0), (94, c3, 0.30)]
        r = min(w, h) * 0.19
        for i, (p_val, col, dx_frac) in enumerate(specs):
            prog = ease_out_quint((t - 0.25 - i * 0.22) / (dur - 1.85))
            _draw_ring_gauge_one(draw, w * (0.5 + dx_frac), h * 0.5, r, int(r * 0.16), p_val, prog, env, col, (240, 252, 255), t)
    return bloom_rgba(img, radius=12.0, intensity=0.68)


def render_radar_5axis(w: int, h: int, t: float, dur: float, dual: bool, pal: tuple) -> Image.Image:
    """5-axis radar polygon chart (single glowing layer or dual overlay comparison)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.30, dur - 0.50, dur)
    if env <= 0.005:
        return img
    cx, cy = w * 0.5, h * 0.5
    rad = min(w, h) * 0.36
    c1, c2, c3 = pal
    angles = [-math.pi * 0.5 + 2.0 * math.pi * k / 5.0 for k in range(5)]

    # 5 concentric pentagon web rings + radial axes
    for lv in range(1, 6):
        rr = rad * (lv / 5.0)
        pts = [(cx + rr * math.cos(a), cy + rr * math.sin(a)) for a in angles]
        draw.polygon(pts, outline=(130, 185, 225, int((150 if lv == 5 else 68) * env)), width=3 if lv == 5 else 2)
    for a in angles:
        ax, ay = cx + rad * math.cos(a), cy + rad * math.sin(a)
        draw.line([(cx, cy), (ax, ay)], fill=(150, 200, 235, int(115 * env)), width=2)
        draw.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], fill=(220, 242, 255, int(220 * env)))

    # Data polygon(s) with smooth breathing after pop-in
    layers = [([0.88, 0.72, 0.94, 0.64, 0.82], c1, 0.30)]
    if dual:
        layers.append(([0.62, 0.92, 0.68, 0.88, 0.58], c2, 0.75))

    for vals, col, delay in layers:
        p = ease_out_back((t - delay) / 1.15, s=1.2)
        p = max(0.0, min(1.06, p)) * env
        wobble = 1.0 + 0.025 * math.sin(t * 3.8 + delay * 3.0)
        poly = []
        for a, v in zip(angles, vals):
            rr = rad * v * p * wobble
            poly.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        draw.polygon(poly, fill=(*col, int(72 * env)))
        draw.line(poly + [poly[0]], fill=(*col, int(250 * env)), width=6, joint="curve")
        draw.line(poly + [poly[0]], fill=(255, 255, 255, int(210 * env)), width=2, joint="curve")
        for px, py in poly:
            draw.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(255, 255, 255, int(255 * env)), outline=(*col, int(255 * env)), width=4)

    return bloom_rgba(img, radius=11.0, intensity=0.65)
