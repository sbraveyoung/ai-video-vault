#!/usr/bin/env python3
"""V10 Deliverable 1: Generate 15 Master Cinema 33x33x33 .cube LUTs (lut_46..lut_60).
Reaches 60 total .cube LUTs in 06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/.
Verifies all 15 via /opt/homebrew/bin/ffmpeg -vf lut3d=... and value range checks.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_overlays_and_luts import s_curve, write_cube_lut
from build_v5_luts_and_textures import _sat

LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"
FFMPEG_BIN = "/opt/homebrew/bin/ffmpeg"


def _luma(r: np.ndarray, g: np.ndarray, b: np.ndarray) -> np.ndarray:
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _split(luma: np.ndarray, sh_piv: float = 0.50, hi_piv: float = 0.48, sh_p: float = 1.25, hi_p: float = 1.15):
    sh = np.clip((sh_piv - luma) / max(sh_piv, 1e-4), 0.0, 1.0) ** sh_p
    hi = np.clip((luma - hi_piv) / max(1.0 - hi_piv, 1e-4), 0.0, 1.0) ** hi_p
    mid = np.clip(1.0 - np.abs(luma - 0.5) * 2.0, 0.0, 1.0) ** 1.4
    return sh, mid, hi


def _film_rolloff(x: np.ndarray, toe: float = 0.012, shoulder: float = 0.965) -> np.ndarray:
    x = np.clip(x, 0.0, 1.0)
    return toe + (shoulder - toe) * (x / (0.14 + 0.86 * x)) ** 0.95


def lut_46_kodak_2383_heavy_teal_orange(rgb: np.ndarray) -> np.ndarray:
    """Kodak 2383 heavy print film teal-orange: dense cyan-teal toe, amber-orange skin/highlight punch."""
    r = _film_rolloff(s_curve(rgb[:, 0], 0.42), 0.010, 0.975)
    g = _film_rolloff(s_curve(rgb[:, 1], 0.36), 0.014, 0.962)
    b = _film_rolloff(s_curve(rgb[:, 2], 0.38), 0.018, 0.942)
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.52, 0.42, 1.30, 1.15)
    # 2383 dye crosstalk + bold split tone
    r2 = 0.98 * r + 0.05 * g - 0.03 * b - 0.135 * sh + 0.045 * mid + 0.130 * hi
    g2 = 0.02 * r + 0.96 * g + 0.02 * b + 0.042 * sh + 0.010 * mid + 0.038 * hi
    b2 = -0.02 * r + 0.06 * g + 0.95 * b + 0.140 * sh - 0.040 * mid - 0.125 * hi
    return _sat(np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0), 1.18)


def lut_47_blade_runner_neon_amber(rgb: np.ndarray) -> np.ndarray:
    """Blade Runner 2049 neon amber: smoky cyan-indigo abyss shadows, incandescent burnt-amber highlights."""
    r = s_curve(rgb[:, 0], 0.38)
    g = s_curve(rgb[:, 1], 0.34)
    b = s_curve(rgb[:, 2], 0.36)
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.46, 0.44, 1.35, 1.10)
    r2 = 0.012 + 0.96 * r - 0.085 * sh + 0.085 * mid + 0.155 * hi
    g2 = 0.014 + 0.92 * g + 0.030 * sh + 0.020 * mid + 0.048 * hi
    b2 = 0.024 + 0.88 * b + 0.115 * sh - 0.065 * mid - 0.145 * hi
    return _sat(np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0), 1.24)


def lut_48_ink_wash_cyan_slate_muted(rgb: np.ndarray) -> np.ndarray:
    """Ink-wash cyan-slate muted: Song-dynasty Xuan paper whites, damp slate-cyan ink shadows."""
    r = s_curve(rgb[:, 0], 0.18)
    g = s_curve(rgb[:, 1], 0.18)
    b = s_curve(rgb[:, 2], 0.16)
    desat = _sat(np.stack([r, g, b], axis=-1), 0.56)
    r, g, b = desat[:, 0], desat[:, 1], desat[:, 2]
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.55, 0.58, 1.20, 1.15)
    r2 = 0.044 + 0.905 * r - 0.048 * sh - 0.012 * mid + 0.026 * hi
    g2 = 0.052 + 0.915 * g + 0.016 * sh + 0.010 * mid + 0.024 * hi
    b2 = 0.058 + 0.915 * b + 0.042 * sh + 0.018 * mid + 0.012 * hi
    return np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0)


def lut_49_japanese_winter_cold_snow(rgb: np.ndarray) -> np.ndarray:
    """Japanese winter cold snow: high-key Hokkaido snow whites, crisp pale ice-blue shadow breath."""
    r = np.power(np.clip(s_curve(rgb[:, 0], 0.12), 1e-6, 1.0), 0.92)
    g = np.power(np.clip(s_curve(rgb[:, 1], 0.12), 1e-6, 1.0), 0.895)
    b = np.power(np.clip(s_curve(rgb[:, 2], 0.14), 1e-6, 1.0), 0.855)
    luma = _luma(r, g, b)
    sh, _, hi = _split(luma, 0.60, 0.62, 1.20, 1.10)
    r2 = 0.036 + 0.925 * r - 0.046 * sh + 0.028 * hi
    g2 = 0.046 + 0.935 * g + 0.008 * sh + 0.036 * hi
    b2 = 0.064 + 0.945 * b + 0.068 * sh + 0.048 * hi
    return _sat(np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0), 0.84)


def lut_50_luxury_black_gold_jewelry(rgb: np.ndarray) -> np.ndarray:
    """Luxury black-gold jewelry highlight: velvet obsidian shadows, radiant 24k champagne specular lift."""
    r = s_curve(rgb[:, 0], 0.44)
    g = s_curve(rgb[:, 1], 0.44)
    b = s_curve(rgb[:, 2], 0.46)
    base = _sat(np.stack([r, g, b], axis=-1), 0.72)
    r, g, b = base[:, 0], base[:, 1], base[:, 2]
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.42, 0.48, 1.40, 1.05)
    spec = np.clip((luma - 0.68) / 0.32, 0.0, 1.0) ** 1.3
    r2 = 0.004 + 0.960 * r - 0.028 * sh + 0.048 * mid + 0.115 * hi + 0.065 * spec
    g2 = 0.004 + 0.950 * g - 0.026 * sh + 0.028 * mid + 0.072 * hi + 0.045 * spec
    b2 = 0.006 + 0.920 * b - 0.012 * sh - 0.042 * mid - 0.078 * hi + 0.010 * spec
    return np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0)


def lut_51_french_vintage_warm_yellow(rgb: np.ndarray) -> np.ndarray:
    """French vintage warm yellow: Amelie-inspired golden sunlight cast, muted olive-emerald shadows."""
    r = s_curve(rgb[:, 0], 0.24)
    g = s_curve(rgb[:, 1], 0.22)
    b = s_curve(rgb[:, 2], 0.24)
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.48, 0.46, 1.25, 1.15)
    r2 = 0.030 + 0.945 * r - 0.018 * sh + 0.055 * mid + 0.095 * hi
    g2 = 0.032 + 0.940 * g + 0.024 * sh + 0.042 * mid + 0.062 * hi
    b2 = 0.016 + 0.875 * b + 0.008 * sh - 0.068 * mid - 0.092 * hi
    return _sat(np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0), 1.06)


def lut_52_high_sat_food_warm_glow(rgb: np.ndarray) -> np.ndarray:
    """High-sat food warm glow: appetizing golden caramel warmth, glossy micro-contrast, rich reds/yellows."""
    r = np.power(np.clip(s_curve(rgb[:, 0], 0.26), 1e-6, 1.0), 0.94)
    g = np.power(np.clip(s_curve(rgb[:, 1], 0.24), 1e-6, 1.0), 0.96)
    b = np.power(np.clip(s_curve(rgb[:, 2], 0.24), 1e-6, 1.0), 1.02)
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.44, 0.46, 1.25, 1.10)
    r2 = 0.018 + 0.975 * r + 0.022 * sh + 0.052 * mid + 0.088 * hi
    g2 = 0.014 + 0.960 * g + 0.006 * sh + 0.026 * mid + 0.046 * hi
    b2 = 0.010 + 0.910 * b - 0.020 * sh - 0.048 * mid - 0.055 * hi
    return _sat(np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0), 1.28)


def lut_53_aerial_emerald_forest(rgb: np.ndarray) -> np.ndarray:
    """Aerial emerald forest: deep jade-emerald canopy separation, crisp mountain air, warm sunlit ridges."""
    r = s_curve(rgb[:, 0], 0.26)
    g = s_curve(rgb[:, 1], 0.28)
    b = s_curve(rgb[:, 2], 0.26)
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.50, 0.54, 1.25, 1.15)
    # Enhance green-cyan foliage richness without clipping highlights
    green_dom = np.clip(g - 0.5 * (r + b), 0.0, 1.0)
    r2 = 0.012 + 0.935 * r - 0.055 * sh - 0.060 * green_dom + 0.050 * hi
    g2 = 0.020 + 0.965 * g + 0.042 * sh + 0.075 * green_dom + 0.032 * hi
    b2 = 0.018 + 0.930 * b + 0.036 * sh + 0.040 * green_dom - 0.022 * hi
    return _sat(np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0), 1.12)


def lut_54_suspense_muted_olive_grey(rgb: np.ndarray) -> np.ndarray:
    """Suspense muted olive-grey: Fincher-style clinical desaturated olive-slate tension, crushed darks."""
    r = s_curve(rgb[:, 0], 0.34)
    g = s_curve(rgb[:, 1], 0.34)
    b = s_curve(rgb[:, 2], 0.36)
    base = _sat(np.stack([r, g, b], axis=-1), 0.52)
    r, g, b = base[:, 0], base[:, 1], base[:, 2]
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.52, 0.56, 1.25, 1.20)
    r2 = 0.016 + 0.915 * r - 0.024 * sh + 0.010 * mid + 0.018 * hi
    g2 = 0.024 + 0.935 * g + 0.022 * sh + 0.028 * mid + 0.026 * hi
    b2 = 0.018 + 0.895 * b - 0.018 * sh - 0.026 * mid - 0.020 * hi
    return np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0)


def lut_55_sunset_peach_pink_soft(rgb: np.ndarray) -> np.ndarray:
    """Sunset peach-pink soft: romantic coral-peach golden twilight highlights, velvety plum-rose shadows."""
    r = np.power(np.clip(s_curve(rgb[:, 0], 0.16), 1e-6, 1.0), 0.93)
    g = np.power(np.clip(s_curve(rgb[:, 1], 0.16), 1e-6, 1.0), 0.96)
    b = np.power(np.clip(s_curve(rgb[:, 2], 0.15), 1e-6, 1.0), 0.96)
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.50, 0.46, 1.20, 1.10)
    r2 = 0.036 + 0.945 * r + 0.036 * sh + 0.056 * mid + 0.095 * hi
    g2 = 0.026 + 0.925 * g - 0.014 * sh + 0.018 * mid + 0.044 * hi
    b2 = 0.038 + 0.920 * b + 0.048 * sh + 0.014 * mid + 0.018 * hi
    return _sat(np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0), 1.08)


def lut_56_deep_space_high_contrast_blue(rgb: np.ndarray) -> np.ndarray:
    """Deep space high-contrast blue: cosmic abyss cobalt-indigo shadows, razor starlight silver-blue highs."""
    r = s_curve(rgb[:, 0], 0.44)
    g = s_curve(rgb[:, 1], 0.42)
    b = s_curve(rgb[:, 2], 0.40)
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.48, 0.56, 1.30, 1.15)
    r2 = 0.004 + 0.895 * r - 0.068 * sh - 0.035 * mid + 0.045 * hi
    g2 = 0.008 + 0.930 * g - 0.014 * sh + 0.008 * mid + 0.062 * hi
    b2 = 0.022 + 0.985 * b + 0.115 * sh + 0.065 * mid + 0.095 * hi
    return _sat(np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0), 1.16)


def lut_57_infrared_artistic_mono(rgb: np.ndarray) -> np.ndarray:
    """Infrared artistic monochrome: Wood-effect glowing white foliage (high G/R), dramatic jet-black skies (neg B)."""
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    # Classic 720nm infrared monochrome channel mixer: boost G & R, crush pure blue sky
    ir = 0.62 * r + 0.78 * g - 0.40 * b
    ir = np.clip(ir, 0.0, 1.0)
    ir = s_curve(ir, 0.50)
    ir = np.power(np.clip(ir, 1e-6, 1.0), 0.94)
    # Subtle selenium cool-silver print tint
    ro = np.clip(0.008 + 0.980 * ir, 0.0, 1.0)
    go = np.clip(0.010 + 0.986 * ir, 0.0, 1.0)
    bo = np.clip(0.014 + 0.996 * ir, 0.0, 1.0)
    return np.stack([ro, go, bo], axis=-1)


def lut_58_hong_kong_warm_crimson(rgb: np.ndarray) -> np.ndarray:
    """Hong Kong warm crimson contrast: In the Mood for Love rich ruby-vermilion warmth, jade-black shadows."""
    r = s_curve(rgb[:, 0], 0.36)
    g = s_curve(rgb[:, 1], 0.34)
    b = s_curve(rgb[:, 2], 0.34)
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.46, 0.44, 1.30, 1.12)
    r2 = 0.016 + 0.985 * r - 0.032 * sh + 0.072 * mid + 0.115 * hi
    g2 = 0.020 + 0.915 * g + 0.036 * sh - 0.018 * mid + 0.018 * hi
    b2 = 0.016 + 0.875 * b + 0.022 * sh - 0.052 * mid - 0.088 * hi
    return _sat(np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0), 1.18)


def lut_59_morandi_soft_grey_pink(rgb: np.ndarray) -> np.ndarray:
    """Morandi soft muted grey-pink: architectural chalky matte blacks, dusty rose-taupe low-saturation serenity."""
    r = s_curve(rgb[:, 0], 0.12)
    g = s_curve(rgb[:, 1], 0.12)
    b = s_curve(rgb[:, 2], 0.12)
    base = _sat(np.stack([r, g, b], axis=-1), 0.58)
    r, g, b = base[:, 0], base[:, 1], base[:, 2]
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.56, 0.54, 1.15, 1.15)
    r2 = 0.056 + 0.885 * r + 0.024 * sh + 0.036 * mid + 0.032 * hi
    g2 = 0.052 + 0.880 * g + 0.008 * sh + 0.012 * mid + 0.018 * hi
    b2 = 0.056 + 0.885 * b + 0.018 * sh + 0.016 * mid + 0.014 * hi
    return np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0)


def lut_60_commercial_skincare_luminous(rgb: np.ndarray) -> np.ndarray:
    """Commercial skincare luminous soft white: pearlescent beauty-counter studio purity, clean soft rolloff."""
    r = np.power(np.clip(s_curve(rgb[:, 0], 0.10), 1e-6, 1.0), 0.89)
    g = np.power(np.clip(s_curve(rgb[:, 1], 0.10), 1e-6, 1.0), 0.895)
    b = np.power(np.clip(s_curve(rgb[:, 2], 0.10), 1e-6, 1.0), 0.90)
    luma = _luma(r, g, b)
    sh, mid, hi = _split(luma, 0.54, 0.56, 1.15, 1.08)
    r2 = 0.034 + 0.940 * r + 0.016 * sh + 0.018 * mid + 0.034 * hi
    g2 = 0.034 + 0.938 * g + 0.014 * sh + 0.014 * mid + 0.032 * hi
    b2 = 0.038 + 0.936 * b + 0.018 * sh + 0.012 * mid + 0.034 * hi
    return _sat(np.clip(np.stack([r2, g2, b2], axis=-1), 0.0, 1.0), 0.92)


V10_LUTS = [
    ("lut_46_柯达2383重度青橙胶片_Kodak2383HeavyTealOrange.cube", "Kodak 2383 Heavy Teal Orange", lut_46_kodak_2383_heavy_teal_orange),
    ("lut_47_银翼杀手霓虹琥珀_BladeRunnerNeonAmber.cube", "Blade Runner Neon Amber", lut_47_blade_runner_neon_amber),
    ("lut_48_水墨青黛低饱和淡雅_InkWashCyanSlateMuted.cube", "Ink Wash Cyan Slate Muted", lut_48_ink_wash_cyan_slate_muted),
    ("lut_49_日系冬日冷调雪景_JapaneseWinterColdSnow.cube", "Japanese Winter Cold Snow", lut_49_japanese_winter_cold_snow),
    ("lut_50_黑金高奢珠宝高光_LuxuryBlackGoldJewelry.cube", "Luxury Black Gold Jewelry Highlight", lut_50_luxury_black_gold_jewelry),
    ("lut_51_法式复古暖黄电影_FrenchVintageWarmYellow.cube", "French Vintage Warm Yellow", lut_51_french_vintage_warm_yellow),
    ("lut_52_高饱和美食暖光诱人_HighSatFoodWarmGlow.cube", "High Sat Food Warm Glow", lut_52_high_sat_food_warm_glow),
    ("lut_53_航拍翡翠森林苍翠_AerialEmeraldForest.cube", "Aerial Emerald Forest", lut_53_aerial_emerald_forest),
    ("lut_54_悬疑低饱和橄榄灰调_SuspenseMutedOliveGrey.cube", "Suspense Muted Olive Grey", lut_54_suspense_muted_olive_grey),
    ("lut_55_落日蜜桃粉橘柔光_SunsetPeachPinkSoft.cube", "Sunset Peach Pink Soft", lut_55_sunset_peach_pink_soft),
    ("lut_56_深空星海高对比冷蓝_DeepSpaceHighContrastBlue.cube", "Deep Space High Contrast Blue", lut_56_deep_space_high_contrast_blue),
    ("lut_57_红外摄影艺术黑白银盐_InfraredArtisticMono.cube", "Infrared Artistic Monochrome", lut_57_infrared_artistic_mono),
    ("lut_58_港风暖红高反差胶片_HongKongWarmCrimson.cube", "Hong Kong Warm Crimson Contrast", lut_58_hong_kong_warm_crimson),
    ("lut_59_莫兰迪柔雾灰粉高级_MorandiSoftGreyPink.cube", "Morandi Soft Muted Grey Pink", lut_59_morandi_soft_grey_pink),
    ("lut_60_商业护肤通透柔白质感_CommercialSkincareLuminous.cube", "Commercial Skincare Luminous White", lut_60_commercial_skincare_luminous),
]


def main() -> None:
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    probe_rgb = np.array([
        [0.10, 0.12, 0.15], [0.50, 0.50, 0.50], [0.85, 0.82, 0.78],
        [0.20, 0.65, 0.25], [0.15, 0.35, 0.85], [0.85, 0.30, 0.20],
    ], dtype=np.float64)

    for fname, title, fn in V10_LUTS:
        dst = LUT_DIR / fname
        write_cube_lut(dst, title, fn)
        lines = dst.read_text(encoding="utf-8").splitlines()
        assert len(lines) == 4 + 33 ** 3, f"{dst.name}: invalid line count {len(lines)}"
        delta = float(np.mean(np.abs(fn(probe_rgb) - probe_rgb)))
        assert delta > 0.02, f"{dst.name}: transform too weak ({delta:.4f})"
        lut_esc = str(dst).replace("\\", "\\\\").replace(":", "\\:")
        res = subprocess.run(
            [
                FFMPEG_BIN, "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", "testsrc=size=160x90:duration=0.1",
                "-vf", f"lut3d='{lut_esc}'", "-frames:v", "1", "-f", "null", "-",
            ],
            capture_output=True, text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"FFmpeg lut3d failed on {dst.name}: {res.stderr.strip()}")
        print(f"[PASS] {dst.name} ({dst.stat().st_size // 1024} KB, delta={delta:.3f}, ffmpeg lut3d OK)")

    total = len(list(LUT_DIR.glob("lut_*.cube")))
    assert total == 60, f"Expected 60 total .cube LUTs, found {total}"
    print(f"[VERIFIED] 15/15 new LUTs built & FFmpeg-verified; total .cube LUTs = {total}")


if __name__ == "__main__":
    main()
