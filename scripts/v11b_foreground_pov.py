#!/usr/bin/env python3
"""Build Deliverable 2: 23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/
- 36 high-res RGBA transparent foreground framing plates & optical POV overlays (fg_01..fg_36.png, 18x 9:16 + 18x 16:9)
- 12 animated 60fps 4.0s foreground/POV loop clips (fg_anim_01..fg_anim_12.mp4) + 8 true VP9 yuva420p Alpha .webm companions.
Strictly botanical/architectural/optical — ZERO humans or animals.
"""

from __future__ import annotations

import concurrent.futures
import math
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))

from v11_common import (
    DIR_FG,
    DualVideoEncoder,
    bloom_rgba,
    draw_text_centered,
    get_font,
    verify_mp4,
    verify_png_rgba,
    verify_webm_alpha,
)
from v11b_fg_plates_a import (
    plate_architectural_cutout,
    plate_bamboo_bokeh,
    plate_candle_bokeh,
    plate_chinese_lattice,
    plate_pine_or_foliage,
    plate_rainy_window,
    plate_sakura_bokeh,
    plate_venetian_blinds,
)
from v11b_fg_plates_b import (
    plate_cctv_pov,
    plate_cinema_viewfinder,
    plate_cracked_or_frost,
    plate_drone_hud,
    plate_neon_bokeh,
    plate_optical_matte,
    plate_vintage_film,
)

FPS = 60
DUR = 4.0

# 36 RGBA PNG plates: exact 18x (1080,1920) + 18x (1920,1080)
PNG_SPECS: list[tuple[str, int, int, str, object]] = [
    ("fg_01_虚化竹叶四角前景遮挡_BokehBambooCorners_9x16.png", 1080, 1920, "bamboo", False),
    ("fg_02_虚化翠竹枝叶前景框_BokehBambooFrame_16x9.png", 1920, 1080, "bamboo", True),
    ("fg_03_柔焦樱花枝条虚化前景_SakuraBranchBokeh_9x16.png", 1080, 1920, "sakura", False),
    ("fg_04_飘落粉樱前景虚化光斑_SakuraPetalBokeh_16x9.png", 1920, 1080, "sakura", True),
    ("fg_05_霜雪冬松枝角虚化前景_WinterPineFrost_9x16.png", 1080, 1920, "foliage", "frost_pine"),
    ("fg_06_苍翠冷杉松针前景框_PineNeedlesFrame_16x9.png", 1920, 1080, "foliage", "green_pine"),
    ("fg_07_秋日红枫虚化边角前景_AutumnMapleBokeh_9x16.png", 1080, 1920, "foliage", "maple"),
    ("fg_08_热带棕榈剪影虚化前景_PalmLeafSilhouette_16x9.png", 1920, 1080, "foliage", "palm"),
    ("fg_09_雨滴窗台玻璃边缘前景_RainyWindowSill_9x16.png", 1080, 1920, "rain", True),
    ("fg_10_绵绵雨雾水珠玻璃前景_RaindropGlassEdge_16x9.png", 1920, 1080, "rain", False),
    ("fg_11_暖金烛光散景边缘前景_WarmCandleBokeh_9x16.png", 1080, 1920, "candle", False),
    ("fg_12_琥珀灯火大光圈虚化边_AmberBokehEdge_16x9.png", 1920, 1080, "candle", True),
    ("fg_13_暗黑百叶窗斜影光栅前景_VenetianBlindSlats_16x9.png", 1920, 1080, "blinds", None),
    ("fg_14_竖屏百叶窗午后斜影前景_VenetianSlatsVert_9x16.png", 1080, 1920, "blinds", None),
    ("fg_15_古风木雕冰裂花窗前景_CarvedWoodLattice_9x16.png", 1080, 1920, "lattice", "ice"),
    ("fg_16_古风回纹雕花木格窗前景_AncientLatticeWindow_16x9.png", 1920, 1080, "lattice", "hui"),
    ("fg_17_中式园林月亮门剪影前景_MoonGateSilhouette_16x9.png", 1920, 1080, "arch", "moongate"),
    ("fg_18_竖屏月洞门青砖剪影前景_MoonGateVert_9x16.png", 1080, 1920, "arch", "moongate"),
    ("fg_19_欧式古典石拱门柱前景_StoneArchForeground_16x9.png", 1920, 1080, "arch", "stone_arch"),
    ("fg_20_暗门微启门缝偷窥视窗_DoorwayCrackPOV_9x16.png", 1080, 1920, "arch", "door_crack"),
    ("fg_21_电影机专业取景器HUD框_CinemaViewfinderHUD_16x9.png", 1920, 1080, "cinema", None),
    ("fg_22_竖屏电影监视器取景HUD_CinemaMonitorVert_9x16.png", 1080, 1920, "cinema", None),
    ("fg_23_监控夜视扫描线POV框_CCTVNightVisionPOV_16x9.png", 1920, 1080, "cctv", False),
    ("fg_24_监控广角鱼眼网格POV_CCTVGridVert_9x16.png", 1080, 1920, "cctv", True),
    ("fg_25_无人机云台遥测HUD视窗_DroneGimbalHUD_16x9.png", 1920, 1080, "drone", False),
    ("fg_26_穿越机战术地平线HUD_FPVHorizonHUD_9x16.png", 1080, 1920, "drone", True),
    ("fg_27_双筒望远镜双圆遮罩POV_BinocularDualMatte_16x9.png", 1920, 1080, "optical", "binocular"),
    ("fg_28_双筒望远镜竖屏测距POV_BinocularVert_9x16.png", 1080, 1920, "optical", "binocular"),
    ("fg_29_高倍天文望远镜准星POV_TelescopeReticle_16x9.png", 1920, 1080, "optical", "telescope"),
    ("fg_30_光学显微镜圆形目镜视窗_MicroscopeOcular_9x16.png", 1080, 1920, "optical", "microscope"),
    ("fg_31_碎裂玻璃镜头边角前景_CrackedGlassLens_16x9.png", 1920, 1080, "glass", "cracked"),
    ("fg_32_冰霜结晶边缘暗角前景_FrostedIceRim_9x16.png", 1080, 1920, "glass", "frost"),
    ("fg_33_复古幻灯片反转片边框_VintageSlideMount_16x9.png", 1920, 1080, "film", False),
    ("fg_34_35毫米胶片齿孔暗场前景_FilmSprocketBorder_9x16.png", 1080, 1920, "film", True),
    ("fg_35_霓虹蓝粉光斑前景遮挡_NeonBokehCorners_16x9.png", 1920, 1080, "neon", False),
    ("fg_36_赛博紫金散景光学边角_CyberBokehOccluders_9x16.png", 1080, 1920, "neon", True),
]

# 12 animated 60fps foreground/POV loop clips (6x 9:16 + 6x 16:9) + 8 VP9 yuva420p Alpha WebMs
ANIM_SPECS: list[tuple[str, int, int, bool, str]] = [
    ("fg_anim_01_微风摇曳虚化竹枝前景_SwayingBambooBokeh_9x16_4s", 1080, 1920, True, "sway_bamboo"),
    ("fg_anim_02_春日柔焦樱枝轻摆前景_SwayingSakuraBokeh_16x9_4s", 1920, 1080, True, "sway_sakura"),
    ("fg_anim_03_冬日霜松枝影微动前景_SwayingPineBokeh_9x16_4s", 1080, 1920, False, "sway_pine"),
    ("fg_anim_04_玻璃雨滴滑落透明前景_GlassRainStreaks_9x16_4s", 1080, 1920, True, "rain_glass"),
    ("fg_anim_05_横屏雨夜窗玻璃水珠流淌_GlassRainStreaks_16x9_4s", 1920, 1080, True, "rain_glass"),
    ("fg_anim_06_监控夜视闪烁扫描HUD_CCTVScanlineHUD_16x9_4s", 1920, 1080, True, "cctv_anim"),
    ("fg_anim_07_无人机云台动态遥测HUD_DroneTelemetryHUD_16x9_4s", 1920, 1080, True, "drone_anim"),
    ("fg_anim_08_竖屏手机监控录制框HUD_CCTVVertHUD_9x16_4s", 1080, 1920, False, "cctv_anim"),
    ("fg_anim_09_电影对焦环呼吸拉焦光学层_CinemaRackFocus_16x9_4s", 1920, 1080, True, "rack_focus"),
    ("fg_anim_10_竖屏呼吸虚化对焦框层_RackFocusVert_9x16_4s", 1080, 1920, False, "rack_focus"),
    ("fg_anim_11_暖金烛火散景微光摇曳_CandleBokehFlicker_9x16_4s", 1080, 1920, True, "candle_anim"),
    ("fg_anim_12_霓虹都市散景柔光流转_NeonBokehDrift_16x9_4s", 1920, 1080, False, "neon_anim"),
]


def build_one_png(spec: tuple[str, int, int, str, object]) -> str:
    fname, w, h, kind, arg = spec
    if kind == "bamboo":
        img = plate_bamboo_bokeh(w, h, frame_dense=bool(arg))
    elif kind == "sakura":
        img = plate_sakura_bokeh(w, h, petals_mode=bool(arg))
    elif kind == "foliage":
        img = plate_pine_or_foliage(w, h, kind=str(arg))
    elif kind == "rain":
        img = plate_rainy_window(w, h, with_sill=bool(arg))
    elif kind == "candle":
        img = plate_candle_bokeh(w, h, amber=bool(arg))
    elif kind == "blinds":
        img = plate_venetian_blinds(w, h)
    elif kind == "lattice":
        img = plate_chinese_lattice(w, h, style=str(arg))
    elif kind == "arch":
        img = plate_architectural_cutout(w, h, kind=str(arg))
    elif kind == "cinema":
        img = plate_cinema_viewfinder(w, h)
    elif kind == "cctv":
        img = plate_cctv_pov(w, h, grid_mode=bool(arg))
    elif kind == "drone":
        img = plate_drone_hud(w, h, fpv=bool(arg))
    elif kind == "optical":
        img = plate_optical_matte(w, h, kind=str(arg))
    elif kind == "glass":
        img = plate_cracked_or_frost(w, h, kind=str(arg))
    elif kind == "film":
        img = plate_vintage_film(w, h, sprocket=bool(arg))
    elif kind == "neon":
        img = plate_neon_bokeh(w, h, cyber=bool(arg))
    else:
        raise ValueError(kind)
    out = DIR_FG / fname
    img.save(out, format="PNG", compress_level=6)
    return f"[OK PNG] {fname} ({out.stat().st_size // 1024} KB)"


def _affine_sway(layer: Image.Image, w: int, h: int, dx: float, dy: float, angle_deg: float, scale: float = 1.04) -> Image.Image:
    """Fast flicker-free optical sway transform on a pre-blurred RGBA bokeh layer."""
    lw, lh = layer.size
    cx, cy = w * 0.5, h * 0.5
    lcx, lcy = lw * 0.5, lh * 0.5
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad) / scale, math.sin(rad) / scale
    a, b = ca, -sa
    d, e = sa, ca
    c = lcx - a * (cx + dx) - b * (cy + dy)
    f = lcy - d * (cx + dx) - e * (cy + dy)
    return layer.transform((w, h), Image.Transform.AFFINE, (a, b, c, d, e, f), resample=Image.Resampling.BILINEAR)


def _render_rack_focus_frame(w: int, h: int, ph: float) -> Image.Image:
    """Pulsing cinema focus-ring & rack-focus HUD overlay (seamless loop)."""
    img = plate_cinema_viewfinder(w, h, phase=ph, rec_on=(math.sin(ph * 2.0) >= -0.2))
    draw = ImageDraw.Draw(img)
    cx, cy = w * 0.5, h * 0.5
    rad = min(w, h) * (0.29 + 0.035 * math.sin(ph))
    # Rotating cinema lens focus distance ring
    rot_deg = 28.0 * math.sin(ph)
    box = [cx - rad, cy - rad, cx + rad, cy + rad]
    draw.arc(box, -42 + rot_deg, 42 + rot_deg, fill=(95, 225, 255, 210), width=5)
    draw.arc(box, 138 + rot_deg, 222 + rot_deg, fill=(95, 225, 255, 210), width=5)
    # Distance scale ticks along top arc
    f_sm = get_font(22, "mono")
    marks = ["0.8m", "1.2m", "2.0m", "3.5m", "INF"]
    for i, lbl in enumerate(marks):
        a = math.radians(-120 + i * 15 + rot_deg * 0.6)
        r0, r1 = rad + 10, rad + 26
        draw.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], fill=(235, 248, 255, 225), width=3)
        draw_text_centered(draw, cx + (r1 + 24) * math.cos(a), cy + (r1 + 24) * math.sin(a), lbl, f_sm, (220, 242, 255, 200))
    # Fixed top witness triangle mark
    draw.polygon([(cx, cy - rad - 44), (cx - 10, cy - rad - 62), (cx + 10, cy - rad - 62)], fill=(255, 185, 65, 245))
    return bloom_rgba(img, radius=6.0, intensity=0.42)


def build_one_anim(spec: tuple[str, int, int, bool, str]) -> str:
    stem, w, h, with_webm, mode = spec
    mp4_path = DIR_FG / f"{stem}.mp4"
    enc = DualVideoEncoder(mp4_path, w, h, fps=FPS, with_webm=with_webm)
    n_frames = int(round(DUR * FPS))

    # Pre-build oversized blurred bokeh layers once for fast, silky-smooth sway/flicker animations
    pad_w, pad_h = int(w * 1.14), int(h * 1.14)
    base_a = base_b = None
    drops = None
    if mode == "sway_bamboo":
        base_a = plate_bamboo_bokeh(pad_w, pad_h, frame_dense=False)
        base_b = plate_bamboo_bokeh(pad_w, pad_h, frame_dense=True, sway=1.5)
    elif mode == "sway_sakura":
        base_a = plate_sakura_bokeh(pad_w, pad_h, petals_mode=False)
        base_b = plate_sakura_bokeh(pad_w, pad_h, petals_mode=True, sway=1.2)
    elif mode == "sway_pine":
        base_a = plate_pine_or_foliage(pad_w, pad_h, kind="frost_pine")
        base_b = plate_pine_or_foliage(pad_w, pad_h, kind="green_pine", sway=1.0)
    elif mode == "candle_anim":
        base_a = plate_candle_bokeh(pad_w, pad_h, amber=False)
        base_b = plate_candle_bokeh(pad_w, pad_h, amber=True, phase=2.1)
    elif mode == "neon_anim":
        base_a = plate_neon_bokeh(pad_w, pad_h, cyber=False)
        base_b = plate_neon_bokeh(pad_w, pad_h, cyber=True, phase=1.8)
    elif mode == "rain_glass":
        base_a = plate_rainy_window(w, h, with_sill=False)
        rng = np.random.default_rng(910 + w)
        # 52 looping transparent rain droplets streaming smoothly down glass
        drops = [
            (
                float(rng.uniform(0.03 * w, 0.97 * w)),
                float(rng.uniform(0.0, 1.0)),
                int(rng.integers(1, 3)),  # integer cycles per 4s for seamless loop!
                float(rng.uniform(6.0, 15.0)),
                float(rng.uniform(55.0, 145.0)),
                float(rng.uniform(0.0, 6.28)),
            )
            for _ in range(52)
        ]

    for f in range(n_frames):
        ph = 2.0 * math.pi * f / n_frames
        if mode.startswith("sway_"):
            assert base_a is not None and base_b is not None
            l1 = _affine_sway(base_a, w, h, 16 * math.sin(ph), 8 * math.cos(ph), 1.6 * math.sin(ph), scale=1.05)
            l2 = _affine_sway(base_b, w, h, -12 * math.cos(ph), 10 * math.sin(ph), -1.2 * math.cos(ph), scale=1.08)
            frame = Image.alpha_composite(l1, l2)
        elif mode in ("candle_anim", "neon_anim"):
            assert base_a is not None and base_b is not None
            l1 = _affine_sway(base_a, w, h, 18 * math.sin(ph), 14 * math.cos(ph), 1.8 * math.sin(ph), scale=1.06)
            l2 = _affine_sway(base_b, w, h, -16 * math.cos(ph), -12 * math.sin(ph), -1.5 * math.sin(ph), scale=1.07)
            # Gentle flicker/breathing on layer 2 alpha
            flick = 0.65 + 0.35 * math.sin(ph * 3.0) * math.cos(ph * 2.0)
            arr2 = np.asarray(l2, dtype=np.float32).copy()
            arr2[:, :, 3] *= flick
            frame = Image.alpha_composite(l1, Image.fromarray(arr2.astype(np.uint8), mode="RGBA"))
        elif mode == "rain_glass":
            assert base_a is not None and drops is not None
            frame = base_a.copy()
            dr = ImageDraw.Draw(frame)
            for x0, y_off, cyc, rad, tail_len, wob in drops:
                u = (y_off + cyc * (f / n_frames)) % 1.0
                y = u * (h + 180) - 90
                x = x0 + 9.0 * math.sin(u * 12.0 + wob)
                # Translucent glistening wet streak behind drop
                dr.line([(x, y - tail_len), (x, y)], fill=(195, 228, 250, 72), width=max(2, int(rad * 0.45)))
                # Glossy glass bead drop with bright specular dot
                dr.ellipse([x - rad * 0.72, y - rad * 1.05, x + rad * 0.72, y + rad * 1.05], fill=(175, 212, 238, 128), outline=(235, 248, 255, 205), width=2)
                dr.ellipse([x - rad * 0.34, y - rad * 0.55, x - rad * 0.02, y - rad * 0.18], fill=(255, 255, 255, 235))
        elif mode == "cctv_anim":
            frame = plate_cctv_pov(w, h, phase=ph * 1.5, grid_mode=(w < h))
        elif mode == "drone_anim":
            frame = plate_drone_hud(w, h, phase=ph, fpv=False)
        elif mode == "rack_focus":
            frame = _render_rack_focus_frame(w, h, ph)
        else:
            raise ValueError(mode)
        enc.write_rgba(frame)

    enc.close()
    msg = f"[OK ANIM] {mp4_path.name} ({mp4_path.stat().st_size // 1024} KB)"
    if with_webm:
        wm = mp4_path.with_suffix(".webm")
        msg += f" + {wm.name} ({wm.stat().st_size // 1024} KB)"
    return msg


def verify_all() -> None:
    errs: list[str] = []
    assert len(PNG_SPECS) == 36 and len(ANIM_SPECS) == 12
    assert sum(1 for s in ANIM_SPECS if s[3]) == 8
    for fname, w, h, *_ in PNG_SPECS:
        errs += verify_png_rgba(DIR_FG / fname, (w, h))
    for stem, w, h, with_webm, _ in ANIM_SPECS:
        mp4 = DIR_FG / f"{stem}.mp4"
        errs += verify_mp4(mp4, exp_wh=(w, h), exp_fps=FPS, dur_range=(3.85, 4.15))
        if with_webm:
            errs += verify_webm_alpha(mp4.with_suffix(".webm"), exp_wh=(w, h))
    if errs:
        raise RuntimeError("23_ verification failed:\n  " + "\n  ".join(errs))
    pngs = len(list(DIR_FG.glob("fg_[0-9][0-9]_*.png")))
    mp4s = len(list(DIR_FG.glob("fg_anim_*.mp4")))
    webms = len(list(DIR_FG.glob("fg_anim_*.webm")))
    print(f"[VERIFIED 23_] {pngs} RGBA PNGs + {mp4s} 60fps MP4s + {webms} VP9 yuva420p Alpha WebMs OK!")


def main() -> None:
    t0 = time.time()
    DIR_FG.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as ex:
        for msg in ex.map(build_one_png, PNG_SPECS):
            print(msg, flush=True)
        for msg in ex.map(build_one_anim, ANIM_SPECS):
            print(msg, flush=True)
    verify_all()
    print(f"[DONE 23_] Elapsed: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
