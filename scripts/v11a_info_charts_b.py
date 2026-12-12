#!/usr/bin/env python3
"""Renderers (Part B) for 22_infographic_and_data_videos: timelines, networks, lat/lon radars, VS bars, countdowns, pie/donut, spectrums."""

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


def render_timeline(w: int, h: int, t: float, dur: float, mode: str, pal: tuple) -> Image.Image:
    """mode: 'horiz' | 'vert' | 'branch'."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.30, dur - 0.45, dur)
    if env <= 0.005:
        return img
    c1, c2, c3 = pal
    prog = ease_in_out_cubic((t - 0.25) / (dur - 1.35))

    if mode == "horiz":
        x0, x1 = w * 0.10, w * 0.90
        cy = h * 0.50
        draw.line([(x0, cy), (x1, cy)], fill=(65, 95, 130, int(115 * env)), width=8)
        cur_x = x0 + (x1 - x0) * prog
        draw.line([(x0, cy), (cur_x, cy)], fill=(*c1, int(245 * env)), width=8)
        draw.line([(x0, cy), (cur_x, cy)], fill=(255, 255, 255, int(210 * env)), width=3)
        for i in range(5):
            u = i / 4.0
            nx = x0 + (x1 - x0) * u
            np_pop = clamp01(ease_out_back((prog - u * 0.86) / 0.16, s=1.4)) * env
            if np_pop <= 0.01:
                continue
            r = 24 * np_pop
            draw.ellipse([nx - r, cy - r, nx + r, cy + r], fill=(*c2, int(245 * env)), outline=(255, 255, 255, int(245 * env)), width=4)
            # Alternating clean milestone card stalks (unlabeled blank framing bars)
            sgn = -1 if i % 2 == 0 else 1
            sy = cy + sgn * (125 * np_pop)
            draw.line([(nx, cy + sgn * r), (nx, sy)], fill=(*c1, int(210 * env)), width=3)
            bw, bh = 110 * np_pop, 46 * np_pop
            draw.rounded_rectangle([nx - bw, sy - bh * (1 if sgn < 0 else 0), nx + bw, sy + bh * (0 if sgn < 0 else 1)], radius=10, fill=(18, 30, 48, int(170 * env)), outline=(*c3, int(235 * env)), width=3)
            f_num = get_font(int(max(12, 26 * np_pop)), "bold")
            draw_text_centered(draw, nx, sy + sgn * bh * 0.5, f"0{i + 1}", f_num, (245, 252, 255, int(250 * env)))
    elif mode == "vert":
        cx = w * 0.50
        y0, y1 = h * 0.14, h * 0.86
        draw.line([(cx, y0), (cx, y1)], fill=(65, 95, 130, int(115 * env)), width=8)
        cur_y = y0 + (y1 - y0) * prog
        draw.line([(cx, y0), (cx, cur_y)], fill=(*c1, int(245 * env)), width=8)
        draw.line([(cx, y0), (cx, cur_y)], fill=(255, 255, 255, int(210 * env)), width=3)
        for i in range(5):
            u = i / 4.0
            ny = y0 + (y1 - y0) * u
            np_pop = clamp01(ease_out_back((prog - u * 0.85) / 0.16, s=1.35)) * env
            if np_pop <= 0.01:
                continue
            r = 26 * np_pop
            draw.ellipse([cx - r, ny - r, cx + r, ny + r], fill=(*c2, int(245 * env)), outline=(255, 255, 255, int(245 * env)), width=4)
            sgn = -1 if i % 2 == 0 else 1
            sx = cx + sgn * (110 * np_pop)
            draw.line([(cx + sgn * r, ny), (sx, ny)], fill=(*c1, int(215 * env)), width=3)
            bw, bh = 250 * np_pop, 44 * np_pop
            bx0 = sx - bw if sgn < 0 else sx
            bx1 = sx if sgn < 0 else sx + bw
            draw.rounded_rectangle([bx0, ny - bh, bx1, ny + bh], radius=12, fill=(18, 30, 48, int(175 * env)), outline=(*c3, int(235 * env)), width=3)
            f_num = get_font(int(max(12, 32 * np_pop)), "bold")
            draw_text_centered(draw, (bx0 + bx1) * 0.5, ny, f"0{i + 1}", f_num, (245, 252, 255, int(250 * env)))
    else:  # branching dual timeline track
        x0, xm, x1 = w * 0.10, w * 0.42, w * 0.90
        cy = h * 0.50
        y_top, y_bot = h * 0.28, h * 0.72
        p1 = clamp01(prog / 0.42)
        p2 = clamp01((prog - 0.38) / 0.62)
        draw.line([(x0, cy), (x0 + (xm - x0) * p1, cy)], fill=(*c1, int(245 * env)), width=9)
        if p2 > 0.01:
            for y_tgt, col in [(y_top, c2), (y_bot, c3)]:
                pts = []
                n_s = 36
                m_s = max(2, int(p2 * (n_s - 1)) + 1)
                for k in range(m_s):
                    u = k / (n_s - 1)
                    xx = xm + (x1 - xm) * u
                    yy = cy + (y_tgt - cy) * ease_in_out_cubic(min(1.0, u * 2.1))
                    pts.append((xx, yy))
                draw.line(pts, fill=(*col, int(245 * env)), width=8, joint="curve")
                draw.line(pts, fill=(255, 255, 255, int(200 * env)), width=3, joint="curve")
                ex, ey = pts[-1]
                draw.ellipse([ex - 15, ey - 15, ex + 15, ey + 15], fill=(255, 255, 255, int(255 * env)), outline=(*col, int(255 * env)), width=4)
        for nx, ny, col, gate in [(x0, cy, c1, 0.02), (xm, cy, c1, 0.38), (x1, y_top, c2, 0.95), (x1, y_bot, c3, 0.95)]:
            sp = clamp01(ease_out_back((prog - gate) / 0.14)) * env
            if sp > 0.02:
                r = 22 * sp
                draw.ellipse([nx - r, ny - r, nx + r, ny + r], fill=(*col, int(250 * env)), outline=(255, 255, 255, int(245 * env)), width=4)

    return bloom_rgba(img, radius=11.0, intensity=0.65)


def render_node_network(w: int, h: int, t: float, dur: float, hub: bool, pal: tuple) -> Image.Image:
    """Animated node-network constellation graph with moving data signal packets."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.35, dur - 0.50, dur)
    if env <= 0.005:
        return img
    c1, c2, c3 = pal
    cx, cy = w * 0.5, h * 0.5
    sx, sy = w * 0.37, h * 0.35

    nodes = []
    if not hub:
        # 14 deterministic drifting constellation nodes
        for k in range(14):
            a = 2.0 * math.pi * k / 14.0 + (0.25 if k % 2 else 0.0)
            rr = 0.38 + 0.54 * ((k * 7 % 11) / 10.0)
            nx = cx + sx * rr * math.cos(a) + 26.0 * math.sin(t * 1.4 + k * 1.7)
            ny = cy + sy * rr * math.sin(a) + 22.0 * math.cos(t * 1.2 + k * 2.1)
            nodes.append((nx, ny, 14 if k % 3 == 0 else 10))
        edges = []
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                d = math.hypot((nodes[i][0] - nodes[j][0]) / sx, (nodes[i][1] - nodes[j][1]) / sy)
                if d < 0.78:
                    edges.append((i, j))
    else:
        nodes.append((cx, cy, 34))
        for ring_i, (cnt, r_fac) in enumerate([(6, 0.48), (10, 0.88)]):
            for k in range(cnt):
                a = 2.0 * math.pi * k / cnt + t * (0.25 if ring_i == 0 else -0.15)
                nodes.append((cx + sx * r_fac * math.cos(a), cy + sy * r_fac * math.sin(a), 16 if ring_i == 0 else 11))
        edges = [(0, i) for i in range(1, 7)] + [(1 + (i % 6), 7 + i) for i in range(10)] + [(1 + i, 1 + (i + 1) % 6) for i in range(6)]

    # Draw edges + travelling glowing packets
    for idx, (i, j) in enumerate(edges):
        p_edge = ease_out_cubic((t - 0.15 - (idx % 8) * 0.09) / 0.85) * env
        if p_edge <= 0.01:
            continue
        x0, y0, _ = nodes[i]
        x1, y1, _ = nodes[j]
        ex = x0 + (x1 - x0) * p_edge
        ey = y0 + (y1 - y0) * p_edge
        draw.line([(x0, y0), (ex, ey)], fill=(*c1, int(115 * env)), width=3)
        # Luminous pulse packet sliding along edge
        u = (t * 0.75 + idx * 0.19) % 1.0
        if p_edge > 0.9:
            px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(*c3, int(240 * env)))

    # Draw nodes with concentric beacon rings
    for idx, (nx, ny, nr) in enumerate(nodes):
        sp = clamp01(ease_out_back((t - 0.12 - (idx % 7) * 0.08) / 0.55)) * env
        if sp <= 0.01:
            continue
        r = nr * sp
        col = c2 if idx == 0 and hub else (c1 if idx % 2 == 0 else c3)
        pulse = (t * 1.4 + idx * 0.27) % 1.0
        pr = r + 6 + pulse * 22
        draw.ellipse([nx - pr, ny - pr, nx + pr, ny + pr], outline=(*col, int(130 * (1.0 - pulse) * env)), width=2)
        draw.ellipse([nx - r, ny - r, nx + r, ny + r], fill=(*col, int(245 * env)), outline=(255, 255, 255, int(240 * env)), width=3)

    return bloom_rgba(img, radius=10.0, intensity=0.68)


def render_latlon_radar(w: int, h: int, t: float, dur: float, polar: bool, pal: tuple) -> Image.Image:
    """Global 3D lat/lon wire-globe OR polar concentric radar grid sweep with blips."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.30, dur - 0.45, dur)
    if env <= 0.005:
        return img
    c1, c2, c3 = pal
    cx, cy = w * 0.5, h * 0.5
    rad = min(w, h) * 0.39

    if not polar:
        # Rotating orthographic latitude/longitude wireframe globe
        rot = t * 0.72
        tilt = 0.28
        ct, st = math.cos(tilt), math.sin(tilt)
        # Outer rim
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=(*c1, int(225 * env)), width=4)
        # Latitude parallels
        for lat_deg in (-60, -30, 0, 30, 60):
            lat = math.radians(lat_deg)
            cl, sl = math.cos(lat), math.sin(lat)
            pts = []
            for k in range(65):
                lon = 2.0 * math.pi * k / 64.0
                x = cl * math.sin(lon)
                y = sl
                z = cl * math.cos(lon)
                y2 = y * ct - z * st
                z2 = y * st + z * ct
                if z2 >= -0.05:
                    pts.append((cx + x * rad, cy - y2 * rad))
                else:
                    if len(pts) >= 2:
                        draw.line(pts, fill=(*c1, int(110 * env)), width=2)
                    pts = []
            if len(pts) >= 2:
                draw.line(pts, fill=(*c1, int(110 * env)), width=2)
        # Rotating meridians
        for m_i in range(12):
            lon = rot + math.pi * m_i / 6.0
            pts = []
            for k in range(49):
                lat = -math.pi * 0.5 + math.pi * k / 48.0
                x = math.cos(lat) * math.sin(lon)
                y = math.sin(lat)
                z = math.cos(lat) * math.cos(lon)
                y2 = y * ct - z * st
                z2 = y * st + z * ct
                if z2 >= -0.04:
                    pts.append((cx + x * rad, cy - y2 * rad))
                else:
                    if len(pts) >= 2:
                        draw.line(pts, fill=(*c1, int(125 * env)), width=2)
                    pts = []
            if len(pts) >= 2:
                draw.line(pts, fill=(*c1, int(125 * env)), width=2)
        # Rotating radar sweep wedge over globe
        sw = (t * 145.0) % 360.0
        for s in range(16):
            a0 = sw - s * 3.5
            al = int((1.0 - s / 16.0) * 95 * env)
            draw.pieslice([cx - rad, cy - rad, cx + rad, cy + rad], a0 - 4.0, a0, fill=(*c2, al))
        sa = math.radians(sw)
        draw.line([(cx, cy), (cx + rad * math.cos(sa), cy + rad * math.sin(sa))], fill=(255, 255, 255, int(245 * env)), width=4)
    else:
        # Polar concentric radar grid
        for k in range(1, 6):
            rr = rad * (k / 5.0)
            draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(*c1, int((220 if k == 5 else 110) * env)), width=4 if k == 5 else 2)
        for k in range(12):
            a = math.pi * k / 6.0
            draw.line([(cx - rad * math.cos(a), cy - rad * math.sin(a)), (cx + rad * math.cos(a), cy + rad * math.sin(a))], fill=(*c1, int(85 * env)), width=2)
        sw = (t * 165.0) % 360.0
        for s in range(18):
            a0 = sw - s * 3.2
            al = int((1.0 - s / 18.0) * 115 * env)
            draw.pieslice([cx - rad, cy - rad, cx + rad, cy + rad], a0 - 3.6, a0, fill=(*c2, al))
        sa = math.radians(sw)
        draw.line([(cx, cy), (cx + rad * math.cos(sa), cy + rad * math.sin(sa))], fill=(255, 255, 255, int(250 * env)), width=5)

    # Radar target ping blips
    blips = [(0.42, 0.55), (-0.52, -0.28), (0.28, -0.62), (-0.32, 0.58), (0.64, -0.15)]
    for i, (bx, by) in enumerate(blips):
        px, py = cx + bx * rad, cy + by * rad
        pulse = (t * 1.6 + i * 0.23) % 1.0
        pr = 10 + pulse * 36
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], outline=(*c3, int(230 * (1.0 - pulse) * env)), width=3)
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(*c3, int(255 * env)))

    return bloom_rgba(img, radius=10.0, intensity=0.65)


def render_vs_bars(w: int, h: int, t: float, dur: float, multi: bool, pal: tuple) -> Image.Image:
    """Comparison VS dual-bar meters."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.28, dur - 0.45, dur)
    if env <= 0.005:
        return img
    c1, c2, c3 = pal
    cx, cy = w * 0.5, h * 0.5

    if not multi:
        prog = ease_out_quint((t - 0.25) / 1.45) * env
        half_span = w * 0.39
        bh = 74
        # Background track
        draw.rounded_rectangle([cx - half_span, cy - bh, cx + half_span, cy + bh], radius=20, fill=(24, 34, 52, int(145 * env)), outline=(120, 160, 200, int(130 * env)), width=3)
        lw = half_span * 0.84 * prog
        rw = half_span * 0.68 * prog
        if lw > 16:
            draw.rounded_rectangle([cx - lw, cy - bh + 10, cx - 12, cy + bh - 10], radius=14, fill=(*c1, int(240 * env)))
        if rw > 16:
            draw.rounded_rectangle([cx + 12, cy - bh + 10, cx + rw, cy + bh - 10], radius=14, fill=(*c2, int(240 * env)))
        # Center VS badge medallion
        br = 68 * clamp01(ease_out_back((t - 0.15) / 0.55)) * env
        draw.ellipse([cx - br, cy - br, cx + br, cy + br], fill=(16, 20, 32, int(245 * env)), outline=(*c3, int(255 * env)), width=6)
        draw_text_centered(draw, cx, cy, "VS", get_font(int(max(16, br * 0.86)), "bold"), (255, 250, 235, int(255 * env)))
    else:
        rows = [(0.86, 0.62), (0.58, 0.90), (0.78, 0.72), (0.94, 0.66)]
        half_span = w * 0.41
        for i, (lv, rv) in enumerate(rows):
            ry = h * (0.28 + i * 0.15)
            p = ease_out_quint((t - 0.22 - i * 0.18) / 1.15) * env
            bh = 34
            draw.rounded_rectangle([cx - half_span, ry - bh, cx + half_span, ry + bh], radius=14, fill=(22, 32, 50, int(140 * env)), outline=(110, 145, 185, int(115 * env)), width=2)
            lw, rw = half_span * lv * p, half_span * rv * p
            if lw > 12:
                draw.rounded_rectangle([cx - lw, ry - bh + 6, cx - 8, ry + bh - 6], radius=10, fill=(*c1, int(240 * env)))
            if rw > 12:
                draw.rounded_rectangle([cx + 8, ry - bh + 6, cx + rw, ry + bh - 6], radius=10, fill=(*c2, int(240 * env)))
            draw.line([(cx, ry - bh - 8), (cx, ry + bh + 8)], fill=(255, 255, 255, int(220 * env)), width=4)
        draw_text_centered(draw, cx, h * 0.16, "VS", get_font(86, "bold"), (*c3, int(250 * env)))

    return bloom_rgba(img, radius=11.0, intensity=0.65)


def render_countdown(w: int, h: int, t: float, dur: float, count_max: int, pal: tuple) -> Image.Image:
    """Digital countdown timers: 3s (4s total), 5s (5s total), or 10-step rapid (5s total, 0.5s/beat)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.12, dur - 0.25, dur)
    if env <= 0.005:
        return img
    c1, c2, c3 = pal
    cx, cy = w * 0.5, h * 0.5
    rad = min(w, h) * 0.34

    step_dur = 0.5 if count_max == 10 else 1.0
    step_idx = int(t // step_dur)
    frac = (t % step_dur) / step_dur
    num_val = max(0, count_max - step_idx)

    # Outer concentric precision dial
    for k in range(60):
        a = -math.pi * 0.5 + 2.0 * math.pi * k / 60.0
        r0 = rad + 26
        r1 = r0 + (22 if k % 5 == 0 else 11)
        draw.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], fill=(*c1, int((200 if k % 5 == 0 else 95) * env)), width=3 if k % 5 == 0 else 2)

    # Sweeping countdown ring
    box = [cx - rad, cy - rad, cx + rad, cy + rad]
    draw.arc(box, 0, 360, fill=(45, 70, 95, int(120 * env)), width=22)
    sweep = 360.0 * (1.0 - frac) if num_val > 0 else 360.0
    draw.arc(box, -90.0, -90.0 + sweep, fill=(*c1, int(250 * env)), width=22)
    # Expanding beat shockwave ring
    pr = rad * (0.95 + 0.35 * ease_out_cubic(frac))
    draw.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=(*c2, int(210 * (1.0 - frac) * env)), width=5)

    # Crisp numeric readout with pop scale
    pop = 1.0 + 0.18 * (1.0 - ease_out_cubic(min(1.0, frac * 3.0)))
    label = f"{num_val:02d}" if count_max >= 5 else f"{num_val}"
    f_big = get_font(int(rad * 0.78 * pop), "bold")
    draw_text_centered(draw, cx, cy, label, f_big, (248, 253, 255, int(255 * env)))

    return bloom_rgba(img, radius=12.0, intensity=0.70)


def render_pie_donut(w: int, h: int, t: float, dur: float, donut: bool, pal: tuple) -> Image.Image:
    """Animated multi-segment pie or donut chart with radial unfolding."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.30, dur - 0.50, dur)
    if env <= 0.005:
        return img
    cx, cy = w * 0.5, h * 0.5
    rad = min(w, h) * 0.34
    prog = ease_out_quint((t - 0.25) / (dur - 1.45))
    slices = [(0.34, pal[0]), (0.26, pal[1]), (0.22, pal[2]), (0.18, (230, 110, 240))]
    cur_a = -90.0
    tot_sweep = 360.0 * prog

    for idx, (frac, col) in enumerate(slices):
        span = 360.0 * frac
        avail = max(0.0, min(span, tot_sweep - (cur_a + 90.0)))
        if avail > 0.6:
            mid = math.radians(cur_a + avail * 0.5)
            off = (16.0 if (not donut and idx == 0) else 6.0) * prog
            ox, oy = cx + off * math.cos(mid), cy + off * math.sin(mid)
            if donut:
                draw.arc([ox - rad, oy - rad, ox + rad, oy + rad], cur_a + 1.5, cur_a + avail - 1.5, fill=(*col, int(245 * env)), width=int(rad * 0.34))
            else:
                draw.pieslice([ox - rad, oy - rad, ox + rad, oy + rad], cur_a + 1.0, cur_a + avail - 1.0, fill=(*col, int(240 * env)), outline=(255, 255, 255, int(180 * env)), width=3)
            # Subtle radial leader callout tick
            if prog > 0.72:
                lp = clamp01((prog - 0.72) / 0.28)
                r_s = rad + 18
                r_e = rad + 62 * lp
                draw.line([(cx + r_s * math.cos(mid), cy + r_s * math.sin(mid)), (cx + r_e * math.cos(mid), cy + r_e * math.sin(mid))], fill=(*col, int(215 * env)), width=3)
                draw.ellipse([cx + r_e * math.cos(mid) - 6, cy + r_e * math.sin(mid) - 6, cx + r_e * math.cos(mid) + 6, cy + r_e * math.sin(mid) + 6], fill=(255, 255, 255, int(245 * env)))
        cur_a += span

    if donut:
        ir = rad * 0.56
        draw.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], outline=(160, 215, 245, int(110 * env)), width=3)
    return bloom_rgba(img, radius=11.0, intensity=0.62)


def render_equalizer(w: int, h: int, t: float, dur: float, mode: str, pal: tuple) -> Image.Image:
    """Real-time equalizer spectrum bars: 'classic' | 'circular' | 'mirror'."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.25, dur - 0.35, dur)
    if env <= 0.005:
        return img
    c1, c2, c3 = pal

    def band_val(k: int, n: int, tt: float) -> float:
        u = k / max(n - 1, 1)
        envelope_shape = 0.45 + 0.55 * math.sin(math.pi * (0.12 + 0.76 * u))
        beat = 0.5 + 0.5 * math.sin(2.0 * math.pi * (tt * 2.0) - u * 4.5)
        w1 = 0.5 + 0.5 * math.sin(tt * (7.5 + (k % 5) * 1.6) + k * 1.37)
        w2 = 0.5 + 0.5 * math.cos(tt * (11.2 + (k % 3) * 2.1) - k * 2.11)
        return clamp01((0.18 + 0.42 * beat + 0.28 * w1 + 0.18 * w2) * envelope_shape)

    if mode == "classic":
        n = 32
        x0, x1 = w * 0.10, w * 0.90
        y1 = h * 0.80
        max_h = h * 0.56
        slot = (x1 - x0) / n
        bw = slot * 0.66
        for k in range(n):
            v = band_val(k, n, t) * env
            v_pk = max(v, band_val(k, n, max(0.0, t - 0.14)) * 0.96 * env)
            bx = x0 + k * slot + (slot - bw) * 0.5
            bh = max_h * v
            u = k / (n - 1)
            col = tuple(int(c1[c] * (1.0 - u) + c2[c] * u) for c in range(3))
            # Segmented LED equalizer blocks
            seg_h = 16
            n_segs = max(1, int(bh // seg_h))
            for s in range(n_segs):
                sy1 = y1 - s * seg_h
                sy0 = sy1 - (seg_h - 4)
                draw.rounded_rectangle([bx, sy0, bx + bw, sy1], radius=3, fill=(*col, int(240 * env)))
            # Floating peak-hold cap
            py = y1 - max_h * v_pk - 10
            draw.rectangle([bx, py - 6, bx + bw, py], fill=(*c3, int(255 * env)))
    elif mode == "circular":
        cx, cy = w * 0.5, h * 0.5
        r_in = min(w, h) * 0.21
        max_len = min(w, h) * 0.21
        n = 48
        draw.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=(*c1, int(190 * env)), width=4)
        for k in range(n):
            a = 2.0 * math.pi * k / n - math.pi * 0.5
            v = band_val(k % 24, 24, t) * env
            r_out = r_in + 12 + max_len * v
            u = (k % 24) / 23.0
            col = tuple(int(c1[c] * (1.0 - u) + c2[c] * u) for c in range(3))
            draw.line([(cx + (r_in + 10) * math.cos(a), cy + (r_in + 10) * math.sin(a)), (cx + r_out * math.cos(a), cy + r_out * math.sin(a))], fill=(*col, int(245 * env)), width=9)
            draw.ellipse([cx + r_out * math.cos(a) - 5, cy + r_out * math.sin(a) - 5, cx + r_out * math.cos(a) + 5, cy + r_out * math.sin(a) + 5], fill=(*c3, int(250 * env)))
    else:  # mirror symmetric center-out
        n = 28
        x0, x1 = w * 0.08, w * 0.92
        cy = h * 0.50
        max_half = h * 0.32
        slot = (x1 - x0) / n
        bw = slot * 0.62
        draw.line([(x0, cy), (x1, cy)], fill=(*c3, int(150 * env)), width=3)
        for k in range(n):
            idx_sym = min(k, n - 1 - k)
            v = band_val(idx_sym, n // 2, t) * env
            bx = x0 + k * slot + (slot - bw) * 0.5
            hh = max_half * v
            u = abs(k - (n - 1) * 0.5) / ((n - 1) * 0.5)
            col = tuple(int(c1[c] * (1.0 - u) + c2[c] * u) for c in range(3))
            if hh > 2:
                draw.rounded_rectangle([bx, cy - hh, bx + bw, cy + hh], radius=int(bw * 0.45), fill=(*col, int(240 * env)))
            draw.ellipse([bx, cy - hh - 10, bx + bw, cy - hh - 10 + bw], fill=(*c3, int(245 * env)))
            draw.ellipse([bx, cy + hh + 10 - bw, bx + bw, cy + hh + 10], fill=(*c3, int(245 * env)))

    return bloom_rgba(img, radius=10.0, intensity=0.66)
