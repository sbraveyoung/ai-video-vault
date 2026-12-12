#!/usr/bin/env python3
"""Render Round 5 — Four Seasons & Ancient Xianxia Dynamic B-Roll Suite (broll_69..broll_82, 14 clips)
from freshly ingested nat_65..nat_78 scenes into 08_broll_videos_动态自然空镜视频/.
Does NOT touch earlier scripts or broll_01..broll_68.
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


def get_pack5_specs() -> list[tuple[BrollSpec, bool]]:
    """Return list of (BrollSpec, sky_fade) for broll_69..broll_82 (nat_65..nat_78)."""
    return [
        (
            BrollSpec(
                out_name="broll_69_极光雪松木屋极夜流光_9x16_6s.mp4",
                img_path=IMG_NATURE / "nat_65_极光雪松木屋静谧夜空_9x16.png",
                lut_path=LUT_DIR / "lut_29_极地冰雪冷冽蓝银_ArcticIceCold.cube",
                vfx_path=ANIM_DIR / "anim_34_梦幻极光彩带柔光飘动_AuroraRibbon_16x9_5s.mp4",
                amb_path=AMB_DIR / "amb_31_极地雪夜极光微风_10s.wav",
                size=(1080, 1920),
                vfx_opacity=0.52,
                motion="tilt_up",
            ),
            True,
        ),
        (
            BrollSpec(
                out_name="broll_70_樱花飘落古石桥溪流春韵_9x16_6s.mp4",
                img_path=IMG_NATURE / "nat_66_樱花飘落古石桥溪流_9x16.png",
                lut_path=LUT_DIR / "lut_20_春日樱粉柔光_SpringBlossomSoft.cube",
                vfx_path=ANIM_DIR / "anim_09_古风粉色樱花花瓣飘落_FallingPetals_9x16_5s.mp4",
                amb_path=AMB_DIR / "amb_32_春日樱林溪水清鸣_10s.wav",
                size=(1080, 1920),
                vfx_opacity=0.82,
                motion="zoom_in",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_71_金色向日葵花海黄昏晨光_16x9_6s.mp4",
                img_path=IMG_NATURE / "nat_67_金色向日葵花海航拍黄昏_16x9.png",
                lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
                vfx_path=ANIM_DIR / "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4",
                amb_path=AMB_DIR / "amb_33_盛夏麦田微风远蝉_10s.wav",
                size=(1920, 1080),
                vfx_opacity=0.48,
                motion="pan_right",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_72_深秋银杏金叶光影大道_9x16_6s.mp4",
                img_path=IMG_NATURE / "nat_68_深秋银杏金叶光影大道_9x16.png",
                lut_path=LUT_DIR / "lut_13_秋日暖棕焦糖胶片_AutumnCaramel.cube",
                vfx_path=ANIM_DIR / "anim_17_秋日红枫落叶飘舞_AutumnLeaves_9x16_5s.mp4",
                amb_path=AMB_DIR / "amb_40_深秋银杏风吹落叶沙沙_10s.wav",
                size=(1080, 1920),
                vfx_opacity=0.72,
                motion="diag_ne",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_73_雷暴乌云闪电怒海狂涛_16x9_6s.mp4",
                img_path=IMG_NATURE / "nat_69_雷暴乌云闪电怒海宽幅_16x9.png",
                lut_path=LUT_DIR / "lut_03_悬疑冷调高反差_ThrillerColdNoir.cube",
                vfx_path=ANIM_DIR / "anim_16_雷电交加分形闪电劈落_LightningBolts_9x16_3s.mp4",
                amb_path=AMB_DIR / "amb_34_暴风骤雨怒海远雷_10s.wav",
                size=(1920, 1080),
                vfx_opacity=0.86,
                motion="zoom_in",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_74_冰岛黑沙滩玄武岩巨浪雾_9x16_6s.mp4",
                img_path=IMG_NATURE / "nat_70_冰岛黑沙滩玄武岩巨浪_9x16.png",
                lut_path=LUT_DIR / "lut_10_雪山冰川清冷极境_NordicGlacierClean.cube",
                vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
                amb_path=AMB_DIR / "amb_24_海浪拍打礁石白噪_10s.wav",
                size=(1080, 1920),
                vfx_opacity=0.55,
                motion="zoom_out",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_75_桂林喀斯特山水晨雾倒影_16x9_6s.mp4",
                img_path=IMG_NATURE / "nat_71_桂林喀斯特山水晨雾倒影_16x9.png",
                lut_path=LUT_DIR / "lut_12_江南水墨青灰低饱和_InkWashDesat.cube",
                vfx_path=ANIM_DIR / "anim_33_水墨山水淡雾边缘晕染_InkMistEdge_16x9_5s.mp4",
                amb_path=AMB_DIR / "amb_07_山涧溪流潺潺流水_10s.wav",
                size=(1920, 1080),
                vfx_opacity=0.56,
                motion="pan_left",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_76_仙侠云海浮峰飞瀑亭台_9x16_6s.mp4",
                img_path=IMG_NATURE / "nat_72_仙侠云海浮峰飞瀑亭台_9x16.png",
                lut_path=LUT_DIR / "lut_02_古风仙侠温润胶片_GuofengWarmJade.cube",
                vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
                amb_path=AMB_DIR / "amb_15_瀑布轰鸣水汽弥漫_10s.wav",
                size=(1080, 1920),
                vfx_opacity=0.58,
                motion="tilt_up",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_77_朱红宫墙飞雪傲梅古韵_9x16_6s.mp4",
                img_path=IMG_NATURE / "nat_73_朱红宫墙飞雪傲梅古韵_9x16.png",
                lut_path=LUT_DIR / "lut_02_古风仙侠温润胶片_GuofengWarmJade.cube",
                vfx_path=ANIM_DIR / "anim_08_唯美漫天飘雪景深雪花_SnowfallBokeh_9x16_5s.mp4",
                amb_path=AMB_DIR / "amb_35_古建筑风铃旗幡微风_10s.wav",
                size=(1080, 1920),
                vfx_opacity=0.80,
                motion="breath_orbit",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_78_江南烟雨灯笼青石古巷_9x16_6s.mp4",
                img_path=IMG_NATURE / "nat_74_江南烟雨灯笼青石古巷_9x16.png",
                lut_path=LUT_DIR / "lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube",
                vfx_path=ANIM_DIR / "anim_07_真实斜风细雨雨丝叠加层_RainStreaks_9x16_5s.mp4",
                amb_path=AMB_DIR / "amb_30_夏夜暴雨屋檐滴水_10s.wav",
                size=(1080, 1920),
                vfx_opacity=0.72,
                motion="zoom_in",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_79_悬崖古松残阳叠嶂暖金_9x16_6s.mp4",
                img_path=IMG_NATURE / "nat_75_悬崖古松残阳叠嶂远景_9x16.png",
                lut_path=LUT_DIR / "lut_17_大漠敦煌暖金赭石_DunhuangOchre.cube",
                vfx_path=ANIM_DIR / "anim_54_电影变形镜头暖金漏光_AnamorphicGoldLeaks_16x9_5s.mp4",
                amb_path=AMB_DIR / "amb_22_高原呼啸寒风_10s.wav",
                size=(1080, 1920),
                vfx_opacity=0.52,
                motion="diag_sw",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_80_荷塘月色古典水榭萤火_16x9_6s.mp4",
                img_path=IMG_NATURE / "nat_76_荷塘月色古典水榭夜景_16x9.png",
                lut_path=LUT_DIR / "lut_02_古风仙侠温润胶片_GuofengWarmJade.cube",
                vfx_path=ANIM_DIR / "anim_52_横屏夏夜森林萤火虫群舞_FireflySwarm_16x9_5s.mp4",
                amb_path=AMB_DIR / "amb_21_深夜夏虫稻田蛙鸣_10s.wav",
                size=(1920, 1080),
                vfx_opacity=0.72,
                motion="breath_orbit",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_81_敦煌大漠石窟圣光微尘_16x9_6s.mp4",
                img_path=IMG_NATURE / "nat_77_敦煌大漠石窟光束奇观_16x9.png",
                lut_path=LUT_DIR / "lut_24_敦煌大漠苍凉橙青_DunhuangDesert.cube",
                vfx_path=ANIM_DIR / "anim_30_微尘浮游阳光粒子_DustMotes_16x9_5s.mp4",
                amb_path=AMB_DIR / "amb_13_荒漠戈壁风沙吹拂_10s.wav",
                size=(1920, 1080),
                vfx_opacity=0.62,
                motion="zoom_in",
            ),
            False,
        ),
        (
            BrollSpec(
                out_name="broll_82_翠竹林海雾霭石阶古刹_9x16_6s.mp4",
                img_path=IMG_NATURE / "nat_78_翠竹林海雾霭石阶古刹_9x16.png",
                lut_path=LUT_DIR / "lut_06_森系雨林苍翠胶片_MoodyEmeraldForest.cube",
                vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
                amb_path=AMB_DIR / "amb_25_翠竹林沙沙风声_10s.wav",
                size=(1080, 1920),
                vfx_opacity=0.56,
                motion="tilt_up",
            ),
            False,
        ),
    ]


def verify_pack5(specs: list[BrollSpec]) -> None:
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
    if len(total_mp4s) != 82:
        errors.append(f"Expected 82 total B-roll MP4s in {BROLL_DIR.name}, found {len(total_mp4s)}")

    if errors:
        print("\n[FAIL] Pack 5 B-roll verification errors:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(f"\n[PASS] All {len(specs)} Pack 5 B-roll MP4s verified cleanly ({len(total_mp4s)} total B-rolls).")


def main() -> None:
    BROLL_DIR.mkdir(parents=True, exist_ok=True)
    items = get_pack5_specs()

    t_start = time.monotonic()
    print(f"Rendering {len(items)} Round 5 dynamic 1080p 30fps 6s B-roll clips (broll_69..broll_82) into {BROLL_DIR} ...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(render_pack3_clip, spec, sky_fade) for spec, sky_fade in items]
        for fut in futures:
            fut.result()

    print(f"\nRendered all {len(items)} clips in {time.monotonic() - t_start:.1f}s. Running ffprobe + volumedetect verification...")
    verify_pack5([spec for spec, _ in items])


if __name__ == "__main__":
    main()
