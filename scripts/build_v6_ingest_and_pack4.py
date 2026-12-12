#!/usr/bin/env python3
"""Round 4 (V6): Ingest 28 Pro scenery JPGs (nat_65..nat_92), generate 14 textures/mattes (tex_17..tex_30), and write 4 creator templates (template_07..template_10)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from scipy.ndimage import gaussian_filter

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_v5_luts_and_textures import fbm_noise, save_rgb_png

BRAIN_DIR = Path("/Users/sbraveyoung/.gemini/antigravity-cli/brain/3bd30486-a67a-4e2d-9226-05d299113bfc")
NATURE_DIR = ROOT / "01_images_图片素材" / "nature_scenery_自然风光与通用空镜"
TEX_DIR = ROOT / "10_textures_and_mattes_质感底纹与遮罩"
TPL_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "templates_爆款分镜与提示词模板"


# ==================== PART 1: INGEST 28 PRO SCENERY JPGS (nat_65..nat_92) ====================

INGEST_MAP: list[tuple[str, str, tuple[int, int]]] = [
    ("nat_65_aurora_snow_cabin_9x16_1796880345457.jpg", "nat_65_极光雪松木屋静谧夜空_9x16.png", (1080, 1920)),
    ("nat_66_sakura_stone_bridge_9x16_1796880356246.jpg", "nat_66_樱花飘落古石桥溪流_9x16.png", (1080, 1920)),
    ("nat_67_sunflower_field_aerial_16x9_1796880364605.jpg", "nat_67_金色向日葵花海航拍黄昏_16x9.png", (1920, 1080)),
    ("nat_68_ginkgo_golden_avenue_9x16_1796880374333.jpg", "nat_68_深秋银杏金叶光影大道_9x16.png", (1080, 1920)),
    ("nat_69_storm_clouds_ocean_16x9_1796880390392.jpg", "nat_69_雷暴乌云闪电怒海宽幅_16x9.png", (1920, 1080)),
    ("nat_70_iceland_black_sand_waves_9x16_1796880402217.jpg", "nat_70_冰岛黑沙滩玄武岩巨浪_9x16.png", (1080, 1920)),
    ("nat_71_guilin_karst_mist_16x9_1796880422930.jpg", "nat_71_桂林喀斯特山水晨雾倒影_16x9.png", (1920, 1080)),
    ("nat_73_xianxia_floating_peaks_9x16_1796880351606.jpg", "nat_72_仙侠云海浮峰飞瀑亭台_9x16.png", (1080, 1920)),
    ("nat_74_crimson_palace_snow_plum_9x16_1796880362494.jpg", "nat_73_朱红宫墙飞雪傲梅古韵_9x16.png", (1080, 1920)),
    ("nat_75_jiangnan_rainy_alley_9x16_1796880370775.jpg", "nat_74_江南烟雨灯笼青石古巷_9x16.png", (1080, 1920)),
    ("nat_76_cliff_pine_sunset_vista_9x16_1796880379022.jpg", "nat_75_悬崖古松残阳叠嶂远景_9x16.png", (1080, 1920)),
    ("nat_77_lotus_pond_pavilion_night_16x9_1796880390049.jpg", "nat_76_荷塘月色古典水榭夜景_16x9.png", (1920, 1080)),
    ("nat_78_dunhuang_desert_grotto_light_16x9_1796880398416.jpg", "nat_77_敦煌大漠石窟光束奇观_16x9.png", (1920, 1080)),
    ("nat_79_bamboo_forest_temple_stairs_9x16_1796880407977.jpg", "nat_78_翠竹林海雾霭石阶古刹_9x16.png", (1080, 1920)),
    ("nat_80_golden_palace_corridor_candles_16x9_1796880419030.jpg", "nat_79_皇宫鎏金长廊摇曳烛海_16x9.png", (1920, 1080)),
    ("nat_81_cyber_elevated_monorail_9x16_1796880345347.jpg", "nat_80_赛博雨夜高架轻轨霓虹_9x16.png", (1080, 1920)),
    ("nat_82_penthouse_executive_office_9x16_1796880357863.jpg", "nat_81_摩天顶层总裁落地窗空景_9x16.png", (1080, 1920)),
    ("nat_83_rainy_neon_corner_empty_9x16_1796880366831.jpg", "nat_82_午夜暴雨霓虹无人街角_9x16.png", (1080, 1920)),
    ("nat_84_dark_underground_garage_9x16_1796880375693.jpg", "nat_83_悬疑雾夜暗黑地下车库_9x16.png", (1080, 1920)),
    ("nat_85_space_station_earth_view_16x9_1796880385062.jpg", "nat_84_太空空间站舷窗蔚蓝地球_16x9.png", (1920, 1080)),
    ("nat_86_holographic_data_hub_16x9_1796880401634.jpg", "nat_85_全息蓝金未来数据中枢_16x9.png", (1920, 1080)),
    ("nat_87_vintage_jazz_lounge_empty_16x9_1796880413333.jpg", "nat_86_复古黑胶爵士酒吧空卡座_16x9.png", (1920, 1080)),
    ("nat_88_gothic_castle_mist_gate_9x16_1796880423430.jpg", "nat_87_雾夜中世纪哥特古堡铁门_9x16.png", (1080, 1920)),
    ("nat_89_morning_dew_leaf_macro_9x16_1796880352110.jpg", "nat_88_清晨露珠翠叶超微距_9x16.png", (1080, 1920)),
    ("nat_90_molten_lava_gold_macro_16x9_1796880361558.jpg", "nat_89_炽热火山熔岩金脉微距_16x9.png", (1920, 1080)),
    ("nat_91_crystal_prism_rainbow_podium_9x16_1796880370738.jpg", "nat_90_水晶棱镜彩虹折射展台_9x16.png", (1080, 1920)),
    ("nat_92_white_jade_marble_podium_9x16_1796880380957.jpg", "nat_91_白玉大理石树影光斑展台_9x16.png", (1080, 1920)),
    ("nat_93_deep_blue_gold_silk_16x9_1796880403288.jpg", "nat_92_深海蓝金流体丝绸质感_16x9.png", (1920, 1080)),
]


def ingest_nat_65_to_92() -> list[Path]:
    NATURE_DIR.mkdir(parents=True, exist_ok=True)
    out: list[Path] = []
    for src_name, dst_name, target_wh in INGEST_MAP:
        src = BRAIN_DIR / src_name
        if not src.exists():
            raise FileNotFoundError(f"Missing raw JPG: {src}")
        with Image.open(src) as im:
            rgb = im.convert("RGB")
            orig_wh = rgb.size
            fitted = ImageOps.fit(rgb, target_wh, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
            dst = NATURE_DIR / dst_name
            fitted.save(dst, format="PNG", optimize=True)
        # Verify written PNG immediately
        with Image.open(dst) as chk:
            assert chk.size == target_wh, f"{dst.name}: size {chk.size} != {target_wh}"
            assert chk.mode == "RGB", f"{dst.name}: mode {chk.mode} != RGB"
        assert dst.stat().st_size >= 50_000, f"{dst.name} too small ({dst.stat().st_size} B)"
        print(f"[OK] {dst.name}: {orig_wh} -> {target_wh} ({dst.stat().st_size // 1024} KB)")
        out.append(dst)

    # Confirm zero numbering gaps across nat_01..nat_92
    for n in range(1, 93):
        matches = list(NATURE_DIR.glob(f"nat_{n:02d}_*.png"))
        assert len(matches) == 1, f"Numbering gap/duplicate for nat_{n:02d}: {matches}"
    print("[VERIFIED] Continuous nat_01..nat_92 (92/92 PNGs present, zero gaps).")
    return out


# ==================== PART 2: 14 MORE PROCEDURAL TEXTURES & LUMA MATTES (tex_17..tex_30) ====================


def build_tex_17_tileable_water_caustics() -> Path:
    """Truly seamless tileable underwater caustic light-network map (16:9, periodic in both X & Y)."""
    w, h = 1920, 1080
    u = np.linspace(0.0, 2.0 * math.pi, w, endpoint=False, dtype=np.float32)
    v = np.linspace(0.0, 2.0 * math.pi, h, endpoint=False, dtype=np.float32)
    uu, vv = np.meshgrid(u, v)

    # Periodic multi-wave domain warping creating crisp organic Voronoi-like caustic filaments
    p = np.zeros_like(uu)
    q = np.zeros_like(vv)
    waves = [
        (3, 2, 0.55, 0.4),
        (-2, 4, 0.48, 1.3),
        (5, -3, 0.36, 2.1),
        (4, 5, 0.30, 0.9),
        (-6, -2, 0.25, 3.0),
        (7, 4, 0.20, 1.7),
        (-3, 7, 0.18, 2.6),
    ]
    for kx, ky, amp, ph in waves:
        arg = kx * uu + ky * vv + ph
        p += amp * np.sin(arg)
        q += amp * np.cos(arg + 0.8)

    # Second-order periodic caustic interference ridges (sharp bright filaments on turquoise water)
    c1 = np.abs(np.sin(2.0 * uu + p * 1.45) + np.cos(2.0 * vv + q * 1.45))
    c2 = np.abs(np.sin(3.0 * uu - 2.0 * vv + q * 1.25) - np.cos(2.0 * uu + 3.0 * vv + p * 1.25))
    c3 = np.abs(np.sin(4.0 * uu + 2.0 * vv - p * 1.1) + np.sin(3.0 * vv - 2.0 * uu + q * 1.1))

    # Sharp bright caustic ridges where interference crosses zero
    r1 = np.exp(-((c1 / 0.34) ** 2))
    r2 = np.exp(-((c2 / 0.36) ** 2))
    r3 = np.exp(-((c3 / 0.40) ** 2))
    caustic = np.clip(r1 * 0.55 + r2 * 0.45 + r3 * 0.32 + (r1 * r2) * 0.85, 0.0, 1.35)
    caustic = np.power(np.clip(caustic, 0.0, 1.0), 1.45)

    # Rich turquoise pool depth + shimmering golden-cyan caustic web (strictly seamless!)
    r = 14.0 + caustic * 218.0 + (caustic ** 2.5) * 35.0
    g = 86.0 + caustic * 165.0 + (caustic ** 2.0) * 18.0
    b = 118.0 + caustic * 135.0
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_17_无缝平铺水下阳光焦散纹理_TileableWaterCaustics_16x9.png")


def build_tex_18_concrete_plaster_wall() -> Path:
    """Minimalist architectural microcement / concrete plaster wall with soft trowel texture & skylight glow."""
    w, h = 1920, 1080
    rng = np.random.default_rng(218)
    broad = fbm_noise(h, w, [(260, 0.45), (110, 0.30), (42, 0.16), (14, 0.09)], seed=218)
    # Subtle wide architectural plaster trowel sweeps
    trowel_raw = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)
    trowel = gaussian_filter(trowel_raw, sigma=(9.0, 32.0)) * 22.0
    # Fine mineral cement sand grain + tiny air-bubble pinholes
    sand = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.65) * 6.0
    pores = (rng.uniform(0.0, 1.0, (h, w)) > 0.9975).astype(np.float32)
    pores = gaussian_filter(pores, sigma=0.95) * 105.0

    # Soft gallery upper-left skylight falloff
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    light = 22.0 * np.exp(-(((xx / w - 0.30) / 0.55) ** 2 + ((yy / h - 0.22) / 0.58) ** 2))
    vig = -16.0 * np.clip(((xx / w - 0.5) * 1.45) ** 2 + ((yy / h - 0.5) * 1.45) ** 2 - 0.25, 0.0, 1.0)

    base = 148.0 + (broad - 0.5) * 38.0 + trowel + sand - pores + light + vig
    # Warm stone-grey architectural microcement tint
    r = base * 1.01
    g = base * 0.995
    b = base * 0.965
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_18_极简微水泥清水混凝土墙面底纹_ConcretePlasterWall_16x9.png")


def build_tex_19_marble_veins() -> Path:
    """Luxury white Carrara marble with bold flowing charcoal & shimmering champagne-gold mineral veins (9:16)."""
    w, h = 1080, 1920
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h

    # Large-scale organic turbulence for dramatic geological marble slabs
    w_big = fbm_noise(h, w, [(420, 0.55), (180, 0.30), (65, 0.15)], seed=219)
    w_med = fbm_noise(h, w, [(220, 0.55), (80, 0.30), (26, 0.15)], seed=319)
    cloud = fbm_noise(h, w, [(360, 0.60), (140, 0.28), (48, 0.12)], seed=419)

    # Bold sweeping diagonal Carrara fractures (low spatial frequency so veins flow gracefully across full canvas)
    field_a = (xn * 1.15 + yn * 1.35) + (w_big - 0.5) * 1.45 + (w_med - 0.5) * 0.38
    field_b = (xn * 0.95 - yn * 0.85) + (w_med - 0.5) * 1.35 + (w_big - 0.5) * 0.45

    # Primary charcoal-slate marble veins + soft mineral smoky shadow halos
    s_a = np.abs(np.sin(field_a * math.pi * 1.35))
    v_sharp = np.exp(-((s_a / 0.042) ** 2))
    v_halo = np.exp(-((s_a / 0.18) ** 2)) * 0.42

    # Secondary champagne-gold mineral seams weaving through marble
    s_b = np.abs(np.sin(field_b * math.pi * 1.15 + 0.5))
    v_gold = np.exp(-((s_b / 0.028) ** 2))
    v_gold_soft = np.exp(-((s_b / 0.10) ** 2)) * 0.28

    # Creamy bright Italian Carrara white base + soft slate clouding + crisp veins + warm metallic gold
    r = 246.0 - (1.0 - cloud) * 18.0 - v_halo * 52.0 - v_sharp * 112.0 + v_gold * 18.0 - v_gold_soft * 12.0
    g = 245.0 - (1.0 - cloud) * 18.0 - v_halo * 50.0 - v_sharp * 110.0 - v_gold * 42.0 - v_gold_soft * 22.0
    b = 242.0 - (1.0 - cloud) * 16.0 - v_halo * 45.0 - v_sharp * 102.0 - v_gold * 128.0 - v_gold_soft * 46.0
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_19_奢华白底灰金大理石天然纹理_WhiteGoldMarbleVeins_9x16.png")


def build_tex_20_dark_carbon_fiber_weave() -> Path:
    """Precision 2x2 twill dark carbon-fiber weave texture with realistic directional sheen (16:9)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # Crisp 2x2 diagonal twill weave cell (12px cell period)
    cell = 12.0
    cx = np.floor(xx / cell).astype(np.int32)
    cy = np.floor(yy / cell).astype(np.int32)
    fx = (xx % cell) / cell
    fy = (yy % cell) / cell

    # 2x2 twill pattern: ((cx + cy) % 4) < 2 selects horizontal vs vertical fiber tow
    is_h = ((cx + cy) % 4) < 2

    # Smooth cylindrical specular profile across each tow + fine individual carbon filament striations
    prof_h = np.sin(fy * math.pi) * (0.72 + 0.28 * np.sin(fx * math.pi))
    prof_v = np.sin(fx * math.pi) * (0.72 + 0.28 * np.sin(fy * math.pi))
    fil_h = 0.90 + 0.10 * np.sin(fy * math.pi * 6.0)
    fil_v = 0.90 + 0.10 * np.sin(fx * math.pi * 6.0)

    tow_h = prof_h * fil_h * 52.0 + 14.0
    tow_v = prof_v * fil_v * 34.0 + 10.0
    weave = np.where(is_h, tow_h, tow_v)

    # Studio specular highlight across carbon surface + dark vignette
    xn, yn = xx / w, yy / h
    sheen = 1.0 + 0.55 * np.exp(-((xn * 0.72 + yn * 0.52 - 0.62) / 0.26) ** 2)
    vig = 1.0 - 0.35 * np.clip(((xn - 0.5) * 1.45) ** 2 + ((yn - 0.5) * 1.45) ** 2, 0.0, 1.0)
    val = weave * sheen * vig

    r = val * 0.94
    g = val * 0.98
    b = val * 1.06 + 1.5
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_20_暗黑碳纤维精密斜纹质感底纹_DarkCarbonFiberWeave_16x9.png")


def build_tex_21_holographic_foil_iridescent() -> Path:
    """Silky luxury pearlescent holographic foil thin-film silk waves (9:16)."""
    w, h = 1080, 1920
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h

    # Smooth sweeping liquid-chrome silk undulations (clean editorial luxury aesthetic)
    w1 = fbm_noise(h, w, [(480, 0.70), (220, 0.30)], seed=221)
    fold = (
        np.sin(xn * 2.8 + yn * 3.6 + w1 * 2.6) * 0.55
        + np.cos(xn * 1.9 - yn * 2.9 + w1 * 2.2) * 0.45
    )
    # Metallic directional specular sheen along liquid foil ridges
    gy, gx = np.gradient(fold * 42.0)
    nz = np.ones_like(gx)
    norm = np.sqrt(gx * gx + gy * gy + nz * nz)
    nx, ny, nz = -gx / norm, -gy / norm, nz / norm
    spec = np.clip(nx * (-0.42) + ny * (-0.52) + nz * 0.74, 0.0, 1.0) ** 3.2

    # Refined pearlescent pastel rainbow thin-film shift (silver-pearl base + iridescent cyan/lilac/rose/champagne)
    phase = (xn * 1.1 + yn * 1.45) * 2.6 + fold * 2.1
    r = 186.0 + 46.0 * np.cos(phase + 0.1) + spec * 52.0
    g = 190.0 + 42.0 * np.cos(phase + 2.1) + spec * 50.0
    b = 206.0 + 42.0 * np.cos(phase + 4.1) + spec * 48.0

    rng = np.random.default_rng(421)
    shimmer = gaussian_filter(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), sigma=0.55) * 3.5
    return save_rgb_png(
        np.stack([r + shimmer, g + shimmer, b + shimmer], axis=-1),
        "tex_21_全息镭射虹彩金属箔质感底纹_HolographicFoilIridescent_9x16.png",
    )


def build_tex_22_halftone_comic_dots() -> Path:
    """Angled 45-degree Ben-Day comic halftone dot overlay (16:9, Multiply/Overlay ready)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # Rotate coordinate grid by 45 degrees for authentic classic print halftone screen
    ang = math.radians(38.0)
    ca, sa = math.cos(ang), math.sin(ang)
    rx = xx * ca - yy * sa
    ry = xx * sa + yy * ca

    pitch = 16.0
    gx = ((rx % pitch) / pitch) - 0.5
    gy = ((ry % pitch) / pitch) - 0.5
    dist = np.sqrt(gx * gx + gy * gy)

    # Radial comic pop-art density ramp (crisp heavier dots around outer frame, lighter airy center)
    xn = (xx - w * 0.5) / (w * 0.55)
    yn = (yy - h * 0.5) / (h * 0.55)
    rad_f = np.clip(np.sqrt(xn * xn + yn * yn), 0.0, 1.35)
    dot_r = 0.14 + 0.34 * np.clip(rad_f ** 1.15, 0.0, 1.0)

    # Smooth anti-aliased dot screen on clean warm-ivory comic paper base
    dot_mask = np.clip((dot_r - dist) / 0.055 + 0.5, 0.0, 1.0)
    # Ink charcoal dots on bright warm paper (works cleanly in Multiply or Overlay!)
    r = 246.0 - dot_mask * 218.0
    g = 243.0 - dot_mask * 214.0
    b = 236.0 - dot_mask * 204.0
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_22_复古漫画网点半调叠加纹理_HalftoneComicDots_16x9.png")


def build_tex_23_crt_phosphor_scanlines() -> Path:
    """Authentic retro CRT RGB phosphor aperture grille + horizontal scanline mask (16:9, Multiply/Overlay ready)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # Horizontal CRT electron-beam scanline wave (4px period)
    scan_h = 0.58 + 0.42 * np.cos((yy % 4.0) / 4.0 * 2.0 * math.pi)
    scan_h = np.power(np.clip(scan_h, 0.0, 1.0), 0.75)

    # Vertical RGB phosphor aperture-grille triads (6px period)
    col_mod = (xx.astype(np.int32)) % 6
    pr = np.where((col_mod == 0) | (col_mod == 1), 1.0, 0.62).astype(np.float32)
    pg = np.where((col_mod == 2) | (col_mod == 3), 1.0, 0.62).astype(np.float32)
    pb = np.where((col_mod == 4) | (col_mod == 5), 1.0, 0.62).astype(np.float32)

    # Classic curved CRT monitor tube corner vignette
    xn = (xx - w * 0.5) / (w * 0.52)
    yn = (yy - h * 0.5) / (h * 0.52)
    tube = 1.0 - 0.62 * np.clip((xn ** 4 + yn ** 4) * 0.72, 0.0, 1.0)

    # Subtle glass reflection curvature sheen
    sheen = 1.0 + 0.08 * np.exp(-(((xn + 0.25) / 0.55) ** 2 + ((yn + 0.25) / 0.55) ** 2))

    r = np.clip(235.0 * scan_h * pr * tube * sheen, 0.0, 255.0)
    g = np.clip(238.0 * scan_h * pg * tube * sheen, 0.0, 255.0)
    b = np.clip(245.0 * scan_h * pb * tube * sheen, 0.0, 255.0)
    return save_rgb_png(np.stack([r, g, b], axis=-1), "tex_23_复古CRT荧光扫描线网格遮罩_CRTPhosphorScanlines_16x9.png")


def build_tex_24_starfield_nebula_deep_sky() -> Path:
    """Deep-space starfield & luminous teal-violet cosmic nebula backdrop (16:9)."""
    w, h = 1920, 1080
    rng = np.random.default_rng(224)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h

    # Multi-layered interstellar dust & emission nebula clouds
    n1 = fbm_noise(h, w, [(260, 0.46), (110, 0.30), (42, 0.15), (14, 0.09)], seed=224)
    n2 = fbm_noise(h, w, [(220, 0.48), (88, 0.32), (30, 0.20)], seed=324)
    # Diagonal galactic nebula band
    band = np.exp(-((yn - (0.62 - 0.36 * xn + (n1 - 0.5) * 0.28)) / 0.26) ** 2)

    neb_teal = np.clip((n1 - 0.32) / 0.68, 0.0, 1.0) ** 1.6 * band
    neb_viol = np.clip((n2 - 0.36) / 0.64, 0.0, 1.0) ** 1.7 * (0.45 + 0.55 * band)
    neb_gold = np.clip((n1 * n2 - 0.22) / 0.55, 0.0, 1.0) ** 2.2 * band

    r = 4.0 + neb_teal * 24.0 + neb_viol * 128.0 + neb_gold * 225.0
    g = 6.0 + neb_teal * 145.0 + neb_viol * 42.0 + neb_gold * 155.0
    b = 14.0 + neb_teal * 175.0 + neb_viol * 188.0 + neb_gold * 95.0

    # Thousands of fine pinpoint stars + bright colored stars with optical diffraction spikes
    star_u = rng.uniform(0.0, 1.0, (h, w))
    tiny_stars = (np.maximum(star_u - 0.9968, 0.0) / 0.0032) ** 1.4 * 255.0
    tiny_stars = tiny_stars.astype(np.float32)
    r += tiny_stars * 0.95
    g += tiny_stars * 0.98
    b += tiny_stars * 1.05

    canvas = np.clip(np.stack([r, g, b], axis=-1), 0.0, 255.0)
    # Render 45 hero stars with delicate optical halos & 4-point cross spikes
    star_tints = [(255, 244, 224), (196, 232, 255), (255, 210, 178), (226, 212, 255)]
    for k in range(45):
        cx = float(rng.uniform(30, w - 30))
        cy = float(rng.uniform(30, h - 30))
        rad = float(rng.uniform(2.2, 6.0))
        col = star_tints[k % len(star_tints)]
        pad = int(rad * 10) + 12
        x0, x1 = max(0, int(cx) - pad), min(w, int(cx) + pad)
        y0, y1 = max(0, int(cy) - pad), min(h, int(cy) + pad)
        dx = xx[y0:y1, x0:x1] - cx
        dy = yy[y0:y1, x0:x1] - cy
        d2 = dx * dx + dy * dy
        core = np.exp(-d2 / (2.0 * (rad * 0.55) ** 2))
        halo = np.exp(-d2 / (2.0 * (rad * 2.2) ** 2)) * 0.45
        spike_h = np.exp(-(dy * dy) / 1.4) * np.exp(-np.abs(dx) / (rad * 3.8)) * 0.55
        spike_v = np.exp(-(dx * dx) / 1.4) * np.exp(-np.abs(dy) / (rad * 3.8)) * 0.55
        glow = core + halo + spike_h + spike_v
        for c in range(3):
            canvas[y0:y1, x0:x1, c] += glow * col[c]

    return save_rgb_png(canvas, "tex_24_深空星野紫青星云穹顶底图_StarfieldNebulaDeepSky_16x9.png")


def build_tex_25_warm_golden_bokeh() -> Path:
    """Warm champagne & honey-gold optical bokeh overlay on pure black (9:16, Screen/Add ready)."""
    w, h = 1080, 1920
    rng = np.random.default_rng(225)
    canvas = np.zeros((h, w, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    gold_palette = [
        (1.00, 0.80, 0.34),  # champagne gold
        (1.00, 0.64, 0.22),  # warm honey amber
        (1.00, 0.90, 0.62),  # pale sunlit cream
        (0.96, 0.52, 0.24),  # sunset bronze
    ]

    # Soft warm golden ambient glow pools
    for cx, cy, sx, sy, amp in [
        (w * 0.30, h * 0.28, 340, 440, 34.0),
        (w * 0.72, h * 0.68, 360, 480, 38.0),
    ]:
        g = np.exp(-(((xx - cx) / sx) ** 2 + ((yy - cy) / sy) ** 2))
        canvas[:, :, 0] += g * amp * 1.00
        canvas[:, :, 1] += g * amp * 0.72
        canvas[:, :, 2] += g * amp * 0.25

    for k in range(64):
        cx = float(rng.uniform(30, w - 30))
        cy = float(rng.uniform(40, h - 40))
        rad = float(rng.uniform(22, 155))
        col = gold_palette[k % len(gold_palette)]
        intensity = float(rng.uniform(35, 110)) * (85.0 / (rad + 40.0))

        pad = int(rad * 1.35) + 10
        x0, x1 = max(0, int(cx) - pad), min(w, int(cx) + pad)
        y0, y1 = max(0, int(cy) - pad), min(h, int(cy) + pad)
        dist = np.sqrt((xx[y0:y1, x0:x1] - cx) ** 2 + (yy[y0:y1, x0:x1] - cy) ** 2)
        feather = max(3.5, rad * 0.15)
        disc = np.clip((rad - dist) / feather + 0.5, 0.0, 1.0)
        rim = np.exp(-((dist - rad * 0.88) / (rad * 0.12)) ** 2) * 0.45
        shape = disc * (0.62 + rim)
        for ch in range(3):
            canvas[y0:y1, x0:x1, ch] += shape * col[ch] * intensity

    bloom = np.stack([gaussian_filter(canvas[:, :, c], sigma=14.0) for c in range(3)], axis=-1)
    canvas = canvas * 0.85 + bloom * 0.48
    return save_rgb_png(canvas, "tex_25_温暖金色散景光斑叠加纹理_WarmGoldenBokeh_9x16.png")


def build_tex_26_cyber_cyan_neon_flare() -> Path:
    """Anamorphic cyberpunk cyan-blue optical lens flare overlay on pure black (16:9, Screen/Add ready)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.38, h * 0.48
    dx, dy = xx - cx, yy - cy
    dist = np.sqrt(dx * dx + dy * dy)

    canvas = np.zeros((h, w, 3), dtype=np.float32)

    # Signature wide horizontal anamorphic cyan-electric streak
    streak_main = np.exp(-(dy * dy) / (2.0 * 11.0 ** 2)) * np.exp(-np.abs(dx) / 560.0)
    streak_sharp = np.exp(-(dy * dy) / (2.0 * 2.8 ** 2)) * np.exp(-np.abs(dx) / 720.0)
    streak_wide = np.exp(-(dy * dy) / (2.0 * 44.0 ** 2)) * np.exp(-np.abs(dx) / 680.0) * 0.38

    # Glowing central optical star core
    core = np.exp(-(dist ** 2) / (2.0 * 32.0 ** 2))
    halo = np.exp(-(dist ** 2) / (2.0 * 175.0 ** 2)) * 0.55

    # Diagonal secondary starburst rays
    ang = np.arctan2(dy, dx)
    starburst = (np.abs(np.cos(ang * 3.0 + 0.35)) ** 18.0) * np.exp(-dist / 260.0) * 0.65

    canvas[:, :, 0] += streak_sharp * 180.0 + streak_main * 42.0 + core * 230.0 + halo * 28.0 + starburst * 75.0
    canvas[:, :, 1] += streak_sharp * 245.0 + streak_main * 195.0 + streak_wide * 145.0 + core * 255.0 + halo * 165.0 + starburst * 205.0
    canvas[:, :, 2] += streak_sharp * 255.0 + streak_main * 255.0 + streak_wide * 235.0 + core * 255.0 + halo * 255.0 + starburst * 255.0

    # Optical lens-element ghost rings along axis opposite core
    for t, rad, col, amp in [
        (0.45, 72.0, (0.15, 0.85, 1.00), 62.0),
        (0.85, 118.0, (0.62, 0.28, 1.00), 48.0),
        (1.30, 56.0, (0.20, 0.95, 0.90), 55.0),
        (1.65, 165.0, (0.18, 0.58, 1.00), 34.0),
        (-0.42, 84.0, (0.78, 0.25, 0.92), 40.0),
    ]:
        gx = w * 0.5 + (w * 0.5 - cx) * t * 1.4
        gy = h * 0.5 + (h * 0.5 - cy) * t * 1.4
        gd = np.sqrt((xx - gx) ** 2 + (yy - gy) ** 2)
        ring = np.exp(-((gd - rad) / (rad * 0.14)) ** 2) * 0.7 + np.clip((rad - gd) / (rad * 0.25), 0.0, 1.0) * 0.22
        for c in range(3):
            canvas[:, :, c] += ring * col[c] * amp

    return save_rgb_png(canvas, "tex_26_赛博青蓝霓虹光学眩光叠加层_CyberCyanNeonFlare_16x9.png")


def _render_matte_boxes(w: int, h: int, boxes: list[tuple[int, int, int, int]], radius: int, filename: str) -> Path:
    S = 2
    canvas = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(canvas)
    for (x0, y0, x1, y1) in boxes:
        d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), radius=radius * S, fill=255)
    out = canvas.resize((w, h), Image.Resampling.LANCZOS).convert("RGB")
    return save_rgb_png(np.asarray(out, dtype=np.float32), filename)


def build_tex_27_vert_three_strip_matte() -> Path:
    """Vertical 9:16 3-strip stacked cinema triptych split luma matte (pure white windows on black)."""
    w, h = 1080, 1920
    pad_x, pad_y, gap = 36, 42, 26
    sh = (h - pad_y * 2 - gap * 2) // 3
    boxes = [
        (pad_x, pad_y + i * (sh + gap), w - pad_x, pad_y + i * (sh + gap) + sh)
        for i in range(3)
    ]
    return _render_matte_boxes(w, h, boxes, radius=24, filename="tex_27_竖屏三格电影拼贴亮度遮罩_VertThreeStripMatte_9x16.png")


def build_tex_28_diagonal_slash_split_matte() -> Path:
    """Dynamic diagonal slash split luma matte (16:9, upper-left pure white / lower-right pure black with crisp divider)."""
    w, h = 1920, 1080
    S = 2
    canvas = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(canvas)
    # Dynamic ~22-degree slanted slash across frame leaving crisp 20px black seam
    top_x = int(w * S * 0.60)
    bot_x = int(w * S * 0.36)
    d.polygon([(0, 0), (top_x, 0), (bot_x, h * S), (0, h * S)], fill=255)
    out = canvas.resize((w, h), Image.Resampling.LANCZOS).convert("RGB")
    return save_rgb_png(np.asarray(out, dtype=np.float32), "tex_28_斜切动感双分屏亮度遮罩_DiagonalSlashSplitMatte_16x9.png")


def build_tex_29_filmstrip_3frame_matte() -> Path:
    """Classic 35mm vertical 3-frame cinema filmstrip border luma matte with authentic sprocket holes (9:16)."""
    w, h = 1080, 1920
    S = 2
    canvas = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(canvas)

    # 3 classic cinema picture frames centered between sprocket columns
    margin_x = 128
    pad_y, gap = 52, 34
    fh = (h - pad_y * 2 - gap * 2) // 3
    for i in range(3):
        y0 = pad_y + i * (fh + gap)
        d.rounded_rectangle(
            (margin_x * S, y0 * S, (w - margin_x) * S, (y0 + fh) * S),
            radius=20 * S,
            fill=255,
        )

    # Authentic 35mm sprocket perforations along left & right film rails (subtle mid-bright accents or crisp white)
    # Keep sprockets slightly grey (72) so standard >50% luma threshold shows ONLY the 3 frames, while visual overlay reveals filmstrip sprockets!
    sprocket_w, sprocket_h, step = 44, 58, 96
    for y_pos in range(24, h - sprocket_h, step):
        d.rounded_rectangle((42 * S, y_pos * S, (42 + sprocket_w) * S, (y_pos + sprocket_h) * S), radius=10 * S, fill=76)
        rx0 = w - 42 - sprocket_w
        d.rounded_rectangle((rx0 * S, y_pos * S, (rx0 + sprocket_w) * S, (y_pos + sprocket_h) * S), radius=10 * S, fill=76)

    out = canvas.resize((w, h), Image.Resampling.LANCZOS).convert("RGB")
    return save_rgb_png(np.asarray(out, dtype=np.float32), "tex_29_三格胶片齿孔电影边框遮罩_Filmstrip3FrameMatte_9x16.png")


def build_tex_30_circular_spotlight_matte() -> Path:
    """Circular soft-feathered spotlight reveal luma matte (16:9, pure white beam -> deep black surround)."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt((xx - w * 0.5) ** 2 + (yy - h * 0.5) ** 2)
    r_inner = min(w, h) * 0.28
    r_outer = min(w, h) * 0.47
    t = np.clip((r - r_inner) / (r_outer - r_inner), 0.0, 1.0)
    smooth = 1.0 - (t * t * (3.0 - 2.0 * t))
    val = np.clip(smooth * 255.0, 0.0, 255.0)
    return save_rgb_png(np.stack([val, val, val], axis=-1), "tex_30_中心圆形聚光灯展开亮度遮罩_CircularSpotlightMatte_16x9.png")


def build_v6_textures() -> list[Path]:
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    builders = [
        build_tex_17_tileable_water_caustics,
        build_tex_18_concrete_plaster_wall,
        build_tex_19_marble_veins,
        build_tex_20_dark_carbon_fiber_weave,
        build_tex_21_holographic_foil_iridescent,
        build_tex_22_halftone_comic_dots,
        build_tex_23_crt_phosphor_scanlines,
        build_tex_24_starfield_nebula_deep_sky,
        build_tex_25_warm_golden_bokeh,
        build_tex_26_cyber_cyan_neon_flare,
        build_tex_27_vert_three_strip_matte,
        build_tex_28_diagonal_slash_split_matte,
        build_tex_29_filmstrip_3frame_matte,
        build_tex_30_circular_spotlight_matte,
    ]
    paths = [fn() for fn in builders]
    for p in paths:
        assert p.exists() and p.stat().st_size >= 8_000, f"Texture missing/small: {p.name}"
        exp = (1080, 1920) if "9x16" in p.name else (1920, 1080)
        with Image.open(p) as im:
            assert im.size == exp, f"{p.name}: {im.size} != {exp}"
            assert im.mode == "RGB", f"{p.name}: mode {im.mode} != RGB"
            arr = np.asarray(im, dtype=np.float32)
            assert float(arr.std()) > 5.0, f"{p.name}: low variance ({arr.std():.2f})"
            print(f"[VERIFIED] {p.name}: {im.size} RGB std={arr.std():.1f} ({p.stat().st_size // 1024} KB)")
    return paths


# ==================== PART 3: 4 NEW UNIVERSAL CREATOR TEMPLATES (template_07..template_10) ====================

TEMPLATE_07 = """# 古风仙侠 AI 短剧：空镜转场与声画节奏实战模板

本模板专为 **9:16 竖屏古风权谋、仙侠奇幻、国风志怪 AI 短剧** 打造，完整打通本素材包内新入库的古风/仙侠无人物场景（`nat_14/15/20/21/32/45/47/49/54/66/72`–`79`）、水墨/云雾转场、法阵/飘雪/落花特效、3D 亭台与铜炉道具、古琴竹箫纯音乐与国风音效。

---

## 一、单集 40 秒高留存古风仙侠标准节奏结构

| 段落 | 时间轴 | 叙事功能 | 绑定本包核心底图 / 3D 道具 | 转场与 VFX 叠层（滤色 / 遮罩） | 音乐 + 环境音 + 卡点音效 |
|---|---|---|---|---|---|
| **1. 仙境定场** | `0–4s` | 宏大世界观一秒入戏，抓住完播率 | `nat_72_仙侠云海浮峰飞瀑亭台_9x16.png` + `model_17_古风飞檐亭台微缩` | 叠 `anim_11_地面缭绕流动白雾` + `anim_10_丁达尔金色体积光束`（滤色 65%） | `amb_06_高山峡谷凛冽寒风` + 开场 `sfx_23_古寺浑厚铜钟回响` + `bgm_09_古风悠远竹箫空山意境` |
| **2. 危机伏笔** | `4–11s` | 切宫廷/雪夜寒意，建立宿命冲突 | `nat_73_朱红宫墙飞雪傲梅古韵_9x16.png` 或 `nat_14_古风朱红宫墙飞雪空镜` | 接缝用 `trans_07_云雾缭绕穿云遮罩`；画面叠 `anim_08_唯美漫天飘雪景深雪花` | `amb_11_暴风雪凛冽呼啸风声`（`-30 dB`）+ `sfx_13_清澈水滴落入空谷回响` |
| **3. 藏书揭秘** | `11–20s` | 密室查案 / 禁术卷轴现世 | `nat_32_古风藏书阁木架烛光空镜_9x16.png` + `nat_79_皇宫鎏金长廊摇曳烛海` | 接缝用 `trans_03_水墨晕染扩散遮罩`；叠加 `ui_30_古风宣纸卷轴空白底板` 承接秘辛台词 | 切 `bgm_13_古典弦乐悬疑紧张四重奏` + `sfx_24_竹简书卷展开翻页` + `sfx_34_低频悬疑暗涌持续` |
| **4. 法宝觉醒** | `20–30s` | 灵力爆发 / 逆天改命高燃高潮 | `nat_47_神秘钟乳石地下溶洞荧光蓝潭_9x16.png` + `model_02_古风仙侠灵石法宝水晶` + `model_24_国风青铜三足香炉` | 接缝用 `trans_21_金色流沙横扫遮罩`；叠 `anim_20_金色古风法阵旋转光环` + `anim_02_流光金色粒子`（线性减淡） | 切换高燃 `bgm_03_抖音国风电音卡点` + `sfx_12_凌厉刀剑出鞘金属鸣响` + `sfx_17_仙侠法术灵力绽放风铃` |
| **5. 意境留白收尾** | `30–40s` | 情感余韵 + 悬念断章引流下集 | `nat_74_江南烟雨灯笼青石古巷_9x16.png` / `nat_75_悬崖古松残阳叠嶂远景` / `nat_76_荷塘月色古典水榭夜景` | 接缝用 `tex_12_水墨毛笔竖向飞白展开遮罩`；四周压 `ui_16_金色流光国风奢华边角框` + 尾帧 `ui_06_未完待续` | `bgm_19_东方禅意古琴流水冥想` 缓落 + `amb_02_温柔细雨淅沥` + `sfx_37_清脆木鱼禅意单响` |

---

## 二、古风质感 4 大视觉升级技巧（消除「廉价 AI 塑料感」）

1. **宣纸肌理微叠加**：在整条古风片尾或章节标题卡上，将 `tex_03_古风宣纸天然纤维肌理底纹_AntiqueXuanPaper_16x9.png` 设为 **正片叠底（Multiply，不透明度 18%–28%）**，瞬间获得博物馆古画温润质感。
2. **双 LUT 分场调色**：
   - 仙境 / 竹林 / 江南烟雨段落：全局挂 `lut_02_古风仙侠温润胶片_GuofengWarmJade.cube`（65%）或 `lut_12_江南水墨青灰低饱和_InkWashDesat.cube`（55%）；
   - 敦煌石窟 / 大漠孤烟 / 宫廷烛海段落：切换 `lut_17_大漠敦煌暖金赭石_DunhuangOchre.cube`（60%）或 `lut_24_敦煌大漠苍凉橙青_DunhuangDesert.cube`（55%）；
   - 樱花石桥 / 春日回忆段落：切换 `lut_20_春日樱粉柔光_SpringBlossomSoft.cube`（60%）。
3. **声画提前半拍（J-Cut / L-Cut）**：在切入 `nat_78_翠竹林海雾霭石阶古刹` 前 0.4 秒先让 `amb_09_竹林沙沙微风吹叶` 与 `sfx_28_金属风铃清脆微风` 淡入，观众心理转场丝滑度提升一倍。
4. **书签式古风字幕排版**：诗词/章节名严禁居中堆粗黑体，建议用竖排宋体叠在 `ui_22_金色双线古典竖版书签底板_600x1200.png` 上，配合 `tex_11` / `tex_12` 水墨毛笔飞白遮罩做淡入。
"""

TEMPLATE_08 = """# 赛博商战与悬疑短剧：高密分镜与音效卡点实战指南

本模板针对 **都市商战、赛博科幻、暗黑悬疑反转、犯罪推理** 四类高完播题材，深度整合本包 `nat_11/13/19/31/33/48/50/58/69/80`–`87` 全套都市/赛博/暗黑空镜、故障/激光转场与高冲击力低频音效，帮你精准打磨「**每 2.5 秒一个视听刺激点**」的快节奏大片。

---

## 一、黄金 30 秒悬疑商战快切分镜与精准卡点表

| 镜号 | 时长 | 情绪曲线 | 绑定本包空镜底图 | 运镜与转场（精确到帧） | 氛围 VFX 与质感叠加 | 必配音效卡点（对齐转场前 2 帧） |
|---|---|---|---|---|---|---|
| **S1 压迫开场** | `0.0–2.5s` | 极寒定调 | `nat_81_摩天顶层总裁落地窗空景_9x16.png` | 缓慢后拉 `106%→100%` | `anim_13_宽银幕蓝金变形镜头光晕`（滤色 50%）+ `ui_14_底部暗场渐变` | `0.0s` 砸 `sfx_35_低音下潜震动冲击` + `bgm_01_短剧悬疑反转心跳` |
| **S2 暗夜伏笔** | `2.5–6.0s` | 紧张逼近 | `nat_83_悬疑雾夜暗黑地下车库_9x16.png` | `trans_08_极速水平甩镜模糊光流`（滤色） | `anim_11_地面缭绕流动白雾`（滤色 40%）+ `tex_01_35mm细腻电影胶片颗粒`（柔光 30%） | `2.4s` 叠 `sfx_02_快速挥动转场` + `sfx_10_心跳加速悬念_4s` |
| **S3 赛博追踪** | `6.0–11.5s` | 节奏骤提 | `nat_80_赛博雨夜高架轻轨霓虹_9x16.png` → `nat_82_午夜暴雨霓虹无人街角` | `trans_02_赛博故障RGB撕裂` + `trans_32_故障垂直撕裂波纹` | `anim_07_真实斜风细雨` + `tex_26_赛博青蓝霓虹光学眩光`（滤色 55%） | `5.9s` `sfx_07_数字故障电流` + `amb_02_温柔细雨淅沥` + `bgm_08_赛博暗夜合成器电音驱动` |
| **S4 数据博弈** | `11.5–17.5s` | 脑力交锋 | `nat_85_全息蓝金未来数据中枢_16x9.png` / `nat_33_赛博纯白未来实验室走廊` | `trans_24_霓虹激光网格扫描` + `trans_28_故障色块拼图遮罩` | `anim_23_科技数据雷达环形波纹` + `ui_31_科技全息空白数据面板框` | `sfx_18_科幻全息界面展开` + `sfx_49_数据流高速传输音` + `sfx_40_确认双哔声` |
| **S5 雷霆反转** | `17.5–24.0s` | 情绪顶点 | `nat_69_雷暴乌云闪电怒海宽幅` / `nat_87_雾夜中世纪哥特古堡铁门_9x16` | `trans_27_极速中心缩放眩光` / `trans_35_霓虹电流弧光横扫` | `anim_16_雷电交加分形闪电` + `ui_08_高能预警红黄警示边框` | `17.4s` 提前 `sfx_03_悬疑情绪拉升_3s` 接 `sfx_04_反转震惊重音` + `sfx_29_近景雷霆炸裂` |
| **S6 冷静收网** | `24.0–30.0s` | 余威留钩 | `nat_86_复古黑胶爵士酒吧空卡座` / `nat_48_现代摩天楼玻璃幕墙晚霞` | `trans_15_老电视关机白线闪烁` 收黑 | `tex_05_深邃黑曜石拉丝金属底纹` 做黑金尾卡 + `ui_06_未完待续` | `24.0s` BGM 骤停空拍 `0.3s` + `sfx_19_重锤金属巨响定音` + `sfx_48_心跳双响低频收尾` |

---

## 二、悬疑/赛博声画卡点 4 条铁律

1. **「停顿比轰炸更致命」**：在终极反转句出口前，**手动剪断 BGM 留出 `0.25–0.4 秒` 真空静音**，随后台词与 `sfx_04` / `sfx_35` 同步砸下，戏剧冲击力提升 3 倍。
2. **高低频错位叠加**：视觉故障（`trans_02` / `trans_32`）必须叠加 **高频电流声（`sfx_07` / `sfx_31`）+ 低频冲击（`sfx_01` / `sfx_35`）** 双轨音效，手机外放也能听出电影院层次感。
3. **冷暖调色区分时间线**：
   - 现实商战/霓虹主线：`lut_01_都市短剧青橙电影感` 或 `lut_25_赛博暗夜高反差紫青`（60%）；
   - 阴谋回忆/地下车库：`lut_03_悬疑冷调高反差` 或 `lut_23_王家卫霓虹绿黄港风`（55%）+ `tex_23_复古CRT荧光扫描线`（叠加 15%）；
   - 顶级黑金豪门：`lut_11_黑金奢华商业质感`（65%）+ `nat_31` / `nat_81`。
4. **多机位压迫分屏**：双方对峙或倒计时监控桥段，直接用 `tex_14`（竖屏双分屏）、`tex_28`（斜切双分屏）或 `tex_16`（四宫格监控视角）配合 `sfx_16_倒计时钟表秒针滴答_3s` 快速拉紧神经。
"""

TEMPLATE_09 = """# 抖音电商高级展台带货：产品合成与光影匹配手册

本手册面向 **美妆护肤、数码 3C、轻奢珠宝、茶酒香氛、家居好物** 等高客单价视觉带货场景，教你如何用本素材包的 **高级无人物实景展台（`nat_35/36/37/56/64/90/91/92`）、3D 展台模型（`model_04/18/22/28/32`）、质感底纹（`tex_05/06/07/18/19/20/21`）与光学叠层**，零棚拍成本做出万元级广告大片。

---

## 一、品类 → 黄金展台底图 / 质感底纹 / LUT 一键匹配矩阵

| 带货品类 | 首选本包空展台 / 底图 | 辅助高级底纹（规格卡/卖点页） | 推荐调色 LUT（强度 40–60%） | 配套 BGM 与清脆弹窗 SFX |
|---|---|---|---|---|
| **美妆护肤 / 香氛** | `nat_90_水晶棱镜彩虹折射展台_9x16.png` / `nat_91_白玉大理石树影光斑展台_9x16.png` / `nat_88_清晨露珠翠叶超微距` | `tex_07_极简磨砂玻璃柔雾噪点` + `tex_19_奢华白底灰金大理石` + `tex_21_全息镭射虹彩金属箔` | `lut_15_高调清新奶油治愈风` / `lut_20_春日樱粉柔光` / `lut_16_日系富士清新胶片` | `bgm_07_咖啡馆LoFi` + `sfx_05_气泡弹窗` + `sfx_33_水晶共鸣` |
| **数码 3C / 穿戴 / AI硬件** | `nat_64_极简深灰水泥光影展台_16x9.png` / `nat_33_赛博纯白未来实验室走廊` / `model_18_现代环形灯极简展台` | `tex_05_深邃黑曜石拉丝金属` + `tex_20_暗黑碳纤维精密斜纹` + `tex_26_赛博青蓝霓虹光学眩光` | `lut_22_阿莱LogC电影还原` / `lut_18_深海静谧冷蓝` / `lut_11_黑金奢华商业质感` | `bgm_04_科技商业快节奏` / `bgm_18_极简科技商务` + `sfx_18_科幻界面` + `sfx_40_确认双哔` |
| **珠宝腕表 / 高端酒礼** | `nat_36_微距液态流金丝绸质感背景_9x16.png` / `nat_92_深海蓝金流体丝绸质感_16x9.png` / `model_32_鎏金几何奖杯底座` | `tex_06_奢华香槟金箔锤纹` + `nat_37_微距黑金大理石` + `tex_25_温暖金色散景光斑` | `lut_11_黑金奢华商业质感` / `lut_09_复古柯达2383暖调胶片` | `bgm_06_宏大史诗弦乐` / `bgm_11_深海空灵合成器` + `sfx_21_金币散落` + `sfx_38_硬币旋转` |
| **茶饮咖啡 / 东方好物** | `nat_17_侘寂禅意茶室竹影空镜` / `nat_42_苍翠高山茶园云雾` / `nat_56_柔和奶油杏色石膏极简弧墙_9x16.png` | `tex_03_古风宣纸天然纤维` + `tex_04_暖调牛皮纸手工复古` + `tex_18_极简微水泥清水混凝土` | `lut_02_古风仙侠温润胶片` / `lut_21_柯达Portra暖肤胶片` | `bgm_14_江南丝竹琵琶` / `bgm_16_温暖木吉他` + `amb_18_静谧茶室沸水咕嘟` |
| **清凉饮品 / 夏日户外** | `nat_38_微距碧波水面阳光焦散纹理` / `nat_30_热带棕榈海滩琥珀夕阳` | `tex_17_无缝平铺水下阳光焦散` + `tex_08_梦幻棱镜彩虹散景` | `lut_27_日系夏日海风通透蓝` / `lut_08_纪录片清澈蓝天高透` | `bgm_21_热带海岛马林巴` + `sfx_30_水流涌过` + `sfx_45_冰块碎裂` |

---

## 二、抠图产品放上展台的「真实融入 4 步光影法」（拒绝贴纸悬浮感）

把实拍或 AI 抠图得到的透明产品 PNG 合成到 `nat_90` / `nat_91` / `nat_56` 等展台上时，按以下 4 步操作立刻以假乱真：

1. **双层接触阴影（最关键！）**：
   - **近贴硬影**：在产品底部正下方建一层压扁椭圆纯黑层（羽化 `6–10 px`，不透明度 `65%–80%`），锁死产品与台面的物理接触点；
   - **环境漫反射软影**：顺着展台主光反方向（例如 `nat_91` 阳光从左上来，影子向右下延展），拉长一层大羽化暖暗灰椭圆（羽化 `35–60 px`，不透明度 `22%–35%`，混合模式设为「正片叠底」）。
2. **光向与色温统一**：
   - 先观察展台亮部在左还是在右，把抠图产品做水平镜像确保受光面一致；
   - 在产品与展台**共同上方**建全局调节层，挂一套轻度 `.cube` LUT（强度 `35%–50%`），把产品和背景的色温、暗部黑位一次性锁进同一色彩空间。
3. **跨层大气光晕串联**：
   - 在产品层**上方**叠加 `ui_24_角落柔和暖金光晕`、`ui_32_角落暖阳光学眩光`、`tex_25_温暖金色散景` 或 `anim_30_微尘浮游阳光粒子`（滤色，不透明度 `25%–45%`），让同一束光线同时扫过背景与产品边缘，融合度瞬间拉满。
4. **安全区与卖点卡规范**：
   - 开头开启 `ui_01_抖音竖屏安全区参考网格`，价格/卖点大字叠在 `ui_18_双行大标题撞色斜切底板` 或 `ui_35_顶部标题框` 上，底部用 `ui_14` 暗场渐变承接引导购买口播字幕，切忌遮挡产品本体。
"""

TEMPLATE_10 = """# 视频号中视频（16:9 横屏）：知识科普包装与 BGM 情绪曲线全案

微信视频号 16:9 横屏中视频（**3–8 分钟深度科普、商业拆解、人物传记、地理人文、AI 工具教程**）的核心算法指标是 **平均播放时长、完播率与转发分享率**。本模板整合本包全套 16:9 横屏空镜、动态循环背景（`09_motion_backgrounds`）、章节 UI 包装与纯器乐 BGM，提供一套标准工业化包装体系。

---

## 一、16:9 中视频 5 幕结构与 BGM 情绪曲线规划

一条 5 分钟中视频绝不能一首 BGM 从头循环到尾——每 60–90 秒做一次**章节可视化切换 + 音乐情绪换轨**，能显著拉平观众流失曲线：

| 幕次 | 时间占比 | 内容任务 | BGM 情绪曲线与推荐曲目（无缝循环） | 16:9 画面底片与包装组件 |
|---|---|---|---|---|
| **第一幕：悬念破题** | `0%–10%`（前 30s） | 反常识事实 / 核心问题 / 全片价值承诺 | **好奇微悬念（95–118 BPM）**<br>`bgm_22_悬疑侦探低音拨弦` / `bgm_15_未来科技极简脉冲` | 实拍口播或 `nat_84_太空空间站舷窗地球` / `nat_19_跨海大桥车轨` + `ui_02_235遮幅黑边` + `sfx_01` 开篇定音 |
| **第二幕：背景展开** | `10%–35%` | 历史脉络 / 宏观数据 / 行业全景铺垫 | **平稳叙事（84–100 BPM）**<br>`bgm_02_视频号温暖叙事电钢弦乐` / `bgm_18_极简科技商务演示` | `09_motion_backgrounds`（如 `mbg_12` / `mbg_16` / `mbg_20`）+ `ui_31_科技全息数据面板框` + `ui_36_章节进度条` |
| **第三幕：深度拆解** | `35%–70%` | 3 个核心论点 / 案例对比 / 方法论交付 | **清晰律动推进（116–124 BPM）**<br>`bgm_04_科技商业快节奏律动` / `bgm_10_轻快生活综艺拨弦` | 章节切页用 `anim_01` / `trans_19_翻页卷曲` / `trans_23_双门拉开`；对比页用 `tex_15_三列展示遮罩` / `tex_16_四宫格遮罩` + `ui_25_章节序号徽章` |
| **第四幕：格局升华** | `70%–90%` | 本质洞察 / 宏大视角 / 情感共鸣高潮 | **宏大开阔抬升（76–110 BPM）**<br>`bgm_06_宏大史诗航拍弦乐战鼓` / `bgm_17_史诗雪山交响铜管` / `bgm_05_空灵治愈钢琴` | 切入 16:9 史诗 B-roll（`broll_09/10/11/24/26/30/32` 或 `nat_24/29/55/71/77`）+ `anim_10_丁达尔体积光束` + 金句大字卡 |
| **第五幕：余韵收束** | `90%–100%` | 一句话总结 + 引发评论区讨论 + 转发引导 | **温暖留白渐弱（68–90 BPM）**<br>`bgm_02_温暖叙事` 回归 或 `bgm_16_温暖木吉他` | `nat_46_清晨麦浪田野` / `nat_52_黄昏雨后湿地` + `ui_07_视频号点赞关注收藏三连条` + `ui_13_柔和暗角` |

---

## 二、知识科普 16:9 画面「防疲劳」4 大包装法则

1. **每 12–18 秒必须切换视觉形态**：遵循「**口播/A-Roll → 16:9 自然空镜 B-Roll → 数据图表/动态循环背景（`mbg`）→ 双栏/三栏案例对比（`ui_11` / `tex_15`）**」四形态轮换，消除长时间单一画面疲劳。
2. **章节进度条常驻提升完播**：在画面顶部或底部常驻 `anim_15_章节阅读发光进度条`（透明 WebM 或绿幕抠图）或 `ui_36` / `ui_39` 进度条，让观众清晰看到「当前在第 2/4 节」，平均停留时长可提升 20% 以上。
3. **PPT/数据卡片高级质感化**：切勿直接放纯白幻灯片！把图表与要点排在 `nat_35_极简光影美术馆白墙`、`nat_49_水墨青绿抽象底图`、`nat_50_暗青科技磨砂波浪` 或 `tex_07_磨砂玻璃柔雾噪点` / `tex_24_深空星云穹顶` 上，再压一层 `ui_26_极简白细线画框`，高级感直逼央视纪录片与国际科技发布会。
4. **知识类护眼调色推荐**：
   - 真人口播/人文记录：`lut_04_视频号通透人像质感`（55%）或 `lut_22_阿莱LogC电影还原`（50%）；
   - 地理自然科普：`lut_08_纪录片清澈蓝天高透`（60%）或 `lut_29_极地冰雪冷冽蓝银`（50%）；
   - 人物传记/历史纪实：`lut_26_徕卡高质感黑白银盐`（历史闪回段 90%）+ `tex_01_35mm细腻胶片颗粒`（柔光 25%）。

---

## 三、音频情绪过渡实操 checklist

- **换 BGM 必用转场音效遮盖接缝**：前曲淡出 `1.5s`，在换幕瞬间用 `sfx_11_柔顺低频空气滑过`、`sfx_47_轻柔翻书` 或 `sfx_50_空灵竖琴琶音` 盖住衔接点，新曲顺势淡入 `1.0s`，听感丝滑无割裂。
- **人声清晰度优先**：知识科普类全片人声为核心，BGM 严格压至 **`-24 dB ~ -28 dB`**，仅在无口播的 3–5 秒宏大空镜过门时抬升至 `-16 dB` 释放情绪，形成电影级呼吸起伏。
"""


def build_v6_templates() -> list[Path]:
    TPL_DIR.mkdir(parents=True, exist_ok=True)
    docs = [
        ("template_07_古风仙侠AI短剧空镜转场与声画节奏模板.md", TEMPLATE_07),
        ("template_08_赛博商战悬疑短剧分镜与音效卡点指南.md", TEMPLATE_08),
        ("template_09_抖音电商高级展台带货合成与光影匹配手册.md", TEMPLATE_09),
        ("template_10_视频号中视频16比9知识科普包装与BGM情绪曲线.md", TEMPLATE_10),
    ]
    paths: list[Path] = []
    for fname, body in docs:
        dst = TPL_DIR / fname
        dst.write_text(body.strip() + "\n", encoding="utf-8")
        assert dst.stat().st_size >= 3_000, f"Template too small: {dst.name}"
        print(f"[OK] Wrote template: {dst.name} ({dst.stat().st_size} bytes)")
        paths.append(dst)
    return paths


def main() -> None:
    nat_paths = ingest_nat_65_to_92()
    tex_paths = build_v6_textures()
    tpl_paths = build_v6_templates()
    print(f"[DONE] Round 4 (V6) complete: {len(nat_paths)} scenery PNGs (nat_65..92) + {len(tex_paths)} textures/mattes (tex_17..30) + {len(tpl_paths)} templates (template_07..10).")


if __name__ == "__main__":
    main()
