#!/usr/bin/env python3
"""Procedural PBR material & architectural studio backdrop renderers for category 19_."""

from __future__ import annotations

import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter


def fbm2d(h: int, w: int, octaves: list[tuple[int, float]], seed: int) -> np.ndarray:
    """Fast multi-octave bilinear upsampled value noise in [0, 1]."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    w_sum = 0.0
    for grid, weight in octaves:
        gh = max(2, int(grid * h / max(h, w)))
        gw = max(2, int(grid * w / max(h, w)))
        n = rng.random((gh, gw)).astype(np.float32)
        up = np.asarray(Image.fromarray(n).resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32)
        acc += up * weight
        w_sum += weight
    out = acc / max(w_sum, 1e-6)
    mn, mx = float(out.min()), float(out.max())
    return (out - mn) / max(mx - mn, 1e-6)


def shade_bump(albedo: np.ndarray, height: np.ndarray, lx: float = -0.45, ly: float = -0.45,
               lz: float = 0.77, bump: float = 2.0, spec_pow: float = 24.0, spec_amp: float = 0.14) -> np.ndarray:
    """Lambertian + Blinn-Phong specular shading from scalar height field."""
    gy, gx = np.gradient(height)
    nx, ny = -gx * bump, -gy * bump
    nz = np.ones_like(nx)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-6)
    nx, ny, nz = nx * inv, ny * inv, nz * inv
    l_norm = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / l_norm, ly / l_norm, lz / l_norm
    diff = np.clip(nx * lx + ny * ly + nz * lz, 0.0, 1.0)
    hx, hy, hz = lx, ly, lz + 1.0
    hn = math.sqrt(hx * hx + hy * hy + hz * hz)
    spec = np.power(np.clip((nx * hx + ny * hy + nz * hz) / hn, 0.0, 1.0), spec_pow) * spec_amp
    return np.clip(albedo * (0.42 + 0.68 * diff[..., None]) + spec[..., None], 0.0, 1.0)


def studio_vignette(arr: np.ndarray, strength: float = 0.28, cx: float = 0.5, cy: float = 0.48) -> np.ndarray:
    h, w, _ = arr.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r2 = ((xx / w - cx) * 1.35) ** 2 + ((yy / h - cy) * 1.35) ** 2
    v = np.clip(1.0 - r2 * strength, 0.45, 1.08)
    return np.clip(arr * v[..., None], 0.0, 1.0)


def add_grain(arr: np.ndarray, seed: int, amp: float = 0.008) -> np.ndarray:
    rng = np.random.default_rng(seed)
    g = rng.normal(0.0, amp, size=arr.shape[:2]).astype(np.float32)
    return np.clip(arr + g[..., None], 0.0, 1.0)


def make_grid(w: int, h: int) -> tuple[np.ndarray, np.ndarray]:
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)
    x = np.linspace(0.0, 1.0, w, dtype=np.float32)
    xx, yy = np.meshgrid(x, y)
    return xx, yy


def render_flatlay_wood(w: int, h: int, tone: str, seed: int) -> np.ndarray:
    xx, yy = make_grid(w, h)
    warp = fbm2d(h, w, [(6, 0.6), (18, 0.3), (48, 0.1)], seed)
    fine = fbm2d(h, w, [(40, 0.5), (160, 0.5)], seed + 1)
    # Horizontal planks with realistic cathedral wood rings
    planks = 5 if w > h else 6
    p_idx = np.floor(yy * planks)
    p_off = (np.sin(p_idx * 12.7 + seed) * 0.5 + 0.5) * 4.0
    rings = np.sin(((yy * planks + warp * 1.35 + p_off) * 14.0 + xx * 1.8) * math.pi)
    grain = 0.5 + 0.38 * rings + 0.12 * (fine - 0.5)
    seam = np.abs((yy * planks) - np.round(yy * planks))
    seam_m = np.clip(seam / 0.008, 0.0, 1.0)
    if tone == "walnut":
        c0 = np.array([0.16, 0.095, 0.062], dtype=np.float32)
        c1 = np.array([0.36, 0.225, 0.140], dtype=np.float32)
    else:  # oak butcher block
        c0 = np.array([0.52, 0.37, 0.23], dtype=np.float32)
        c1 = np.array([0.78, 0.61, 0.42], dtype=np.float32)
    albedo = c0 + (c1 - c0) * np.clip(grain, 0, 1)[..., None]
    albedo *= (0.45 + 0.55 * seam_m[..., None])
    out = shade_bump(albedo, grain * 0.6 + fine * 0.4, lx=-0.55, ly=-0.35, bump=3.0, spec_pow=32, spec_amp=0.12)
    # Soft studio window key light pool
    key = np.exp(-(((xx - 0.32) / 0.58) ** 2 + ((yy - 0.35) / 0.62) ** 2)) * 0.22
    out = np.clip(out * (0.90 + key[..., None]), 0, 1)
    return add_grain(studio_vignette(out, 0.26), seed + 9)


def render_marble(w: int, h: int, seed: int) -> np.ndarray:
    xx, yy = make_grid(w, h)
    n1 = fbm2d(h, w, [(5, 0.5), (14, 0.3), (36, 0.15), (90, 0.05)], seed)
    n2 = fbm2d(h, w, [(9, 0.55), (28, 0.3), (75, 0.15)], seed + 3)
    vein = np.abs(np.sin((xx * 2.8 + yy * 1.9 + n1 * 2.6) * math.pi))
    vein = np.power(1.0 - vein, 7.5)
    gold_vein = np.power(1.0 - np.abs(np.sin((xx * 1.7 - yy * 2.4 + n2 * 3.1) * math.pi)), 14.0)
    base = np.array([0.93, 0.935, 0.945], dtype=np.float32)[None, None, :] - n2[..., None] * 0.055
    base = base * (1.0 - vein[..., None] * 0.26) + np.array([0.55, 0.57, 0.61], dtype=np.float32) * (vein[..., None] * 0.26)
    base = base * (1.0 - gold_vein[..., None] * 0.35) + np.array([0.82, 0.70, 0.44], dtype=np.float32) * (gold_vein[..., None] * 0.35)
    # Softbox sheen band across diagonal
    sheen = np.exp(-(((xx * 0.7 + yy * 0.7 - 0.62) / 0.22) ** 2)) * 0.10
    out = shade_bump(base, n2 * 0.2 - vein * 0.08, bump=0.9, spec_pow=48, spec_amp=0.16) + sheen[..., None]
    return add_grain(studio_vignette(np.clip(out, 0, 1), 0.18), seed + 5, 0.005)


def render_tech_desk_mat(w: int, h: int, seed: int) -> np.ndarray:
    xx, yy = make_grid(w, h)
    px = np.arange(w, dtype=np.float32)[None, :]
    py = np.arange(h, dtype=np.float32)[:, None]
    weave = (np.sin(px * 0.75) * np.sin(py * 0.75)) * 0.5 + 0.5
    micro = fbm2d(h, w, [(24, 0.4), (96, 0.6)], seed)
    albedo = np.zeros((h, w, 3), dtype=np.float32)
    albedo[..., 0] = 0.075 + weave * 0.02 + micro * 0.025
    albedo[..., 1] = 0.085 + weave * 0.022 + micro * 0.028
    albedo[..., 2] = 0.105 + weave * 0.025 + micro * 0.032
    out = shade_bump(albedo, weave * 0.35 + micro * 0.65, lx=0.2, ly=-0.6, bump=2.2, spec_pow=28, spec_amp=0.12)
    # Recessed desk-mat stitched border + glowing cyan rim light along top & left edge
    margin_x, margin_y = 0.045, 0.065
    border = (np.abs(xx - margin_x) < 0.002) | (np.abs(xx - (1 - margin_x)) < 0.002) | (np.abs(yy - margin_y) < 0.003) | (np.abs(yy - (1 - margin_y)) < 0.003)
    out = np.where(border[..., None], out * 0.65 + 0.06, out)
    rim_top = np.exp(-((yy / 0.16) ** 2)) * 0.35
    rim_edge = np.exp(-(((xx - 0.5) / 0.42) ** 2)) * np.exp(-((yy / 0.045) ** 2)) * 0.65
    rim_bot = np.exp(-(((1.0 - yy) / 0.14) ** 2)) * 0.18
    out += (rim_top + rim_edge)[..., None] * np.array([0.04, 0.85, 1.0], dtype=np.float32)
    out += rim_bot[..., None] * np.array([0.55, 0.16, 0.95], dtype=np.float32)
    return add_grain(np.clip(out, 0, 1), seed + 7)


def render_woven_surface(w: int, h: int, kind: str, seed: int) -> np.ndarray:
    xx, yy = make_grid(w, h)
    px = np.arange(w, dtype=np.float32)[None, :]
    py = np.arange(h, dtype=np.float32)[:, None]
    n = fbm2d(h, w, [(12, 0.5), (48, 0.5)], seed)
    if kind == "bamboo":
        slat = np.sin(py * 0.16) * 0.5 + 0.5
        cord = np.exp(-(((np.mod(px, 160.0) - 80.0) / 5.5) ** 2))
        height = slat * 0.75 + cord * 0.35 + n * 0.15
        c0 = np.array([0.50, 0.39, 0.21], dtype=np.float32)
        c1 = np.array([0.79, 0.68, 0.44], dtype=np.float32)
        albedo = c0 + (c1 - c0) * np.clip(slat * 0.7 + n * 0.3, 0, 1)[..., None]
        albedo = albedo * (1.0 - cord[..., None] * 0.35) + np.array([0.36, 0.27, 0.15], dtype=np.float32) * (cord[..., None] * 0.35)
        out = shade_bump(albedo, height, lx=-0.5, ly=-0.5, bump=3.6, spec_pow=22, spec_amp=0.10)
        # Gentle diagonal sunlit botanical shadow dappling
        dapple = fbm2d(h, w, [(4, 0.7), (9, 0.3)], seed + 19)
        sun = np.clip((dapple - 0.38) * 1.9, 0.0, 1.0)
        out = out * (0.76 + 0.34 * sun[..., None]) + sun[..., None] * np.array([0.07, 0.05, 0.01], dtype=np.float32)
    else:  # sunlit beige linen
        warp = np.sin(px * 0.68 + n * 1.8) * 0.5 + 0.5
        weft = np.sin(py * 0.68 - n * 1.8) * 0.5 + 0.5
        height = (warp + weft) * 0.45 + n * 0.25
        albedo = np.array([0.84, 0.79, 0.71], dtype=np.float32) + (height[..., None] - 0.5) * 0.09
        out = shade_bump(albedo, height, lx=-0.6, ly=-0.3, bump=2.8, spec_pow=12, spec_amp=0.05)
        beam = np.clip(np.sin((xx * 2.2 + yy * 1.4) * math.pi) * 0.5 + 0.5, 0, 1)
        out = out * (0.84 + 0.22 * gaussian_filter(beam, sigma=24.0)[..., None])
    return add_grain(studio_vignette(np.clip(out, 0, 1), 0.22), seed + 11)


def render_concrete_or_slate(w: int, h: int, kind: str, seed: int) -> np.ndarray:
    xx, yy = make_grid(w, h)
    n1 = fbm2d(h, w, [(5, 0.45), (16, 0.3), (48, 0.15), (140, 0.10)], seed)
    n2 = fbm2d(h, w, [(22, 0.5), (90, 0.5)], seed + 4)
    if kind == "concrete":
        base = np.array([0.52, 0.53, 0.54], dtype=np.float32) + (n1[..., None] - 0.5) * 0.16
        out = shade_bump(base, n1 * 0.6 + n2 * 0.4, lx=-0.4, ly=-0.5, bump=2.6, spec_pow=18, spec_amp=0.08)
    elif kind == "slate":
        base = np.array([0.14, 0.15, 0.165], dtype=np.float32) + (n1[..., None] - 0.5) * 0.09
        out = shade_bump(base, n1 * 0.5 + n2 * 0.5, lx=0.55, ly=-0.4, bump=3.5, spec_pow=36, spec_amp=0.14)
        # Warm coffee-bar side rim light
        rim = np.exp(-(((1.0 - xx) / 0.34) ** 2)) * 0.20
        out += rim[..., None] * np.array([1.0, 0.72, 0.42], dtype=np.float32)
    elif kind == "velvet":
        aniso = fbm2d(h, w, [(4, 0.55), (14, 0.35), (60, 0.10)], seed)
        c0 = np.array([0.025, 0.14, 0.10], dtype=np.float32)
        c1 = np.array([0.075, 0.32, 0.23], dtype=np.float32)
        base = c0 + (c1 - c0) * aniso[..., None]
        sheen = np.exp(-(((xx - 0.45) / 0.42) ** 2 + ((yy - 0.38) / 0.45) ** 2)) * 0.24
        out = shade_bump(base, aniso * 0.4 + n2 * 0.15, bump=1.4, spec_pow=10, spec_amp=0.12) + sheen[..., None] * np.array([0.16, 0.48, 0.36], dtype=np.float32)
    elif kind == "titanium":
        # Brushed champagne metal streaks
        rng = np.random.default_rng(seed)
        row_noise = rng.normal(0.0, 1.0, size=(h, max(4, w // 32))).astype(np.float32)
        streaks = np.asarray(Image.fromarray(row_noise).resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
        streaks = (streaks - streaks.min()) / max(streaks.max() - streaks.min(), 1e-6)
        band = np.exp(-(((xx * 0.8 + yy * 0.45 - 0.62) / 0.22) ** 2))
        base = np.array([0.62, 0.56, 0.49], dtype=np.float32) + (streaks[..., None] - 0.5) * 0.10
        out = base * (0.78 + 0.42 * band[..., None]) + (band ** 2)[..., None] * np.array([0.22, 0.20, 0.16], dtype=np.float32)
    elif kind == "terrazzo":
        base = np.full((h, w, 3), [0.91, 0.89, 0.85], dtype=np.float32) + (n2[..., None] - 0.5) * 0.04
        img = Image.fromarray(np.clip(base * 255, 0, 255).astype(np.uint8), "RGB")
        draw = ImageDraw.Draw(img)
        rng = np.random.default_rng(seed)
        chips = [(194, 134, 96), (128, 146, 132), (82, 86, 92), (218, 186, 136), (168, 158, 146)]
        for _ in range(420):
            cx, cy = float(rng.uniform(0, w)), float(rng.uniform(0, h))
            r = float(rng.uniform(6, 28))
            nv = int(rng.integers(4, 8))
            ang = np.sort(rng.uniform(0, 2 * math.pi, nv))
            rad = r * rng.uniform(0.55, 1.15, nv)
            pts = [(cx + math.cos(a) * rr, cy + math.sin(a) * rr) for a, rr in zip(ang, rad)]
            draw.polygon(pts, fill=chips[int(rng.integers(0, len(chips)))])
        out = np.asarray(img.filter(ImageFilter.GaussianBlur(radius=0.5)), dtype=np.float32) / 255.0
        out = shade_bump(out, n2 * 0.25, bump=1.0, spec_pow=36, spec_amp=0.08)
    else:  # frosted acrylic lightbox
        r2 = ((xx - 0.5) * 1.45) ** 2 + ((yy - 0.5) * 1.45) ** 2
        glow = np.exp(-r2 * 1.15)
        base = np.stack([0.78 + 0.20 * glow, 0.82 + 0.16 * glow, 0.88 + 0.11 * glow], axis=-1)
        out = base + (n2[..., None] - 0.5) * 0.018
    return add_grain(studio_vignette(np.clip(out, 0, 1), 0.24), seed + 13, 0.006)


def render_studio_backdrop(w: int, h: int, style: str, seed: int) -> np.ndarray:
    xx, yy = make_grid(w, h)
    n = fbm2d(h, w, [(6, 0.5), (20, 0.35), (64, 0.15)], seed)

    if style == "newsroom_glass":
        # Curved dark-glass architectural newsroom + reflective floor + glowing cyan/amber ribs
        floor_y = 0.74
        wall = np.stack([0.03 + 0.04 * (1 - yy), 0.06 + 0.08 * (1 - yy), 0.13 + 0.14 * (1 - yy)], axis=-1)
        # Curved glass panel verticals + soft horizontal data lines
        curve = np.sin(xx * math.pi)
        v_ribs = np.exp(-((np.abs(np.sin(xx * 8.0 * math.pi)) / 0.06) ** 2)) * (0.35 + 0.65 * curve)
        h_band = np.exp(-(((yy - 0.38 - 0.04 * (1 - curve)) / 0.012) ** 2))
        h_band2 = np.exp(-(((yy - 0.56 - 0.03 * (1 - curve)) / 0.008) ** 2))
        wall += v_ribs[..., None] * np.array([0.06, 0.30, 0.52], dtype=np.float32) * np.clip(1.0 - yy / floor_y, 0, 1)[..., None]
        wall += h_band[..., None] * np.array([0.12, 0.72, 1.0], dtype=np.float32) * 0.95
        wall += h_band2[..., None] * np.array([1.0, 0.62, 0.18], dtype=np.float32) * 0.75
        # Soft bokeh studio ceiling spotlights
        spot = np.exp(-(((xx - 0.25) / 0.18) ** 2 + ((yy - 0.10) / 0.12) ** 2)) + np.exp(-(((xx - 0.75) / 0.18) ** 2 + ((yy - 0.10) / 0.12) ** 2))
        wall += spot[..., None] * np.array([0.16, 0.38, 0.62], dtype=np.float32) * 0.6
        # Glossy studio floor reflection
        is_floor = yy >= floor_y
        refl_y = np.clip((2 * floor_y - yy) * h, 0, h - 1).astype(np.int32)
        refl = wall[refl_y[:, 0], :, :] * 0.42 + np.array([0.015, 0.025, 0.045], dtype=np.float32)
        out = np.where(is_floor[..., None], refl, wall)
        return add_grain(studio_vignette(np.clip(out, 0, 1), 0.28), seed)

    if style == "concrete_podcast":
        # Board-formed architectural concrete wall + recessed 3000K linear LED coves
        base = np.array([0.28, 0.285, 0.295], dtype=np.float32) + (n[..., None] - 0.5) * 0.10
        seam_y = np.exp(-((np.abs(np.sin(yy * 5.0 * math.pi)) / 0.022) ** 2))
        seam_x = np.exp(-((np.abs(np.sin(xx * 4.0 * math.pi)) / 0.015) ** 2))
        base *= (1.0 - np.maximum(seam_y, seam_x)[..., None] * 0.26)
        out = shade_bump(base, n * 0.6, lx=0.0, ly=-0.7, bump=1.8, spec_pow=16, spec_amp=0.06)
        # Warm vertical recessed light coves left & right + top wash
        cove_l = np.exp(-(((xx - 0.14) / 0.018) ** 2)) + np.exp(-(((xx - 0.14) / 0.12) ** 2)) * 0.32
        cove_r = np.exp(-(((xx - 0.86) / 0.018) ** 2)) + np.exp(-(((xx - 0.86) / 0.12) ** 2)) * 0.32
        top_wash = np.exp(-((yy / 0.28) ** 2)) * 0.28 * np.exp(-(((xx - 0.5) / 0.42) ** 2))
        out += (cove_l + cove_r)[..., None] * np.array([1.0, 0.72, 0.42], dtype=np.float32) * 0.68
        out += top_wash[..., None] * np.array([1.0, 0.82, 0.62], dtype=np.float32)
        return add_grain(studio_vignette(np.clip(out, 0, 1), 0.30), seed)

    if style == "wood_slat_talkshow":
        # Vertical warm oak acoustic slats over charcoal felt + recessed LED strips
        slat_phase = np.mod(xx * 44.0, 1.0)
        is_slat = (slat_phase > 0.26).astype(np.float32)
        slat_round = np.sin(np.clip((slat_phase - 0.26) / 0.74, 0, 1) * math.pi)
        grain = fbm2d(h, w, [(10, 0.5), (60, 0.5)], seed)
        wood = np.array([0.42, 0.26, 0.14], dtype=np.float32) + (grain[..., None] - 0.5) * 0.10
        wood *= (0.65 + 0.42 * slat_round[..., None])
        felt = np.array([0.055, 0.058, 0.064], dtype=np.float32) + grain[..., None] * 0.02
        out = felt * (1.0 - is_slat[..., None]) + wood * is_slat[..., None]
        # 3 recessed warm architectural LED light strips
        for cx in (0.20, 0.50, 0.80):
            strip = np.exp(-(((xx - cx) / 0.008) ** 2)) * 0.95 + np.exp(-(((xx - cx) / 0.085) ** 2)) * 0.26
            out += strip[..., None] * np.array([1.0, 0.76, 0.44], dtype=np.float32)
        return add_grain(studio_vignette(np.clip(out, 0, 1), 0.34), seed)

    if style == "holo_science":
        # Deep sapphire studio dome + concentric holographic gold-cyan orbital rings + floor reflection
        cx, cy = 0.5, 0.44
        dx, dy = (xx - cx) * (w / h), yy - cy
        r = np.sqrt(dx * dx + dy * dy)
        bg = np.stack([0.02 + 0.05 * np.exp(-r * 2.5), 0.05 + 0.14 * np.exp(-r * 2.2), 0.12 + 0.26 * np.exp(-r * 1.9)], axis=-1)
        rings = np.zeros((h, w, 3), dtype=np.float32)
        for rad, col, thick in [(0.18, (0.15, 0.88, 1.0), 0.004), (0.29, (1.0, 0.76, 0.30), 0.005), (0.41, (0.12, 0.72, 1.0), 0.004)]:
            m = np.exp(-(((r - rad) / thick) ** 2)) + np.exp(-(((r - rad) / (thick * 6)) ** 2)) * 0.25
            ang = np.arctan2(dy, dx)
            dash = (np.sin(ang * 12.0 + rad * 20.0) > -0.35).astype(np.float32)
            rings += (m * (0.45 + 0.55 * dash))[..., None] * np.array(col, dtype=np.float32)
        out = bg + rings * 0.85
        # Reflective stage deck bottom 24%
        floor_y = 0.76
        refl_y = np.clip((2 * floor_y - yy) * h, 0, h - 1).astype(np.int32)
        refl = out[refl_y[:, 0], :, :] * 0.45 + np.array([0.01, 0.02, 0.05], dtype=np.float32)
        out = np.where((yy >= floor_y)[..., None], refl, out)
        return add_grain(studio_vignette(np.clip(out, 0, 1), 0.24), seed)

    if style == "champagne_cyc":
        # Seamless luxury champagne-ivory infinity cyclorama stage
        curve = np.exp(-(((yy - 0.72) / 0.14) ** 2)) * 0.08
        key = np.exp(-(((xx - 0.46) / 0.44) ** 2 + ((yy - 0.40) / 0.46) ** 2)) * 0.28
        rim = np.exp(-(((xx - 0.84) / 0.22) ** 2 + ((yy - 0.26) / 0.35) ** 2)) * 0.18
        base = np.array([0.74, 0.67, 0.58], dtype=np.float32) - curve[..., None]
        out = base + key[..., None] * np.array([0.24, 0.22, 0.18], dtype=np.float32) + rim[..., None] * np.array([0.26, 0.20, 0.10], dtype=np.float32)
        return add_grain(studio_vignette(np.clip(out, 0, 1), 0.22), seed, 0.005)

    if style == "chinese_lattice":
        # Traditional Chinese sandalwood lattice cultural salon with warm backlit xuan paper
        paper = np.array([0.92, 0.84, 0.68], dtype=np.float32) + (n[..., None] - 0.5) * 0.08
        warm_glow = np.exp(-(((xx - 0.5) / 0.44) ** 2 + ((yy - 0.45) / 0.46) ** 2))
        paper = paper * (0.48 + 0.62 * warm_glow[..., None])
        # Geometric ice-ray / octagon Chinese wooden window muntins
        gx = np.abs(np.sin(xx * 10.0 * math.pi))
        gy = np.abs(np.sin(yy * 6.0 * math.pi))
        d1 = np.abs(np.sin((xx * 10.0 + yy * 6.0) * math.pi))
        frame = (gx < 0.075) | (gy < 0.075) | ((d1 < 0.055) & ((xx < 0.26) | (xx > 0.74)))
        border = (xx < 0.05) | (xx > 0.95) | (yy < 0.07) | (yy > 0.90)
        wood = np.array([0.16, 0.09, 0.06], dtype=np.float32) + (n[..., None] - 0.5) * 0.04
        out = np.where((frame | border)[..., None], wood, paper)
        return add_grain(studio_vignette(np.clip(out, 0, 1), 0.30), seed)

    if style == "obsidian_stage":
        # Vertical obsidian product stage with glossy horizon plinth & champagne rim strip
        horizon = 0.68
        wall = np.stack([0.04 + 0.06 * np.exp(-(((xx - 0.5) / 0.38) ** 2)),
                         0.045 + 0.065 * np.exp(-(((xx - 0.5) / 0.38) ** 2)),
                         0.055 + 0.075 * np.exp(-(((xx - 0.5) / 0.38) ** 2))], axis=-1) + (n[..., None] - 0.5) * 0.02
        strip = np.exp(-(((yy - horizon) / 0.006) ** 2)) * np.exp(-(((xx - 0.5) / 0.42) ** 2))
        halo = np.exp(-(((yy - horizon) / 0.06) ** 2)) * np.exp(-(((xx - 0.5) / 0.45) ** 2)) * 0.32
        wall += (strip + halo)[..., None] * np.array([1.0, 0.84, 0.52], dtype=np.float32)
        floor = np.stack([0.025 + 0.04 * (1 - (yy - horizon) / 0.32),
                          0.028 + 0.04 * (1 - (yy - horizon) / 0.32),
                          0.034 + 0.045 * (1 - (yy - horizon) / 0.32)], axis=-1)
        floor += (np.exp(-(((yy - horizon) / 0.09) ** 2)) * np.exp(-(((xx - 0.5) / 0.40) ** 2)))[..., None] * np.array([0.45, 0.36, 0.22], dtype=np.float32)
        out = np.where((yy >= horizon)[..., None], floor, wall)
        return add_grain(studio_vignette(np.clip(out, 0, 1), 0.28), seed)

    if style == "sunset_loft":
        # Warm venetian plaster wall + dramatic golden-hour Venetian blind diagonal light slats
        plaster = np.array([0.46, 0.34, 0.26], dtype=np.float32) + (n[..., None] - 0.5) * 0.11
        slats = np.clip(np.sin((yy * 11.5 - xx * 3.8) * math.pi) * 1.4 + 0.25, 0.0, 1.0)
        slats = gaussian_filter(slats, sigma=8.0)
        window_mask = np.exp(-(((xx - 0.48) / 0.45) ** 2 + ((yy - 0.44) / 0.38) ** 2))
        sun = slats * window_mask
        out = plaster * (0.58 + 0.72 * sun[..., None]) + sun[..., None] * np.array([0.38, 0.20, 0.04], dtype=np.float32)
        return add_grain(studio_vignette(np.clip(out, 0, 1), 0.30), seed)

    if style == "cream_arch":
        # Minimalist warm Mediterranean cream plaster architectural arch niche
        base = np.array([0.89, 0.84, 0.77], dtype=np.float32) + (n[..., None] - 0.5) * 0.045
        # Recessed arch centered horizontally
        in_rect = (np.abs(xx - 0.5) < 0.33) & (yy > 0.32) & (yy < 0.86)
        in_cap = (((xx - 0.5) / 0.33) ** 2 + ((yy - 0.32) / (0.33 * w / h)) ** 2) < 1.0
        niche = in_rect | (in_cap & (yy <= 0.32))
        shadow_edge = gaussian_filter(niche.astype(np.float32), sigma=18.0)
        recess = base * 0.86 - np.clip(xx - 0.32, 0, 0.45)[..., None] * 0.10
        out = np.where(niche[..., None], recess, base)
        out -= np.clip(shadow_edge - niche.astype(np.float32), 0, 1)[..., None] * 0.14
        return add_grain(studio_vignette(np.clip(out, 0, 1), 0.18), seed, 0.005)

    if style == "neon_stream_wall":
        # Dark acoustic diamond tiles + dual cyan/magenta studio indirect LED bars
        u = np.abs(np.mod(xx * 8.0 + yy * 14.0, 2.0) - 1.0)
        v = np.abs(np.mod(xx * 8.0 - yy * 14.0, 2.0) - 1.0)
        tile_h = np.minimum(u, v)
        base = np.array([0.055, 0.065, 0.095], dtype=np.float32) + tile_h[..., None] * 0.04
        out = shade_bump(base, tile_h, lx=-0.4, ly=-0.5, bump=2.8, spec_pow=28, spec_amp=0.14)
        bar_l = np.exp(-(((xx - 0.10) / 0.014) ** 2)) * 0.95 + np.exp(-(((xx - 0.10) / 0.16) ** 2)) * 0.38
        bar_r = np.exp(-(((xx - 0.90) / 0.014) ** 2)) * 0.95 + np.exp(-(((xx - 0.90) / 0.16) ** 2)) * 0.38
        out += bar_l[..., None] * np.array([0.06, 0.86, 1.0], dtype=np.float32)
        out += bar_r[..., None] * np.array([0.98, 0.16, 0.68], dtype=np.float32)
        return add_grain(studio_vignette(np.clip(out, 0, 1), 0.25), seed)

    if style == "gallery_wall":
        # Museum-grade matte gallery wall with 3 overhead track spotlight scallops + oak plinth
        wall = np.array([0.84, 0.83, 0.80], dtype=np.float32) + (n[..., None] - 0.5) * 0.03
        spots = np.zeros((h, w), dtype=np.float32)
        for sx in (0.24, 0.50, 0.76):
            cone = np.exp(-(((xx - sx) / (0.12 + yy * 0.14)) ** 2)) * np.exp(-(((yy - 0.22) / 0.36) ** 2))
            spots += cone
        out = wall * (0.76 + 0.26 * np.clip(spots, 0, 1.2)[..., None])
        # Floor baseboard bottom 12%
        out = np.where((yy > 0.88)[..., None], np.array([0.52, 0.40, 0.28], dtype=np.float32) * (0.85 + 0.15 * n[..., None]), out)
        return add_grain(studio_vignette(np.clip(out, 0, 1), 0.22), seed, 0.005)

    # cyber_purple_pod
    cx, cy = 0.5, 0.45
    dx, dy = (xx - cx), (yy - cy)
    dist = np.maximum(np.abs(dx) * 1.15, np.abs(dy) * 0.78)
    ribs = np.exp(-((np.abs(np.sin(dist * 18.0 * math.pi)) / 0.07) ** 2)) * np.clip(dist * 2.2, 0, 1)
    base = np.stack([0.05 + 0.08 * np.exp(-dist * 3.0), 0.03 + 0.06 * np.exp(-dist * 3.0), 0.12 + 0.18 * np.exp(-dist * 2.5)], axis=-1)
    out = base + ribs[..., None] * np.array([0.64, 0.22, 1.0], dtype=np.float32) * 0.65
    center_bar = np.exp(-(((xx - 0.5) / 0.012) ** 2)) * np.exp(-(((yy - 0.45) / 0.28) ** 2))
    out += center_bar[..., None] * np.array([0.12, 0.92, 1.0], dtype=np.float32) * 0.75
    return add_grain(studio_vignette(np.clip(out, 0, 1), 0.26), seed)
