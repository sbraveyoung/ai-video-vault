#!/usr/bin/env python3
"""Render Round 4 (16 new) universal 1080p 30fps 6s dynamic nature B-roll MP4s (broll_53..broll_68)
into 08_broll_videos_动态自然空镜视频/ covering the remaining under-used nat_01..nat_64 scenes
plus dramatic seasonal/cinema alternate LUT+VFX treatments using lut_16..30, anim_24..51, amb_16..30.
Does NOT touch earlier scripts or broll_01..broll_52.
"""

from __future__ import annotations

import concurrent.futures
import sys
import time
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_v3_brolls import (
    AMB_DIR,
    ANIM_DIR,
    BROLL_DIR,
    FPS,
    IMG_NATURE,
    LUT_DIR,
    BrollSpec,
    check_audio_non_silent,
    probe_video,
)
from build_v5_brolls_pack3 import render_pack3_clip


def get_pack4_specs() -> list[BrollSpec]:
    return [
        # --- 8 Vertical 9:16 (1080x1920) 6s Clips ---
        BrollSpec(
            out_name="broll_53_热带棕榈海滩琥珀夕阳_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_30_热带棕榈海滩琥珀夕阳_9x16.png",
            lut_path=LUT_DIR / "lut_27_日系夏日海风通透蓝_SummerSeaBlue.cube",
            vfx_path=ANIM_DIR / "anim_30_微尘浮游阳光粒子_DustMotes_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_24_海浪拍打礁石白噪_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.50,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_54_豪门水晶灯宴会金箔庆典_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_31_豪门挑高水晶灯宴会厅空镜_9x16.png",
            lut_path=LUT_DIR / "lut_11_黑金奢华商业质感_BlackGoldLuxury.cube",
            vfx_path=ANIM_DIR / "anim_45_鎏金庆典彩带金箔飘落_GoldenConfetti_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_28_老式机械钟表滴答悬疑_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.68,
            motion="tilt_up",
        ),
        BrollSpec(
            out_name="broll_55_古风藏书阁烛光老胶片_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_32_古风藏书阁木架烛光空镜_9x16.png",
            lut_path=LUT_DIR / "lut_30_复古褪色红棕老电影_VintageFadedRed.cube",
            vfx_path=ANIM_DIR / "anim_51_竖屏复古胶片划痕暗角颗粒_RetroFilmScratches_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_23_古寺铜钟回荡山风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.56,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_56_盘山公路航拍秋色暖胶片_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_53_蜿蜒盘山公路航拍秋色_9x16.png",
            lut_path=LUT_DIR / "lut_21_柯达Portra暖肤胶片_KodakPortra400.cube",
            vfx_path=ANIM_DIR / "anim_17_秋日红枫落叶飘舞_AutumnLeaves_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_16_秋风吹过落叶沙沙_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.72,
            motion="diag_ne",
        ),
        BrollSpec(
            out_name="broll_57_奶油石膏极简弧墙柔光_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_56_柔和奶油杏色石膏极简弧墙_9x16.png",
            lut_path=LUT_DIR / "lut_20_春日樱粉柔光_SpringBlossomSoft.cube",
            vfx_path=ANIM_DIR / "anim_24_柔和七彩散景大光斑呼吸_SoftBokehGlow_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_18_静谧茶室沸水咕嘟声_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.45,
            motion="breath_orbit",
        ),
        BrollSpec(
            out_name="broll_58_清晨粉色朝霞云海微风_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_59_清晨粉色朝霞云海窗外视角_9x16.png",
            lut_path=LUT_DIR / "lut_20_春日樱粉柔光_SpringBlossomSoft.cube",
            vfx_path=ANIM_DIR / "anim_34_梦幻极光彩带柔光飘动_AuroraRibbon_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_19_高空云端气流呼啸_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.42,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_59_翡翠梯田晨雾鸟瞰流云_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_63_翡翠梯田晨雾鸟瞰_9x16.png",
            lut_path=LUT_DIR / "lut_16_日系富士清新胶片_FujiPro400H.cube",
            vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_25_翠竹林沙沙风声_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.54,
            motion="diag_sw",
        ),
        BrollSpec(
            out_name="broll_60_暗夜霓虹赛博脉冲港风_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_13_雨夜车窗霓虹散景微距_9x16.png",
            lut_path=LUT_DIR / "lut_23_王家卫霓虹绿黄港风_WKW_NeonGreen.cube",
            vfx_path=ANIM_DIR / "anim_50_竖屏赛博霓虹激光脉冲网格_NeonLaserGridPulse_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_30_夏夜暴雨屋檐滴水_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.52,
            motion="tilt_down",
        ),
        # --- 8 Widescreen 16:9 (1920x1080) 6s Clips ---
        BrollSpec(
            out_name="broll_61_星空沙漠银河拱桥苍凉_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_29_星空沙漠银河拱桥夜空_16x9.png",
            lut_path=LUT_DIR / "lut_24_敦煌大漠苍凉橙青_DunhuangDesert.cube",
            vfx_path=ANIM_DIR / "anim_22_梦幻紫蓝星尘上升微粒_CosmicStardust_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_22_高原呼啸寒风_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.55,
            motion="pan_left",
        ),
        BrollSpec(
            out_name="broll_62_极简美术馆白墙胶片质感_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_35_极简光影美术馆白墙展厅_16x9.png",
            lut_path=LUT_DIR / "lut_22_阿莱LogC电影还原_ArriRec709.cube",
            vfx_path=ANIM_DIR / "anim_32_复古8毫米电影边框噪点_Super8Grain_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_27_安静书房雨打玻璃窗_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.48,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_63_暗青科技磨砂全息雷达_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_50_深邃极简暗青科技磨砂波浪底图_16x9.png",
            lut_path=LUT_DIR / "lut_25_赛博暗夜高反差紫青_CyberNightContrast.cube",
            vfx_path=ANIM_DIR / "anim_44_科技全息环形雷达扫描仪_HoloHUDScanner_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_28_老式机械钟表滴答悬疑_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.62,
            motion="breath_orbit",
        ),
        BrollSpec(
            out_name="broll_64_深海蓝金光线水下焦散_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_60_深海蓝金光线水下抽象光幕_16x9.png",
            lut_path=LUT_DIR / "lut_18_深海静谧冷蓝_DeepOceanBlue.cube",
            vfx_path=ANIM_DIR / "anim_19_水下阳光焦散波纹光影_WaterCaustics_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_12_深海水下低频暗流_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.60,
            motion="diag_ne",
        ),
        BrollSpec(
            out_name="broll_65_极简深灰水泥光影展台_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_64_极简深灰水泥光影展台_16x9.png",
            lut_path=LUT_DIR / "lut_26_徕卡高质感黑白银盐_LeicaMonochrome.cube",
            vfx_path=ANIM_DIR / "anim_25_电影宽幅金色边框流光_GoldFrameGlow_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_27_安静书房雨打玻璃窗_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.58,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_66_江南烟雨石桥水墨飞白_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_07_江南烟雨石桥水巷空镜_16x9.png",
            lut_path=LUT_DIR / "lut_19_黑白高反差纪实_MonochromeNoir.cube",
            vfx_path=ANIM_DIR / "anim_48_横屏雨夜车窗水珠折射反光_RainOnWindow_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_30_夏夜暴雨屋檐滴水_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.62,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_67_挪威峡湾极地暴风急雪_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_41_挪威峡湾青蓝静水倒影_16x9.png",
            lut_path=LUT_DIR / "lut_29_极地冰雪冷冽蓝银_ArcticIceCold.cube",
            vfx_path=ANIM_DIR / "anim_47_横屏暴风雪急雪漫天飞舞_BlizzardSnow_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_29_冰川裂冰深沉微响_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.72,
            motion="diag_sw",
        ),
        BrollSpec(
            out_name="broll_68_秋日红叶山谷末日废土_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_08_秋日层林尽染红叶山谷_16x9.png",
            lut_path=LUT_DIR / "lut_28_末日废土电影黄绿_WastelandOlive.cube",
            vfx_path=ANIM_DIR / "anim_42_横屏唯美樱花花瓣飘舞_CherryBlossoms_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_21_深夜夏虫稻田蛙鸣_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.66,
            motion="pan_left",
        ),
    ]


def verify_pack4(specs: list[BrollSpec]) -> None:
    errors: list[str] = []
    for spec in specs:
        p = BROLL_DIR / spec.out_name
        if not p.exists():
            errors.append(f"Missing output: {p.name}")
            continue
        if p.stat().st_size < 100_000:
            errors.append(f"Suspiciously small output: {p.name} ({p.stat().st_size} B)")
        info = probe_video(p)
        vstreams = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
        astreams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
        if not vstreams:
            errors.append(f"No video stream: {p.name}")
            continue
        if not astreams:
            errors.append(f"No audio stream: {p.name}")
            continue
        vs, aus = vstreams[0], astreams[0]
        exp_w, exp_h = spec.size
        if (vs.get("width"), vs.get("height")) != (exp_w, exp_h):
            errors.append(f"Wrong resolution {p.name}: {vs.get('width')}x{vs.get('height')} != {exp_w}x{exp_h}")
        if vs.get("codec_name") != "h264":
            errors.append(f"Wrong video codec {p.name}: {vs.get('codec_name')}")
        if vs.get("pix_fmt") != "yuv420p":
            errors.append(f"Wrong pix_fmt {p.name}: {vs.get('pix_fmt')}")
        if vs.get("profile") != "High":
            errors.append(f"Wrong profile {p.name}: {vs.get('profile')}")
        if vs.get("r_frame_rate") != f"{FPS}/1":
            errors.append(f"Wrong FPS {p.name}: {vs.get('r_frame_rate')}")
        if aus.get("codec_name") != "aac":
            errors.append(f"Wrong audio codec {p.name}: {aus.get('codec_name')}")
        if int(aus.get("sample_rate", 0)) != 48000:
            errors.append(f"Wrong sample_rate {p.name}: {aus.get('sample_rate')}")
        if int(aus.get("channels", 0)) != 2:
            errors.append(f"Audio not stereo {p.name}: channels={aus.get('channels')}")
        dur = float(info.get("format", {}).get("duration", 0.0))
        if not (5.85 <= dur <= 6.15):
            errors.append(f"Unexpected duration {p.name}: {dur:.3f}s")
        mean_db = check_audio_non_silent(p)
        if mean_db < -60.0:
            errors.append(f"Silent audio {p.name}: mean_volume={mean_db} dB")
        print(
            f"[VERIFY] {p.name}: {vs.get('width')}x{vs.get('height')} {vs.get('pix_fmt')} "
            f"{vs.get('profile')} {vs.get('r_frame_rate')} | aac {aus.get('channels')}ch "
            f"{aus.get('sample_rate')}Hz ({mean_db:.1f} dB) | {dur:.2f}s"
        )

    total_mp4s = sorted(p for p in BROLL_DIR.glob("*.mp4") if not p.name.startswith(".tmp_"))
    if len(total_mp4s) != 68:
        errors.append(f"Expected 68 total B-roll MP4s in {BROLL_DIR.name}, found {len(total_mp4s)}")

    if errors:
        print("\n[FAIL] Pack 4 B-roll verification errors:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(f"\n[PASS] All {len(specs)} Pack 4 B-roll MP4s verified cleanly ({len(total_mp4s)} total B-rolls).")


def main() -> None:
    BROLL_DIR.mkdir(parents=True, exist_ok=True)
    specs = get_pack4_specs()

    t_start = time.monotonic()
    print(f"Rendering {len(specs)} Round 4 dynamic 1080p 30fps 6s B-roll clips (broll_53..broll_68) into {BROLL_DIR} ...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(render_pack3_clip, spec) for spec in specs]
        for fut in futures:
            fut.result()

    print(f"\nRendered all {len(specs)} clips in {time.monotonic() - t_start:.1f}s. Running ffprobe + volumedetect verification...")
    verify_pack4(specs)


if __name__ == "__main__":
    main()
