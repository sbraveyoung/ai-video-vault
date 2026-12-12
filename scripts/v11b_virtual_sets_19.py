#!/usr/bin/env python3
"""Generate 19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面:
- 24 PBR-lit studio plates (plate_01..24.png: 12x 1920x1080 + 12x 1080x1920)
- 16 seamless 6.0s looping animated virtual-studio MP4s (vset_01..16.mp4: 10x 16:9 + 6x 9:16, 30fps, BT.709 TV yuv420p)
Strictly architectural/material, zero humans/animals/characters.
"""

from __future__ import annotations

import math
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v11b_pbr_materials as pbr

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
OUT_DIR = ROOT / "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面"
FFMPEG = "/opt/homebrew/bin/ffmpeg"

PLATES = [
    # 12x 1920x1080
    ("plate_01_暖胡桃木手作俯拍桌面_WalnutCraftDesk_16x9.png", 1920, 1080, "wood_walnut"),
    ("plate_02_卡拉拉白玉大理石美妆台面_CarraraMarbleCounter_16x9.png", 1920, 1080, "marble"),
    ("plate_03_暗哑极客科技桌垫青光轮廓_DarkTechDeskMatCyan_16x9.png", 1920, 1080, "tech_mat"),
    ("plate_04_温润编织竹席禅意茶台_WovenBambooTeaMat_16x9.png", 1920, 1080, "bamboo"),
    ("plate_05_暖阳米白亚麻布艺俯拍台面_SunlitBeigeLinen_16x9.png", 1920, 1080, "linen"),
    ("plate_06_工业拉丝微水泥工作台面_BrushedConcreteBench_16x9.png", 1920, 1080, "concrete"),
    ("plate_07_弧形深色玻璃新闻虚拟演播厅_DarkGlassNewsroom_16x9.png", 1920, 1080, "newsroom_glass"),
    ("plate_08_极简清水混凝土播客演播墙_MinimalConcretePodcast_16x9.png", 1920, 1080, "concrete_podcast"),
    ("plate_09_暖调原木声学格栅访谈背景_AcousticWoodSlatStudio_16x9.png", 1920, 1080, "wood_slat_talkshow"),
    ("plate_10_未来蓝金全息科学演播大厅_HoloScienceStudio_16x9.png", 1920, 1080, "holo_science"),
    ("plate_11_奢华香槟金无影弧形演播舞台_LuxuryChampagneCyc_16x9.png", 1920, 1080, "champagne_cyc"),
    ("plate_12_新中式镂空雕花格栅文化沙龙_ChineseLatticeSalon_16x9.png", 1920, 1080, "chinese_lattice"),
    # 12x 1080x1920
    ("plate_13_柔光磨砂亚克力摄影灯箱台_FrostedAcrylicLightbox_9x16.png", 1080, 1920, "acrylic"),
    ("plate_14_原木橡木美食料理案板俯拍_OakCulinaryBoard_9x16.png", 1080, 1920, "wood_oak"),
    ("plate_15_黑曜石镜面商业展台倒影_ObsidianProductStage_9x16.png", 1080, 1920, "obsidian_stage"),
    ("plate_16_暖调落日工业风阁楼演播背景_SunsetLoftStudio_9x16.png", 1080, 1920, "sunset_loft"),
    ("plate_17_高定暗绿绒面珠宝俯拍展盘_EmeraldVelvetFlatlay_9x16.png", 1080, 1920, "velvet"),
    ("plate_18_奶油杏色微弧极简石膏墙景_CreamPlasterArch_9x16.png", 1080, 1920, "cream_arch"),
    ("plate_19_深空蓝霓虹灯带直播间背景墙_DeepBlueNeonStudio_9x16.png", 1080, 1920, "neon_stream_wall"),
    ("plate_20_拉丝香槟钛金轻奢陈列台面_BrushedTitaniumCounter_9x16.png", 1080, 1920, "titanium"),
    ("plate_21_水磨石北欧风极简俯拍台面_NordicTerrazzoTable_9x16.png", 1080, 1920, "terrazzo"),
    ("plate_22_深灰岩板极简咖啡吧台俯拍_DarkSlateBarTop_9x16.png", 1080, 1920, "slate"),
    ("plate_23_现代艺术画廊柔光展墙背景_GalleryLightWall_9x16.png", 1080, 1920, "gallery_wall"),
    ("plate_24_赛博暗紫网格虚拟直播演播舱_CyberPurpleStudioPod_9x16.png", 1080, 1920, "cyber_purple_pod"),
]


def render_plate_array(w: int, h: int, kind: str, seed: int) -> np.ndarray:
    if kind == "wood_walnut":
        return pbr.render_flatlay_wood(w, h, "walnut", seed)
    if kind == "wood_oak":
        return pbr.render_flatlay_wood(w, h, "oak", seed)
    if kind == "marble":
        return pbr.render_marble(w, h, seed)
    if kind == "tech_mat":
        return pbr.render_tech_desk_mat(w, h, seed)
    if kind in ("bamboo", "linen"):
        return pbr.render_woven_surface(w, h, kind, seed)
    if kind in ("concrete", "slate", "velvet", "titanium", "terrazzo", "acrylic"):
        return pbr.render_concrete_or_slate(w, h, kind, seed)
    return pbr.render_studio_backdrop(w, h, kind, seed)


def build_plate(item: tuple[int, tuple[str, int, int, str]]) -> str:
    idx, (fname, w, h, kind) = item
    arr = render_plate_array(w, h, kind, seed=1900 + idx * 41)
    img = Image.fromarray(np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8), mode="RGB")
    out = OUT_DIR / fname
    img.save(out, "PNG", optimize=True)
    return f"{fname} ({w}x{h})"


VSETS = [
    # 10x 1920x1080 (6.0s seamless loops)
    ("vset_01_深色玻璃新闻演播厅流光_NewsroomGlassLoop_16x9_6s.mp4", 1920, 1080, "plate_07_弧形深色玻璃新闻虚拟演播厅_DarkGlassNewsroom_16x9.png", "glass_sweep"),
    ("vset_02_原木格栅访谈演播厅呼吸灯_WoodSlatBreathLoop_16x9_6s.mp4", 1920, 1080, "plate_09_暖调原木声学格栅访谈背景_AcousticWoodSlatStudio_16x9.png", "warm_breath"),
    ("vset_03_清水混凝土播客墙暖光扫掠_ConcretePodcastSweep_16x9_6s.mp4", 1920, 1080, "plate_08_极简清水混凝土播客演播墙_MinimalConcretePodcast_16x9.png", "cove_sweep"),
    ("vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4", 1920, 1080, "plate_10_未来蓝金全息科学演播大厅_HoloScienceStudio_16x9.png", "holo_orbit"),
    ("vset_05_香槟金无影弧棚柔光漂移_ChampagneCycDrift_16x9_6s.mp4", 1920, 1080, "plate_11_奢华香槟金无影弧形演播舞台_LuxuryChampagneCyc_16x9.png", "cyc_drift"),
    ("vset_06_新中式雕花格栅禅光流动_ChineseLatticeGlow_16x9_6s.mp4", 1920, 1080, "plate_12_新中式镂空雕花格栅文化沙龙_ChineseLatticeSalon_16x9.png", "zen_lantern"),
    ("vset_07_金融财经大屏玻璃网格律动_FinanceGlassGrid_16x9_6s.mp4", 1920, 1080, "plate_07_弧形深色玻璃新闻虚拟演播厅_DarkGlassNewsroom_16x9.png", "finance_grid"),
    ("vset_08_极简科技白棚冷光呼吸墙_CleanTechWhiteWall_16x9_6s.mp4", 1920, 1080, "plate_02_卡拉拉白玉大理石美妆台面_CarraraMarbleCounter_16x9.png", "white_studio"),
    ("vset_09_暗夜蓝紫LED矩阵演播墙_LEDMatrixBlueViolet_16x9_6s.mp4", 1920, 1080, "plate_03_暗哑极客科技桌垫青光轮廓_DarkTechDeskMatCyan_16x9.png", "led_matrix"),
    ("vset_10_高端书房暖金散景演播背景_WarmGoldBokehStudio_16x9_6s.mp4", 1920, 1080, "plate_09_暖调原木声学格栅访谈背景_AcousticWoodSlatStudio_16x9.png", "gold_bokeh"),
    # 6x 1080x1920 (6.0s seamless loops)
    ("vset_11_竖屏深空蓝霓虹直播间循环_NeonStreamWall_9x16_6s.mp4", 1080, 1920, "plate_19_深空蓝霓虹灯带直播间背景墙_DeepBlueNeonStudio_9x16.png", "neon_pulse"),
    ("vset_12_竖屏落日百叶窗光影微动_SunsetLoftSway_9x16_6s.mp4", 1080, 1920, "plate_16_暖调落日工业风阁楼演播背景_SunsetLoftStudio_9x16.png", "sunset_sway"),
    ("vset_13_竖屏奶油弧墙晨光柔动_CreamArchLight_9x16_6s.mp4", 1080, 1920, "plate_18_奶油杏色微弧极简石膏墙景_CreamPlasterArch_9x16.png", "cyc_drift"),
    ("vset_14_竖屏黑曜石奢华金光舞台_ObsidianGoldStage_9x16_6s.mp4", 1080, 1920, "plate_15_黑曜石镜面商业展台倒影_ObsidianProductStage_9x16.png", "gold_bokeh"),
    ("vset_15_竖屏艺术画廊射灯微尘光_GallerySpotDust_9x16_6s.mp4", 1080, 1920, "plate_23_现代艺术画廊柔光展墙背景_GalleryLightWall_9x16.png", "cove_sweep"),
    ("vset_16_竖屏赛博暗紫虚拟舱呼吸_CyberPodBreath_9x16_6s.mp4", 1080, 1920, "plate_24_赛博暗紫网格虚拟直播演播舱_CyberPurpleStudioPod_9x16.png", "neon_pulse"),
]


def build_vset(item: tuple[int, tuple[str, int, int, str, str]]) -> str:
    idx, (fname, w, h, plate_name, anim) = item
    fps = 30
    n_frames = 180  # exact 6.0s
    with Image.open(OUT_DIR / plate_name) as im:
        base = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0

    # Precompute half-res coordinate grids for ultra-fast smooth volumetric lighting overlays
    hw, hh = w // 2, h // 2
    yy = np.linspace(0.0, 1.0, hh, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, hw, dtype=np.float32)[None, :]
    dx = (xx - 0.5) * (w / h)
    dy = yy - 0.45
    rr = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)

    # Pre-sample deterministic bokeh orb trajectories (strictly 2*pi periodic!)
    rng = np.random.default_rng(2900 + idx * 53)
    n_orbs = 18
    ox0 = rng.uniform(0.08, 0.92, n_orbs).astype(np.float32)
    oy0 = rng.uniform(0.10, 0.88, n_orbs).astype(np.float32)
    orad = rng.uniform(0.028, 0.085, n_orbs).astype(np.float32)
    ophi = rng.uniform(0, 2 * math.pi, n_orbs).astype(np.float32)
    oamp = rng.uniform(0.025, 0.065, n_orbs).astype(np.float32)

    out_mp4 = OUT_DIR / fname
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0",
        "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18",
        "-preset", "medium", "-threads", "2",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-movflags", "+faststart", str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    for f in range(n_frames):
        th = 2.0 * math.pi * f / n_frames
        s1, c1 = math.sin(th), math.cos(th)
        s2, c2 = math.sin(2.0 * th), math.cos(2.0 * th)
        add_low = np.zeros((hh, hw, 3), dtype=np.float32)
        mul = 1.0

        if anim == "glass_sweep":
            sweep_x = 0.5 + 0.42 * s1
            beam = np.exp(-(((xx - sweep_x) / 0.14) ** 2)) * 0.24
            ticker = np.exp(-(((yy - 0.38) / 0.008) ** 2)) * (0.5 + 0.5 * np.sin((xx * 6.0 - th / math.pi) * 2.0 * math.pi))
            add_low += beam[..., None] * np.array([0.12, 0.68, 1.0], dtype=np.float32)
            add_low += ticker[..., None] * np.array([0.25, 0.85, 1.0], dtype=np.float32) * 0.45
        elif anim == "warm_breath":
            mul = 0.94 + 0.08 * s1
            for cx, ph in ((0.20, 0.0), (0.50, 2.1), (0.80, 4.2)):
                p = 0.5 + 0.5 * math.sin(th + ph)
                glow = np.exp(-(((xx - cx) / 0.11) ** 2)) * (0.10 + 0.16 * p)
                add_low += glow[..., None] * np.array([1.0, 0.70, 0.36], dtype=np.float32)
        elif anim == "cove_sweep":
            sw = np.exp(-(((xx * 0.8 + yy * 0.3 - (0.55 + 0.28 * s1)) / 0.18) ** 2)) * 0.18
            add_low += sw[..., None] * np.array([1.0, 0.82, 0.60], dtype=np.float32)
        elif anim == "holo_orbit":
            r1 = np.exp(-(((rr - 0.23) / 0.009) ** 2)) * (0.5 + 0.5 * np.sin(ang * 4.0 + th))
            r2 = np.exp(-(((rr - 0.35) / 0.010) ** 2)) * (0.5 + 0.5 * np.cos(ang * 6.0 - 2.0 * th))
            add_low += r1[..., None] * np.array([0.10, 0.90, 1.0], dtype=np.float32) * 0.65
            add_low += r2[..., None] * np.array([1.0, 0.76, 0.26], dtype=np.float32) * 0.55
        elif anim == "cyc_drift":
            px = 0.48 + 0.14 * s1
            py = 0.38 + 0.08 * c1
            pool = np.exp(-(((xx - px) / 0.36) ** 2 + ((yy - py) / 0.38) ** 2)) * 0.16
            add_low += pool[..., None] * np.array([0.98, 0.92, 0.80], dtype=np.float32)
        elif anim == "zen_lantern":
            pulse = 0.5 + 0.5 * s1
            core = np.exp(-(((xx - 0.5) / 0.34) ** 2 + ((yy - 0.46) / 0.34) ** 2)) * (0.14 + 0.12 * pulse)
            add_low += core[..., None] * np.array([1.0, 0.72, 0.30], dtype=np.float32)
        elif anim == "finance_grid":
            gx = np.exp(-((np.abs(np.sin((xx * 10.0 + th / (2 * math.pi)) * math.pi)) / 0.05) ** 2))
            gy = np.exp(-((np.abs(np.sin(yy * 6.0 * math.pi)) / 0.04) ** 2))
            grid = np.maximum(gx, gy) * np.clip(1.0 - yy / 0.76, 0, 1) * 0.24
            wave = np.exp(-(((yy - (0.42 + 0.08 * np.sin(xx * 6.283 + th))) / 0.012) ** 2)) * 0.55
            add_low += grid[..., None] * np.array([0.10, 0.62, 1.0], dtype=np.float32)
            add_low += wave[..., None] * np.array([0.15, 1.0, 0.72], dtype=np.float32)
        elif anim == "white_studio":
            band = np.exp(-(((xx * 0.7 + yy * 0.5 - (0.60 + 0.24 * s1)) / 0.22) ** 2)) * 0.14
            add_low += band[..., None] * np.array([0.78, 0.92, 1.0], dtype=np.float32)
            mul = 0.94 + 0.04 * c1
        elif anim == "led_matrix":
            dots = (np.sin(xx * 42.0) * np.sin(yy * 24.0) > 0.65).astype(np.float32)
            wave = 0.5 + 0.5 * np.sin(xx * 6.283 + th - yy * 3.14)
            add_low += (dots * wave * 0.42)[..., None] * np.array([0.14, 0.82, 1.0], dtype=np.float32)
            add_low += (dots * (1.0 - wave) * 0.34)[..., None] * np.array([0.72, 0.22, 1.0], dtype=np.float32)
        elif anim == "gold_bokeh":
            for k in range(n_orbs):
                cx = ox0[k] + oamp[k] * math.cos(th + ophi[k])
                cy = oy0[k] + oamp[k] * 0.7 * math.sin(th + ophi[k])
                d2 = (((xx - cx) * (w / h)) ** 2 + (yy - cy) ** 2) / (orad[k] * orad[k])
                orb = np.exp(-d2 * 1.8) * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(2 * th + ophi[k])))
                add_low += orb[..., None] * np.array([1.0, 0.78, 0.36], dtype=np.float32) * 0.28
        elif anim == "neon_pulse":
            p_l = 0.18 + 0.18 * (0.5 + 0.5 * s1)
            p_r = 0.18 + 0.18 * (0.5 + 0.5 * c1)
            gl = np.exp(-(((xx - 0.12) / 0.22) ** 2)) * p_l
            gr = np.exp(-(((xx - 0.88) / 0.22) ** 2)) * p_r
            scan = np.exp(-(((yy - (0.5 + 0.36 * s2)) / 0.025) ** 2)) * 0.20
            add_low += gl[..., None] * np.array([0.08, 0.88, 1.0], dtype=np.float32)
            add_low += gr[..., None] * np.array([1.0, 0.18, 0.72], dtype=np.float32)
            add_low += scan[..., None] * np.array([0.55, 0.35, 1.0], dtype=np.float32)
        elif anim == "sunset_sway":
            slat = np.clip(np.sin((yy * 11.5 - xx * 3.8 + 0.18 * s1) * math.pi) * 0.5 + 0.5, 0, 1)
            win = np.exp(-(((xx - 0.5) / 0.45) ** 2 + ((yy - 0.45) / 0.40) ** 2))
            add_low += (slat * win * 0.24)[..., None] * np.array([1.0, 0.58, 0.18], dtype=np.float32)

        # Upsample smooth light overlay (2x via repeat+bilinear-like fast Kronecker or PIL)
        add_u8 = np.clip(add_low * 255.0, 0, 255).astype(np.uint8)
        add_full = np.asarray(Image.fromarray(add_u8, "RGB").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
        frame = np.clip(base * mul + add_full, 0.0, 1.0)
        proc.stdin.write((frame * 255.0 + 0.5).astype(np.uint8).tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed ({rc}) on {fname}")
    return f"{fname} ({w}x{h} 6.0s)"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("=== Rendering 24 PBR studio plates ===")
    with ProcessPoolExecutor(max_workers=8) as ex:
        for res in ex.map(build_plate, enumerate(PLATES, 1)):
            print(" ", res)

    print("=== Rendering 16 looping virtual-studio MP4s ===")
    with ProcessPoolExecutor(max_workers=6) as ex:
        for res in ex.map(build_vset, enumerate(VSETS, 1)):
            print(" ", res)

    print(f"Done 19_: {len(list(OUT_DIR.glob('*.png')))} PNGs, {len(list(OUT_DIR.glob('*.mp4')))} MP4s")


if __name__ == "__main__":
    main()
