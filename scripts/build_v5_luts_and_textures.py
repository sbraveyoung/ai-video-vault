#!/usr/bin/env python3
"""Generate V5 cinema 3D LUTs (lut_21..lut_30) and 16 high-res procedural textures & luma mattes (tex_01..tex_16)."""

from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_overlays_and_luts import s_curve, write_cube_lut

LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"
TEX_DIR = ROOT / "10_textures_and_mattes_质感底纹与遮罩"
FFMPEG_BIN = "/opt/homebrew/bin/ffmpeg"


# ==================== 10 NEW 33x33x33 .CUBE CINEMA LUTS (lut_21..lut_30) ====================


def _sat(res: np.ndarray, factor: float) -> np.ndarray:
    lum = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
    return lum + (res - lum) * factor


def lut_kodak_portra_400(rgb: np.ndarray) -> np.ndarray:
    """柯达 Portra 400 暖肤胶片: golden-apricot mids, soft shadow toe, silky highlight roll-off."""
    r = np.power(np.clip(s_curve(rgb[:, 0], 0.16), 1e-6, 1.0), 0.945)
    g = np.power(np.clip(s_curve(rgb[:, 1], 0.15), 1e-6, 1.0), 0.955)
    b = np.power(np.clip(s_curve(rgb[:, 2], 0.14), 1e-6, 1.0), 0.975)

    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.46 - luma) / 0.46, 0.0, 1.0) ** 1.35
    mid = np.clip(1.0 - np.abs(luma - 0.54) * 2.0, 0.0, 1.0)
    hi = np.clip((luma - 0.56) / 0.44, 0.0, 1.0) ** 1.2

    # Warm flattering Portra midtones, slightly lifted matte neutral-warm blacks, creamy highlights
    r2 = 0.022 + 0.946 * r + 0.008 * sh + 0.044 * mid + 0.028 * hi
    g2 = 0.021 + 0.946 * g + 0.005 * sh + 0.020 * mid + 0.016 * hi
    b2 = 0.024 + 0.932 * b + 0.012 * sh - 0.030 * mid - 0.024 * hi
    return _sat(np.stack([r2, g2, b2], axis=-1), 0.96)


def lut_arri_rec709(rgb: np.ndarray) -> np.ndarray:
    """阿莱 LogC 电影还原 ARRI Rec709: smooth filmic shoulder, lush deep blacks, natural cinema color matrix."""
    # Filmic toe & soft highlight roll-off (K1S1-inspired natural cinema curve)
    x = np.clip(rgb, 0.0, 1.0)
    # Soft S-contrast preserving highlight gradation
    r = s_curve(x[:, 0], 0.30)
    g = s_curve(x[:, 1], 0.30)
    b = s_curve(x[:, 2], 0.30)
    # Smooth highlight shoulder compression above 0.72
    def shoulder(c: np.ndarray) -> np.ndarray:
        hi = np.clip((c - 0.70) / 0.30, 0.0, 1.0)
        return c - 0.045 * (hi ** 1.8)

    r, g, b = shoulder(r), shoulder(g), shoulder(b)
    # Subtle ARRI organic color matrix (richer greens, cleaner reds, natural deep blues)
    r2 = 1.035 * r - 0.020 * g - 0.010 * b + 0.006
    g2 = -0.012 * r + 1.022 * g - 0.006 * b + 0.006
    b2 = -0.008 * r - 0.018 * g + 1.032 * b + 0.008
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.07)


def lut_wkw_neon_green(rgb: np.ndarray) -> np.ndarray:
    """王家卫霓虹绿黄港风 WKW Neon Green: emerald-jade shadows, sodium yellow-green mids, warm tungsten highlights."""
    r = s_curve(rgb[:, 0], 0.34)
    g = s_curve(rgb[:, 1], 0.32)
    b = s_curve(rgb[:, 2], 0.34)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.52 - luma) / 0.52, 0.0, 1.0) ** 1.25
    mid = np.clip(1.0 - np.abs(luma - 0.48) * 2.0, 0.0, 1.0)
    hi = np.clip((luma - 0.55) / 0.45, 0.0, 1.0) ** 1.15

    r2 = 0.014 + 0.945 * r - 0.062 * sh + 0.032 * mid + 0.072 * hi
    g2 = 0.026 + 0.955 * g + 0.056 * sh + 0.048 * mid + 0.036 * hi
    b2 = 0.016 + 0.890 * b + 0.022 * sh - 0.068 * mid - 0.065 * hi
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.13)


def lut_dunhuang_desert(rgb: np.ndarray) -> np.ndarray:
    """敦煌大漠苍凉橙青 Dunhuang Desert: stark dusty slate-teal shadows vs seared terracotta-orange highlights."""
    r = s_curve(rgb[:, 0], 0.34)
    g = s_curve(rgb[:, 1], 0.30)
    b = s_curve(rgb[:, 2], 0.32)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.50 - luma) / 0.50, 0.0, 1.0) ** 1.3
    hi = np.clip((luma - 0.40) / 0.60, 0.0, 1.0) ** 1.15

    # Desolate cold slate-teal in deep shadows; arid terracotta-orange in sunlit mid/highlights
    r2 = 0.012 + 0.950 * r - 0.068 * sh + 0.110 * hi
    g2 = 0.018 + 0.935 * g + 0.018 * sh + 0.018 * hi
    b2 = 0.024 + 0.920 * b + 0.088 * sh - 0.095 * hi
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.05)


def lut_cyber_night_contrast(rgb: np.ndarray) -> np.ndarray:
    """赛博暗夜高反差紫青: obsidian deep shadows, electric violet-indigo darks, sharp cyan mids, neon magenta highs."""
    r = s_curve(rgb[:, 0], 0.44)
    g = s_curve(rgb[:, 1], 0.40)
    b = s_curve(rgb[:, 2], 0.42)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.46 - luma) / 0.46, 0.0, 1.0) ** 1.3
    mid = np.clip(1.0 - np.abs(luma - 0.52) * 2.1, 0.0, 1.0)
    hi = np.clip((luma - 0.58) / 0.42, 0.0, 1.0) ** 1.15

    r2 = 0.006 + 0.965 * r + 0.046 * sh - 0.055 * mid + 0.095 * hi
    g2 = 0.005 + 0.955 * g - 0.036 * sh + 0.055 * mid - 0.030 * hi
    b2 = 0.020 + 0.975 * b + 0.115 * sh + 0.068 * mid + 0.072 * hi
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.26)


def lut_leica_monochrome(rgb: np.ndarray) -> np.ndarray:
    """徕卡高质感黑白银盐 Leica Monochrome: silky orthochromatic-inspired gradation & subtle warm silver fiber print."""
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    # Balanced Leica monochrome luminance favoring rich foliage/skin midtone micro-contrast
    mono = 0.28 * r + 0.56 * g + 0.16 * b
    # Sculpted yet continuous darkroom tone curve preserving fine shadow & highlight texture
    mono = np.power(np.clip(s_curve(mono, 0.28), 1e-6, 1.0), 0.98)
    mono = 0.016 + 0.968 * mono
    mid = np.clip(1.0 - np.abs(mono - 0.5) * 2.0, 0.0, 1.0)
    # Whisper-subtle warm-silver fiber paper tone
    r2 = mono + 0.008 * mid
    g2 = mono + 0.004 * mid
    b2 = mono - 0.006 * mid
    return np.stack([r2, g2, b2], axis=-1)


def lut_summer_sea_blue(rgb: np.ndarray) -> np.ndarray:
    """日系夏日海风通透蓝: airy high-key lift, crisp cerulean/aquamarine blues, sunlit transparent clarity."""
    r = np.power(np.clip(s_curve(rgb[:, 0], 0.16), 1e-6, 1.0), 0.93)
    g = np.power(np.clip(s_curve(rgb[:, 1], 0.16), 1e-6, 1.0), 0.915)
    b = np.power(np.clip(s_curve(rgb[:, 2], 0.18), 1e-6, 1.0), 0.885)

    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.52 - luma) / 0.52, 0.0, 1.0) ** 1.2
    hi = np.clip((luma - 0.55) / 0.45, 0.0, 1.0)
    blue_dom = np.clip(b - np.maximum(r, g) * 0.86, 0.0, 1.0)

    r2 = 0.018 + 0.945 * r - 0.036 * sh + 0.022 * hi - 0.032 * blue_dom
    g2 = 0.024 + 0.955 * g + 0.018 * sh + 0.018 * hi + 0.024 * blue_dom
    b2 = 0.032 + 0.960 * b + 0.062 * sh + 0.010 * hi + 0.055 * blue_dom
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.08)


def lut_wasteland_olive(rgb: np.ndarray) -> np.ndarray:
    """末日废土电影黄绿 Wasteland Olive: gritty desaturated olive shadows, oxidized mustard mids, dusty amber highs."""
    r = s_curve(rgb[:, 0], 0.34)
    g = s_curve(rgb[:, 1], 0.32)
    b = s_curve(rgb[:, 2], 0.30)
    res = _sat(np.stack([r, g, b], axis=-1), 0.74)
    r, g, b = res[:, 0], res[:, 1], res[:, 2]

    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.55 - luma) / 0.55, 0.0, 1.0) ** 1.2
    hi = np.clip((luma - 0.42) / 0.58, 0.0, 1.0) ** 1.1

    r2 = 0.022 + 0.940 * r + 0.008 * sh + 0.058 * hi
    g2 = 0.028 + 0.945 * g + 0.032 * sh + 0.044 * hi
    b2 = 0.016 + 0.880 * b - 0.026 * sh - 0.064 * hi
    return np.stack([r2, g2, b2], axis=-1)


def lut_arctic_ice_cold(rgb: np.ndarray) -> np.ndarray:
    """极地冰雪冷冽蓝银 Arctic Ice Cold: crisp steel-cobalt shadows, cool desaturated silver mids, gleaming ice whites."""
    r = s_curve(rgb[:, 0], 0.28)
    g = s_curve(rgb[:, 1], 0.26)
    b = s_curve(rgb[:, 2], 0.26)
    res = _sat(np.stack([r, g, b], axis=-1), 0.82)
    r, g, b = res[:, 0], res[:, 1], res[:, 2]

    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.56 - luma) / 0.56, 0.0, 1.0) ** 1.25
    hi = np.clip((luma - 0.58) / 0.42, 0.0, 1.0) ** 1.1

    r2 = 0.012 + 0.925 * r - 0.052 * sh + 0.015 * hi
    g2 = 0.018 + 0.955 * g + 0.006 * sh + 0.024 * hi
    b2 = 0.030 + 0.970 * b + 0.082 * sh + 0.032 * hi
    return np.stack([r2, g2, b2], axis=-1)


def lut_vintage_faded_red(rgb: np.ndarray) -> np.ndarray:
    """复古褪色红棕老电影 Vintage Faded Red: lifted warm-sepia matte shadows, aged crimson-brown mids, cream highlights."""
    r = s_curve(rgb[:, 0], 0.16)
    g = s_curve(rgb[:, 1], 0.15)
    b = s_curve(rgb[:, 2], 0.14)
    res = _sat(np.stack([r, g, b], axis=-1), 0.84)
    r, g, b = res[:, 0], res[:, 1], res[:, 2]

    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.52 - luma) / 0.52, 0.0, 1.0) ** 1.25
    mid = np.clip(1.0 - np.abs(luma - 0.50) * 2.0, 0.0, 1.0)
    hi = np.clip((luma - 0.52) / 0.48, 0.0, 1.0)

    # Classic faded Eastmancolor print: lifted burgundy-brown shadows + warm cream roll-off
    r2 = 0.064 + 0.890 * r + 0.042 * sh + 0.048 * mid + 0.024 * hi
    g2 = 0.042 + 0.890 * g + 0.006 * sh - 0.012 * mid + 0.014 * hi
    b2 = 0.038 + 0.865 * b + 0.004 * sh - 0.036 * mid - 0.022 * hi
    return np.stack([r2, g2, b2], axis=-1)


V5_LUTS = [
    ("lut_21_柯达Portra暖肤胶片_KodakPortra400.cube", "Kodak Portra 400 Warm Skin Film", lut_kodak_portra_400),
    ("lut_22_阿莱LogC电影还原_ArriRec709.cube", "ARRI LogC to Rec709 Filmic", lut_arri_rec709),
    ("lut_23_王家卫霓虹绿黄港风_WKW_NeonGreen.cube", "WKW Hong Kong Neon Green", lut_wkw_neon_green),
    ("lut_24_敦煌大漠苍凉橙青_DunhuangDesert.cube", "Dunhuang Desert Orange Teal", lut_dunhuang_desert),
    ("lut_25_赛博暗夜高反差紫青_CyberNightContrast.cube", "Cyber Night High Contrast Violet Cyan", lut_cyber_night_contrast),
    ("lut_26_徕卡高质感黑白银盐_LeicaMonochrome.cube", "Leica Silver Halide Monochrome", lut_leica_monochrome),
    ("lut_27_日系夏日海风通透蓝_SummerSeaBlue.cube", "Japanese Summer Sea Breeze Blue", lut_summer_sea_blue),
    ("lut_28_末日废土电影黄绿_WastelandOlive.cube", "Wasteland Cinema Olive Ochre", lut_wasteland_olive),
    ("lut_29_极地冰雪冷冽蓝银_ArcticIceCold.cube", "Arctic Ice Cold Silver Blue", lut_arctic_ice_cold),
    ("lut_30_复古褪色红棕老电影_VintageFadedRed.cube", "Vintage Faded Red Brown Film", lut_vintage_faded_red),
]


def build_v5_luts() -> list[Path]:
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    out: list[Path] = []
    for fname, title, fn in V5_LUTS:
        dst = LUT_DIR / fname
        write_cube_lut(dst, title, fn)
        out.append(dst)
        print(f"[OK] Wrote 33x33x33 LUT: {dst.name} ({dst.stat().st_size // 1024} KB)")
    return out


def verify_luts_ffmpeg(paths: list[Path]) -> None:
    for lut in paths:
        lines = lut.read_text(encoding="utf-8").splitlines()
        assert len(lines) == 4 + 33 ** 3, f"{lut.name}: expected {4 + 33**3} lines, got {len(lines)}"
        lut_esc = str(lut).replace("\\", "\\\\").replace(":", "\\:")
        res = subprocess.run(
            [
                FFMPEG_BIN,
                "-hide_banner",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                "testsrc=size=160x90:duration=0.1",
                "-vf",
                f"lut3d='{lut_esc}'",
                "-frames:v",
                "1",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"FFmpeg lut3d failed on {lut.name}: {res.stderr.strip()}")
        print(f"[VERIFIED] ffmpeg lut3d OK: {lut.name}")


# ==================== NOISE & PROCEDURAL TEXTURE HELPERS ====================


def fbm_noise(h: int, w: int, octaves: list[tuple[int, float]], seed: int) -> np.ndarray:
    """Fast multi-octave smooth organic value noise via bilinear-upscaled random grids."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    weight_sum = 0.0
    for scale, weight in octaves:
        gh = max(2, h // scale)
        gw = max(2, w // scale)
        grid = rng.uniform(0.0, 1.0, (gh, gw)).astype(np.float32)
        up = np.asarray(Image.fromarray(grid, mode="F").resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32)
        acc += up * weight
        weight_sum += weight
    acc /= max(weight_sum, 1e-6)
    lo, hi = float(acc.min()), float(acc.max())
    return (acc - lo) / max(hi - lo, 1e-6)


def save_rgb_png(arr: np.ndarray, filename: str) -> Path:
    dst = TEX_DIR / filename
    u8 = np.clip(arr, 0.0, 255.0).astype(np.uint8)
    Image.fromarray(u8, mode="RGB").save(dst, format="PNG", optimize=True)
    print(f"[OK] Saved {dst.name} ({u8.shape[1]}x{u8.shape[0]}, {dst.stat().st_size // 1024} KB)")
    return dst


# ==================== 16 HIGH-RES PROCEDURAL TEXTURES & LUMA MATTES (tex_01..tex_16) ====================


def build_tex_01_35mm_fine_grain() -> Path:
    """35mm fine photographic film grain overlay (mid-gray 128 centered for Overlay/Soft Light)."""
    w, h = 1920, 1080
    rng = np.random.default_rng(101)
    # Multi-scale organic silver-halide luma grain + very subtle chroma dye grain
    base_luma = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)
    fine_grain = gaussian_filter(base_luma, sigma=0.55) * 14.5
    micro_clump = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=1.4) * 7.5
    luma_g = fine_grain + micro_clump

    # Very subtle organic film-emulsion RGB dye channel separation
    dr = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.8) * 2.6
    dg = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.8) * 2.2
    db = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.8) * 3.0

    # Gentle organic optical vignette modulation around 128 neutral center
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r2 = ((xx - w / 2) / (w * 0.6)) ** 2 + ((yy - h / 2) / (h * 0.6)) ** 2
    vig = -5.0 * np.clip(r2 - 0.35, 0.0, 1.0)

    out = np.stack([128.0 + luma_g + dr + vig, 128.0 + luma_g + dg + vig, 128.0 + luma_g + db + vig], axis=-1)
    return save_rgb_png(out, "tex_01_35mm细腻电影胶片颗粒叠层_35mmFilmGrain_16x9.png")


def build_tex_02_16mm_heavy_grain() -> Path:
    """16mm heavy organic film grain overlay (9:16, mid-gray 128 centered for Overlay/Soft Light)."""
    w, h = 1080, 1920
    rng = np.random.default_rng(102)
    # Chunkier 16mm halide clumping (upscaled half-res grain + full-res bite)
    half_g = rng.normal(0.0, 1.0, (h // 2, w // 2)).astype(np.float32)
    clump = np.asarray(Image.fromarray(half_g, mode="F").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
    clump = gaussian_filter(clump, sigma=0.85) * 24.0
    fine = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.6) * 14.0
    macro = (fbm_noise(h, w, [(120, 0.6), (40, 0.4)], seed=120) - 0.5) * 18.0
    luma_g = clump + fine + macro

    dr = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=1.1) * 5.2
    dg = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=1.1) * 4.2
    db = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=1.1) * 6.0

    out = np.stack([128.0 + luma_g + dr, 128.0 + luma_g + dg, 128.0 + luma_g + db], axis=-1)
    return save_rgb_png(out, "tex_02_16mm粗犷复古胶片颗粒叠层_16mmHeavyGrain_9x16.png")


def build_tex_03_antique_xuan_paper() -> Path:
    """Antique Chinese Xuan/rice paper texture with organic cloud mottling and delicate mulberry fibers."""
    w, h = 1920, 1080
    rng = np.random.default_rng(103)
    cloud = fbm_noise(h, w, [(220, 0.42), (90, 0.30), (32, 0.18), (10, 0.10)], seed=103)
    fine_pulp = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.7) * 4.5

    # Aged deckle edge warming vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge_d = np.sqrt(((xx - w / 2) / (w * 0.56)) ** 2 + ((yy - h / 2) / (h * 0.56)) ** 2)
    age = np.clip((edge_d - 0.55) / 0.70, 0.0, 1.0) ** 1.6

    r = 238.0 + (cloud - 0.5) * 18.0 - age * 22.0 + fine_pulp
    g = 230.0 + (cloud - 0.5) * 19.0 - age * 26.0 + fine_pulp * 0.95
    b = 212.0 + (cloud - 0.5) * 22.0 - age * 34.0 + fine_pulp * 0.85

    img = Image.fromarray(np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8), mode="RGB")
    # Overlay delicate silk-mulberry Xuan paper fibers
    fib = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fib)
    for _ in range(900):
        x0 = float(rng.uniform(0, w))
        y0 = float(rng.uniform(0, h))
        ang = float(rng.uniform(0, 2 * math.pi))
        length = float(rng.uniform(14, 64))
        pts = []
        for s in range(5):
            t = s / 4.0
            ang += float(rng.uniform(-0.35, 0.35))
            pts.append((x0 + math.cos(ang) * length * t, y0 + math.sin(ang) * length * t))
        if rng.random() < 0.65:
            col = (205, 192, 166, int(rng.integers(24, 62)))
        else:
            col = (252, 248, 238, int(rng.integers(32, 78)))
        fd.line(pts, fill=col, width=1)
    fib = fib.filter(ImageFilter.GaussianBlur(0.6))
    img = Image.alpha_composite(img.convert("RGBA"), fib).convert("RGB")
    return save_rgb_png(np.asarray(img, dtype=np.float32), "tex_03_古风宣纸天然纤维肌理底纹_AntiqueXuanPaper_16x9.png")


def build_tex_04_warm_kraft_paper() -> Path:
    """Warm artisan kraft paper texture with directional pulp grain and natural dark flecks."""
    w, h = 1080, 1920
    rng = np.random.default_rng(104)
    cloud = fbm_noise(h, w, [(180, 0.40), (70, 0.30), (24, 0.20), (8, 0.10)], seed=104)
    # Directional paper-mill pulp streaks (slightly vertical bias)
    raw = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)
    pulp_v = gaussian_filter(raw, sigma=(4.5, 0.7)) * 9.5
    pulp_f = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.75) * 6.5

    # Natural dark kraft wood-pulp flecks
    flecks = (rng.uniform(0.0, 1.0, (h, w)) > 0.9965).astype(np.float32)
    flecks = gaussian_filter(flecks, sigma=0.8) * 145.0

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vig = np.clip(np.sqrt(((xx - w / 2) / (w * 0.58)) ** 2 + ((yy - h / 2) / (h * 0.58)) ** 2) - 0.55, 0.0, 1.0) ** 1.5

    r = 198.0 + (cloud - 0.5) * 26.0 + pulp_v + pulp_f - flecks * 0.85 - vig * 26.0
    g = 160.0 + (cloud - 0.5) * 23.0 + pulp_v * 0.85 + pulp_f * 0.85 - flecks * 0.78 - vig * 24.0
    b = 114.0 + (cloud - 0.5) * 20.0 + pulp_v * 0.70 + pulp_f * 0.72 - flecks * 0.65 - vig * 20.0

    img = Image.fromarray(np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8), mode="RGB")
    fib = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fib)
    for _ in range(1100):
        x0 = float(rng.uniform(0, w))
        y0 = float(rng.uniform(0, h))
        ang = float(rng.normal(math.pi / 2, 0.55))
        length = float(rng.uniform(10, 42))
        col = (128, 94, 58, int(rng.integers(25, 68))) if rng.random() < 0.7 else (228, 198, 158, int(rng.integers(22, 52)))
        fd.line([(x0, y0), (x0 + math.cos(ang) * length, y0 + math.sin(ang) * length)], fill=col, width=1)
    img = Image.alpha_composite(img.convert("RGBA"), fib.filter(ImageFilter.GaussianBlur(0.5))).convert("RGB")
    return save_rgb_png(np.asarray(img, dtype=np.float32), "tex_04_暖调牛皮纸手工复古质感底纹_WarmKraftPaper_9x16.png")


def build_tex_05_brushed_obsidian_metal() -> Path:
    """Dark brushed obsidian metal texture with anisotropic micro-scratches and soft studio specular sheen."""
    w, h = 1920, 1080
    rng = np.random.default_rng(105)
    # Anisotropic horizontal fine brushed streaks
    fine_brush = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=(0.45, 22.0)) * 22.0
    med_brush = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=(1.1, 65.0)) * 18.0
    micro_grain = rng.normal(0.0, 1.8, (h, w)).astype(np.float32)

    # Diagonal architectural metallic sheen band
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h
    diag = np.exp(-((xn * 0.78 + yn * 0.48 - 0.62) / 0.24) ** 2) * 34.0
    diag2 = np.exp(-((xn * 0.75 + yn * 0.45 - 0.25) / 0.16) ** 2) * 14.0
    vig = -12.0 * np.clip(((xn - 0.5) * 1.4) ** 2 + ((yn - 0.5) * 1.4) ** 2, 0.0, 1.0)

    base = 26.0 + diag + diag2 + fine_brush + med_brush + micro_grain + vig
    # Cool graphite-obsidian metallic tint
    r = base * 0.94
    g = base * 0.98
    b = base * 1.06 + 2.0
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_05_深邃黑曜石拉丝金属质感底纹_BrushedObsidianMetal_16x9.png")


def build_tex_06_champagne_gold_foil() -> Path:
    """Luxury champagne gold foil texture with hammered relief normal lighting and metallic lustre."""
    w, h = 1080, 1920
    # Height field combining broad gentle foil folds + crisp hammered dimples + fine metallic micro-crinkles
    h_broad = fbm_noise(h, w, [(220, 0.55), (90, 0.45)], seed=106)
    h_crinkle = np.abs(fbm_noise(h, w, [(48, 0.50), (20, 0.32), (8, 0.18)], seed=206) - 0.5) * 2.0
    height = h_broad * 0.55 + h_crinkle * 0.45

    # Compute surface normals for realistic directional specular gold lighting
    gy, gx = np.gradient(height * 28.0)
    nz = np.ones_like(gx)
    norm = np.sqrt(gx * gx + gy * gy + nz * nz)
    nx, ny, nz = -gx / norm, -gy / norm, nz / norm

    # Dual studio key lights (warm upper-left key + soft champagne lower-right fill)
    l1 = np.array([-0.48, -0.58, 0.66], dtype=np.float32)
    l2 = np.array([0.52, 0.38, 0.76], dtype=np.float32)
    diff1 = np.clip(nx * l1[0] + ny * l1[1] + nz * l1[2], 0.0, 1.0)
    diff2 = np.clip(nx * l2[0] + ny * l2[1] + nz * l2[2], 0.0, 1.0)

    # Specular reflection (view = (0,0,1))
    h1 = l1 + np.array([0.0, 0.0, 1.0], dtype=np.float32)
    h1 /= np.linalg.norm(h1)
    spec1 = np.clip(nx * h1[0] + ny * h1[1] + nz * h1[2], 0.0, 1.0) ** 18.0
    h2 = l2 + np.array([0.0, 0.0, 1.0], dtype=np.float32)
    h2 /= np.linalg.norm(h2)
    spec2 = np.clip(nx * h2[0] + ny * h2[1] + nz * h2[2], 0.0, 1.0) ** 12.0

    # Rich metallic champagne gold ramp (deep antique bronze -> lustrous gold -> platinum champagne specular)
    illum = np.clip(0.24 + 0.56 * diff1 + 0.24 * diff2, 0.0, 1.25)
    sparkle = spec1 * 0.95 + spec2 * 0.40
    rng = np.random.default_rng(306)
    micro = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.5) * 4.5

    r = illum * 218.0 + sparkle * 95.0 + micro
    g = illum * 176.0 + sparkle * 92.0 + micro * 0.9
    b = illum * 102.0 + sparkle * 88.0 + micro * 0.7
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_06_奢华香槟金箔锤纹质感底纹_ChampagneGoldFoil_9x16.png")


def build_tex_07_frosted_glass_noise() -> Path:
    """Frosted glass blur noise texture: silky translucent pastel refraction + ultra-fine frosted etch sparkle."""
    w, h = 1920, 1080
    rng = np.random.default_rng(107)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h

    # Soft diffused light blobs behind frosted glass
    blob1 = np.exp(-(((xn - 0.28) / 0.34) ** 2 + ((yn - 0.32) / 0.42) ** 2))
    blob2 = np.exp(-(((xn - 0.74) / 0.36) ** 2 + ((yn - 0.66) / 0.44) ** 2))
    blob3 = np.exp(-(((xn - 0.52) / 0.40) ** 2 + ((yn - 0.18) / 0.35) ** 2))
    cloud = fbm_noise(h, w, [(260, 0.65), (110, 0.35)], seed=107)

    # Frosted etched glass micro-crystal scatter
    frost = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)
    frost_fine = gaussian_filter(frost, sigma=0.55) * 10.5
    frost_med = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=2.0) * 6.0

    # Cool pearl-mist glass base with gentle cyan/lavender/champagne diffused refractions
    r = 186.0 + blob1 * 28.0 + blob2 * 18.0 + blob3 * 22.0 + (cloud - 0.5) * 18.0 + frost_fine + frost_med
    g = 198.0 + blob1 * 34.0 + blob2 * 22.0 + blob3 * 16.0 + (cloud - 0.5) * 16.0 + frost_fine + frost_med
    b = 212.0 + blob1 * 26.0 + blob2 * 38.0 + blob3 * 26.0 + (cloud - 0.5) * 18.0 + frost_fine + frost_med
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_07_极简磨砂玻璃柔雾噪点质感_FrostedGlassNoise_16x9.png")


def build_tex_08_chromatic_prism_bokeh() -> Path:
    """Chromatic prism optical bokeh texture on deep pure black bg (9:16, Screen/Add blend ready)."""
    w, h = 1080, 1920
    rng = np.random.default_rng(108)
    canvas = np.zeros((h, w, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    palette = [
        (0.20, 0.85, 1.00),  # cyan
        (0.95, 0.42, 0.78),  # prism rose
        (1.00, 0.78, 0.32),  # warm gold
        (0.58, 0.42, 1.00),  # royal violet
        (0.35, 1.00, 0.78),  # mint teal
    ]

    # Soft background atmospheric prism wash (kept near black at edges)
    for cx, cy, sx, sy, col, amp in [
        (w * 0.25, h * 0.30, 360, 480, (0.14, 0.52, 0.78), 38.0),
        (w * 0.78, h * 0.65, 380, 520, (0.72, 0.24, 0.56), 36.0),
        (w * 0.50, h * 0.48, 320, 440, (0.76, 0.56, 0.20), 26.0),
    ]:
        g = np.exp(-(((xx - cx) / sx) ** 2 + ((yy - cy) / sy) ** 2))
        for c in range(3):
            canvas[:, :, c] += g * col[c] * amp

    # Layered optical bokeh discs with realistic chromatic aberration rim dispersion
    for k in range(52):
        cx = float(rng.uniform(40, w - 40))
        cy = float(rng.uniform(60, h - 60))
        rad = float(rng.uniform(28, 165))
        col = palette[k % len(palette)]
        intensity = float(rng.uniform(32, 95)) * (95.0 / (rad + 45.0))

        # Bounding box slice for fast exact rendering
        pad = int(rad * 1.45) + 12
        x0, x1 = max(0, int(cx) - pad), min(w, int(cx) + pad)
        y0, y1 = max(0, int(cy) - pad), min(h, int(cy) + pad)
        sub_x = xx[y0:y1, x0:x1] - cx
        sub_y = yy[y0:y1, x0:x1] - cy

        # Slight radial RGB channel offset for authentic glass prism dispersion
        shift = rad * 0.045
        ang = math.atan2(cy - h / 2, cx - w / 2)
        dx, dy = math.cos(ang) * shift, math.sin(ang) * shift
        offsets = [(dx, dy), (0.0, 0.0), (-dx, -dy)]
        feather = max(4.0, rad * 0.16)

        for ch, (ox, oy) in enumerate(offsets):
            dist = np.sqrt((sub_x - ox) ** 2 + (sub_y - oy) ** 2)
            disc = np.clip((rad - dist) / feather + 0.5, 0.0, 1.0)
            # Authentic lens bokeh bright rim halo
            rim = np.exp(-((dist - rad * 0.86) / (rad * 0.14)) ** 2) * 0.55
            shape = disc * (0.55 + rim)
            canvas[y0:y1, x0:x1, ch] += shape * col[ch] * intensity

    # Soft global optical bloom pass
    bloom = np.stack([gaussian_filter(canvas[:, :, c], sigma=12.0) for c in range(3)], axis=-1)
    canvas = canvas * 0.85 + bloom * 0.45
    return save_rgb_png(canvas, "tex_08_梦幻棱镜彩虹散景光斑纹理_ChromaticPrismBokeh_9x16.png")


def build_tex_09_vintage_scratch_dust() -> Path:
    """Vintage film scratches & dust overlay on pure black bg (16:9, Screen/Add blend ready)."""
    w, h = 1920, 1080
    rng = np.random.default_rng(109)
    img = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(img)

    # Vertical projector film-emulsion scratches (varying length, subtle jitter, warm/silver tone)
    for _ in range(36):
        x = float(rng.uniform(20, w - 20))
        y_start = float(rng.uniform(0, h * 0.45)) if rng.random() < 0.6 else 0.0
        y_end = float(rng.uniform(h * 0.55, h)) if rng.random() < 0.6 else float(h)
        brightness = int(rng.integers(55, 205))
        col = (brightness, int(brightness * 0.97), int(brightness * 0.90))
        pts = []
        steps = 18
        for s in range(steps + 1):
            t = s / steps
            pts.append((x + float(rng.uniform(-1.2, 1.2)), y_start + (y_end - y_start) * t))
        d.line(pts, fill=col, width=1 if rng.random() < 0.8 else 2)

    # Fine dust specks & film emulsion pinholes
    for _ in range(620):
        cx = float(rng.uniform(0, w))
        cy = float(rng.uniform(0, h))
        rad = float(rng.uniform(0.6, 3.2))
        val = int(rng.integers(90, 245))
        d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(val, int(val * 0.98), int(val * 0.92)))

    # Organic curled lint / hair fibers on film gate
    for _ in range(28):
        x0 = float(rng.uniform(40, w - 40))
        y0 = float(rng.uniform(40, h - 40))
        ang = float(rng.uniform(0, 2 * math.pi))
        pts = [(x0, y0)]
        for _seg in range(8):
            ang += float(rng.uniform(-0.55, 0.55))
            step = float(rng.uniform(4.0, 11.0))
            pts.append((pts[-1][0] + math.cos(ang) * step, pts[-1][1] + math.sin(ang) * step))
        val = int(rng.integers(110, 215))
        d.line(pts, fill=(val, val, int(val * 0.94)), width=1)

    # Slight soft blur + subtle subtle dark film gate edge light leak
    arr = np.asarray(img.filter(ImageFilter.GaussianBlur(0.45)), dtype=np.float32)
    arr += gaussian_filter(arr, sigma=2.2) * 0.35
    return save_rgb_png(arr, "tex_09_老电影划痕噪点微尘叠加层_VintageScratchDust_16x9.png")


def build_tex_10_radial_vignette_matte() -> Path:
    """Radial soft optical vignette luma matte (white center -> smooth black edges, 16:9)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = (xx - w * 0.5) / (w * 0.52)
    yn = (yy - h * 0.5) / (h * 0.54)
    r = np.sqrt(xn * xn + yn * yn)
    # Smooth photographic S-falloff from pure white (255) center to deep black (0) corners
    t = np.clip((r - 0.38) / 0.84, 0.0, 1.0)
    smooth = 1.0 - (t * t * (3.0 - 2.0 * t))
    val = np.clip(smooth * 255.0, 0.0, 255.0)
    return save_rgb_png(np.stack([val, val, val], axis=-1), "tex_10_电影四周柔和暗角亮度遮罩_RadialVignetteMatte_16x9.png")


def build_tex_11_ink_brush_horiz_matte() -> Path:
    """Horizontal Chinese ink-brush reveal luma matte with organic dry-brush bristles (飞白) on black."""
    w, h = 1920, 1080
    rng = np.random.default_rng(111)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h

    # Organic undulating brush centerline & tapered width profile
    n_coarse = fbm_noise(h, w, [(160, 0.55), (56, 0.30), (18, 0.15)], seed=111)
    # Horizontal bristle striations (stretched horizontally for brush hair trails)
    bristles = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=(2.2, 42.0))
    bristles = (bristles - bristles.min()) / max(float(bristles.max() - bristles.min()), 1e-6)

    # Main sweeping stroke envelope across frame
    center_y = 0.50 + 0.045 * np.sin(xn * 4.2 + 0.4) + (n_coarse - 0.5) * 0.08
    # Broad expressive body tapering cleanly at left entry and sweeping dry-brush tail at right
    half_h = 0.25 + 0.06 * np.sin(xn * math.pi) - 0.08 * np.clip((xn - 0.72) / 0.28, 0.0, 1.0)
    dist_y = np.abs(yn - center_y) / np.maximum(half_h, 0.05)

    # Horizontal end caps with organic dry-brush feathering
    cap_l = np.clip((xn - 0.045 + (bristles - 0.5) * 0.06) / 0.045, 0.0, 1.0)
    cap_r = np.clip((0.955 - xn + (bristles - 0.5) * 0.12) / 0.085, 0.0, 1.0)

    # Core solid white ink + dry-brush bristle breakups near edges & tail
    edge_noise = (n_coarse - 0.5) * 0.42 + (bristles - 0.5) * 0.55
    mask = np.clip((1.0 - (dist_y + edge_noise * np.clip(dist_y, 0.25, 1.2))) / 0.24, 0.0, 1.0)
    mask *= cap_l * cap_r

    # Add realistic dry-brush streaks (飞白) near right tail
    tail_zone = np.clip((xn - 0.68) / 0.28, 0.0, 1.0)
    mask *= np.clip(1.0 - tail_zone * (1.0 - bristles) * 1.15, 0.0, 1.0)

    # Expressive ink-droplet accents around brush edges
    splat = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(splat)
    for _ in range(85):
        sx = float(rng.uniform(w * 0.08, w * 0.94))
        sy = float(h * 0.5 + rng.normal(0.0, h * 0.25))
        sr = float(rng.uniform(2.5, 14.0))
        sd.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=int(rng.integers(190, 255)))
    splat_arr = np.asarray(splat.filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255.0

    final = np.clip(np.maximum(mask, splat_arr * 0.92), 0.0, 1.0)
    final = gaussian_filter(final, sigma=0.8)
    # Crisp luma contrast with clean pure white core & pure black background
    final = np.clip((final - 0.08) / 0.84, 0.0, 1.0) * 255.0
    return save_rgb_png(np.stack([final, final, final], axis=-1), "tex_11_水墨毛笔横向飞白展开遮罩_InkBrushHorizMatte_16x9.png")


def build_tex_12_ink_brush_vert_matte() -> Path:
    """Vertical Chinese ink-brush reveal luma matte (9:16) with organic dry-brush bristles on black."""
    w, h = 1080, 1920
    rng = np.random.default_rng(112)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h

    n_coarse = fbm_noise(h, w, [(160, 0.55), (56, 0.30), (18, 0.15)], seed=112)
    bristles = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=(46.0, 2.2))
    bristles = (bristles - bristles.min()) / max(float(bristles.max() - bristles.min()), 1e-6)

    center_x = 0.50 + 0.045 * np.sin(yn * 4.0 - 0.3) + (n_coarse - 0.5) * 0.08
    half_w = 0.28 + 0.06 * np.sin(yn * math.pi) - 0.09 * np.clip((yn - 0.72) / 0.28, 0.0, 1.0)
    dist_x = np.abs(xn - center_x) / np.maximum(half_w, 0.05)

    cap_t = np.clip((yn - 0.04 + (bristles - 0.5) * 0.05) / 0.045, 0.0, 1.0)
    cap_b = np.clip((0.96 - yn + (bristles - 0.5) * 0.11) / 0.085, 0.0, 1.0)

    edge_noise = (n_coarse - 0.5) * 0.42 + (bristles - 0.5) * 0.55
    mask = np.clip((1.0 - (dist_x + edge_noise * np.clip(dist_x, 0.25, 1.2))) / 0.24, 0.0, 1.0)
    mask *= cap_t * cap_b

    tail_zone = np.clip((yn - 0.68) / 0.28, 0.0, 1.0)
    mask *= np.clip(1.0 - tail_zone * (1.0 - bristles) * 1.15, 0.0, 1.0)

    splat = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(splat)
    for _ in range(85):
        sx = float(w * 0.5 + rng.normal(0.0, w * 0.26))
        sy = float(rng.uniform(h * 0.08, h * 0.94))
        sr = float(rng.uniform(2.5, 13.0))
        sd.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=int(rng.integers(190, 255)))
    splat_arr = np.asarray(splat.filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255.0

    final = np.clip(np.maximum(mask, splat_arr * 0.92), 0.0, 1.0)
    final = gaussian_filter(final, sigma=0.8)
    final = np.clip((final - 0.08) / 0.84, 0.0, 1.0) * 255.0
    return save_rgb_png(np.stack([final, final, final], axis=-1), "tex_12_水墨毛笔竖向飞白展开遮罩_InkBrushVertMatte_9x16.png")


def build_tex_13_torn_paper_split_matte() -> Path:
    """Torn-paper horizontal split luma matte (pure white top / pure black bottom with organic fibrous jagged edge)."""
    w, h = 1920, 1080
    rng = np.random.default_rng(113)
    # 1D multi-octave jagged torn-paper seam across width
    x_idx = np.linspace(0.0, 1.0, w, dtype=np.float32)

    def noise_1d(n_pts: int, amp: float) -> np.ndarray:
        pts = rng.uniform(-1.0, 1.0, n_pts).astype(np.float32)
        xp = np.linspace(0.0, 1.0, n_pts, dtype=np.float32)
        return np.interp(x_idx, xp, pts) * amp

    seam_y = (
        h * 0.50
        + noise_1d(9, 44.0)
        + noise_1d(28, 22.0)
        + noise_1d(85, 11.0)
        + noise_1d(260, 4.8)
        + noise_1d(720, 2.0)
    )
    # Secondary inner paper-fiber bevel width for realistic fibrous torn edge
    bevel_w = 10.0 + np.abs(noise_1d(45, 9.0) + noise_1d(180, 4.5))
    fiber_tex = fbm_noise(h, w, [(16, 0.6), (5, 0.4)], seed=213)

    yy = np.arange(h, dtype=np.float32)[:, None]
    dist = seam_y[None, :] - yy  # >0 above seam (white), <0 below seam (black)

    # Clean anti-aliased jagged cut + delicate fibrous semi-translucent deckle strip along the tear
    main_edge = np.clip((dist + (fiber_tex - 0.5) * 4.5) / 2.2 + 0.5, 0.0, 1.0)
    fringe = np.clip((dist + bevel_w[None, :] + (fiber_tex - 0.5) * 8.0) / 3.0 + 0.5, 0.0, 1.0)
    matte = np.clip(main_edge * 0.82 + fringe * 0.18 * (0.45 + 0.55 * fiber_tex), 0.0, 1.0)
    # Ensure top & bottom far from tear are strictly pure 255 & 0
    matte = np.where(dist > 36.0, 1.0, np.where(dist < -36.0, 0.0, matte)) * 255.0
    return save_rgb_png(np.stack([matte, matte, matte], axis=-1), "tex_13_手撕纸张横向锯齿分屏遮罩_TornPaperSplitMatte_16x9.png")


def _render_rounded_grid_matte(w: int, h: int, boxes: list[tuple[int, int, int, int]], radius: int, filename: str) -> Path:
    """Render supersampled anti-aliased pure white viewports on pure black ground for Luma Matte."""
    S = 2
    canvas = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(canvas)
    for (x0, y0, x1, y1) in boxes:
        d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), radius=radius * S, fill=255)
    out = canvas.resize((w, h), Image.Resampling.LANCZOS).convert("RGB")
    return save_rgb_png(np.asarray(out, dtype=np.float32), filename)


def build_tex_14_dual_split_vert_matte() -> Path:
    """2-panel vertical split-screen matte (9:16, 1080x1920, two rounded white panes on pure black)."""
    w, h = 1080, 1920
    pad, gap = 36, 32
    ph = (h - pad * 2 - gap) // 2
    boxes = [
        (pad, pad, w - pad, pad + ph),
        (pad, pad + ph + gap, w - pad, h - pad),
    ]
    return _render_rounded_grid_matte(w, h, boxes, radius=28, filename="tex_14_竖屏双分屏上下对比亮度遮罩_DualSplitVerticalMatte_9x16.png")


def build_tex_15_triple_column_matte() -> Path:
    """3-column showcase grid luma matte (16:9, 1920x1080, three crisp equal white columns on black)."""
    w, h = 1920, 1080
    pad, gap = 40, 28
    cw = (w - pad * 2 - gap * 2) // 3
    boxes = [
        (pad + i * (cw + gap), pad, pad + i * (cw + gap) + cw, h - pad)
        for i in range(3)
    ]
    return _render_rounded_grid_matte(w, h, boxes, radius=24, filename="tex_15_三列竖格展示分屏亮度遮罩_TripleColumnMatte_16x9.png")


def build_tex_16_quad_comparison_matte() -> Path:
    """4-quadrant comparison frame luma matte (16:9, 1920x1080, 2x2 rounded white panes on black)."""
    w, h = 1920, 1080
    pad, gap = 36, 26
    cw = (w - pad * 2 - gap) // 2
    ch = (h - pad * 2 - gap) // 2
    boxes = [
        (pad + c * (cw + gap), pad + r * (ch + gap), pad + c * (cw + gap) + cw, pad + r * (ch + gap) + ch)
        for r in range(2)
        for c in range(2)
    ]
    return _render_rounded_grid_matte(w, h, boxes, radius=22, filename="tex_16_四宫格四象限对比亮度遮罩_QuadComparisonMatte_16x9.png")


def build_all_textures() -> list[Path]:
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    builders = [
        build_tex_01_35mm_fine_grain,
        build_tex_02_16mm_heavy_grain,
        build_tex_03_antique_xuan_paper,
        build_tex_04_warm_kraft_paper,
        build_tex_05_brushed_obsidian_metal,
        build_tex_06_champagne_gold_foil,
        build_tex_07_frosted_glass_noise,
        build_tex_08_chromatic_prism_bokeh,
        build_tex_09_vintage_scratch_dust,
        build_tex_10_radial_vignette_matte,
        build_tex_11_ink_brush_horiz_matte,
        build_tex_12_ink_brush_vert_matte,
        build_tex_13_torn_paper_split_matte,
        build_tex_14_dual_split_vert_matte,
        build_tex_15_triple_column_matte,
        build_tex_16_quad_comparison_matte,
    ]
    paths = [fn() for fn in builders]
    return paths


def verify_textures(paths: list[Path]) -> None:
    assert len(paths) == 16, f"Expected 16 textures, got {len(paths)}"
    for p in paths:
        assert p.exists() and p.stat().st_size >= 10_000, f"Texture missing or too small: {p.name}"
        exp = (1080, 1920) if "9x16" in p.name else (1920, 1080)
        with Image.open(p) as im:
            assert im.size == exp, f"{p.name}: size {im.size} != {exp}"
            assert im.mode == "RGB", f"{p.name}: mode {im.mode} != RGB"
            arr = np.asarray(im, dtype=np.float32)
            std = float(arr.std())
            assert std > 2.5, f"{p.name}: flat/empty image (std={std:.2f})"
            print(f"[VERIFIED] {p.name}: {im.size} RGB std={std:.1f} min={int(arr.min())} max={int(arr.max())}")


def main() -> None:
    lut_paths = build_v5_luts()
    verify_luts_ffmpeg(lut_paths)
    tex_paths = build_all_textures()
    verify_textures(tex_paths)
    print(f"[DONE] Generated & verified {len(lut_paths)} V5 .cube LUTs (lut_21..30) and {len(tex_paths)} textures/mattes (tex_01..16).")


if __name__ == "__main__":
    main()
