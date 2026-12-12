#!/usr/bin/env python3
"""Generate 18_matched_scene_pairs_同机位昼夜气象对照场景 (32 PNGs = 16 pixel-aligned pairs).

Uses physically motivated photometric relighting (luma/chroma/gradient/edge-masked
sky darkening, starfield, moonlight, aurora, warm window/lantern glow, rain streaks,
snowfall, alpenglow, and neon specular color shifts) on 16 iconic Pro AI photographs
from 01_images_图片素材/nature_scenery_自然风光与通用空镜/ (nat_01..92).
Strictly zero humans, faces, animals, or characters.
"""

from __future__ import annotations

import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, sobel

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
NAT_DIR = ROOT / "01_images_图片素材/nature_scenery_自然风光与通用空镜"
OUT_DIR = ROOT / "18_matched_scene_pairs_同机位昼夜气象对照场景"


def to_f32(img: Image.Image) -> np.ndarray:
    return np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0


def to_u8_img(arr: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8), mode="RGB")


def luma(a: np.ndarray) -> np.ndarray:
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def sky_mask(a: np.ndarray, horizon_y: float = 0.52, luma_thresh: float = 0.35) -> np.ndarray:
    h, w, _ = a.shape
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    y_w = np.clip((horizon_y - y) / 0.28 + 0.5, 0.0, 1.0)
    lum = luma(a)
    bright = np.clip((lum - luma_thresh) / 0.35, 0.0, 1.0)
    blue_bias = np.clip((a[..., 2] - a[..., 0] * 0.65 + 0.15) * 1.4, 0.0, 1.0)
    m = y_w * (0.55 * bright + 0.45 * np.maximum(bright, blue_bias))
    return gaussian_filter(m, sigma=min(h, w) * 0.015)


def add_starfield(arr: np.ndarray, mask: np.ndarray, seed: int, count: int = 900, milky_way: bool = True) -> np.ndarray:
    h, w, _ = arr.shape
    rng = np.random.default_rng(seed)
    stars = np.zeros((h, w, 3), dtype=np.float32)
    xs = rng.integers(0, w, size=count)
    ys = rng.integers(0, int(h * 0.68), size=count)
    mags = (rng.random(count) ** 3.2) * 1.15 + 0.12
    tints = rng.choice(3, size=count, p=[0.6, 0.25, 0.15])
    palette = np.array([[0.88, 0.94, 1.0], [1.0, 0.96, 0.88], [0.76, 0.86, 1.0]], dtype=np.float32)
    for x, y, m, t in zip(xs, ys, mags, tints):
        stars[y, x] += palette[t] * m
        if m > 0.72 and 1 <= x < w - 1 and 1 <= y < h - 1:
            stars[y - 1:y + 2, x - 1:x + 2] += palette[t] * (m * 0.32)
    stars = stars + gaussian_filter(stars, sigma=(1.2, 1.2, 0)) * 0.75

    if milky_way:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        u = (xx / w - 0.48) * math.cos(0.45) + (yy / h - 0.22) * math.sin(0.45)
        band = np.exp(-((u / 0.16) ** 2)) * np.clip(1.0 - yy / (h * 0.62), 0.0, 1.0)
        noise = gaussian_filter(rng.random((h // 8, w // 8)).astype(np.float32), sigma=2.2)
        noise = np.asarray(Image.fromarray(noise).resize((w, h), Image.Resampling.BILINEAR))
        mw = band * (0.35 + 0.65 * noise) * 0.22
        stars[..., 0] += mw * 0.65
        stars[..., 1] += mw * 0.78
        stars[..., 2] += mw * 1.15

    return np.clip(arr + stars * mask[..., None], 0.0, 1.0)


def add_rain_streaks(arr: np.ndarray, seed: int, count: int = 1600, angle_deg: float = -12.0,
                     alpha: float = 0.28, color: tuple[float, float, float] = (0.72, 0.84, 0.98)) -> np.ndarray:
    h, w, _ = arr.shape
    rng = np.random.default_rng(seed)
    layer = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(layer)
    rad = math.radians(angle_deg)
    dx_u, dy_u = math.sin(rad), math.cos(rad)
    for _ in range(count):
        x0 = float(rng.uniform(-w * 0.1, w * 1.1))
        y0 = float(rng.uniform(-h * 0.1, h * 1.05))
        length = float(rng.uniform(28, 125))
        width = 1 if rng.random() < 0.78 else 2
        val = int(rng.uniform(45, 210))
        draw.line([(x0, y0), (x0 + dx_u * length, y0 + dy_u * length)], fill=val, width=width)
    layer = layer.filter(ImageFilter.GaussianBlur(radius=0.6))
    m = (np.asarray(layer, dtype=np.float32) / 255.0) * alpha
    col = np.array(color, dtype=np.float32)[None, None, :]
    return np.clip(arr * (1.0 - m[..., None] * 0.35) + col * m[..., None], 0.0, 1.0)


def add_snowfall(arr: np.ndarray, seed: int, near_cnt: int = 240, far_cnt: int = 1200) -> np.ndarray:
    h, w, _ = arr.shape
    rng = np.random.default_rng(seed)
    far = Image.new("L", (w, h), 0)
    df = ImageDraw.Draw(far)
    for _ in range(far_cnt):
        x, y = float(rng.uniform(0, w)), float(rng.uniform(0, h))
        r = float(rng.uniform(1.0, 2.8))
        df.ellipse((x - r, y - r, x + r, y + r), fill=int(rng.uniform(95, 220)))
    far = far.filter(ImageFilter.GaussianBlur(radius=0.8))

    near = Image.new("L", (w, h), 0)
    dn = ImageDraw.Draw(near)
    for _ in range(near_cnt):
        x, y = float(rng.uniform(0, w)), float(rng.uniform(0, h))
        r = float(rng.uniform(3.2, 8.5))
        dn.ellipse((x - r, y - r, x + r, y + r), fill=int(rng.uniform(110, 240)))
    near = near.filter(ImageFilter.GaussianBlur(radius=2.6))

    m = np.clip((np.asarray(far, dtype=np.float32) * 0.65 + np.asarray(near, dtype=np.float32) * 0.55) / 255.0, 0, 1)
    snow_col = np.array([0.92, 0.96, 1.0], dtype=np.float32)[None, None, :]
    return np.clip(arr * (1.0 - m[..., None] * 0.35) + snow_col * m[..., None] * 0.92, 0.0, 1.0)


def add_bokeh_orbs(arr: np.ndarray, seed: int, count: int, colors: list[tuple[float, float, float]],
                   y_range: tuple[float, float] = (0.25, 0.92), r_range: tuple[float, float] = (5.0, 26.0),
                   intensity: float = 0.65) -> np.ndarray:
    h, w, _ = arr.shape
    rng = np.random.default_rng(seed)
    glow = np.zeros((h, w, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for _ in range(count):
        cx = float(rng.uniform(w * 0.05, w * 0.95))
        cy = float(rng.uniform(h * y_range[0], h * y_range[1]))
        r = float(rng.uniform(r_range[0], r_range[1]))
        c = np.array(colors[int(rng.integers(0, len(colors)))], dtype=np.float32)
        strength = float(rng.uniform(0.35, 1.0)) * intensity
        x0, x1 = max(0, int(cx - r * 2.5)), min(w, int(cx + r * 2.5) + 1)
        y0, y1 = max(0, int(cy - r * 2.5)), min(h, int(cy + r * 2.5) + 1)
        d2 = ((xx[y0:y1, x0:x1] - cx) ** 2 + (yy[y0:y1, x0:x1] - cy) ** 2) / (r * r)
        kern = np.exp(-d2 * 1.4) + 0.35 * np.exp(-d2 * 0.25)
        glow[y0:y1, x0:x1] += kern[..., None] * c[None, None, :] * strength
    return np.clip(arr + glow, 0.0, 1.0)


def relight(arr: np.ndarray, mode: str, seed: int) -> np.ndarray:
    h, w, _ = arr.shape
    lum = luma(arr)
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]

    if mode == "alpine_starry_night":
        sm = sky_mask(arr, 0.50, 0.28)
        # Nocturnal Purkinje compression + deep indigo shadows + silver peak moonlight
        base = np.power(np.clip(arr, 0, 1), 1.55)
        gray = lum[..., None]
        desat = base * 0.52 + gray * 0.48
        night = np.stack([desat[..., 0] * 0.34, desat[..., 1] * 0.48, desat[..., 2] * 0.88 + 0.04], axis=-1)
        # Moonlight rim on bright snow ridges
        ridge = np.clip((lum - 0.48) / 0.42, 0.0, 1.0) * (1.0 - sm * 0.6)
        night += ridge[..., None] * np.array([0.28, 0.36, 0.52], dtype=np.float32)
        # Darken upper sky to deep cosmos
        sky_col = np.stack([0.015 + 0.02 * (1 - yy), 0.032 + 0.035 * (1 - yy), 0.095 + 0.06 * yy], axis=-1)
        out = night * (1.0 - sm[..., None] * 0.82) + sky_col * (sm[..., None] * 0.82)
        out = add_starfield(out, np.clip(sm * 1.25, 0, 1), seed, count=1100, milky_way=True)
        # Soft moon halo top-right
        moon_d = np.sqrt(((xx - 0.76) * (w / h)) ** 2 + (yy - 0.17) ** 2)
        halo = np.exp(-((moon_d / 0.14) ** 2)) * 0.28 + np.exp(-((moon_d / 0.022) ** 2)) * 0.85
        out += halo[..., None] * np.array([0.82, 0.90, 1.0], dtype=np.float32)
        return np.clip(out, 0.0, 1.0)

    if mode == "forest_firefly_night":
        base = np.power(np.clip(arr, 0, 1), 1.65)
        night = np.stack([base[..., 0] * 0.22, base[..., 1] * 0.52 + 0.02, base[..., 2] * 0.78 + 0.04], axis=-1)
        # Cool moonlight shafts where original shafts were bright
        shaft = gaussian_filter(np.clip((lum - 0.55) / 0.38, 0.0, 1.0), sigma=10.0)
        night += shaft[..., None] * np.array([0.10, 0.28, 0.38], dtype=np.float32)
        # Emerald & warm-amber firefly orbs drifting among trees
        out = add_bokeh_orbs(
            night, seed, count=75,
            colors=[(0.35, 1.0, 0.72), (0.85, 1.0, 0.45), (0.25, 0.85, 1.0)],
            y_range=(0.22, 0.90), r_range=(3.5, 16.0), intensity=0.58,
        )
        return np.clip(out, 0.0, 1.0)

    if mode == "storm_rain_coast":
        sm = sky_mask(arr, 0.44, 0.30)
        gray = lum[..., None]
        storm = (arr * 0.42 + gray * 0.58) ** 1.48
        storm = np.stack([storm[..., 0] * 0.48, storm[..., 1] * 0.62, storm[..., 2] * 0.82 + 0.03], axis=-1)
        # Keep crashing white foam crisp
        foam = np.clip((lum - 0.70) / 0.28, 0.0, 1.0) * (1.0 - sm)
        storm += foam[..., None] * np.array([0.22, 0.26, 0.32], dtype=np.float32)
        # Storm lightning glow in upper cloud bank
        flash = np.exp(-(((xx - 0.32) / 0.26) ** 2 + ((yy - 0.16) / 0.12) ** 2)) * 0.45 * np.clip(sm + 0.35, 0, 1)
        storm += flash[..., None] * np.array([0.75, 0.86, 1.0], dtype=np.float32)
        out = add_rain_streaks(storm, seed, count=2100, angle_deg=-15.0, alpha=0.34)
        return np.clip(out, 0.0, 1.0)

    if mode == "sakura_twilight_rain":
        # Shift spring daylight to violet-crimson twilight + warm lantern bounce + rain
        base = np.power(np.clip(arr, 0, 1), 1.42)
        twi = np.stack([
            base[..., 0] * 0.72 + 0.05 * (1.0 - yy),
            base[..., 1] * 0.44 + 0.02,
            base[..., 2] * 0.88 + 0.08 * (1.0 - yy * 0.6),
        ], axis=-1)
        # Preserve glowing sakura blossom highlights in rose-gold
        blossom = np.clip((arr[..., 0] - arr[..., 1] * 0.65) * 1.4, 0.0, 1.0) * np.clip((lum - 0.38) / 0.45, 0, 1)
        twi += gaussian_filter(blossom, sigma=4.0)[..., None] * np.array([0.36, 0.14, 0.26], dtype=np.float32)
        # Warm golden sunset mist at horizon center
        glow = np.exp(-(((xx - 0.5) / 0.48) ** 2 + ((yy - 0.56) / 0.22) ** 2)) * 0.26
        twi += glow[..., None] * np.array([1.0, 0.48, 0.28], dtype=np.float32)
        return add_rain_streaks(np.clip(twi, 0, 1), seed, count=1500, angle_deg=-10.0, alpha=0.28, color=(0.95, 0.76, 0.88))

    if mode == "winter_snow_transform":
        # Summer/Autumn -> Snowstorm Winter (frost-dusted bright leaves + icy blue shadows + snowfall)
        gray = lum[..., None]
        cold = arr * 0.32 + gray * 0.68
        cold = np.stack([cold[..., 0] * 0.76 + 0.04, cold[..., 1] * 0.86 + 0.07, cold[..., 2] * 1.06 + 0.12], axis=-1)
        # Frost accumulation on upper/bright foliage surfaces & edges
        gy = sobel(lum, axis=0)
        frost_mask = np.clip((lum - 0.34) / 0.42 + np.clip(-gy * 0.9, 0, 0.55), 0.0, 1.0)
        frost_mask = gaussian_filter(frost_mask, sigma=1.6)
        snow_white = np.array([0.88, 0.93, 0.99], dtype=np.float32)[None, None, :]
        out = cold * (1.0 - frost_mask[..., None] * 0.58) + snow_white * (frost_mask[..., None] * 0.58)
        # Cold alpine fog veil in distance
        fog = np.clip(1.0 - yy * 0.85, 0.0, 1.0) * 0.18
        out = out * (1.0 - fog[..., None]) + np.array([0.78, 0.87, 0.96], dtype=np.float32) * fog[..., None]
        return add_snowfall(np.clip(out, 0, 1), seed, near_cnt=280, far_cnt=1500)

    if mode == "golden_alpenglow_sunset":
        sm = sky_mask(arr, 0.48, 0.32)
        # Dramatic warm amber-crimson golden hour / alpenglow transformation
        warm = np.stack([
            np.clip(np.power(arr[..., 0], 0.92) * 1.18 + 0.06, 0, 1),
            np.clip(np.power(arr[..., 1], 1.12) * 0.84 + 0.02, 0, 1),
            np.clip(np.power(arr[..., 2], 1.38) * 0.52 + 0.04 * (1.0 - yy), 0, 1),
        ], axis=-1)
        # Sunset horizon gradient: deep violet-crimson top -> blazing tangerine horizon
        sky_grad = np.stack([
            0.35 + 0.65 * np.clip(yy * 2.1, 0, 1),
            0.12 + 0.48 * np.clip(yy * 1.9, 0, 1),
            0.38 - 0.24 * np.clip(yy * 1.6, 0, 1),
        ], axis=-1)
        out = warm * (1.0 - sm[..., None] * 0.58) + sky_grad * (sm[..., None] * 0.58)
        # Low-angle sun bloom
        sun = np.exp(-(((xx - 0.52) / 0.36) ** 2 + ((yy - 0.42) / 0.18) ** 2)) * 0.34
        out += sun[..., None] * np.array([1.0, 0.62, 0.22], dtype=np.float32)
        return np.clip(out, 0.0, 1.0)

    if mode == "cyber_neon_rain":
        # Natural glass skyscrapers -> Midnight Cyberpunk Cyan/Magenta Rain
        base = np.power(np.clip(arr, 0, 1), 1.68)
        dark = np.stack([base[..., 0] * 0.32, base[..., 1] * 0.42, base[..., 2] * 0.85 + 0.05], axis=-1)
        gx = sobel(lum, axis=1)
        gy = sobel(lum, axis=0)
        edge = np.clip(np.hypot(gx, gy) * 1.8, 0.0, 1.0)
        spec = np.clip((lum - 0.52) / 0.40, 0.0, 1.0)
        # Split cyan left / magenta right neon reflections on glass edges & speculars
        cyan_w = np.clip(1.15 - xx * 1.2, 0.0, 1.0) * (edge * 0.7 + spec * 0.65)
        mag_w = np.clip(xx * 1.2 - 0.15, 0.0, 1.0) * (edge * 0.7 + spec * 0.65)
        neon = (
            gaussian_filter(cyan_w, sigma=3.0)[..., None] * np.array([0.05, 0.92, 1.0], dtype=np.float32)
            + gaussian_filter(mag_w, sigma=3.0)[..., None] * np.array([1.0, 0.14, 0.68], dtype=np.float32)
        )
        out = np.clip(dark + neon * 0.78, 0.0, 1.0)
        out = add_rain_streaks(out, seed, count=1800, angle_deg=-9.0, alpha=0.26, color=(0.55, 0.92, 1.0))
        return np.clip(out, 0.0, 1.0)

    if mode == "xianxia_moonlit_lantern":
        sm = sky_mask(arr, 0.46, 0.30)
        base = np.power(np.clip(arr, 0, 1), 1.52)
        night = np.stack([base[..., 0] * 0.28, base[..., 1] * 0.52 + 0.02, base[..., 2] * 0.88 + 0.05], axis=-1)
        # Warm golden lantern glow extracted from warm midtone pavilion structures
        warmth = np.clip((arr[..., 0] - arr[..., 2]) * 2.2, 0.0, 1.0) * np.clip(yy * 1.6 - 0.25, 0, 1)
        lantern = gaussian_filter(warmth, sigma=6.0)
        night += lantern[..., None] * np.array([1.0, 0.58, 0.16], dtype=np.float32) * 0.85
        sky_col = np.stack([0.02 + 0.02 * yy, 0.05 + 0.05 * yy, 0.14 + 0.08 * yy], axis=-1)
        out = night * (1.0 - sm[..., None] * 0.72) + sky_col * (sm[..., None] * 0.72)
        out = add_starfield(out, np.clip(sm * 1.2, 0, 1), seed, count=950, milky_way=True)
        moon_d = np.sqrt(((xx - 0.28) * (w / h)) ** 2 + (yy - 0.16) ** 2)
        moon = np.exp(-((moon_d / 0.035) ** 2)) * 0.92 + np.exp(-((moon_d / 0.16) ** 2)) * 0.32
        out += moon[..., None] * np.array([0.85, 0.95, 1.0], dtype=np.float32)
        return np.clip(out, 0.0, 1.0)

    if mode == "jiangnan_lantern_rain_night":
        base = np.power(np.clip(arr, 0, 1), 1.62)
        night = np.stack([base[..., 0] * 0.30, base[..., 1] * 0.44 + 0.02, base[..., 2] * 0.78 + 0.05], axis=-1)
        # Warm glowing windows/lanterns along mid-band + reflected warm shimmer in canal below
        warm_win = np.clip((arr[..., 0] - arr[..., 2] * 0.85 + 0.05) * 1.8, 0, 1) * np.clip((lum - 0.32) / 0.45, 0, 1)
        band = np.exp(-(((yy - 0.50) / 0.24) ** 2))
        glow_src = gaussian_filter(warm_win * band, sigma=8.0)
        night += glow_src[..., None] * np.array([1.0, 0.56, 0.16], dtype=np.float32) * 1.15
        # Add subtle canal bokeh reflections
        out = add_bokeh_orbs(
            night, seed, count=28,
            colors=[(1.0, 0.62, 0.20), (1.0, 0.42, 0.14)],
            y_range=(0.40, 0.88), r_range=(8.0, 26.0), intensity=0.45,
        )
        return add_rain_streaks(out, seed + 7, count=1900, angle_deg=-11.0, alpha=0.28)

    if mode == "interior_candlelight_night":
        # Daylight tea room -> Serene candlelit night interior
        base = np.power(np.clip(arr, 0, 1), 1.82)
        dark = np.stack([base[..., 0] * 0.46, base[..., 1] * 0.34, base[..., 2] * 0.38 + 0.02], axis=-1)
        # Localized warm amber candle pool near center-lower table area
        pool = np.exp(-(((xx - 0.50) / 0.36) ** 2 + ((yy - 0.62) / 0.32) ** 2))
        warm_light = arr * pool[..., None] * np.array([1.12, 0.66, 0.28], dtype=np.float32) * 0.88
        out = dark + warm_light
        # Cool moonlight blue rim along upper window zone
        win_m = np.clip((lum - 0.68) / 0.30, 0, 1) * np.clip(1.0 - yy * 1.3, 0, 1)
        out += gaussian_filter(win_m, sigma=6.0)[..., None] * np.array([0.08, 0.16, 0.34], dtype=np.float32)
        return np.clip(out, 0.0, 1.0)

    if mode == "livingroom_bluehour_rain":
        # Bright sunlit window living room -> Moody Blue-Hour Rainy Night
        base = np.power(np.clip(arr, 0, 1), 1.72)
        blue = np.stack([base[..., 0] * 0.32, base[..., 1] * 0.46 + 0.02, base[..., 2] * 0.86 + 0.06], axis=-1)
        # Warm floor-lamp bounce in right/lower corner
        lamp = np.exp(-(((xx - 0.80) / 0.28) ** 2 + ((yy - 0.68) / 0.32) ** 2)) * 0.38
        blue += lamp[..., None] * np.array([1.0, 0.64, 0.28], dtype=np.float32)
        # Window rain streaks masked primarily to bright window regions
        win_m = gaussian_filter(np.clip((lum - 0.42) / 0.35, 0, 1), sigma=4.0)
        rained = add_rain_streaks(blue, seed, count=1400, angle_deg=-8.0, alpha=0.32)
        return np.clip(blue * (1.0 - win_m[..., None] * 0.75) + rained * (win_m[..., None] * 0.75), 0, 1)

    if mode == "cyber_lab_red_alert":
        # Pure white futuristic lab -> Dark Obsidian Red/Cyan Security Alert Mode
        inv_l = 1.0 - lum
        base = np.power(np.clip(arr, 0, 1), 2.15)
        dark = np.stack([base[..., 0] * 0.34 + 0.02, base[..., 1] * 0.26 + 0.02, base[..., 2] * 0.42 + 0.05], axis=-1)
        gx = sobel(lum, axis=1)
        gy = sobel(lum, axis=0)
        edge = np.clip(np.hypot(gx, gy) * 2.2, 0.0, 1.0)
        spec = np.clip((lum - 0.72) / 0.26, 0.0, 1.0)
        # Red alert core + electric cyan ceiling ribs
        red_glow = gaussian_filter(spec * np.clip(yy * 1.4, 0, 1) + edge * 0.55, sigma=3.5)
        cyan_glow = gaussian_filter(spec * np.clip(1.1 - yy * 1.3, 0, 1) + edge * 0.40, sigma=2.5)
        out = (
            dark
            + red_glow[..., None] * np.array([1.0, 0.14, 0.22], dtype=np.float32) * 0.75
            + cyan_glow[..., None] * np.array([0.08, 0.85, 1.0], dtype=np.float32) * 0.62
        )
        # Subtle sci-fi scanlines
        scan = 0.95 + 0.05 * np.sin(np.arange(h, dtype=np.float32)[:, None] * 1.57)
        return np.clip(out * scan[..., None], 0.0, 1.0)

    if mode == "fjord_aurora_night":
        sm = sky_mask(arr, 0.46, 0.25)
        base = np.power(np.clip(arr, 0, 1), 1.62)
        night = np.stack([base[..., 0] * 0.24, base[..., 1] * 0.46 + 0.02, base[..., 2] * 0.76 + 0.04], axis=-1)
        # Procedural waving Aurora Borealis curtain in upper sky
        curve1 = 0.22 + 0.06 * np.sin(xx * 5.2 + 0.8) + 0.03 * np.cos(xx * 11.0)
        curtain = np.exp(-(((yy - curve1) / 0.11) ** 2)) * (0.55 + 0.45 * np.sin(xx * 28.0 + yy * 6.0))
        curtain = np.clip(curtain, 0, 1) * np.clip(1.0 - yy / 0.56, 0, 1)
        curtain = gaussian_filter(curtain, sigma=(8.0, 2.5))
        aurora_col = (
            curtain[..., None] * np.array([0.10, 0.96, 0.62], dtype=np.float32) * 0.82
            + (curtain ** 2)[..., None] * np.array([0.48, 0.20, 0.92], dtype=np.float32) * 0.55
        )
        # Mirror subtle aurora reflection onto lower fjord water
        refl = np.flipud(aurora_col) * np.clip((yy - 0.52) / 0.22, 0, 1)[..., None] * 0.36
        sky_dark = np.stack([0.015 * np.ones_like(yy), 0.035 * np.ones_like(yy), 0.09 + 0.03 * yy], axis=-1)
        out = night * (1.0 - sm[..., None] * 0.78) + sky_dark * (sm[..., None] * 0.78)
        out = add_starfield(out, np.clip(sm * 1.2, 0, 1), seed, count=900, milky_way=False)
        return np.clip(out + aurora_col * np.clip(sm + 0.25, 0, 1)[..., None] + refl, 0.0, 1.0)

    if mode == "guilin_ink_storm":
        # Clear morning Guilin -> Dramatic Ink-Wash Tempest Rain
        gray = lum[..., None]
        ink = np.power(arr * 0.25 + gray * 0.75, 1.38)
        ink = np.stack([ink[..., 0] * 0.64, ink[..., 1] * 0.74 + 0.02, ink[..., 2] * 0.84 + 0.04], axis=-1)
        # Heavy dark ink clouds top + misty rain veil mid
        top_dark = np.clip(1.0 - yy * 2.2, 0, 1) * 0.42
        ink = ink * (1.0 - top_dark[..., None])
        mist = np.exp(-(((yy - 0.48) / 0.16) ** 2)) * 0.22
        ink = ink * (1.0 - mist[..., None]) + np.array([0.62, 0.70, 0.75], dtype=np.float32) * mist[..., None]
        return add_rain_streaks(np.clip(ink, 0, 1), seed, count=2200, angle_deg=-16.0, alpha=0.35, color=(0.78, 0.86, 0.90))

    raise ValueError(f"Unknown mode: {mode}")


PAIRS = [
    # 8 Vertical 1080x1920 pairs
    ("pair_01", "nat_01_日照金山云海翻涌_9x16.png", "日照金山晴昼云海", "同机位雪山月夜星河", "9x16", "alpine_starry_night"),
    ("pair_02", "nat_02_迷雾森林丁达尔晨光_9x16.png", "迷雾森林晴日晨光", "同机位森林暗夜荧光萤火", "9x16", "forest_firefly_night"),
    ("pair_03", "nat_03_蔚蓝海岸悬崖白浪俯拍_9x16.png", "蔚蓝海岸晴空碧浪", "同机位海岸雷暴雨夜惊涛", "9x16", "storm_rain_coast"),
    ("pair_04", "nat_10_樱花纷飞古道春光空镜_9x16.png", "春日樱花晴光古道", "同机位樱花落日暮光雨巷", "9x16", "sakura_twilight_rain"),
    ("pair_05", "nat_15_翡翠竹海石阶迷雾空镜_9x16.png", "盛夏翡翠竹海晴雾", "同机位竹海凛冬覆雪寒岚", "9x16", "winter_snow_transform"),
    ("pair_06", "nat_22_盛夏向日葵花海蓝天白云_9x16.png", "盛夏向日葵晴空万里", "同机位向日葵黄金落日余晖", "9x16", "golden_alpenglow_sunset"),
    ("pair_07", "nat_48_现代摩天楼玻璃幕墙晚霞倒影_9x16.png", "摩天楼幕墙黄昏实景", "同机位赛博霓虹雨夜都会", "9x16", "cyber_neon_rain"),
    ("pair_08", "nat_72_仙侠云海浮峰飞瀑亭台_9x16.png", "仙侠云海白昼晴峰", "同机位仙侠幽蓝月夜星穹", "9x16", "xianxia_moonlit_lantern"),
    # 8 Widescreen 1920x1080 pairs
    ("pair_09", "nat_07_江南烟雨石桥水巷空镜_16x9.png", "江南水巷白昼石桥", "同机位江南夜雨暖灯倒影", "16x9", "jiangnan_lantern_rain_night"),
    ("pair_10", "nat_08_秋日层林尽染红叶山谷_16x9.png", "秋日红叶晴朗山谷", "同机位初冬大雪纷飞山谷", "16x9", "winter_snow_transform"),
    ("pair_11", "nat_17_侘寂禅意茶室竹影空镜_16x9.png", "侘寂茶室白昼暖阳", "同机位茶室深夜烛影静谧", "16x9", "interior_candlelight_night"),
    ("pair_12", "nat_18_阳光白纱落地窗客厅空镜_16x9.png", "现代客厅晴日白纱", "同机位客厅暗蓝雨夜氛围", "16x9", "livingroom_bluehour_rain"),
    ("pair_13", "nat_26_川西雪山草甸溪流晴空_16x9.png", "川西雪山晴空碧水", "同机位雪山日照金山晚霞", "16x9", "golden_alpenglow_sunset"),
    ("pair_14", "nat_33_赛博纯白未来实验室走廊_16x9.png", "纯白未来实验室白昼", "同机位赛博警戒霓虹暗夜", "16x9", "cyber_lab_red_alert"),
    ("pair_15", "nat_41_挪威峡湾青蓝静水倒影_16x9.png", "挪威峡湾晴日倒影", "同机位峡湾极光星空夜色", "16x9", "fjord_aurora_night"),
    ("pair_16", "nat_71_桂林喀斯特山水晨雾倒影_16x9.png", "桂林山水晨雾晴岚", "同机位山水泼墨暴雨烟云", "16x9", "guilin_ink_storm"),
]


def build_pair(item: tuple[int, tuple[str, str, str, str, str, str]]) -> str:
    idx, (pid, src_name, lbl_a, lbl_b, orient, mode) = item
    src = NAT_DIR / src_name
    exp_size = (1080, 1920) if orient == "9x16" else (1920, 1080)
    with Image.open(src) as im:
        im_rgb = im.convert("RGB")
        if im_rgb.size != exp_size:
            im_rgb = im_rgb.resize(exp_size, Image.Resampling.LANCZOS)
        arr_a = to_f32(im_rgb)

    arr_b = relight(arr_a, mode, seed=1800 + idx * 37)
    mad = float(np.mean(np.abs(arr_a - arr_b)) * 255.0)

    out_a = OUT_DIR / f"{pid}a_{lbl_a}_{orient}.png"
    out_b = OUT_DIR / f"{pid}b_{lbl_b}_{orient}.png"
    to_u8_img(arr_a).save(out_a, "PNG", optimize=True)
    to_u8_img(arr_b).save(out_b, "PNG", optimize=True)
    return f"{pid} ({orient}) MAD={mad:.2f} -> {out_a.name} | {out_b.name}"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=8) as ex:
        for res in ex.map(build_pair, enumerate(PAIRS, 1)):
            print(res)
    print(f"Total PNGs in {OUT_DIR.name}: {len(list(OUT_DIR.glob('*.png')))}")


if __name__ == "__main__":
    main()
