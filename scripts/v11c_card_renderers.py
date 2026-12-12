#!/usr/bin/env python3
"""Broadcast kinetic visual renderers for 24_callout_and_kinetic_cards (ZERO body parts, ZERO faces, ZERO animals)."""

from __future__ import annotations

import math
from PIL import Image, ImageDraw

from v11_common import (
    bloom_rgba,
    clamp01,
    draw_heart_poly,
    draw_star_poly,
    draw_text_centered,
    ease_in_cubic,
    ease_in_out_cubic,
    ease_out_back,
    ease_out_cubic,
    ease_out_quint,
    envelope,
    get_font,
)


def render_step_badge(w: int, h: int, t: float, dur: float, num: int, style_i: int, pal: tuple) -> Image.Image:
    """Animated pop-in numbered step badge ('01'..'10') with geometric frame & kinetic ring."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env_in = ease_out_back(t / 0.55, s=1.55)
    env_out = 1.0 - ease_in_cubic((t - (dur - 0.45)) / 0.45) if t > dur - 0.45 else 1.0
    sc = max(0.0, env_in * env_out)
    al = clamp01(min(t / 0.16, env_out))
    if sc <= 0.02 or al <= 0.01:
        return img

    c1, c2, c3 = pal
    cx, cy = w * 0.5, h * 0.5
    r = min(w, h) * 0.21 * sc

    # Expanding shockwave ring on entry
    if t < 0.85:
        rp = clamp01((t - 0.08) / 0.65)
        rr = min(w, h) * (0.18 + 0.16 * ease_out_cubic(rp))
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(*c2, int(210 * (1.0 - rp) * al)), width=5)

    # Rotating decorative arc brackets
    rot = t * 90.0
    rb = r * 1.24
    if rb > 8:
        draw.arc([cx - rb, cy - rb, cx + rb, cy + rb], rot, rot + 75, fill=(*c2, int(235 * al)), width=6)
        draw.arc([cx - rb, cy - rb, cx + rb, cy + rb], rot + 180, rot + 255, fill=(*c1, int(235 * al)), width=6)

    # Badge body shape varies cleanly by style_i (0=circle, 1=rounded square, 2=hexagon, 3=diamond pill)
    shape = style_i % 4
    if shape == 0:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(14, 22, 36, int(225 * al)), outline=(*c1, int(250 * al)), width=10)
        if r > 22:
            draw.ellipse([cx - r + 16, cy - r + 16, cx + r - 16, cy + r - 16], outline=(*c3, int(145 * al)), width=3)
    elif shape == 1:
        draw.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], radius=int(r * 0.28), fill=(16, 22, 34, int(230 * al)), outline=(*c1, int(250 * al)), width=10)
        draw.rounded_rectangle([cx - r * 0.84, cy - r * 0.84, cx + r * 0.84, cy + r * 0.84], radius=int(r * 0.20), outline=(*c2, int(155 * al)), width=3)
    elif shape == 2:
        pts = [(cx + r * 1.08 * math.cos(math.pi / 6 + math.pi * k / 3), cy + r * 1.08 * math.sin(math.pi / 6 + math.pi * k / 3)) for k in range(6)]
        draw.polygon(pts, fill=(14, 22, 36, int(230 * al)))
        draw.line(pts + [pts[0]], fill=(*c1, int(250 * al)), width=10, joint="curve")
    else:
        pts = [(cx, cy - r * 1.15), (cx + r * 1.15, cy), (cx, cy + r * 1.15), (cx - r * 1.15, cy)]
        draw.polygon(pts, fill=(16, 20, 32, int(230 * al)))
        draw.line(pts + [pts[0]], fill=(*c1, int(250 * al)), width=10, joint="curve")

    f_num = get_font(max(18, int(r * 0.92)), "bold")
    draw_text_centered(draw, cx, cy, f"{num:02d}", f_num, (248, 252, 255, int(255 * al)))
    return bloom_rgba(img, radius=10.0, intensity=0.62)


def render_chapter_opener(w: int, h: int, t: float, dur: float, part_num: int, pal: tuple) -> Image.Image:
    """Cinematic chapter opener ('PART 01'..'PART 05') with light-sweep bars & geometric accents."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.35, dur - 0.55, dur)
    if env <= 0.005:
        return img
    c1, c2, c3 = pal
    cx, cy = w * 0.5, h * 0.5
    p_bar = ease_out_quint((t - 0.10) / 0.75) * env
    p_txt = ease_out_back((t - 0.25) / 0.65, s=1.2)
    p_txt = clamp01(p_txt) * env

    # Expanding horizontal top & bottom rule lines with diamond center nodes
    span = w * (0.36 if w > h else 0.42) * p_bar
    y_gap = 128 if w > h else 142
    for sy in (-1, 1):
        yy = cy + sy * y_gap
        draw.line([(cx - span, yy), (cx + span, yy)], fill=(*c1, int(240 * env)), width=5)
        draw.line([(cx - span * 0.6, yy), (cx + span * 0.6, yy)], fill=(255, 255, 255, int(215 * env)), width=2)
        dr = 11 * p_bar
        draw.polygon([(cx, yy - dr), (cx + dr, yy), (cx, yy + dr), (cx - dr, yy)], fill=(*c2, int(250 * env)))

    # Translucent dark sleek backdrop ribbon behind text
    bw, bh = span * 1.05, y_gap - 24
    if bw > 10 and bh > 10:
        draw.rounded_rectangle([cx - bw, cy - bh, cx + bw, cy + bh], radius=18, fill=(10, 16, 28, int(175 * env)), outline=(*c1, int(130 * env)), width=3)

    # Diagonal moving light sheen across card
    sheen_u = clamp01((t - 0.45) / 0.95)
    if 0.0 < sheen_u < 1.0:
        sx = cx - bw + (2 * bw) * sheen_u
        draw.line([(sx - 35, cy + bh), (sx + 35, cy - bh)], fill=(255, 255, 255, int(125 * math.sin(math.pi * sheen_u) * env)), width=22)

    # Crisp 'PART 0X' typography
    f_big = get_font(max(24, int((136 if w > h else 124) * (0.75 + 0.25 * p_txt))), "bold")
    draw_text_centered(draw, cx, cy, f"PART 0{part_num}", f_big, (248, 252, 255, int(255 * env)))
    # Side vertical accent ticks
    if span > 40:
        for sx in (-1, 1):
            vx = cx + sx * (bw + 24)
            draw.line([(vx, cy - 44 * p_bar), (vx, cy + 44 * p_bar)], fill=(*c3, int(225 * env)), width=6)

    return bloom_rgba(img, radius=11.0, intensity=0.66)


def render_callout_pointer(w: int, h: int, t: float, dur: float, mode: str, pal: tuple) -> Image.Image:
    """mode: 'pointer_cyan' | 'pin_gold' | 'map_pin' | 'spotlight' | 'dual_vert'."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.25, dur - 0.45, dur)
    if env <= 0.005:
        return img
    c1, c2, c3 = pal

    def draw_one_pointer(ax: float, ay: float, kx: float, ky: float, ex: float, t_off: float = 0.0) -> None:
        p1 = ease_out_cubic((t - 0.12 - t_off) / 0.35) * env
        p2 = ease_out_cubic((t - 0.38 - t_off) / 0.38) * env
        p3 = ease_out_quint((t - 0.64 - t_off) / 0.45) * env
        # Target anchor beacon rings
        if p1 > 0.02:
            pulse = (t * 2.0 + t_off) % 1.0
            pr = 22 + pulse * 44
            draw.ellipse([ax - pr, ay - pr, ax + pr, ay + pr], outline=(*c1, int(200 * (1.0 - pulse) * p1)), width=3)
            draw.ellipse([ax - 16 * p1, ay - 16 * p1, ax + 16 * p1, ay + 16 * p1], outline=(*c2, int(250 * p1)), width=4)
            draw.ellipse([ax - 7 * p1, ay - 7 * p1, ax + 7 * p1, ay + 7 * p1], fill=(255, 255, 255, int(255 * p1)))
        # Diagonal leader leg
        if p2 > 0.02:
            lx, ly = ax + (kx - ax) * p2, ay + (ky - ay) * p2
            draw.line([(ax, ay), (lx, ly)], fill=(*c1, int(245 * env)), width=5)
        # Horizontal shelf + blank translucent callout frame
        if p3 > 0.02:
            hx = kx + (ex - kx) * p3
            draw.line([(kx, ky), (hx, ky)], fill=(*c1, int(245 * env)), width=5)
            x0, x1 = min(kx, hx), max(kx, hx)
            if x1 - x0 > 18:
                draw.rounded_rectangle([x0, ky - 86, x1, ky - 10], radius=12, fill=(14, 24, 38, int(185 * env)), outline=(*c2, int(235 * env)), width=3)
                if x1 - x0 > 56:
                    draw.rounded_rectangle([x0 + 22, ky - 66, x0 + 22 + (x1 - x0 - 44) * 0.72, ky - 50], radius=6, fill=(*c3, int(220 * env)))
                    draw.rounded_rectangle([x0 + 22, ky - 38, x0 + 22 + (x1 - x0 - 44) * 0.45, ky - 26], radius=5, fill=(175, 205, 230, int(155 * env)))

    if mode == "pointer_cyan":
        draw_one_pointer(w * 0.34, h * 0.62, w * 0.48, h * 0.42, w * 0.78)
    elif mode == "pin_gold":
        draw_one_pointer(w * 0.28, h * 0.58, w * 0.42, h * 0.44, w * 0.88)
    elif mode == "dual_vert":
        draw_one_pointer(w * 0.24, h * 0.42, w * 0.38, h * 0.32, w * 0.88, 0.0)
        draw_one_pointer(w * 0.76, h * 0.66, w * 0.62, h * 0.58, w * 0.12, 0.42)
    elif mode == "map_pin":
        cx, cy = w * 0.5, h * 0.54
        p = clamp01(ease_out_back((t - 0.12) / 0.55, s=1.6)) * env
        # Concentric ground ripple ellipses
        for k in range(3):
            u = (t * 1.15 + k * 0.33) % 1.0
            rx, ry = (45 + 150 * u) * env, (18 + 58 * u) * env
            if rx > 2 and ry > 2:
                draw.ellipse([cx - rx, cy + 70 - ry, cx + rx, cy + 70 + ry], outline=(*c1, int(210 * (1.0 - u) * env)), width=4)
        # Dropping glossy teardrop map pin
        drop_y = cy - 95 * (1.0 - p) + 12 * math.sin(t * 4.5) * env
        pr = 78 * p
        if pr > 8:
            tip = (cx, drop_y + pr * 1.95)
            draw.polygon([(cx - pr * 0.84, drop_y + pr * 0.38), (cx + pr * 0.84, drop_y + pr * 0.38), tip], fill=(*c1, int(245 * env)))
            draw.ellipse([cx - pr, drop_y - pr, cx + pr, drop_y + pr], fill=(*c1, int(250 * env)), outline=(255, 255, 255, int(235 * env)), width=5)
            ir = pr * 0.44
            draw.ellipse([cx - ir, drop_y - ir, cx + ir, drop_y + ir], fill=(14, 22, 34, int(245 * env)), outline=(*c3, int(235 * env)), width=4)
    else:  # spotlight ring + pointer line
        ax, ay = w * 0.36, h * 0.54
        rad = min(w, h) * 0.17 * ease_out_cubic(t / 0.45) * env
        if rad > 10:
            rot = t * 110.0
            draw.ellipse([ax - rad, ay - rad, ax + rad, ay + rad], outline=(*c1, int(235 * env)), width=6)
            draw.arc([ax - rad - 18, ay - rad - 18, ax + rad + 18, ay + rad + 18], rot, rot + 115, fill=(*c2, int(240 * env)), width=5)
            draw.arc([ax - rad - 18, ay - rad - 18, ax + rad + 18, ay + rad + 18], rot + 180, rot + 295, fill=(*c3, int(220 * env)), width=5)
        draw_one_pointer(ax + rad * 0.78, ay - rad * 0.62, w * 0.56, h * 0.34, w * 0.85, 0.18)

    return bloom_rgba(img, radius=10.0, intensity=0.62)


def render_news_banner(w: int, h: int, t: float, dur: float, mode: str, pal: tuple) -> Image.Image:
    """Breaking-news / finance / alert empty banner strips ready for custom text."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    p_in = ease_out_quint(t / 0.55)
    p_out = 1.0 - ease_in_cubic((t - (dur - 0.48)) / 0.48) if t > dur - 0.48 else 1.0
    p = clamp01(p_in * p_out)
    if p <= 0.01:
        return img
    c1, c2, c3 = pal

    if w > h:
        y_top = h * 0.74
        bh = 136
        x0 = w * 0.06
        full_w = w * 0.88
    else:
        y_top = h * 0.16 if mode == "alert" else h * 0.72
        bh = 152
        x0 = w * 0.05
        full_w = w * 0.90

    cw = full_w * p
    if cw < 24:
        return img

    # Main broadcast banner strip + angled left accent tag block (100% blank for user titles!)
    tag_w = min(cw * 0.24, 210)
    draw.rounded_rectangle([x0, y_top, x0 + cw, y_top + bh], radius=14, fill=(14, 18, 28, int(230 * p)), outline=(*c1, int(235 * p)), width=4)
    # Left glowing slanted alert pill
    draw.polygon([(x0, y_top), (x0 + tag_w, y_top), (x0 + tag_w - 28, y_top + bh), (x0, y_top + bh)], fill=(*c1, int(248 * p)))
    # Animated pulsing chevron arrows inside accent tag
    for k in range(3):
        cx_a = x0 + 38 + k * 36 + int((t * 45) % 24) - 12
        if cx_a + 18 < x0 + tag_w - 24:
            cy_a = y_top + bh * 0.5
            al = int((160 + 95 * math.sin(t * 8.0 - k * 1.1)) * p)
            draw.line([(cx_a, cy_a - 22), (cx_a + 18, cy_a), (cx_a, cy_a + 22)], fill=(255, 255, 255, al), width=6)

    # Bottom ticker glow rail + traveling light highlight
    draw.rectangle([x0, y_top + bh - 10, x0 + cw, y_top + bh], fill=(*c2, int(245 * p)))
    scan_x = x0 + (cw * ((t * 0.55) % 1.0))
    sx0, sx1 = max(x0, scan_x - 80), min(x0 + cw, scan_x + 80)
    if sx1 > sx0 + 4:
        draw.rectangle([sx0, y_top + bh - 10, sx1, y_top + bh], fill=(255, 255, 255, int(235 * p)))

    # Secondary sub-strip for finance mode
    if mode == "finance" and cw * 0.78 > 40:
        sy = y_top + bh + 12
        draw.rounded_rectangle([x0 + 28, sy, x0 + cw * 0.78, sy + 44], radius=8, fill=(22, 34, 56, int(215 * p)), outline=(*c3, int(200 * p)), width=2)

    return bloom_rgba(img, radius=9.0, intensity=0.55)


def render_star_rating(w: int, h: int, t: float, dur: float, n_lit: float, pal: tuple) -> Image.Image:
    """5-star rating sequential pop-in & golden illumination fill animation."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.25, dur - 0.45, dur)
    if env <= 0.005:
        return img
    c1, c2, c3 = pal
    cx, cy = w * 0.5, h * 0.5
    gap = 185 if w > h else 164
    r_out = 72 if w > h else 64
    r_in = r_out * 0.43

    # Subtle sleek pill dock behind stars
    pw = gap * 2.55
    draw.rounded_rectangle([cx - pw, cy - r_out * 1.55, cx + pw, cy + r_out * 1.55], radius=48, fill=(14, 18, 28, int(175 * env)), outline=(*c1, int(130 * env)), width=3)

    for i in range(5):
        sx = cx + (i - 2) * gap
        # Unlit base outline star
        draw_star_poly(draw, sx, cy, r_out, r_in, fill=(42, 48, 62, int(190 * env)), outline=(120, 130, 150, int(180 * env)), width=3)
        lit_amt = clamp01(n_lit - i)
        if lit_amt <= 0.01:
            continue
        t_start = 0.28 + i * 0.36
        p = ease_out_back((t - t_start) / 0.42, s=1.8)
        if t < t_start:
            continue
        sc = max(0.05, min(1.22, p)) * env
        if lit_amt >= 0.99:
            draw_star_poly(draw, sx, cy, r_out * sc, r_in * sc, fill=(*c1, int(250 * env)), outline=(*c3, int(255 * env)), width=3)
        else:
            # Half-star clean left-half fill mask
            tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            td = ImageDraw.Draw(tmp)
            draw_star_poly(td, sx, cy, r_out * sc, r_in * sc, fill=(*c1, int(250 * env)), outline=(*c3, int(255 * env)), width=3)
            td.rectangle([sx, cy - r_out * 1.3, sx + r_out * 1.4, cy + r_out * 1.3], fill=(0, 0, 0, 0))
            img = Image.alpha_composite(img, tmp)
            draw = ImageDraw.Draw(img)
        # Sparkle burst rays right as star lights up
        sp = (t - t_start) / 0.55
        if 0.0 < sp < 1.0:
            for k in range(8):
                a = 2.0 * math.pi * k / 8.0
                r0 = r_out * (0.95 + 0.35 * sp)
                r1 = r_out * (1.25 + 0.60 * sp)
                al = int(245 * (1.0 - sp) * env)
                draw.line([(sx + r0 * math.cos(a), cy + r0 * math.sin(a)), (sx + r1 * math.cos(a), cy + r1 * math.sin(a))], fill=(*c2, al), width=4)

    return bloom_rgba(img, radius=11.0, intensity=0.68)


def render_icon_micro_badge(w: int, h: int, t: float, dur: float, mode: str, pal: tuple) -> Image.Image:
    """Icon-only (ZERO text, ZERO body parts/hands/faces!) interaction micro-badges."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    env = envelope(t, 0.25, dur - 0.45, dur)
    if env <= 0.005:
        return img
    c1, c2, c3 = pal
    cx, cy = w * 0.5, h * 0.5

    def sparkle_burst(ix: float, iy: float, t0: float, col: tuple[int, int, int], r_base: float) -> None:
        sp = (t - t0) / 0.58
        if 0.0 < sp < 1.0:
            rr = r_base * (1.05 + 0.95 * ease_out_cubic(sp))
            draw.ellipse([ix - rr, iy - rr, ix + rr, iy + rr], outline=(*col, int(210 * (1.0 - sp) * env)), width=4)
            for k in range(8):
                a = math.pi * k / 4.0
                p0 = r_base * (1.1 + 0.5 * sp)
                p1 = r_base * (1.45 + 0.8 * sp)
                draw.line([(ix + p0 * math.cos(a), iy + p0 * math.sin(a)), (ix + p1 * math.cos(a), iy + p1 * math.sin(a))], fill=(*col, int(245 * (1.0 - sp) * env)), width=5)

    if mode == "heart_star_bookmark":
        # 3 glossy pill icon medallions: Heart + Five-Point Star + Bookmark Ribbon (ZERO text, ZERO hands!)
        items = [(-255, (255, 62, 118), 0.25), (0, (255, 200, 52), 0.72), (255, (48, 205, 255), 1.18)]
        draw.rounded_rectangle([cx - 390, cy - 130, cx + 390, cy + 130], radius=65, fill=(14, 18, 30, int(195 * env)), outline=(165, 195, 230, int(125 * env)), width=3)
        for idx, (dx, col, t0) in enumerate(items):
            ix = cx + dx
            sc = max(0.05, ease_out_back((t - t0) / 0.45, s=1.75)) if t >= t0 else 0.0
            r = 88 * (0.9 + 0.1 * sc)
            draw.ellipse([ix - r, cy - r, ix + r, cy + r], fill=(24, 30, 46, int(230 * env)), outline=(*col, int((250 if sc > 0 else 95) * env)), width=5)
            if sc > 0.05:
                s_i = 54 * sc
                if idx == 0:
                    draw_heart_poly(draw, ix, cy + 4, s_i, fill=(*col, int(250 * env)), outline=(255, 225, 235, int(240 * env)))
                elif idx == 1:
                    draw_star_poly(draw, ix, cy, s_i * 1.08, s_i * 0.46, fill=(*col, int(250 * env)), outline=(255, 250, 225, int(240 * env)), width=3)
                else:
                    # Clean bookmark ribbon silhouette
                    bw, bh = s_i * 0.68, s_i * 0.92
                    pts = [(ix - bw, cy - bh), (ix + bw, cy - bh), (ix + bw, cy + bh), (ix, cy + bh * 0.42), (ix - bw, cy + bh)]
                    draw.polygon(pts, fill=(*col, int(250 * env)), outline=(235, 252, 255, int(240 * env)))
                sparkle_burst(ix, cy, t0, col, 86)
    elif mode == "bell_sparkle":
        # Animated ringing golden bell icon + radiating sound wave arcs + crimson dot (ZERO text!)
        sc = clamp01(ease_out_back((t - 0.15) / 0.48, s=1.5)) * env
        r_d = 155 * sc
        if r_d > 10:
            draw.ellipse([cx - r_d, cy - r_d, cx + r_d, cy + r_d], fill=(16, 20, 32, int(225 * env)), outline=(*c1, int(245 * env)), width=7)
            wob = 16.0 * math.sin(t * 22.0) * math.exp(-max(0.0, t - 0.45) * 1.3)
            # Bell dome, flared skirt, and clapper ball
            bx = cx + wob * 0.35
            draw.chord([bx - 64 * sc, cy - 82 * sc, bx + 64 * sc, cy + 48 * sc], 180, 360, fill=(*c1, int(250 * env)))
            draw.polygon([(bx - 64 * sc, cy - 17 * sc), (bx + 64 * sc, cy - 17 * sc), (bx + 84 * sc, cy + 48 * sc), (bx - 84 * sc, cy + 48 * sc)], fill=(*c1, int(250 * env)))
            draw.ellipse([bx - 22 * sc + wob, cy + 42 * sc, bx + 22 * sc + wob, cy + 84 * sc], fill=(*c3, int(255 * env)))
            # Notification dot upper-right
            draw.ellipse([cx + 42 * sc, cy - 96 * sc, cx + 88 * sc, cy - 50 * sc], fill=(255, 62, 82, int(255 * env)), outline=(255, 255, 255, int(240 * env)), width=4)
            # Radiating ring wave arcs left & right
            for k in range(2):
                u = (t * 2.2 + k * 0.45) % 1.0
                rr = (175 + u * 95) * sc
                al = int(225 * (1.0 - u) * env)
                draw.arc([cx - rr, cy - rr, cx + rr, cy + rr], -38, 38, fill=(*c2, al), width=6)
                draw.arc([cx - rr, cy - rr, cx + rr, cy + rr], 142, 218, fill=(*c2, al), width=6)
    else:  # checkmark + curved share arrow + faceted diamond gem (ZERO text, ZERO hands!)
        items = [(-255, (42, 232, 142), 0.25), (0, (55, 195, 255), 0.72), (255, (210, 95, 255), 1.18)]
        draw.rounded_rectangle([cx - 390, cy - 130, cx + 390, cy + 130], radius=65, fill=(14, 18, 30, int(195 * env)), outline=(165, 195, 230, int(125 * env)), width=3)
        for idx, (dx, col, t0) in enumerate(items):
            ix = cx + dx
            sc = max(0.05, ease_out_back((t - t0) / 0.45, s=1.7)) if t >= t0 else 0.0
            r = 88
            draw.ellipse([ix - r, cy - r, ix + r, cy + r], fill=(24, 30, 46, int(230 * env)), outline=(*col, int((250 if sc > 0 else 95) * env)), width=5)
            if sc > 0.05:
                s_i = 52 * sc
                if idx == 0:
                    # Crisp checkmark polyline
                    draw.line([(ix - s_i * 0.65, cy + s_i * 0.05), (ix - s_i * 0.15, cy + s_i * 0.55), (ix + s_i * 0.72, cy - s_i * 0.52)], fill=(*col, int(255 * env)), width=14, joint="curve")
                elif idx == 1:
                    # Curved forward share arrow
                    draw.arc([ix - s_i * 0.85, cy - s_i * 0.25, ix + s_i * 0.65, cy + s_i * 1.15], 195, 290, fill=(*col, int(250 * env)), width=12)
                    draw.polygon([(ix + s_i * 0.82, cy - s_i * 0.12), (ix + s_i * 0.18, cy - s_i * 0.62), (ix + s_i * 0.24, cy + s_i * 0.36)], fill=(*col, int(250 * env)))
                else:
                    # Faceted diamond gem
                    pts = [(ix - s_i * 0.55, cy - s_i * 0.58), (ix + s_i * 0.55, cy - s_i * 0.58), (ix + s_i * 0.92, cy - s_i * 0.08), (ix, cy + s_i * 0.86), (ix - s_i * 0.92, cy - s_i * 0.08)]
                    draw.polygon(pts, fill=(*col, int(245 * env)), outline=(250, 240, 255, int(240 * env)))
                    draw.line([(ix - s_i * 0.92, cy - s_i * 0.08), (ix + s_i * 0.92, cy - s_i * 0.08)], fill=(255, 255, 255, int(215 * env)), width=3)
                sparkle_burst(ix, cy, t0, col, 86)

    return bloom_rgba(img, radius=10.0, intensity=0.65)
