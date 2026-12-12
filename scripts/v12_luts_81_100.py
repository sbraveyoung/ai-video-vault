#!/usr/bin/env python3
"""Generate 20 Final Cinema LUTs (lut_81..lut_100.cube -> Milestone 100 total .cube LUTs)
in 06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/.
Standard 33x33x33 .cube format (35,937 entries, R varies fastest, then G, then B).
Never touches lut_01..80.cube. Verifies all 20 via /opt/homebrew/bin/ffmpeg -vf lut3d.
"""

from __future__ import annotations

import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE"
FFMPEG = "/opt/homebrew/bin/ffmpeg"
SIZE = 33


def s_curve(x: np.ndarray, contrast: float = 1.12, pivot: float = 0.48) -> np.ndarray:
    c = np.clip(x, 0.0, 1.0)
    lo = pivot * np.power(np.maximum(c / max(pivot, 1e-5), 1e-6), contrast)
    hi = 1.0 - (1.0 - pivot) * np.power(np.maximum((1.0 - c) / max(1.0 - pivot, 1e-5), 1e-6), contrast)
    return np.where(c <= pivot, lo, hi)


def luma(rgb: np.ndarray) -> np.ndarray:
    return (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2])[..., None]


def adjust_sat(rgb: np.ndarray, sat: float, vibrance: float = 0.0) -> np.ndarray:
    y = luma(rgb)
    diff = rgb - y
    if vibrance != 0.0:
        mx = np.max(rgb, axis=-1, keepdims=True)
        mn = np.min(rgb, axis=-1, keepdims=True)
        cur_sat = mx - mn
        eff_sat = sat + vibrance * (1.0 - cur_sat)
        return y + diff * eff_sat
    return y + diff * sat


def apply_mat(rgb: np.ndarray, m: list[list[float]]) -> np.ndarray:
    return np.einsum("ij,...j->...i", np.array(m, dtype=np.float64), rgb)


def split_tone(
    rgb: np.ndarray,
    sh_tint: tuple[float, float, float],
    hi_tint: tuple[float, float, float],
    mid_tint: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> np.ndarray:
    y = luma(rgb)
    w_sh = np.power(np.clip(1.0 - y * 1.45, 0.0, 1.0), 1.6)
    w_hi = np.power(np.clip((y - 0.35) / 0.65, 0.0, 1.0), 1.5)
    w_mid = np.clip(4.0 * y * (1.0 - y), 0.0, 1.0)
    out = (
        rgb
        + w_sh * np.array(sh_tint, dtype=np.float64)
        + w_hi * np.array(hi_tint, dtype=np.float64)
        + w_mid * np.array(mid_tint, dtype=np.float64)
    )
    return out


def lift_gamma_gain(
    rgb: np.ndarray,
    lift: tuple[float, float, float] = (0.0, 0.0, 0.0),
    gamma: tuple[float, float, float] = (1.0, 1.0, 1.0),
    gain: tuple[float, float, float] = (1.0, 1.0, 1.0),
) -> np.ndarray:
    lv = np.array(lift, dtype=np.float64)
    gv = np.array(gamma, dtype=np.float64)
    gn = np.array(gain, dtype=np.float64)
    x = np.clip(rgb * gn + lv * (1.0 - rgb), 0.0, 1.0)
    return np.power(np.maximum(x, 1e-6), 1.0 / gv)


def soft_knee(rgb: np.ndarray, floor: float = 0.0, ceil: float = 1.0) -> np.ndarray:
    x = np.clip(rgb, 0.0, 1.0)
    return floor + x * (ceil - floor)


def grade_look(rgb: np.ndarray, key: str) -> np.ndarray:
    x = rgb.astype(np.float64)

    if key == "nordic_fjord":
        # Nordic Fjord Slate: crisp cool slate shadows, muted desaturated greens, icy steel highlights
        o = s_curve(x, 1.16, 0.46)
        o = adjust_sat(o, 0.74, vibrance=0.08)
        o = apply_mat(o, [[0.94, 0.03, 0.03], [0.00, 0.99, 0.01], [0.02, 0.05, 0.99]])
        o = split_tone(o, (-0.018, 0.006, 0.034), (0.008, 0.012, 0.018), (-0.008, 0.002, 0.010))
        return np.clip(soft_knee(o, 0.015, 0.975), 0.0, 1.0)

    if key == "kyoto_moss":
        # Kyoto Moss Rain: damp emerald-moss midtones, soft misty lifted blacks, cool jade rain highlights
        o = s_curve(x, 1.10, 0.44)
        o = adjust_sat(o, 0.84, vibrance=0.10)
        o = apply_mat(o, [[0.92, 0.06, 0.00], [0.02, 1.05, -0.02], [-0.01, 0.05, 0.96]])
        o = split_tone(o, (-0.014, 0.022, 0.016), (0.006, 0.016, 0.012), (-0.008, 0.014, 0.004))
        return np.clip(soft_knee(o, 0.028, 0.965), 0.0, 1.0)

    if key == "sahara_amber":
        # Sahara Amber Dust: warm ochre/amber highlights, toasted terracotta mids, dusty warm lifted shadow floor
        o = s_curve(x, 1.14, 0.50)
        o = adjust_sat(o, 0.94, vibrance=0.12)
        o = lift_gamma_gain(o, (0.020, 0.008, -0.004), (1.06, 1.01, 0.91), (1.06, 1.00, 0.86))
        o = split_tone(o, (0.024, 0.010, -0.010), (0.042, 0.022, -0.024))
        return np.clip(soft_knee(o, 0.022, 0.985), 0.0, 1.0)

    if key == "midnight_indigo":
        # Midnight Indigo Neon: deep midnight-indigo shadows, crisp luminous cyan-magenta urban highlights
        o = s_curve(x, 1.28, 0.44)
        o = adjust_sat(o, 1.12, vibrance=0.14)
        o = apply_mat(o, [[1.02, -0.03, 0.04], [-0.02, 0.98, 0.06], [0.04, 0.04, 1.08]])
        o = split_tone(o, (-0.016, -0.008, 0.046), (0.022, 0.010, 0.032), (-0.008, -0.004, 0.018))
        return np.clip(o, 0.0, 1.0)

    if key == "velvet_burgundy":
        # Velvet Burgundy Drama: opulent wine-red shadow depth, warm ivory skin/candlelight rolloff
        o = s_curve(x, 1.24, 0.45)
        o = adjust_sat(o, 0.92)
        o = apply_mat(o, [[1.08, 0.02, -0.04], [-0.03, 0.95, 0.01], [0.03, -0.04, 0.97]])
        o = split_tone(o, (0.034, -0.014, 0.010), (0.028, 0.018, 0.002), (0.012, -0.008, -0.002))
        return np.clip(soft_knee(o, 0.012, 0.97), 0.0, 1.0)

    if key == "warm_linen":
        # Warm Linen Daylight: airy sunlit linen whites, gentle low-contrast organic warmth
        o = s_curve(x, 0.96, 0.52)
        o = adjust_sat(o, 0.90, vibrance=0.08)
        o = lift_gamma_gain(o, (0.018, 0.015, 0.010), (1.06, 1.05, 1.00), (1.03, 1.01, 0.96))
        o = split_tone(o, (0.012, 0.009, 0.002), (0.024, 0.018, 0.006))
        return np.clip(soft_knee(o, 0.018, 0.992), 0.0, 1.0)

    if key == "crisp_alpine":
        # Crisp Alpine Snow: clean icy glacier cyan-white highlights, sharp high-altitude micro-contrast
        o = s_curve(x, 1.18, 0.50)
        o = adjust_sat(o, 0.96, vibrance=0.10)
        o = lift_gamma_gain(o, (-0.005, 0.002, 0.014), (0.98, 1.01, 1.06), (0.98, 1.01, 1.06))
        o = split_tone(o, (-0.012, 0.004, 0.024), (-0.004, 0.008, 0.020))
        return np.clip(o, 0.0, 1.0)

    if key == "polaroid_600":
        # Vintage Polaroid 600: signature faded warm-green shadows, creamy yellow-magenta instant print highs
        o = s_curve(x, 1.04, 0.48)
        o = adjust_sat(o, 0.82)
        o = apply_mat(o, [[1.02, 0.04, -0.04], [0.02, 0.98, 0.02], [-0.03, 0.06, 0.92]])
        o = split_tone(o, (-0.006, 0.026, 0.022), (0.032, 0.018, -0.014), (0.008, 0.006, -0.006))
        return np.clip(soft_knee(o, 0.052, 0.955), 0.0, 1.0)

    if key == "emerald_wuxia":
        # Emerald Jade Wuxia: cinematic Chinese martial arts rich jade-teal shadows & warm amber lantern mids
        o = s_curve(x, 1.22, 0.46)
        o = adjust_sat(o, 0.96, vibrance=0.12)
        o = apply_mat(o, [[0.96, 0.04, -0.04], [0.00, 1.06, 0.02], [-0.02, 0.07, 0.96]])
        o = split_tone(o, (-0.024, 0.026, 0.024), (0.030, 0.020, -0.012), (-0.004, 0.010, 0.002))
        return np.clip(soft_knee(o, 0.010, 0.975), 0.0, 1.0)

    if key == "titanium_scifi":
        # Titanium Sci-Fi Steel: clinical brushed-titanium desaturated cyan-gray with steely metallic highs
        o = s_curve(x, 1.26, 0.47)
        o = adjust_sat(o, 0.62, vibrance=0.06)
        o = apply_mat(o, [[0.90, 0.04, 0.06], [0.00, 0.98, 0.04], [0.02, 0.08, 0.98]])
        o = split_tone(o, (-0.018, 0.004, 0.024), (-0.006, 0.012, 0.024))
        return np.clip(soft_knee(o, 0.014, 0.98), 0.0, 1.0)

    if key == "peach_blossom":
        # Peach Blossom Spring: delicate pastel rose-peach midtones, luminous soft sakura highlights
        o = s_curve(x, 1.02, 0.52)
        o = adjust_sat(o, 1.04, vibrance=0.10)
        o = lift_gamma_gain(o, (0.018, 0.010, 0.016), (1.07, 1.02, 1.03), (1.05, 0.99, 1.01))
        o = split_tone(o, (0.014, 0.004, 0.018), (0.036, 0.016, 0.014), (0.016, 0.004, 0.008))
        return np.clip(soft_knee(o, 0.020, 0.99), 0.0, 1.0)

    if key == "espresso_coffee":
        # Espresso Dark Coffee: rich roasted brown-black shadows, warm caramel-bronze highlights
        o = s_curve(x, 1.24, 0.42)
        o = adjust_sat(o, 0.78)
        o = lift_gamma_gain(o, (0.012, 0.004, -0.008), (0.98, 0.92, 0.84), (1.02, 0.95, 0.84))
        o = split_tone(o, (0.022, 0.008, -0.012), (0.030, 0.018, -0.008))
        return np.clip(soft_knee(o, 0.014, 0.955), 0.0, 1.0)

    if key == "deep_ocean":
        # Deep Ocean Abyss: submerged Prussian-blue depths, bioluminescent aqua-cyan highlight accents
        o = s_curve(x, 1.24, 0.44)
        o = adjust_sat(o, 0.90, vibrance=0.14)
        o = apply_mat(o, [[0.82, 0.06, 0.04], [-0.02, 0.98, 0.08], [0.00, 0.10, 1.06]])
        o = split_tone(o, (-0.024, 0.006, 0.044), (-0.012, 0.024, 0.034))
        return np.clip(o, 0.0, 1.0)

    if key == "golden_wheat":
        # Golden Wheat Harvest: nostalgic autumn sunlight, glowing honey-gold highs, warm olive foliage
        o = s_curve(x, 1.12, 0.49)
        o = adjust_sat(o, 1.06, vibrance=0.10)
        o = apply_mat(o, [[1.06, 0.04, -0.06], [0.02, 1.01, -0.04], [-0.04, 0.02, 0.88]])
        o = split_tone(o, (0.012, 0.008, -0.010), (0.044, 0.030, -0.022))
        return np.clip(soft_knee(o, 0.016, 0.985), 0.0, 1.0)

    if key == "silver_noir":
        # Silver Halide Noir: classic dramatic high-contrast monochrome silver-gelatin film with crisp tonal punch
        # Weighted panchromatic film emulsion (red-boosted skin/sky separation)
        mono = np.clip(0.34 * x[..., 0] + 0.54 * x[..., 1] + 0.12 * x[..., 2], 0.0, 1.0)
        mono = s_curve(mono, 1.44, 0.46)
        # Subtle selenium-silver cool-neutral split
        r = mono * 0.995 + 0.006 * np.power(1.0 - mono, 2.0)
        g = mono * 0.998 + 0.008 * np.power(1.0 - mono, 2.0)
        b = mono * 1.008 + 0.014 * np.power(1.0 - mono, 2.0)
        return np.clip(soft_knee(np.stack([r, g, b], axis=-1), 0.008, 0.985), 0.0, 1.0)

    if key == "cyberpunk_mc":
        # Cyberpunk Magenta-Cyan: electric neon magenta highlights & vibrant electric teal-cyan shadows
        o = s_curve(x, 1.28, 0.47)
        o = adjust_sat(o, 1.24, vibrance=0.16)
        o = apply_mat(o, [[1.08, -0.06, 0.08], [-0.04, 0.96, 0.10], [0.08, 0.04, 1.06]])
        o = split_tone(o, (-0.024, 0.028, 0.042), (0.048, -0.016, 0.044))
        return np.clip(o, 0.0, 1.0)

    if key == "terracotta_med":
        # Terracotta Mediterranean: sun-baked Tuscan clay oranges, azure-teal skies, warm coastal glow
        o = s_curve(x, 1.14, 0.49)
        o = adjust_sat(o, 1.08, vibrance=0.12)
        o = apply_mat(o, [[1.08, 0.03, -0.06], [-0.01, 0.98, 0.02], [-0.04, 0.06, 0.96]])
        o = split_tone(o, (0.018, 0.004, -0.008), (0.038, 0.018, -0.016))
        return np.clip(soft_knee(o, 0.014, 0.985), 0.0, 1.0)

    if key == "misty_bamboo":
        # Misty Bamboo Ink: Neo-Chinese ink wash aesthetic — soft celadon-slate atmosphere & calligraphic charcoal blacks
        o = s_curve(x, 1.18, 0.44)
        o = adjust_sat(o, 0.56, vibrance=0.10)
        o = apply_mat(o, [[0.92, 0.06, 0.02], [0.01, 1.02, 0.00], [0.00, 0.05, 0.96]])
        o = split_tone(o, (-0.012, 0.010, 0.012), (0.010, 0.016, 0.010))
        return np.clip(soft_knee(o, 0.026, 0.965), 0.0, 1.0)

    if key == "champagne_lux":
        # Champagne Luxury Glow: silky warm champagne-gold highlight sheen, velvety neutral shadows for high-end commercials
        o = s_curve(x, 1.10, 0.48)
        o = adjust_sat(o, 0.94, vibrance=0.06)
        o = lift_gamma_gain(o, (0.010, 0.008, 0.004), (1.04, 1.02, 0.97), (1.04, 1.02, 0.94))
        o = split_tone(o, (0.006, 0.004, 0.002), (0.036, 0.028, 0.008))
        return np.clip(soft_knee(o, 0.012, 0.988), 0.0, 1.0)

    # classic_broadcast: clean neutral broadcast Rec.709 balance with gentle filmic highlight rolloff
    o = s_curve(x, 1.06, 0.48)
    o = adjust_sat(o, 1.03, vibrance=0.04)
    return np.clip(soft_knee(o, 0.008, 0.988), 0.0, 1.0)


LUT_SPECS: list[tuple[str, str, str]] = [
    ("lut_81_北欧峡湾冷灰石板电影调_NordicFjordSlate.cube", "Nordic Fjord Slate", "nordic_fjord"),
    ("lut_82_京都苔雨幽绿静谧胶片调_KyotoMossRain.cube", "Kyoto Moss Rain", "kyoto_moss"),
    ("lut_83_撒哈拉琥珀沙尘炙热电影调_SaharaAmberDust.cube", "Sahara Amber Dust", "sahara_amber"),
    ("lut_84_午夜靛蓝霓虹都市夜景调_MidnightIndigoNeon.cube", "Midnight Indigo Neon", "midnight_indigo"),
    ("lut_85_丝绒勃艮第戏剧深红质感调_VelvetBurgundyDrama.cube", "Velvet Burgundy Drama", "velvet_burgundy"),
    ("lut_86_暖白亚麻日光清透通透调_WarmLinenDaylight.cube", "Warm Linen Daylight", "warm_linen"),
    ("lut_87_阿尔卑斯冷冽雪山晶莹调_CrispAlpineSnow.cube", "Crisp Alpine Snow", "crisp_alpine"),
    ("lut_88_复古宝丽来600即时成像调_VintagePolaroid600.cube", "Vintage Polaroid 600", "polaroid_600"),
    ("lut_89_翡翠碧玉武侠国风影调_EmeraldJadeWuxia.cube", "Emerald Jade Wuxia", "emerald_wuxia"),
    ("lut_90_钛合金科幻冷钢金属影调_TitaniumSciFiSteel.cube", "Titanium Sci-Fi Steel", "titanium_scifi"),
    ("lut_91_春日桃花粉暖浪漫清透调_PeachBlossomSpring.cube", "Peach Blossom Spring", "peach_blossom"),
    ("lut_92_意式浓缩深烘咖啡暗暖调_EspressoDarkCoffee.cube", "Espresso Dark Coffee", "espresso_coffee"),
    ("lut_93_深海幽蓝潜渊冷峻影调_DeepOceanAbyss.cube", "Deep Ocean Abyss", "deep_ocean"),
    ("lut_94_秋收金麦暖阳田园胶片调_GoldenWheatHarvest.cube", "Golden Wheat Harvest", "golden_wheat"),
    ("lut_95_卤化银经典黑白黑色电影调_SilverHalideNoir.cube", "Silver Halide Noir", "silver_noir"),
    ("lut_96_赛博朋克品红青蓝霓虹调_CyberpunkMagentaCyan.cube", "Cyberpunk Magenta-Cyan", "cyberpunk_mc"),
    ("lut_97_地中海赤陶暖橘阳光度假调_TerracottaMediterranean.cube", "Terracotta Mediterranean", "terracotta_med"),
    ("lut_98_烟雨翠竹新中式水墨影调_MistyBambooInk.cube", "Misty Bamboo Ink", "misty_bamboo"),
    ("lut_99_香槟鎏金高奢柔和光泽调_ChampagneLuxuryGlow.cube", "Champagne Luxury Glow", "champagne_lux"),
    ("lut_100_经典广播级精准平衡还原调_ClassicBroadcastBalanced.cube", "Classic Broadcast Balanced", "classic_broadcast"),
]


def _write_and_verify_one(spec: tuple[str, str, str]) -> str:
    fname, title, key = spec
    out_path = LUT_DIR / fname
    vals = np.linspace(0.0, 1.0, SIZE, dtype=np.float64)
    # Standard .cube order: B outermost, G middle, R fastest
    bb, gg, rr = np.meshgrid(vals, vals, vals, indexing="ij")
    grid = np.stack([rr, gg, bb], axis=-1).reshape(-1, 3)
    res = np.clip(grade_look(grid, key), 0.0, 1.0)

    lines = [
        f'TITLE "{title}"',
        f"LUT_3D_SIZE {SIZE}",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
    ]
    lines.extend(f"{r:.6f} {g:.6f} {b:.6f}" for r, g, b in res)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Verify live through FFmpeg lut3d filter
    escaped = str(out_path).replace(":", "\\:").replace("'", "\\'")
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i", "smptehdbars=size=320x180:duration=0.1",
        "-vf", f"lut3d=file='{escaped}'",
        "-f", "null", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg lut3d failed for {fname}: {proc.stderr}")
    return f"  [OK LUT] {fname} ({len(res)} entries, ffmpeg lut3d PASS)"


def main() -> None:
    print("[v12_luts_81_100] Generating & FFmpeg-verifying 20 cinema LUTs (lut_81..lut_100.cube)...")
    with ProcessPoolExecutor(max_workers=6) as ex:
        for msg in ex.map(_write_and_verify_one, LUT_SPECS):
            print(msg)
    total = len(list(LUT_DIR.glob("lut_*.cube")))
    print(f"[v12_luts_81_100] Done! Total .cube LUTs in folder: {total}")


if __name__ == "__main__":
    main()
