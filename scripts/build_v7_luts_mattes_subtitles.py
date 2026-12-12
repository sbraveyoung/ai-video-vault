#!/usr/bin/env python3
"""Round 5 (V7): Generate 15 cinema LUTs (lut_31..45), 16 procedural textures/light-leaks/mattes (tex_31..46), and 8 kinetic subtitle & FFmpeg preset suites (preset_01..08)."""

from __future__ import annotations

import json
import math
import re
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
from build_v5_luts_and_textures import _sat, fbm_noise, save_rgb_png

LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"
TEX_DIR = ROOT / "10_textures_and_mattes_质感底纹与遮罩"
SUB_DIR = ROOT / "12_subtitle_styles_and_presets_字幕样式与剪辑预设"
FFMPEG_BIN = "/opt/homebrew/bin/ffmpeg"


# ==================== PART 1: 15 NEW 33x33x33 .CUBE CINEMA LUTS (lut_31..lut_45) ====================


def lut_hollywood_heavy_teal_orange(rgb: np.ndarray) -> np.ndarray:
    """青橙好莱坞重度电影: punchy blockbuster contrast, deep teal shadows, blazing amber-orange highlights."""
    r = s_curve(rgb[:, 0], 0.36)
    g = s_curve(rgb[:, 1], 0.32)
    b = s_curve(rgb[:, 2], 0.34)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.54 - luma) / 0.54, 0.0, 1.0) ** 1.25
    hi = np.clip((luma - 0.38) / 0.62, 0.0, 1.0) ** 1.15
    r2 = 0.008 + 0.960 * r - 0.110 * sh + 0.125 * hi
    g2 = 0.014 + 0.955 * g + 0.036 * sh + 0.032 * hi
    b2 = 0.022 + 0.945 * b + 0.130 * sh - 0.115 * hi
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.20)


def lut_guofeng_gongbi_jade(rgb: np.ndarray) -> np.ndarray:
    """古风工笔画低饱和青绿: classical Song mineral pigment muted malachite-jade & silk parchment highlights."""
    r = s_curve(rgb[:, 0], 0.14)
    g = s_curve(rgb[:, 1], 0.14)
    b = s_curve(rgb[:, 2], 0.12)
    res = _sat(np.stack([r, g, b], axis=-1), 0.80)
    r, g, b = res[:, 0], res[:, 1], res[:, 2]
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.52 - luma) / 0.52, 0.0, 1.0) ** 1.2
    hi = np.clip((luma - 0.52) / 0.48, 0.0, 1.0)
    r2 = 0.034 + 0.925 * r - 0.035 * sh + 0.045 * hi
    g2 = 0.042 + 0.935 * g + 0.036 * sh + 0.032 * hi
    b2 = 0.038 + 0.915 * b + 0.022 * sh - 0.018 * hi
    return np.stack([r2, g2, b2], axis=-1)


def lut_xianxia_ethereal_cyan_white(rgb: np.ndarray) -> np.ndarray:
    """仙侠云海柔光青白: airy celestial bright whites, soft jade-cyan midtones, serene silver mist shadows."""
    r = np.power(np.clip(s_curve(rgb[:, 0], 0.14), 1e-6, 1.0), 0.92)
    g = np.power(np.clip(s_curve(rgb[:, 1], 0.14), 1e-6, 1.0), 0.90)
    b = np.power(np.clip(s_curve(rgb[:, 2], 0.14), 1e-6, 1.0), 0.89)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.55 - luma) / 0.55, 0.0, 1.0) ** 1.2
    hi = np.clip((luma - 0.56) / 0.44, 0.0, 1.0)
    r2 = 0.028 + 0.935 * r - 0.040 * sh + 0.036 * hi
    g2 = 0.038 + 0.945 * g + 0.022 * sh + 0.038 * hi
    b2 = 0.046 + 0.950 * b + 0.048 * sh + 0.042 * hi
    return _sat(np.stack([r2, g2, b2], axis=-1), 0.90)


def lut_cyber_neon_pink_cyan(rgb: np.ndarray) -> np.ndarray:
    """赛博霓虹粉青高饱和: ultra-vivid cyberpunk electric cyan shadows & hot neon magenta-pink highlights."""
    r = s_curve(rgb[:, 0], 0.36)
    g = s_curve(rgb[:, 1], 0.32)
    b = s_curve(rgb[:, 2], 0.36)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.50 - luma) / 0.50, 0.0, 1.0) ** 1.25
    hi = np.clip((luma - 0.48) / 0.52, 0.0, 1.0) ** 1.15
    r2 = 0.006 + 0.970 * r - 0.055 * sh + 0.115 * hi
    g2 = 0.014 + 0.940 * g + 0.072 * sh - 0.048 * hi
    b2 = 0.024 + 0.975 * b + 0.120 * sh + 0.095 * hi
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.32)


def lut_executive_grey_black_gold(rgb: np.ndarray) -> np.ndarray:
    """高级灰黑金商务: refined desaturated architectural slate-grey darks with champagne-gold highlight luxury."""
    r = s_curve(rgb[:, 0], 0.28)
    g = s_curve(rgb[:, 1], 0.28)
    b = s_curve(rgb[:, 2], 0.28)
    res = _sat(np.stack([r, g, b], axis=-1), 0.68)
    r, g, b = res[:, 0], res[:, 1], res[:, 2]
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.46 - luma) / 0.46, 0.0, 1.0) ** 1.3
    hi = np.clip((luma - 0.48) / 0.52, 0.0, 1.0) ** 1.1
    r2 = 0.012 + 0.955 * r - 0.018 * sh + 0.068 * hi
    g2 = 0.014 + 0.952 * g - 0.010 * sh + 0.044 * hi
    b2 = 0.018 + 0.940 * b + 0.012 * sh - 0.036 * hi
    return np.stack([r2, g2, b2], axis=-1)


def lut_japanese_airy_light_blue(rgb: np.ndarray) -> np.ndarray:
    """日系清透淡蓝胶片: Hamada-style pastel high-key light blue airiness, clean milky highlights, soft shadows."""
    r = np.power(np.clip(s_curve(rgb[:, 0], 0.10), 1e-6, 1.0), 0.91)
    g = np.power(np.clip(s_curve(rgb[:, 1], 0.10), 1e-6, 1.0), 0.895)
    b = np.power(np.clip(s_curve(rgb[:, 2], 0.11), 1e-6, 1.0), 0.865)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.58 - luma) / 0.58, 0.0, 1.0) ** 1.15
    r2 = 0.034 + 0.925 * r - 0.032 * sh
    g2 = 0.042 + 0.935 * g + 0.008 * sh
    b2 = 0.056 + 0.935 * b + 0.052 * sh
    return _sat(np.stack([r2, g2, b2], axis=-1), 0.88)


def lut_warm_honey_cream_skin(rgb: np.ndarray) -> np.ndarray:
    """暖阳蜂蜜奶油人像: soft flattering golden-honey warmth, lifted creamy shadows, smooth highlight roll-off."""
    r = np.power(np.clip(s_curve(rgb[:, 0], 0.15), 1e-6, 1.0), 0.925)
    g = np.power(np.clip(s_curve(rgb[:, 1], 0.14), 1e-6, 1.0), 0.940)
    b = np.power(np.clip(s_curve(rgb[:, 2], 0.13), 1e-6, 1.0), 0.975)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mid = np.clip(1.0 - np.abs(luma - 0.54) * 1.9, 0.0, 1.0)
    hi = np.clip((luma - 0.56) / 0.44, 0.0, 1.0)
    r2 = 0.032 + 0.940 * r + 0.052 * mid + 0.026 * hi
    g2 = 0.028 + 0.938 * g + 0.026 * mid + 0.016 * hi
    b2 = 0.024 + 0.920 * b - 0.032 * mid - 0.018 * hi
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.02)


def lut_gothic_dark_cold_cyan(rgb: np.ndarray) -> np.ndarray:
    """哥特暗黑冷青低光: brooding low-key Gothic darks with icy cyan-slate shadows & controlled silver highs."""
    r = np.power(np.clip(s_curve(rgb[:, 0], 0.40), 1e-6, 1.0), 1.12)
    g = np.power(np.clip(s_curve(rgb[:, 1], 0.38), 1e-6, 1.0), 1.08)
    b = np.power(np.clip(s_curve(rgb[:, 2], 0.38), 1e-6, 1.0), 1.04)
    res = _sat(np.stack([r, g, b], axis=-1), 0.76)
    r, g, b = res[:, 0], res[:, 1], res[:, 2]
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.55 - luma) / 0.55, 0.0, 1.0) ** 1.2
    r2 = 0.005 + 0.895 * r - 0.048 * sh
    g2 = 0.012 + 0.930 * g + 0.014 * sh
    b2 = 0.020 + 0.955 * b + 0.062 * sh
    return np.stack([r2, g2, b2], axis=-1)


def lut_retro_vhs_faded_green(rgb: np.ndarray) -> np.ndarray:
    """复古VHS磁带褪色偏绿: analog 80s/90s VHS faded low-contrast greenish shadows & muted warm-magenta highs."""
    r = s_curve(rgb[:, 0], 0.08)
    g = s_curve(rgb[:, 1], 0.08)
    b = s_curve(rgb[:, 2], 0.08)
    res = _sat(np.stack([r, g, b], axis=-1), 0.82)
    r, g, b = res[:, 0], res[:, 1], res[:, 2]
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.54 - luma) / 0.54, 0.0, 1.0) ** 1.15
    hi = np.clip((luma - 0.52) / 0.48, 0.0, 1.0)
    r2 = 0.042 + 0.880 * r - 0.024 * sh + 0.048 * hi
    g2 = 0.064 + 0.885 * g + 0.050 * sh - 0.012 * hi
    b2 = 0.050 + 0.865 * b + 0.018 * sh + 0.022 * hi
    return np.stack([r2, g2, b2], axis=-1)


def lut_desert_molten_gold_contrast(rgb: np.ndarray) -> np.ndarray:
    """大漠鎏金高反差: dramatic high-contrast epic desert gold with deep espresso blacks & molten sunlit peaks."""
    r = s_curve(rgb[:, 0], 0.42)
    g = s_curve(rgb[:, 1], 0.38)
    b = s_curve(rgb[:, 2], 0.36)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.42 - luma) / 0.42, 0.0, 1.0) ** 1.3
    hi = np.clip((luma - 0.40) / 0.60, 0.0, 1.0) ** 1.1
    r2 = 0.008 + 0.965 * r + 0.016 * sh + 0.115 * hi
    g2 = 0.006 + 0.945 * g - 0.008 * sh + 0.052 * hi
    b2 = 0.004 + 0.880 * b - 0.016 * sh - 0.095 * hi
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.18)


def lut_nordic_deep_forest_green(rgb: np.ndarray) -> np.ndarray:
    """北欧森系墨绿深沉: deep Scandinavian pine & moss richness, moody dark slate shadows, calm muted warmth."""
    r = s_curve(rgb[:, 0], 0.26)
    g = s_curve(rgb[:, 1], 0.24)
    b = s_curve(rgb[:, 2], 0.24)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.58 - luma) / 0.58, 0.0, 1.0) ** 1.2
    green_dom = np.clip(g - np.maximum(r, b) * 0.85, 0.0, 1.0)
    r2 = 0.010 + 0.910 * r - 0.055 * sh - 0.040 * green_dom
    g2 = 0.018 + 0.940 * g + 0.025 * sh + 0.032 * green_dom
    b2 = 0.016 + 0.905 * b + 0.018 * sh - 0.015 * green_dom
    return _sat(np.stack([r2, g2, b2], axis=-1), 0.86)


def lut_autumn_crimson_amber(rgb: np.ndarray) -> np.ndarray:
    """秋日红枫暖琥珀: blazing crimson maple & glowing golden-amber foliage with crisp cool shadow depth."""
    r = s_curve(rgb[:, 0], 0.26)
    g = s_curve(rgb[:, 1], 0.24)
    b = s_curve(rgb[:, 2], 0.24)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.44 - luma) / 0.44, 0.0, 1.0) ** 1.3
    mid_hi = np.clip((luma - 0.30) / 0.70, 0.0, 1.0)
    warm_dom = np.clip(r - b, 0.0, 1.0)
    r2 = 0.014 + 0.960 * r - 0.020 * sh + 0.088 * mid_hi + 0.048 * warm_dom
    g2 = 0.014 + 0.940 * g - 0.008 * sh + 0.016 * mid_hi - 0.018 * warm_dom
    b2 = 0.020 + 0.910 * b + 0.042 * sh - 0.078 * mid_hi - 0.032 * warm_dom
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.16)


def lut_underwater_aqua_clarity(rgb: np.ndarray) -> np.ndarray:
    """水下蓝绿通透校正: restores subtle coral-warmth while shifting murky green cast to crystal turquoise-cobalt."""
    r = np.power(np.clip(s_curve(rgb[:, 0], 0.22), 1e-6, 1.0), 0.92)
    g = s_curve(rgb[:, 1], 0.22)
    b = np.power(np.clip(s_curve(rgb[:, 2], 0.24), 1e-6, 1.0), 0.93)
    # Gently counteract greenish water absorption while boosting sapphire-aqua clarity
    r2 = 0.012 + 1.045 * r - 0.030 * g
    g2 = 0.010 + 0.965 * g + 0.025 * b
    b2 = 0.020 + 1.055 * b - 0.022 * g
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.14)


def lut_editorial_magazine_bw(rgb: np.ndarray) -> np.ndarray:
    """极简高对比杂志黑白: crisp high-fashion monochrome with graphic obsidian blacks & gleaming editorial whites."""
    mono = 0.32 * rgb[:, 0] + 0.56 * rgb[:, 1] + 0.12 * rgb[:, 2]
    mono = s_curve(mono, 0.54)
    mono = np.power(np.clip(mono, 1e-6, 1.0), 0.96)
    # Clean crisp graphic black-and-white endpoints
    mono = np.clip((mono - 0.025) / 0.950, 0.0, 1.0)
    return np.stack([mono, mono, mono], axis=-1)


def lut_dreamy_romantic_violet_gold(rgb: np.ndarray) -> np.ndarray:
    """梦幻柔焦浪漫紫金: poetic lavender-violet shadows meeting warm champagne-peach twilight highlights."""
    r = s_curve(rgb[:, 0], 0.16)
    g = s_curve(rgb[:, 1], 0.16)
    b = s_curve(rgb[:, 2], 0.16)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.52 - luma) / 0.52, 0.0, 1.0) ** 1.25
    hi = np.clip((luma - 0.48) / 0.52, 0.0, 1.0) ** 1.1
    r2 = 0.036 + 0.935 * r + 0.042 * sh + 0.068 * hi
    g2 = 0.024 + 0.930 * g - 0.024 * sh + 0.034 * hi
    b2 = 0.048 + 0.930 * b + 0.082 * sh - 0.042 * hi
    return _sat(np.stack([r2, g2, b2], axis=-1), 1.04)


V7_LUTS = [
    ("lut_31_青橙好莱坞重度电影_HollywoodHeavyTealOrange.cube", "Hollywood Heavy Teal and Orange", lut_hollywood_heavy_teal_orange),
    ("lut_32_古风工笔画低饱和青绿_GuofengGongbiJade.cube", "Guofeng Gongbi Mineral Jade", lut_guofeng_gongbi_jade),
    ("lut_33_仙侠云海柔光青白_XianxiaEtherealCyanWhite.cube", "Xianxia Ethereal Cyan White", lut_xianxia_ethereal_cyan_white),
    ("lut_34_赛博霓虹粉青高饱和_CyberNeonPinkCyan.cube", "Cyber Neon Pink Cyan HighSat", lut_cyber_neon_pink_cyan),
    ("lut_35_高级灰黑金商务_ExecutiveGreyBlackGold.cube", "Executive Slate Grey Black Gold", lut_executive_grey_black_gold),
    ("lut_36_日系清透淡蓝胶片_JapaneseAiryLightBlue.cube", "Japanese Airy Light Blue Film", lut_japanese_airy_light_blue),
    ("lut_37_暖阳蜂蜜奶油人像_WarmHoneyCreamSkin.cube", "Warm Honey Cream Skin Friendly", lut_warm_honey_cream_skin),
    ("lut_38_哥特暗黑冷青低光_GothicDarkColdCyan.cube", "Gothic Dark Cold Cyan LowKey", lut_gothic_dark_cold_cyan),
    ("lut_39_复古VHS磁带褪色偏绿_RetroVHSFadedGreen.cube", "Retro VHS Faded Green Tape", lut_retro_vhs_faded_green),
    ("lut_40_大漠鎏金高反差_DesertMoltenGoldContrast.cube", "Desert Molten Gold High Contrast", lut_desert_molten_gold_contrast),
    ("lut_41_北欧森系墨绿深沉_NordicDeepForestGreen.cube", "Nordic Deep Forest Emerald", lut_nordic_deep_forest_green),
    ("lut_42_秋日红枫暖琥珀_AutumnCrimsonAmber.cube", "Autumn Crimson Maple Amber", lut_autumn_crimson_amber),
    ("lut_43_水下蓝绿通透校正_UnderwaterAquaClarity.cube", "Underwater Aqua Clarity Correction", lut_underwater_aqua_clarity),
    ("lut_44_极简高对比杂志黑白_EditorialMagazineBW.cube", "Editorial Magazine High Contrast BW", lut_editorial_magazine_bw),
    ("lut_45_梦幻柔焦浪漫紫金_DreamyRomanticVioletGold.cube", "Dreamy Romantic Violet Gold", lut_dreamy_romantic_violet_gold),
]


def build_v7_luts() -> list[Path]:
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for fname, title, fn in V7_LUTS:
        dst = LUT_DIR / fname
        write_cube_lut(dst, title, fn)
        lines = dst.read_text(encoding="utf-8").splitlines()
        assert len(lines) == 4 + 33 ** 3, f"{dst.name}: invalid line count {len(lines)}"
        lut_esc = str(dst).replace("\\", "\\\\").replace(":", "\\:")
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
            raise RuntimeError(f"FFmpeg lut3d failed on {dst.name}: {res.stderr.strip()}")
        print(f"[VERIFIED] {dst.name} ({dst.stat().st_size // 1024} KB, ffmpeg lut3d OK)")
        paths.append(dst)
    return paths


# ==================== PART 2: 16 NEW PROCEDURAL TEXTURES, LIGHT LEAKS & LUMA MATTES (tex_31..tex_46) ====================


def build_tex_31_warm_sunset_anamorphic() -> Path:
    """Warm sunset golden-amber anamorphic lens streak on pure black (16:9, Screen/Add ready)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.62, h * 0.44
    dx, dy = xx - cx, yy - cy
    dist = np.sqrt(dx * dx + dy * dy)
    canvas = np.zeros((h, w, 3), dtype=np.float32)

    s_sharp = np.exp(-(dy * dy) / (2.0 * 3.2 ** 2)) * np.exp(-np.abs(dx) / 760.0)
    s_mid = np.exp(-(dy * dy) / (2.0 * 14.0 ** 2)) * np.exp(-np.abs(dx) / 620.0)
    s_wide = np.exp(-(dy * dy) / (2.0 * 52.0 ** 2)) * np.exp(-np.abs(dx) / 740.0) * 0.45
    core = np.exp(-(dist ** 2) / (2.0 * 40.0 ** 2))
    halo = np.exp(-(dist ** 2) / (2.0 * 240.0 ** 2)) * 0.62

    canvas[:, :, 0] += s_sharp * 255 + s_mid * 255 + s_wide * 235 + core * 255 + halo * 240
    canvas[:, :, 1] += s_sharp * 235 + s_mid * 165 + s_wide * 120 + core * 238 + halo * 125
    canvas[:, :, 2] += s_sharp * 185 + s_mid * 65 + s_wide * 35 + core * 195 + halo * 38

    for t, rad, col, amp in [
        (0.42, 86.0, (1.00, 0.62, 0.22), 54.0),
        (0.85, 138.0, (0.95, 0.36, 0.18), 40.0),
        (1.28, 62.0, (1.00, 0.82, 0.40), 52.0),
        (-0.48, 92.0, (0.95, 0.48, 0.26), 36.0),
    ]:
        gx = w * 0.5 + (w * 0.5 - cx) * t * 1.45
        gy = h * 0.5 + (h * 0.5 - cy) * t * 1.45
        gd = np.sqrt((xx - gx) ** 2 + (yy - gy) ** 2)
        ring = np.exp(-((gd - rad) / (rad * 0.16)) ** 2) * 0.65 + np.clip((rad - gd) / (rad * 0.3), 0.0, 1.0) * 0.24
        for c in range(3):
            canvas[:, :, c] += ring * col[c] * amp
    return save_rgb_png(canvas, "tex_31_暖阳落日变形镜头光晕拉丝_WarmSunsetAnamorphic_16x9.png")


def build_tex_32_cyan_scifi_prism_flare() -> Path:
    """Cyan sci-fi prism dispersion flare on pure black (9:16, Screen/Add ready)."""
    w, h = 1080, 1920
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.50, h * 0.36
    dx, dy = xx - cx, yy - cy
    dist = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)

    canvas = np.zeros((h, w, 3), dtype=np.float32)
    # Slanted futuristic cyan/violet prism beam + crisp diamond star rays
    theta = math.radians(-26.0)
    u = dx * math.cos(theta) + dy * math.sin(theta)
    v = -dx * math.sin(theta) + dy * math.cos(theta)
    beam_c = np.exp(-(v * v) / (2.0 * 14.0 ** 2)) * np.exp(-np.abs(u) / 540.0)
    beam_r = np.exp(-((v - 18.0) ** 2) / (2.0 * 24.0 ** 2)) * np.exp(-np.abs(u) / 480.0) * 0.65
    beam_b = np.exp(-((v + 18.0) ** 2) / (2.0 * 24.0 ** 2)) * np.exp(-np.abs(u) / 520.0) * 0.85

    core = np.exp(-(dist ** 2) / (2.0 * 30.0 ** 2))
    halo = np.exp(-(dist ** 2) / (2.0 * 220.0 ** 2)) * 0.58
    rays = (np.abs(np.cos(ang * 2.0 + 0.45)) ** 24.0) * np.exp(-dist / 360.0) * 0.85
    # Concentric prismatic ring wave
    ring = np.exp(-((dist - 240.0) / 14.0) ** 2) * 0.42
    ring2 = np.exp(-((dist - 380.0) / 22.0) ** 2) * 0.25

    canvas[:, :, 0] += beam_r * 195 + beam_c * 45 + core * 230 + halo * 35 + rays * 120 + ring * 140 + ring2 * 90
    canvas[:, :, 1] += beam_c * 240 + beam_b * 110 + core * 255 + halo * 185 + rays * 235 + ring * 210 + ring2 * 140
    canvas[:, :, 2] += beam_c * 255 + beam_b * 255 + beam_r * 210 + core * 255 + halo * 255 + rays * 255 + ring * 255 + ring2 * 255
    return save_rgb_png(canvas, "tex_32_赛博青蓝棱镜光效眩光_CyanSciFiPrismFlare_9x16.png")


def build_tex_33_vintage_rainbow_light_leak() -> Path:
    """Vintage 35mm film rainbow light leak burn on pure black (16:9, Screen/Add ready)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h
    warp = fbm_noise(h, w, [(320, 0.65), (120, 0.35)], seed=333)

    canvas = np.zeros((h, w, 3), dtype=np.float32)
    # Flowing analog light-leak lobes sweeping from left & right film gate edges
    blobs = [
        (0.06, 0.48, 0.24, 0.62, (1.00, 0.24, 0.10), 230.0),  # fiery scarlet burn
        (0.18, 0.56, 0.26, 0.54, (1.00, 0.62, 0.14), 205.0),  # warm tangerine-gold
        (0.32, 0.42, 0.22, 0.46, (1.00, 0.88, 0.36), 125.0),  # golden yellow feather
        (0.88, 0.34, 0.24, 0.52, (0.86, 0.22, 0.72), 165.0),  # vintage magenta edge leak
        (0.95, 0.68, 0.22, 0.48, (0.18, 0.76, 0.96), 130.0),  # prism cyan tail
    ]
    for bx, by, sx, sy, col, amp in blobs:
        g = np.exp(-(((xn - bx + (warp - 0.5) * 0.16) / sx) ** 2 + ((yn - by + (warp - 0.5) * 0.14) / sy) ** 2))
        for c in range(3):
            canvas[:, :, c] += g * col[c] * amp
    # Subtle analog emulsion grain
    rng = np.random.default_rng(334)
    grain = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.7) * 5.0
    canvas = np.where(canvas > 4.0, canvas + grain[:, :, None], canvas)
    return save_rgb_png(canvas, "tex_33_复古胶片彩虹漏光烧灼叠加_VintageRainbowLightLeak_16x9.png")


def build_tex_34_aged_silk_brocade() -> Path:
    """Aged antique silk brocade woven damask texture (9:16)."""
    w, h = 1080, 1920
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # Fine silk warp & weft satin sheen threads
    warp_t = np.sin(xx * math.pi * 0.5) * 0.5 + 0.5
    weft_t = np.sin(yy * math.pi * 0.5) * 0.5 + 0.5

    # Classical Chinese interlocking lattice-cloud brocade motif (periodic diamond-medallion damask)
    p = 144.0
    u = ((xx % p) / p - 0.5) * 2.0 * math.pi
    v = ((yy % p) / p - 0.5) * 2.0 * math.pi
    medallion = np.cos(u) * np.cos(v)
    ring_pat = np.exp(-((np.sqrt(u * u + v * v) - 2.1) / 0.35) ** 2)
    lattice = np.exp(-((np.abs(np.abs(u) + np.abs(v) - math.pi)) / 0.24) ** 2)
    damask = np.clip(np.maximum(np.clip(medallion, 0.0, 1.0) ** 1.8 * 0.65, np.maximum(ring_pat * 0.75, lattice * 0.85)), 0.0, 1.0)

    # Organic silk fold sheen + aged parchment variation
    folds = fbm_noise(h, w, [(360, 0.60), (140, 0.28), (48, 0.12)], seed=334)
    weave = np.where(damask > 0.35, warp_t * 14.0 + 18.0, weft_t * 8.0)

    # Antique royal ivory-gold silk palette
    xn, yn = xx / w, yy / h
    vig = -22.0 * np.clip(((xn - 0.5) * 1.4) ** 2 + ((yn - 0.5) * 1.4) ** 2 - 0.20, 0.0, 1.0)
    r = 196.0 + (folds - 0.5) * 32.0 + damask * 34.0 + weave + vig
    g = 172.0 + (folds - 0.5) * 28.0 + damask * 28.0 + weave * 0.90 + vig * 0.95
    b = 128.0 + (folds - 0.5) * 24.0 + damask * 14.0 + weave * 0.65 + vig * 0.85
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_34_古风暗纹鎏金织锦绸缎底纹_AgedSilkBrocade_9x16.png")


def build_tex_35_dark_slate_rock() -> Path:
    """Dark sculpted charcoal slate rock surface with layered mineral cleavage lighting (16:9)."""
    w, h = 1920, 1080
    # Layered geological strata height field (stretched slightly horizontally like natural slate cleavage)
    h1 = fbm_noise(h, w, [(240, 0.45), (90, 0.30), (30, 0.16), (10, 0.09)], seed=335)
    h2 = np.abs(fbm_noise(h, w, [(110, 0.55), (36, 0.30), (12, 0.15)], seed=435) - 0.5) * 2.0
    # Slight stepped mineral shelf quantization
    height = h1 * 0.65 + np.power(h2, 0.75) * 0.35
    height = gaussian_filter(height, sigma=(0.8, 1.8))

    gy, gx = np.gradient(height * 34.0)
    nz = np.ones_like(gx)
    norm = np.sqrt(gx * gx + gy * gy + nz * nz)
    nx, ny, nz = -gx / norm, -gy / norm, nz / norm

    l1 = np.array([-0.55, -0.62, 0.56], dtype=np.float32)
    diff = np.clip(nx * l1[0] + ny * l1[1] + nz * l1[2], 0.0, 1.0)
    hvec = l1 + np.array([0.0, 0.0, 1.0], dtype=np.float32)
    hvec /= np.linalg.norm(hvec)
    spec = np.clip(nx * hvec[0] + ny * hvec[1] + nz * hvec[2], 0.0, 1.0) ** 14.0

    rng = np.random.default_rng(535)
    grit = rng.normal(0.0, 2.5, (h, w)).astype(np.float32)
    val = 18.0 + diff * 46.0 + spec * 32.0 + (h1 - 0.5) * 14.0 + grit
    r = val * 0.94
    g = val * 0.98
    b = val * 1.05 + 2.0
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_35_深邃暗灰板岩岩石肌理底纹_DarkSlateRock_16x9.png")


def build_tex_36_brushed_champagne_metal() -> Path:
    """Luxury brushed champagne-gold anodized metal surface (16:9)."""
    w, h = 1920, 1080
    rng = np.random.default_rng(336)
    fine = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=(0.45, 26.0)) * 22.0
    med = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=(1.2, 72.0)) * 16.0
    micro = rng.normal(0.0, 1.6, (h, w)).astype(np.float32)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h
    band1 = np.exp(-((xn * 0.80 + yn * 0.42 - 0.58) / 0.22) ** 2) * 48.0
    band2 = np.exp(-((xn * 0.78 + yn * 0.40 - 0.18) / 0.16) ** 2) * 24.0
    vig = -20.0 * np.clip(((xn - 0.5) * 1.45) ** 2 + ((yn - 0.5) * 1.45) ** 2 - 0.2, 0.0, 1.0)

    lum = 152.0 + band1 + band2 + fine + med + micro + vig
    r = lum * 1.12
    g = lum * 0.97
    b = lum * 0.72
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_36_奢华香槟金拉丝金属底纹_BrushedChampagneMetal_16x9.png")


def build_tex_37_velvet_midnight_curtain() -> Path:
    """Opulent draped midnight-navy velvet stage curtain folds (9:16)."""
    w, h = 1080, 1920
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h
    sway = fbm_noise(h, w, [(420, 0.75), (160, 0.25)], seed=337)

    # Rich vertical theatrical velvet pleats gently flaring downward
    fold_x = xn * (6.2 - 0.7 * yn) + (sway - 0.5) * 0.55
    pleat = (
        0.55 * np.sin(fold_x * math.pi * 2.0)
        + 0.30 * np.sin(fold_x * math.pi * 3.7 + 1.1)
        + 0.15 * np.cos(fold_x * math.pi * 7.2 - 0.4)
    )
    # Velvet shading: grazing-angle plush sheen on slopes + deep rich ink creases
    gx = np.gradient(pleat, axis=1)
    velvet_sheen = np.clip(1.0 - np.abs(gx) * 28.0, 0.0, 1.0) ** 2.2 * np.clip(pleat * 0.5 + 0.5, 0.0, 1.0)
    top_light = 0.68 + 0.38 * np.exp(-((yn - 0.22) / 0.58) ** 2)

    rng = np.random.default_rng(437)
    plush = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.65) * 3.0

    lit = (0.28 + 0.72 * np.clip(pleat * 0.5 + 0.5, 0.0, 1.0)) * top_light
    r = lit * 18.0 + velvet_sheen * 36.0 + plush
    g = lit * 30.0 + velvet_sheen * 54.0 + plush
    b = lit * 68.0 + velvet_sheen * 98.0 + plush
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_37_深邃午夜蓝天鹅绒帷幕质感_VelvetMidnightCurtain_9x16.png")


def build_tex_38_frosted_raindrop_glass() -> Path:
    """Frosted misty glass pane covered in glistening refracting rain droplets & trails (9:16)."""
    w, h = 1080, 1920
    rng = np.random.default_rng(338)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h

    # Cool rainy dusk blurred city glow behind misted frosted glass
    mist = fbm_noise(h, w, [(260, 0.6), (90, 0.4)], seed=338)
    b1 = np.exp(-(((xn - 0.30) / 0.42) ** 2 + ((yn - 0.28) / 0.38) ** 2))
    b2 = np.exp(-(((xn - 0.75) / 0.40) ** 2 + ((yn - 0.66) / 0.42) ** 2))
    frost = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.65) * 5.0

    canvas = np.stack([
        34.0 + b1 * 48.0 + b2 * 64.0 + (mist - 0.5) * 18.0 + frost,
        52.0 + b1 * 76.0 + b2 * 44.0 + (mist - 0.5) * 20.0 + frost,
        74.0 + b1 * 96.0 + b2 * 58.0 + (mist - 0.5) * 22.0 + frost,
    ], axis=-1)

    # Render vertical wet clear water streaks + 180 realistic refracting droplets with dark lower rim & bright upper specular
    for _ in range(18):
        tx = float(rng.uniform(40, w - 40))
        y0 = float(rng.uniform(40, h * 0.55))
        y1 = min(float(h - 30), y0 + float(rng.uniform(220, 620)))
        tw = float(rng.uniform(3.0, 6.5))
        x_lo, x_hi = max(0, int(tx - tw * 2)), min(w, int(tx + tw * 2) + 1)
        y_lo, y_hi = int(y0), int(y1)
        dx = xx[y_lo:y_hi, x_lo:x_hi] - tx
        tr = np.exp(-(dx * dx) / (2.0 * (tw * 0.55) ** 2))
        canvas[y_lo:y_hi, x_lo:x_hi, :] += tr[:, :, None] * np.array([18.0, 24.0, 32.0], dtype=np.float32)

    for _ in range(210):
        cx = float(rng.uniform(20, w - 20))
        cy = float(rng.uniform(20, h - 20))
        rx = float(rng.uniform(5.0, 24.0))
        ry = rx * float(rng.uniform(1.05, 1.45))  # gravity-elongated droplet
        pad = int(max(rx, ry) * 1.4) + 4
        x0, x1 = max(0, int(cx) - pad), min(w, int(cx) + pad)
        y0, y1 = max(0, int(cy) - pad), min(h, int(cy) + pad)
        nx = (xx[y0:y1, x0:x1] - cx) / rx
        ny = (yy[y0:y1, x0:x1] - cy) / ry
        r2 = nx * nx + ny * ny
        inside = np.clip((1.0 - np.sqrt(r2)) / 0.14 + 0.5, 0.0, 1.0)
        # Inverted droplet refraction: bright top crescent + dark lower rim + crisp specular highlight
        spec_top = np.exp(-((nx + 0.30) ** 2 + (ny + 0.34) ** 2) / 0.08) * 155.0
        rim_bot = np.clip(ny, 0.0, 1.0) ** 2.0 * np.exp(-((np.sqrt(r2) - 0.82) / 0.18) ** 2) * 85.0
        shadow = np.exp(-((nx - 0.12) ** 2 + (ny - 0.96) ** 2) / 0.18) * 32.0 * (1.0 - inside)

        for c, boost in enumerate((0.92, 0.98, 1.08)):
            canvas[y0:y1, x0:x1, c] = (
                canvas[y0:y1, x0:x1, c] * (1.0 - 0.22 * inside)
                + inside * (22.0 + spec_top + rim_bot) * boost
                - shadow
            )
    return save_rgb_png(canvas, "tex_38_磨砂雨滴玻璃水珠肌理叠加_FrostedRaindropGlass_9x16.png")


def _matte_from_draw(w: int, h: int, draw_fn, filename: str) -> Path:
    S = 2
    canvas = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(canvas)
    draw_fn(d, w * S, h * S, S)
    out = canvas.resize((w, h), Image.Resampling.LANCZOS).convert("RGB")
    return save_rgb_png(np.asarray(out, dtype=np.float32), filename)


def build_tex_39_photo_collage_2x2_matte() -> Path:
    """9:16 2x2 photo collage luma matte."""
    def draw_fn(d, W, H, S):
        pad, gap = 36 * S, 26 * S
        cw = (W - pad * 2 - gap) // 2
        ch = (H - pad * 2 - gap) // 2
        for r in range(2):
            for c in range(2):
                x0 = pad + c * (cw + gap)
                y0 = pad + r * (ch + gap)
                d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), radius=24 * S, fill=255)
    return _matte_from_draw(1080, 1920, draw_fn, "tex_39_田字二乘二照片拼贴亮度遮罩_PhotoCollage2x2Matte_9x16.png")


def build_tex_40_vert_four_strip_matte() -> Path:
    """9:16 4-strip stacked cinema montage luma matte."""
    def draw_fn(d, W, H, S):
        px, py, gap = 34 * S, 36 * S, 22 * S
        sh = (H - py * 2 - gap * 3) // 4
        for i in range(4):
            y0 = py + i * (sh + gap)
            d.rounded_rectangle((px, y0, W - px, y0 + sh), radius=20 * S, fill=255)
    return _matte_from_draw(1080, 1920, draw_fn, "tex_40_竖屏四联横带蒙太奇亮度遮罩_VertFourStripMatte_9x16.png")


def build_tex_41_diagonal_three_slice_matte() -> Path:
    """16:9 dynamic 3-slice parallel slanted diagonal luma matte."""
    def draw_fn(d, W, H, S):
        pad = 28 * S
        slant = int(W * 0.12)
        gap = 28 * S
        # 3 slanted white panels separated by crisp black slash gaps
        x1_t, x1_b = int(W * 0.38), int(W * 0.38) - slant
        x2_t, x2_b = int(W * 0.72), int(W * 0.72) - slant
        d.polygon([(pad, pad), (x1_t - gap // 2, pad), (x1_b - gap // 2, H - pad), (pad, H - pad)], fill=255)
        d.polygon([(x1_t + gap // 2, pad), (x2_t - gap // 2, pad), (x2_b - gap // 2, H - pad), (x1_b + gap // 2, H - pad)], fill=255)
        d.polygon([(x2_t + gap // 2, pad), (W - pad, pad), (W - pad, H - pad), (x2_b + gap // 2, H - pad)], fill=255)
    return _matte_from_draw(1920, 1080, draw_fn, "tex_41_斜切三联动感分屏亮度遮罩_DiagonalThreeSliceMatte_16x9.png")


def build_tex_42_golden_ratio_pip_matte() -> Path:
    """16:9 golden-ratio (1:1.618) primary viewport + dual right PIP windows luma matte."""
    def draw_fn(d, W, H, S):
        pad, gap = 36 * S, 26 * S
        avail_w = W - pad * 2 - gap
        avail_h = H - pad * 2
        main_w = int(avail_w * 0.618)
        pip_w = avail_w - main_w
        pip_h_top = int((avail_h - gap) * 0.618)
        pip_h_bot = (avail_h - gap) - pip_h_top
        d.rounded_rectangle((pad, pad, pad + main_w, H - pad), radius=24 * S, fill=255)
        rx = pad + main_w + gap
        d.rounded_rectangle((rx, pad, rx + pip_w, pad + pip_h_top), radius=22 * S, fill=255)
        d.rounded_rectangle((rx, pad + pip_h_top + gap, rx + pip_w, H - pad), radius=22 * S, fill=255)
    return _matte_from_draw(1920, 1080, draw_fn, "tex_42_黄金比例画中画视窗亮度遮罩_GoldenRatioPIPMatte_16x9.png")


def build_tex_43_arch_doorway_reveal_matte() -> Path:
    """9:16 classical architectural arch doorway reveal luma matte."""
    def draw_fn(d, W, H, S):
        mx = 136 * S
        top_y = 148 * S
        bot_y = H - 148 * S
        arch_w = W - mx * 2
        rad = arch_w // 2
        # Semicircular arch crown + vertical doorway rectangle
        d.ellipse((mx, top_y, mx + arch_w, top_y + arch_w), fill=255)
        d.rectangle((mx, top_y + rad, mx + arch_w, bot_y), fill=255)
    return _matte_from_draw(1080, 1920, draw_fn, "tex_43_古典拱门门洞展开亮度遮罩_ArchDoorwayRevealMatte_9x16.png")


def build_tex_44_diamond_iris_reveal_matte() -> Path:
    """16:9 centered geometric diamond iris reveal luma matte."""
    def draw_fn(d, W, H, S):
        cx, cy = W // 2, H // 2
        rx, ry = int(W * 0.34), int(H * 0.44)
        d.polygon([(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)], fill=255)
    return _matte_from_draw(1920, 1080, draw_fn, "tex_44_几何菱形虹膜展开亮度遮罩_DiamondIrisRevealMatte_16x9.png")


def build_tex_45_circular_vignette_feather_matte() -> Path:
    """9:16 vertical smooth feathered circular/oval vignette luma matte."""
    w, h = 1080, 1920
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = (xx - w * 0.5) / (w * 0.48)
    yn = (yy - h * 0.5) / (h * 0.48)
    r = np.sqrt(xn * xn + yn * yn)
    t = np.clip((r - 0.46) / 0.68, 0.0, 1.0)
    val = (1.0 - (t * t * (3.0 - 2.0 * t))) * 255.0
    return save_rgb_png(np.stack([val, val, val], axis=-1), "tex_45_圆形柔边暗角羽化亮度遮罩_CircularVignetteFeatherMatte_9x16.png")


def build_tex_46_torn_kraft_corner_matte() -> Path:
    """16:9 organic fibrous torn-paper diagonal corner reveal luma matte."""
    w, h = 1920, 1080
    rng = np.random.default_rng(346)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h

    # Multi-octave fibrous edge perturbation along diagonal corner tear (bottom-right peeled back)
    n1 = fbm_noise(h, w, [(180, 0.50), (58, 0.30), (18, 0.14), (6, 0.06)], seed=346)
    n2 = fbm_noise(h, w, [(40, 0.6), (12, 0.4)], seed=446)
    # Distance to diagonal corner line (xn + yn = 1.38)
    dist = (1.36 - (xn * 0.92 + yn * 1.08)) + (n1 - 0.5) * 0.15 + (n2 - 0.5) * 0.045
    main_edge = np.clip(dist / 0.0045 + 0.5, 0.0, 1.0)
    deckle = np.clip((dist + 0.018 + (n2 - 0.5) * 0.020) / 0.006 + 0.5, 0.0, 1.0)
    matte = np.clip(main_edge * 0.80 + deckle * 0.20 * (0.45 + 0.55 * n2), 0.0, 1.0)
    matte = np.where(dist > 0.06, 1.0, np.where(dist < -0.06, 0.0, matte)) * 255.0
    return save_rgb_png(np.stack([matte, matte, matte], axis=-1), "tex_46_手撕牛皮纸斜角撕裂亮度遮罩_TornKraftCornerMatte_16x9.png")


def build_v7_textures() -> list[Path]:
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    builders = [
        build_tex_31_warm_sunset_anamorphic,
        build_tex_32_cyan_scifi_prism_flare,
        build_tex_33_vintage_rainbow_light_leak,
        build_tex_34_aged_silk_brocade,
        build_tex_35_dark_slate_rock,
        build_tex_36_brushed_champagne_metal,
        build_tex_37_velvet_midnight_curtain,
        build_tex_38_frosted_raindrop_glass,
        build_tex_39_photo_collage_2x2_matte,
        build_tex_40_vert_four_strip_matte,
        build_tex_41_diagonal_three_slice_matte,
        build_tex_42_golden_ratio_pip_matte,
        build_tex_43_arch_doorway_reveal_matte,
        build_tex_44_diamond_iris_reveal_matte,
        build_tex_45_circular_vignette_feather_matte,
        build_tex_46_torn_kraft_corner_matte,
    ]
    paths = [fn() for fn in builders]
    for p in paths:
        assert p.exists() and p.stat().st_size >= 6_000, f"Texture missing/small: {p.name}"
        exp = (1080, 1920) if "9x16" in p.name else (1920, 1080)
        with Image.open(p) as im:
            assert im.size == exp, f"{p.name}: {im.size} != {exp}"
            assert im.mode == "RGB", f"{p.name}: mode {im.mode} != RGB"
            arr = np.asarray(im, dtype=np.float32)
            assert float(arr.std()) > 5.0, f"{p.name}: low variance"
            print(f"[VERIFIED] {p.name}: {im.size} RGB std={arr.std():.1f} ({p.stat().st_size // 1024} KB)")
    return paths


# ==================== PART 3: 8 UNIVERSAL KINETIC SUBTITLE STYLES & PRESETS (preset_01..preset_08) ====================


SUBTITLE_PRESETS: list[dict] = [
    {
        "id": "preset_01",
        "stem": "preset_01_抖音高能爆款黄白粗体描边_9x16",
        "title": "抖音高能爆款黄白粗体描边（9:16 竖屏）",
        "res": (1080, 1920),
        "font": "PingFang SC",
        "font_fallback": ["STHeiti", "Source Han Sans CN Heavy", "Microsoft YaHei Bold"],
        "font_size": 76,
        "bold": -1,
        "primary_ass": "&H0026D8FF",   # vibrant Douyin yellow (#FFD826 in BGR)
        "secondary_ass": "&H00FFFFFF",
        "outline_ass": "&H0012100E",   # deep obsidian outline
        "back_ass": "&H88000000",      # crisp drop shadow
        "border_style": 1,
        "outline": 6,
        "shadow": 4,
        "alignment": 2,
        "margin_v": 410,
        "spacing": 2,
        "primary_hex": "#FFD826",
        "secondary_hex": "#FFFFFF",
        "outline_hex": "#0E1012",
        "shadow_hex": "#00000088",
        "kinetic_tag": r"{\fad(90,90)\fscx92\fscy92\t(0,110,\fscx104\fscy104)\t(110,200,\fscx100\fscy100)}",
        "events": [
            ("0:00:00.20", "0:00:02.60", "Main", r"{\fad(80,80)\fscx90\fscy90\t(0,110,\fscx106\fscy106)\t(110,190,\fscx100\fscy100)}[开场黄金3秒高能主标题占位]"),
            ("0:00:02.70", "0:00:05.80", "Sub", r"{\fad(80,80)}[重点信息一行字幕占位文本]"),
            ("0:00:06.00", "0:00:09.20", "Main", r"{\fad(80,100)\fscx94\fscy94\t(0,120,\fscx103\fscy103)\t(120,210,\fscx100\fscy100)}[核心转折金句高亮占位文本]"),
        ],
        "usage_zh": "适配抖音/快手/小红书 9:16 爆款短视频，底边距 410px 精准避开底部文案区，弹窗回弹动效抓眼球。",
    },
    {
        "id": "preset_02",
        "stem": "preset_02_古风仙侠衬线烫金柔光_9x16",
        "title": "古风仙侠衬线烫金柔光（9:16 竖屏）",
        "res": (1080, 1920),
        "font": "Songti SC",
        "font_fallback": ["STSong", "Source Han Serif CN SemiBold", "SimSun"],
        "font_size": 64,
        "bold": 0,
        "primary_ass": "&H009CE2F8",   # warm champagne gold (#F8E29C)
        "secondary_ass": "&H00EAF6FF",
        "outline_ass": "&H00182236",   # dark bronze-umber stroke
        "back_ass": "&H900A0C12",
        "border_style": 1,
        "outline": 3,
        "shadow": 3,
        "alignment": 2,
        "margin_v": 380,
        "spacing": 8,
        "primary_hex": "#F8E29C",
        "secondary_hex": "#FFF6EA",
        "outline_hex": "#362218",
        "shadow_hex": "#120C0A90",
        "kinetic_tag": r"{\fad(320,260)\blur1.4\t(0,320,\blur0.3)}",
        "events": [
            ("0:00:00.30", "0:00:03.40", "Main", r"{\fad(360,280)\blur1.8\t(0,360,\blur0.3)}[古风仙侠章节卷首占位]"),
            ("0:00:03.60", "0:00:07.00", "Sub", r"{\fad(240,220)}[诗词意境旁白字幕占位文本]"),
            ("0:00:07.20", "0:00:10.60", "Main", r"{\fad(280,320)\blur1.4\t(0,280,\blur0.2)}[宿命转折金句字幕占位文本]"),
        ],
        "usage_zh": "适配古风仙侠短剧、国学诗词、非遗文化，宽字距宋体配柔和羽化淡入，自带烫金古韵质感。",
    },
    {
        "id": "preset_03",
        "stem": "preset_03_赛博科幻青紫发光扫描_9x16",
        "title": "赛博科幻青紫发光扫描（9:16 竖屏）",
        "res": (1080, 1920),
        "font": "PingFang SC",
        "font_fallback": ["STHeiti", "Alibaba PuHuiTi Bold", "Orbitron"],
        "font_size": 66,
        "bold": -1,
        "primary_ass": "&H00FFF6EE",   # icy neon white-cyan (#EEF6FF)
        "secondary_ass": "&H00FFEA28", # electric cyan (#28EAFF)
        "outline_ass": "&H00E838B0",   # cyber neon purple-cyan border
        "back_ass": "&H66FFAA00",
        "border_style": 1,
        "outline": 4,
        "shadow": 2,
        "alignment": 2,
        "margin_v": 400,
        "spacing": 4,
        "primary_hex": "#EEF6FF",
        "secondary_hex": "#28EAFF",
        "outline_hex": "#B038E8",
        "shadow_hex": "#00AAFF66",
        "kinetic_tag": r"{\fad(120,100)\blur2.6\3c&H00FFE618&\t(0,180,\blur0.8\3c&H00E838B0&)}",
        "events": [
            ("0:00:00.15", "0:00:02.80", "Main", r"{\fad(100,90)\blur3.0\3c&H00FFE618&\t(0,180,\blur0.9\3c&H00E838B0&)}[AI前沿科技信号接入占位]"),
            ("0:00:02.95", "0:00:06.10", "Sub", r"{\fad(90,90)\blur0.6}[赛博悬疑解说字幕占位文本]"),
            ("0:00:06.25", "0:00:09.50", "Main", r"{\fad(100,120)\fscx96\fscy96\t(0,100,\fscx102\fscy102)\t(100,180,\fscx100\fscy100)}[数据真相揭示高亮占位文本]"),
        ],
        "usage_zh": "适配 AI 科技评测、赛博夜景短剧、未来数据可视化，青紫发光描边扫描切入。",
    },
    {
        "id": "preset_04",
        "stem": "preset_04_视频号极简知识黑底白字卡片_16x9",
        "title": "视频号极简知识黑底白字卡片（16:9 横屏）",
        "res": (1920, 1080),
        "font": "PingFang SC",
        "font_fallback": ["Hiragino Sans GB", "Source Han Sans CN Medium", "Microsoft YaHei"],
        "font_size": 52,
        "bold": 0,
        "primary_ass": "&H00FAFAFA",   # crisp pure white (#FAFAFA)
        "secondary_ass": "&H0080D4FF",
        "outline_ass": "&H50141210",   # translucent charcoal opaque box
        "back_ass": "&H50141210",
        "border_style": 3,             # opaque rounded-feel subtitle card box
        "outline": 16,
        "shadow": 0,
        "alignment": 2,
        "margin_v": 68,
        "spacing": 2,
        "primary_hex": "#FAFAFA",
        "secondary_hex": "#FFD480",
        "outline_hex": "#101214B0",
        "shadow_hex": "#00000000",
        "kinetic_tag": r"{\fad(140,140)}",
        "events": [
            ("0:00:00.25", "0:00:03.60", "Main", r"{\fad(150,150)}[视频号知识科普核心论点占位]"),
            ("0:00:03.75", "0:00:07.40", "Sub", r"{\fad(120,120)}[清晰克制黑底白字讲解字幕占位文本]"),
            ("0:00:07.60", "0:00:11.20", "Main", r"{\fad(150,180)}[方法论总结与行动建议占位文本]"),
        ],
        "usage_zh": "适配微信视频号 16:9 深度知识/商业/教程中视频，BorderStyle=3 自带半透明黑底托卡，任意浅色背景清晰不撞色。",
    },
    {
        "id": "preset_05",
        "stem": "preset_05_电影宽银幕中英双语暖白_16x9",
        "title": "电影宽银幕中英双语暖白（16:9 横屏）",
        "res": (1920, 1080),
        "font": "Songti SC",
        "font_fallback": ["PingFang SC", "Noto Serif CJK SC", "Helvetica Neue"],
        "font_size": 48,
        "bold": 0,
        "primary_ass": "&H00EAF4FA",   # filmic warm pearl white (#FAF4EA)
        "secondary_ass": "&H00D4DCE2",
        "outline_ass": "&H0012100E",
        "back_ass": "&H8008080A",
        "border_style": 1,
        "outline": 2,
        "shadow": 2,
        "alignment": 2,
        "margin_v": 44,
        "spacing": 4,
        "primary_hex": "#FAF4EA",
        "secondary_hex": "#E2DCD4",
        "outline_hex": "#0E1012",
        "shadow_hex": "#0A080880",
        "kinetic_tag": r"{\fad(220,200)}",
        "events": [
            ("0:00:00.30", "0:00:04.00", "Main", r"{\fad(240,220)}[电影宽银幕中文主字幕占位文本]\N{\fs28\fnHelvetica Neue\fsp2\c&H00D6DCE2&}[Cinema Widescreen English Subtitle Placeholder]"),
            ("0:00:04.20", "0:00:08.20", "Main", r"{\fad(220,220)}[纪录片叙事中英双语对照占位文本]\N{\fs28\fnHelvetica Neue\fsp2\c&H00D6DCE2&}[Documentary Bilingual Narrative Line Placeholder]"),
            ("0:00:08.40", "0:00:12.40", "Main", r"{\fad(220,280)}[留白收束金句中英双语占位文本]\N{\fs28\fnHelvetica Neue\fsp2\c&H00D6DCE2&}[Minimalist Closing Line English Placeholder]"),
        ],
        "usage_zh": "适配 2.35:1 宽银幕纪录片、文旅大片与人文电影感视频，直接落于 `ui_02` 底部黑边区域，中英双行比例优雅。",
    },
    {
        "id": "preset_06",
        "stem": "preset_06_治愈系奶油柔和微阴影_9x16",
        "title": "治愈系奶油柔和微阴影（9:16 竖屏）",
        "res": (1080, 1920),
        "font": "PingFang SC",
        "font_fallback": ["Hiragino Sans GB", "Source Han Sans CN Regular", "STHeiti Light"],
        "font_size": 56,
        "bold": 0,
        "primary_ass": "&H00ECF8FF",   # soft warm cream (#FFF8EC)
        "secondary_ass": "&H00D6E8F8",
        "outline_ass": "&H503A4452",   # gentle cocoa-taupe soft edge
        "back_ass": "&H70282C34",
        "border_style": 1,
        "outline": 2,
        "shadow": 3,
        "alignment": 2,
        "margin_v": 370,
        "spacing": 5,
        "primary_hex": "#FFF8EC",
        "secondary_hex": "#F8E8D6",
        "outline_hex": "#52443A50",
        "shadow_hex": "#342C2870",
        "kinetic_tag": r"{\fad(280,260)\blur0.5}",
        "events": [
            ("0:00:00.40", "0:00:03.80", "Main", r"{\fad(300,260)\blur0.5}[治愈生活温柔开场占位文本]"),
            ("0:00:04.00", "0:00:07.60", "Sub", r"{\fad(260,260)\blur0.4}[温暖自然慢节奏轻字幕占位文本]"),
            ("0:00:07.80", "0:00:11.40", "Main", r"{\fad(260,320)\blur0.5}[细腻生活感悟收尾占位文本]"),
        ],
        "usage_zh": "适配治愈风景、日系胶片 Vlog、家居好物与助眠电台，零粗硬黑框，柔和奶油色配轻羽化微影极显高级。",
    },
    {
        "id": "preset_07",
        "stem": "preset_07_悬疑惊悚红黑冲击标题_9x16",
        "title": "悬疑惊悚红黑冲击标题（9:16 竖屏）",
        "res": (1080, 1920),
        "font": "STHeiti",
        "font_fallback": ["PingFang SC", "Source Han Serif CN Heavy", "SimHei"],
        "font_size": 82,
        "bold": -1,
        "primary_ass": "&H003832E8",   # stark crimson thriller red (#E83238)
        "secondary_ass": "&H00ECEEF2",
        "outline_ass": "&H0008080A",   # pitch-black bold stroke
        "back_ass": "&HAA000000",
        "border_style": 1,
        "outline": 7,
        "shadow": 5,
        "alignment": 5,                # dramatic center-screen impact title
        "margin_v": 120,
        "spacing": 6,
        "primary_hex": "#E83238",
        "secondary_hex": "#F2EEEC",
        "outline_hex": "#0A0808",
        "shadow_hex": "#000000AA",
        "kinetic_tag": r"{\fad(60,120)\fscx118\fscy118\t(0,110,\fscx100\fscy100)}",
        "events": [
            ("0:00:00.10", "0:00:02.40", "Main", r"{\fad(60,100)\fscx122\fscy122\t(0,110,\fscx100\fscy100)}[高能悬疑冲击主标题占位]"),
            ("0:00:02.60", "0:00:05.80", "Sub", r"{\an2\marginv390\fad(80,80)\c&H00F2F0EE&}[暗黑推理压迫感字幕占位文本]"),
            ("0:00:06.00", "0:00:08.80", "Main", r"{\fad(60,180)\fscx120\fscy120\t(0,100,\fscx100\fscy100)}[终极反转警示大字占位]"),
        ],
        "usage_zh": "适配悬疑短剧、商战反转与暗黑推理高潮点，居中冲击缩放进场（122%→100%），配合 `sfx_04` / `sfx_35` 爆发力极强。",
    },
]


def _ass_time_to_srt(t_ass: str) -> str:
    # Convert H:MM:SS.cc -> HH:MM:SS,mmm
    h, m, rest = t_ass.split(":")
    s, cs = rest.split(".")
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(cs) * 10:03d}"


def _strip_ass_tags(text: str) -> str:
    cleaned = re.sub(r"\{[^}]*\}", "", text)
    return cleaned.replace(r"\N", "\n")


def _render_ass(cfg: dict) -> str:
    w, h = cfg["res"]
    sub_size = max(36, int(cfg["font_size"] * 0.86))
    return "\n".join([
        "[Script Info]",
        f"; Universal Kinetic Subtitle Preset: {cfg['title']}",
        "ScriptType: v4.00+",
        f"PlayResX: {w}",
        f"PlayResY: {h}",
        "ScaledBorderAndShadow: yes",
        "WrapStyle: 1",
        "YCbCr Matrix: TV.709",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Main,{cfg['font']},{cfg['font_size']},{cfg['primary_ass']},{cfg['secondary_ass']},{cfg['outline_ass']},{cfg['back_ass']},{cfg['bold']},0,0,0,100,100,{cfg['spacing']},0,{cfg['border_style']},{cfg['outline']},{cfg['shadow']},{cfg['alignment']},64,64,{cfg['margin_v']},1",
        f"Style: Sub,{cfg['font']},{sub_size},{cfg['secondary_ass']},{cfg['primary_ass']},{cfg['outline_ass']},{cfg['back_ass']},0,0,0,0,100,100,{max(1, cfg['spacing'] - 1)},0,{cfg['border_style']},{max(2, cfg['outline'] - 1)},{cfg['shadow']},2,64,64,{cfg['margin_v']},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        *[
            f"Dialogue: 0,{start},{end},{style},,0,0,0,,{text}"
            for start, end, style, text in cfg["events"]
        ],
        "",
    ])


def _render_srt(cfg: dict) -> str:
    blocks = []
    for idx, (start, end, _style, text) in enumerate(cfg["events"], start=1):
        blocks.append(f"{idx}\n{_ass_time_to_srt(start)} --> {_ass_time_to_srt(end)}\n{_strip_ass_tags(text)}\n")
    return "\n".join(blocks)


PRESET_08_JSON = {
    "preset_id": "preset_08",
    "name": "通用 FFmpeg 一键烧录 ASS 字幕 + 3D LUT + 滤色 VFX + 立体声混流配方",
    "output_standard": {
        "video_codec": "libx264",
        "profile": "high",
        "pixel_format": "yuv420p",
        "color_space": "bt709",
        "crf": 18,
        "movflags": "+faststart",
        "audio_codec": "aac",
        "audio_bitrate": "192k",
        "audio_sample_rate": 48000,
        "audio_channels": 2,
        "loudness_target_lufs": -14.0,
    },
    "recipes": [
        {
            "id": "recipe_1_broll_lut_ass",
            "title": "竖屏 9:16 空镜 + .cube LUT + ASS 动效字幕 + BGM/环境音混流",
            "inputs": {
                "video": "08_broll_videos_动态自然空镜视频/broll_01_日照金山云海流光空镜_9x16_6s.mp4",
                "lut": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_31_青橙好莱坞重度电影_HollywoodHeavyTealOrange.cube",
                "ass": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_01_抖音高能爆款黄白粗体描边_9x16.ass",
                "bgm": "02_audio_音频素材/bgm_背景音乐/bgm_06_宏大史诗航拍弦乐战鼓_110bpm_16s.wav",
            },
            "filter_complex_video": "[0:v]lut3d='<LUT_PATH>',ass='<ASS_PATH>',format=yuv420p[vout]",
            "filter_complex_audio": "[0:a]volume=0.55[amb];[1:a]atrim=0:6,afade=t=in:st=0:d=0.4,afade=t=out:st=5.2:d=0.8,volume=0.35[bgm];[amb][bgm]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[aout]",
        },
        {
            "id": "recipe_2_still_kenburns_screen_vfx",
            "title": "高清静图空镜 Ken Burns 缓推 + 黑底滤色 VFX + LUT + 环境音",
            "inputs": {
                "image": "01_images_图片素材/nature_scenery_自然风光与通用空镜/nat_72_仙侠云海浮峰飞瀑亭台_9x16.png",
                "vfx_black_bg": "04_animations_动画特效/anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4",
                "lut": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_33_仙侠云海柔光青白_XianxiaEtherealCyanWhite.cube",
                "ambience": "02_audio_音频素材/ambience_自然环境底噪/amb_06_高山峡谷凛冽寒风_10s.wav",
            },
            "filter_complex_video": "[0:v]scale=2160:3840,zoompan=z='1+0.08*on/180':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=180:s=1080x1920:fps=30,lut3d='<LUT_PATH>'[bg];[1:v]scale=1080:1920,loop=-1:size=150:start=0,trim=duration=6,setpts=PTS-STARTPTS[fx];[bg][fx]blend=all_mode=screen:all_opacity=0.75,format=yuv420p[vout]",
        },
        {
            "id": "recipe_3_texture_grain_luma_matte",
            "title": "35mm 胶片颗粒叠加（柔光）+ Luma Matte 亮度遮罩合成",
            "inputs": {
                "clip_a": "clip_a_16x9.mp4",
                "grain_tex": "10_textures_and_mattes_质感底纹与遮罩/tex_01_35mm细腻电影胶片颗粒叠层_35mmFilmGrain_16x9.png",
                "matte_png": "10_textures_and_mattes_质感底纹与遮罩/tex_11_水墨毛笔横向飞白展开遮罩_InkBrushHorizMatte_16x9.png",
            },
            "filter_complex_video": "[0:v][1:v]blend=all_mode=softlight:all_opacity=0.28[g];[2:v]format=gray[m];[g][m]alphamerge[masked]",
        },
    ],
    "nle_quick_mapping": {
        "CapCut_剪映": "文本 → 导入字幕（.srt），再按对应 preset_*.json 的字号、十六进制色值、描边宽度与安全区坐标一键套用",
        "Premiere_Pro": "字幕面板导入 .srt，或使用 Essential Graphics 参照 preset_*.json 颜色/阴影/动画关键帧创建 .mogrt 模板",
        "DaVinci_Resolve": "媒体池导入 .srt 拖入字幕轨，或在 Fusion Text+ 节点套用字体/字距/阴影色值",
        "FFmpeg_CLI": "直接使用 `ass='<preset.ass>'` 过滤器硬烧录完整动效与样式（需含 libass 编译的 ffmpeg）",
    },
}

PRESET_08_MD = """# 通用 FFmpeg 一键烧录 ASS 字幕 + 3D LUT + VFX + 音频混流配方手册

本手册配套 `12_subtitle_styles_and_presets_字幕样式与剪辑预设/` 全部 7 套跨题材动效字幕预设（`preset_01`–`preset_07` 的 `.ass` / `.srt` / `.json`）及 `preset_08_*.json`，支持 **剪映、Premiere Pro、DaVinci Resolve** 与 **FFmpeg 自动化批量出片**。

---

## 一、7 套字幕样式预设一键对照表

| 编号 | 样式预设 | 画幅 | 主体色 / 描边色 | 动效特征 | 最佳适用题材 |
|---|---|---|---|---|---|
| `preset_01` | 抖音高能爆款黄白粗体描边 | `9:16` | `#FFD826` / `#0E1012`（6px） | 弹性回弹 `90%→106%→100%` | 抖音干货、爆款钩子、高能口播 |
| `preset_02` | 古风仙侠衬线烫金柔光 | `9:16` | `#F8E29C` / `#362218`（3px） | 柔焦羽化淡入 `blur 1.8→0.3` | 古风短剧、仙侠意境、诗词国学 |
| `preset_03` | 赛博科幻青紫发光扫描 | `9:16` | `#EEF6FF` / 青→紫渐变发光 | 霓虹扫描色移 + 微光收敛 | AI 评测、赛博夜景、未来科技 |
| `preset_04` | 视频号极简知识黑底白字卡片 | `16:9` | `#FAFAFA` + 半透黑底托卡 | 克制平滑淡入淡出（150ms） | 视频号中视频、财经/教程拆解 |
| `preset_05` | 电影宽银幕中英双语暖白 | `16:9` | `#FAF4EA` + 英文 `#E2DCD4` | 影院缓淡入，精准落 2.35 黑边 | 纪录片、航拍大片、人文电影感 |
| `preset_06` | 治愈系奶油柔和微阴影 | `9:16` | `#FFF8EC` + 柔和微影 | 300ms 轻柔羽化呼吸 | 治愈风光、日系胶片、好物美学 |
| `preset_07` | 悬疑惊悚红黑冲击标题 | `9:16` | `#E83238` / `#0A0808`（7px） | 居中强冲击砸落 `122%→100%` | 悬疑反转、商战高潮、警示大字 |

---

## 二、FFmpeg 一键批量成片标准命令（直接改路径运行）

### 配方 1：动态空镜 + 3D LUT + ASS 动效字幕 + BGM/环境音双轨混音

```bash
ffmpeg -y \
  -i 08_broll_videos_动态自然空镜视频/broll_01_日照金山云海流光空镜_9x16_6s.mp4 \
  -i 02_audio_音频素材/bgm_背景音乐/bgm_06_宏大史诗航拍弦乐战鼓_110bpm_16s.wav \
  -filter_complex "\
[0:v]lut3d='06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_31_青橙好莱坞重度电影_HollywoodHeavyTealOrange.cube',\
ass='12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_01_抖音高能爆款黄白粗体描边_9x16.ass',\
format=yuv420p[vout];\
[0:a]volume=0.55[amb];\
[1:a]atrim=0:6,afade=t=in:st=0:d=0.4,afade=t=out:st=5.2:d=0.8,volume=0.35[bgm];\
[amb][bgm]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[aout]" \
  -map "[vout]" -map "[aout]" \
  -c:v libx264 -profile:v high -crf 18 -pix_fmt yuv420p -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  output_final_9x16.mp4
```

### 配方 2：黑底滤色 VFX + 35mm 胶片颗粒叠层（Soft Light）

```bash
ffmpeg -y \
  -i input_16x9.mp4 \
  -i 04_animations_动画特效/anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4 \
  -i 10_textures_and_mattes_质感底纹与遮罩/tex_01_35mm细腻电影胶片颗粒叠层_35mmFilmGrain_16x9.png \
  -filter_complex "\
[0:v][1:v]blend=all_mode=screen:all_opacity=0.65[v1];\
[v1][2:v]blend=all_mode=softlight:all_opacity=0.25,format=yuv420p[vout]" \
  -map "[vout]" -map 0:a? \
  -c:v libx264 -profile:v high -crf 18 -pix_fmt yuv420p -movflags +faststart \
  output_graded_16x9.mp4
```

---

## 三、剪映 / Premiere / DaVinci 快速导入说明

1. **导入时间轴**：将 `preset_01..07_*.srt` 直接拖入剪映「文本 → 识别/导入字幕」或 PR「字幕面板」，再将 `[字幕占位文本]` 替换为实际台词即可保留全部节奏节点。
2. **精准复刻配色与字号**：打开同名 `preset_01..07_*.json` 复制十六进制主色（`primary_hex`）、描边色（`outline_hex`）、字距（`spacing`）与安全区底边距（`margin_v`）。
3. **FFmpeg 自动化产线**：直接把 `.ass` 内的 `[...占位文本]` 用 Python 脚本替换后通过 `-vf "ass=..."` 批处理，即可实现零人工干预的全自动电影级字幕压制。
"""


def build_v7_subtitle_presets() -> list[Path]:
    SUB_DIR.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    # Check if local ffmpeg supports the libass 'ass' filter
    flt_out = subprocess.run([FFMPEG_BIN, "-hide_banner", "-filters"], capture_output=True, text=True, check=True).stdout
    has_ass_filter = " ass " in flt_out

    for cfg in SUBTITLE_PRESETS:
        stem = cfg["stem"]
        ass_path = SUB_DIR / f"{stem}.ass"
        srt_path = SUB_DIR / f"{stem}.srt"
        json_path = SUB_DIR / f"{stem}.json"

        ass_text = _render_ass(cfg)
        srt_text = _render_srt(cfg)
        meta_json = {
            "preset_id": cfg["id"],
            "title": cfg["title"],
            "resolution": {"width": cfg["res"][0], "height": cfg["res"][1]},
            "typography": {
                "font_primary": cfg["font"],
                "font_fallbacks": cfg["font_fallback"],
                "font_size_px": cfg["font_size"],
                "bold": cfg["bold"] != 0,
                "letter_spacing_px": cfg["spacing"],
            },
            "colors": {
                "primary_hex": cfg["primary_hex"],
                "secondary_hex": cfg["secondary_hex"],
                "outline_hex": cfg["outline_hex"],
                "shadow_hex": cfg["shadow_hex"],
            },
            "layout": {
                "border_style": "opaque_card" if cfg["border_style"] == 3 else "stroke_and_shadow",
                "outline_px": cfg["outline"],
                "shadow_px": cfg["shadow"],
                "ass_alignment": cfg["alignment"],
                "margin_bottom_px": cfg["margin_v"],
            },
            "kinetic_ass_override": cfg["kinetic_tag"],
            "companion_files": {
                "ass": ass_path.name,
                "srt": srt_path.name,
            },
            "usage_zh": cfg["usage_zh"],
        }

        ass_path.write_text(ass_text, encoding="utf-8")
        srt_path.write_text(srt_text, encoding="utf-8")
        json_path.write_text(json.dumps(meta_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        # Validate UTF-8, ASS structure, SRT timecode syntax, and JSON parseability
        chk_ass = ass_path.read_text(encoding="utf-8")
        assert "[Script Info]" in chk_ass and "[V4+ Styles]" in chk_ass and "[Events]" in chk_ass
        assert chk_ass.count("Dialogue:") == len(cfg["events"])
        chk_srt = srt_path.read_text(encoding="utf-8")
        assert "-->" in chk_srt and len(chk_srt) > 80
        json.loads(json_path.read_text(encoding="utf-8"))

        if has_ass_filter:
            esc = str(ass_path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
            w, h = cfg["res"]
            res = subprocess.run(
                [
                    FFMPEG_BIN,
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    f"color=c=black:s={w}x{h}:d=0.5",
                    "-vf",
                    f"ass='{esc}'",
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
                raise RuntimeError(f"FFmpeg ass filter check failed on {ass_path.name}: {res.stderr.strip()}")
            print(f"[VERIFIED] {stem} (.ass + .srt + .json, ffmpeg libass OK)")
        else:
            print(f"[VERIFIED] {stem} (.ass + .srt + .json, syntax/UTF-8/JSON OK)")

        paths.extend([ass_path, srt_path, json_path])

    # Preset 08: FFmpeg master recipes JSON + Markdown handbook
    p8_json = SUB_DIR / "preset_08_通用FFmpeg一键烧录ASS_LUT_音频混流配方.json"
    p8_md = SUB_DIR / "preset_08_通用FFmpeg一键烧录ASS_LUT_音频混流配方.md"
    p8_json.write_text(json.dumps(PRESET_08_JSON, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    p8_md.write_text(PRESET_08_MD.strip() + "\n", encoding="utf-8")
    json.loads(p8_json.read_text(encoding="utf-8"))
    assert p8_md.stat().st_size >= 2_000
    print(f"[VERIFIED] preset_08 (.json {p8_json.stat().st_size} B + .md {p8_md.stat().st_size} B)")
    paths.extend([p8_json, p8_md])

    return paths


def main() -> None:
    luts = build_v7_luts()
    texs = build_v7_textures()
    subs = build_v7_subtitle_presets()
    print(
        f"[DONE] Round 5 (V7) complete: {len(luts)} LUTs (lut_31..45) + {len(texs)} textures/mattes (tex_31..46) "
        f"+ 8 subtitle/preset suites ({len(subs)} files in {SUB_DIR.name})."
    )


if __name__ == "__main__":
    main()
