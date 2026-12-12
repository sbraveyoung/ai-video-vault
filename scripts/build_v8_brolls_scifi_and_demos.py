#!/usr/bin/env python3
"""Round 6 — Sci-Fi/Noir/Luxury Podium B-Roll Suite (broll_83..broll_96, 14 clips from nat_79..92)
+ 4 Master Showcase Reels (demo_03..demo_06) in 07_showcase_demo_成片样片/.
Strictly zero people, zero faces, zero vocals/speech.
Does NOT touch earlier scripts or broll_01..broll_82 / demo_01..demo_02.
"""

from __future__ import annotations

import concurrent.futures
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_v3_brolls import (
    AMB_DIR,
    ANIM_DIR,
    BROLL_DIR,
    FFMPEG,
    FPS,
    IMG_NATURE,
    LUT_DIR,
    BrollSpec,
    check_audio_non_silent,
    probe_video,
)
from build_v5_brolls_pack3 import render_pack3_clip

BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"
TRANS_DIR = ROOT / "03_transitions_视频转场"
DEMO_DIR = ROOT / "07_showcase_demo_成片样片"


@dataclass(frozen=True)
class ShowcaseSpec:
    out_name: str
    size: tuple[int, int]
    total_dur: float
    shot_dur: float
    xfade_dur: float
    shots: tuple[Path, ...]
    xfades: tuple[str, ...]
    trans_overlays: tuple[Path, ...]
    bgm_path: Path
    sfx_cuts: tuple[Path, ...]


def get_pack6_broll_specs() -> list[BrollSpec]:
    """14 new 6.0s 1080p dynamic B-rolls (broll_83..broll_96) covering nat_79..nat_92."""
    return [
        BrollSpec(
            out_name="broll_83_皇宫鎏金长廊摇曳烛海_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_79_皇宫鎏金长廊摇曳烛海_16x9.png",
            lut_path=LUT_DIR / "lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube",
            vfx_path=ANIM_DIR / "anim_37_烈焰底部上升热浪火星_BottomEmbers_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_35_古建筑风铃旗幡微风_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.55,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_84_赛博雨夜高架轻轨霓虹_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_80_赛博雨夜高架轻轨霓虹_9x16.png",
            lut_path=LUT_DIR / "lut_14_赛博紫青高饱和夜景_CyberVioletCyan.cube",
            vfx_path=ANIM_DIR / "anim_07_真实斜风细雨雨丝叠加层_RainStreaks_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_30_夏夜暴雨屋檐滴水_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.72,
            motion="diag_ne",
        ),
        BrollSpec(
            out_name="broll_85_摩天顶层总裁落地窗夜景_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_81_摩天顶层总裁落地窗空景_9x16.png",
            lut_path=LUT_DIR / "lut_11_黑金奢华商业质感_BlackGoldLuxury.cube",
            vfx_path=ANIM_DIR / "anim_13_宽银幕蓝金变形镜头光晕_AnamorphicLensFlare_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_38_高空摩天楼窗外微风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.45,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_86_午夜暴雨霓虹无人街角_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_82_午夜暴雨霓虹无人街角_9x16.png",
            lut_path=LUT_DIR / "lut_23_王家卫霓虹绿黄港风_WKW_NeonGreen.cube",
            vfx_path=ANIM_DIR / "anim_38_柔和雨滴镜头水珠反光_LensDroplets_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_30_夏夜暴雨屋檐滴水_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.68,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_87_悬疑雾夜暗黑地下车库_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_83_悬疑雾夜暗黑地下车库_9x16.png",
            lut_path=LUT_DIR / "lut_03_悬疑冷调高反差_ThrillerColdNoir.cube",
            vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_28_老式机械钟表滴答悬疑_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.50,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_88_太空空间站舷窗蔚蓝地球_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_84_太空空间站舷窗蔚蓝地球_16x9.png",
            lut_path=LUT_DIR / "lut_18_深海静谧冷蓝_DeepOceanBlue.cube",
            vfx_path=ANIM_DIR / "anim_22_梦幻紫蓝星尘上升微粒_CosmicStardust_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_37_星际空间站舱内低频嗡鸣_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.50,
            motion="breath_orbit",
        ),
        BrollSpec(
            out_name="broll_89_全息蓝金未来数据中枢_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_85_全息蓝金未来数据中枢_16x9.png",
            lut_path=LUT_DIR / "lut_25_赛博暗夜高反差紫青_CyberNightContrast.cube",
            vfx_path=ANIM_DIR / "anim_44_科技全息环形雷达扫描仪_HoloHUDScanner_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_37_星际空间站舱内低频嗡鸣_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.58,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_90_复古黑胶爵士酒吧暖光_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_86_复古黑胶爵士酒吧空卡座_16x9.png",
            lut_path=LUT_DIR / "lut_30_复古褪色红棕老电影_VintageFadedRed.cube",
            vfx_path=ANIM_DIR / "anim_32_复古8毫米电影边框噪点_Super8Grain_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_27_安静书房雨打玻璃窗_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.46,
            motion="pan_left",
        ),
        BrollSpec(
            out_name="broll_91_雾夜中世纪哥特古堡铁门_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_87_雾夜中世纪哥特古堡铁门_9x16.png",
            lut_path=LUT_DIR / "lut_03_悬疑冷调高反差_ThrillerColdNoir.cube",
            vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_34_暴风骤雨怒海远雷_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.62,
            motion="tilt_up",
        ),
        BrollSpec(
            out_name="broll_92_清晨露珠翠叶超微距晨光_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_88_清晨露珠翠叶超微距_9x16.png",
            lut_path=LUT_DIR / "lut_16_日系富士清新胶片_FujiPro400H.cube",
            vfx_path=ANIM_DIR / "anim_30_微尘浮游阳光粒子_DustMotes_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_39_热带雨林晨雾自然生态_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.54,
            motion="breath_orbit",
        ),
        BrollSpec(
            out_name="broll_93_炽热火山熔岩金脉火星_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_89_炽热火山熔岩金脉微距_16x9.png",
            lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            vfx_path=ANIM_DIR / "anim_37_烈焰底部上升热浪火星_BottomEmbers_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_26_壁炉柴火噼啪燃烧_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.68,
            motion="diag_ne",
        ),
        BrollSpec(
            out_name="broll_94_水晶棱镜彩虹折射展台_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_90_水晶棱镜彩虹折射展台_9x16.png",
            lut_path=LUT_DIR / "lut_15_高调清新奶油治愈风_CreamyBrightClean.cube",
            vfx_path=ANIM_DIR / "anim_24_柔和七彩散景大光斑呼吸_SoftBokehGlow_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_18_静谧茶室沸水咕嘟声_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.46,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_95_白玉大理石树影光斑展台_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_91_白玉大理石树影光斑展台_9x16.png",
            lut_path=LUT_DIR / "lut_21_柯达Portra暖肤胶片_KodakPortra400.cube",
            vfx_path=ANIM_DIR / "anim_30_微尘浮游阳光粒子_DustMotes_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_32_春日樱林溪水清鸣_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.48,
            motion="diag_sw",
        ),
        BrollSpec(
            out_name="broll_96_深海蓝金流体丝绸微粒_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_92_深海蓝金流体丝绸质感_16x9.png",
            lut_path=LUT_DIR / "lut_11_黑金奢华商业质感_BlackGoldLuxury.cube",
            vfx_path=ANIM_DIR / "anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_12_深海水下低频暗流_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.50,
            motion="zoom_out",
        ),
    ]


def get_showcase_specs() -> list[ShowcaseSpec]:
    """4 brand-new Master Showcase Reels (demo_03..demo_06), strictly zero people/vocals."""
    return [
        ShowcaseSpec(
            out_name="demo_03_古风仙侠空镜混剪样片_9x16_16s.mp4",
            size=(1080, 1920),
            total_dur=16.0,
            shot_dur=3.52,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_76_仙侠云海浮峰飞瀑亭台_9x16_6s.mp4",
                BROLL_DIR / "broll_77_朱红宫墙飞雪傲梅古韵_9x16_6s.mp4",
                BROLL_DIR / "broll_78_江南烟雨灯笼青石古巷_9x16_6s.mp4",
                BROLL_DIR / "broll_82_翠竹林海雾霭石阶古刹_9x16_6s.mp4",
                BROLL_DIR / "broll_79_悬崖古松残阳叠嶂暖金_9x16_6s.mp4",
            ),
            xfades=("fade", "smoothup", "dissolve", "fadewhite"),
            trans_overlays=(
                TRANS_DIR / "trans_01_胶片漏光烧灼闪白_LightLeakBurn_1080p60.mp4",
                TRANS_DIR / "trans_38_暗金粒子飓风横扫_GoldDustSweep_1080p60.mp4",
                TRANS_DIR / "trans_31_镜头焦外散景闪切_BokehFlash_1080p60.mp4",
                TRANS_DIR / "trans_36_胶片过曝暖橙灼烧_WarmFilmOverexpose_1080p60.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_34_仙侠云海史诗弦乐_98bpm_20s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_46_电影铜锣渐强定音_CinemaGongSwell.wav",
                SFX_DIR / "sfx_50_空灵竖琴琶音转场_HarpSweep.wav",
                SFX_DIR / "sfx_02_快速挥动转场_FastWhoosh.wav",
                SFX_DIR / "sfx_86_古寺大铜锣定音重击_TempleGongHit.wav",
            ),
        ),
        ShowcaseSpec(
            out_name="demo_04_赛博悬疑都市空镜样片_9x16_16s.mp4",
            size=(1080, 1920),
            total_dur=16.0,
            shot_dur=3.52,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_84_赛博雨夜高架轻轨霓虹_9x16_6s.mp4",
                BROLL_DIR / "broll_85_摩天顶层总裁落地窗夜景_9x16_6s.mp4",
                BROLL_DIR / "broll_86_午夜暴雨霓虹无人街角_9x16_6s.mp4",
                BROLL_DIR / "broll_87_悬疑雾夜暗黑地下车库_9x16_6s.mp4",
                BROLL_DIR / "broll_91_雾夜中世纪哥特古堡铁门_9x16_6s.mp4",
            ),
            xfades=("wipeleft", "smoothleft", "fadeblack", "zoomin"),
            trans_overlays=(
                TRANS_DIR / "trans_02_赛博故障RGB撕裂_CyberGlitch_1080p60.mp4",
                TRANS_DIR / "trans_35_霓虹电流弧光横扫_ElectricArcSweep_1080p60.mp4",
                TRANS_DIR / "trans_04_斜向极速光刃擦除_DiagonalWhipSlash_1080p60.mp4",
                TRANS_DIR / "trans_09_中心冲击波扩散光环_ShockwaveRipple_1080p60.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_36_赛博雨夜暗黑Bassline_128bpm_16s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_82_电影808低音下潜_Cinematic808Drop.wav",
                SFX_DIR / "sfx_108_激光束极速掠过_LaserZapPass.wav",
                SFX_DIR / "sfx_35_低音下潜震动冲击_SubDropImpact.wav",
                SFX_DIR / "sfx_01_重低音卡点冲击_CinematicBoom.wav",
            ),
        ),
        ShowcaseSpec(
            out_name="demo_05_四季山河宽幅纪录样片_16x9_18s.mp4",
            size=(1920, 1080),
            total_dur=18.0,
            shot_dur=3.92,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_71_金色向日葵花海黄昏晨光_16x9_6s.mp4",
                BROLL_DIR / "broll_75_桂林喀斯特山水晨雾倒影_16x9_6s.mp4",
                BROLL_DIR / "broll_10_秋日红叶山谷晨光溪流_16x9_6s.mp4",
                BROLL_DIR / "broll_73_雷暴乌云闪电怒海狂涛_16x9_6s.mp4",
                BROLL_DIR / "broll_88_太空空间站舷窗蔚蓝地球_16x9_6s.mp4",
            ),
            xfades=("fade", "smoothright", "dissolve", "zoomin"),
            trans_overlays=(
                TRANS_DIR / "trans_12_梦幻彩虹棱镜眩光扫掠_PrismFlareSweep_1080p60.mp4",
                TRANS_DIR / "trans_31_镜头焦外散景闪切_BokehFlash_1080p60.mp4",
                TRANS_DIR / "trans_08_极速水平甩镜模糊光流_WhipPanBlur_1080p60.mp4",
                TRANS_DIR / "trans_40_高能白光雷达横扫_RadarSweepFlash_1080p60.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_17_史诗雪山交响铜管铺底_92bpm_18s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_11_柔顺低频空气滑过_SoftAirSwoosh.wav",
                SFX_DIR / "sfx_36_极速风声左到右掠过_PanWhooshLR.wav",
                SFX_DIR / "sfx_04_反转震惊重音_DramaHit.wav",
                SFX_DIR / "sfx_01_重低音卡点冲击_CinematicBoom.wav",
            ),
        ),
        ShowcaseSpec(
            out_name="demo_06_奢华展台商业光影样片_9x16_15s.mp4",
            size=(1080, 1920),
            total_dur=15.0,
            shot_dur=3.32,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_94_水晶棱镜彩虹折射展台_9x16_6s.mp4",
                BROLL_DIR / "broll_95_白玉大理石树影光斑展台_9x16_6s.mp4",
                BROLL_DIR / "broll_33_流金丝绸微距粒子奢华_9x16_6s.mp4",
                BROLL_DIR / "broll_54_豪门水晶灯宴会金箔庆典_9x16_6s.mp4",
                BROLL_DIR / "broll_92_清晨露珠翠叶超微距晨光_9x16_6s.mp4",
            ),
            xfades=("smoothleft", "fade", "smoothup", "dissolve"),
            trans_overlays=(
                TRANS_DIR / "trans_12_梦幻彩虹棱镜眩光扫掠_PrismFlareSweep_1080p60.mp4",
                TRANS_DIR / "trans_38_暗金粒子飓风横扫_GoldDustSweep_1080p60.mp4",
                TRANS_DIR / "trans_01_胶片漏光烧灼闪白_LightLeakBurn_1080p60.mp4",
                TRANS_DIR / "trans_31_镜头焦外散景闪切_BokehFlash_1080p60.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_37_高端商战极简科技脉冲_120bpm_16s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_98_消息通知流光闪烁_NotifyShimmer.wav",
                SFX_DIR / "sfx_02_快速挥动转场_FastWhoosh.wav",
                SFX_DIR / "sfx_50_空灵竖琴琶音转场_HarpSweep.wav",
                SFX_DIR / "sfx_35_低音下潜震动冲击_SubDropImpact.wav",
            ),
        ),
    ]


def render_showcase_reel(spec: ShowcaseSpec) -> Path:
    """Assemble a 5-shot Showcase Reel with xfade cuts, Screen-blended transition overlays,
    ducked B-roll natural ambience, full instrumental BGM, and cut-synced stereo SFX."""
    for p in (*spec.shots, *spec.trans_overlays, spec.bgm_path, *spec.sfx_cuts):
        if not p.exists():
            raise FileNotFoundError(f"Missing showcase input for {spec.out_name}: {p}")

    w, h = spec.size
    n_shots = len(spec.shots)
    assert n_shots == 5
    step = spec.shot_dur - spec.xfade_dur  # time between consecutive cut starts

    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error"]
    # Inputs 0..4: 5 B-roll shots
    for p in spec.shots:
        cmd += ["-i", str(p)]
    # Inputs 5..8: 4 Screen transition overlays
    for p in spec.trans_overlays:
        cmd += ["-i", str(p)]
    # Input 9: stereo instrumental BGM (looped seamlessly if needed)
    cmd += ["-stream_loop", "-1", "-i", str(spec.bgm_path)]
    # Inputs 10..13: 4 cut-synced stereo SFX
    for p in spec.sfx_cuts:
        cmd += ["-i", str(p)]

    fc_parts: list[str] = []

    # 1. Trim middle full-brightness portion (0.70s .. 0.70+shot_dur) of each B-roll shot
    for i in range(n_shots):
        fc_parts.append(
            f"[{i}:v]trim=start=0.70:duration={spec.shot_dur:.3f},setpts=PTS-STARTPTS,"
            f"fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
            f"setsar=1,format=gbrp[v{i}]"
        )
        fc_parts.append(
            f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"atrim=start=0.70:duration={spec.shot_dur:.3f},asetpts=PTS-STARTPTS,"
            f"volume=0.28[a{i}]"
        )

    # 2. Chain xfade video cuts & acrossfade ducked ambience bed
    prev_v = "v0"
    prev_a = "a0"
    cut_centers: list[float] = []
    for k in range(n_shots - 1):
        offset = (k + 1) * step
        cut_centers.append(offset + spec.xfade_dur * 0.5)
        next_v = f"xv{k}"
        next_a = f"xa{k}"
        xf = spec.xfades[k]
        fc_parts.append(
            f"[{prev_v}][v{k+1}]xfade=transition={xf}:duration={spec.xfade_dur:.3f}:offset={offset:.3f}[{next_v}]"
        )
        fc_parts.append(
            f"[{prev_a}][a{k+1}]acrossfade=d={spec.xfade_dur:.3f}:c1=tri:c2=tri[{next_a}]"
        )
        prev_v = next_v
        prev_a = next_a

    # 3. Prepare 4 Screen-blended transition flash streams padded with pure black to exact total_dur
    cur_v = prev_v
    for k in range(n_shots - 1):
        t_inp = 5 + k
        t_info = probe_video(spec.trans_overlays[k])
        t_dur = float(t_info.get("format", {}).get("duration", 1.0))
        t_start = max(0.0, cut_centers[k] - t_dur * 0.5)
        tr_lbl = f"tr{k}"
        out_v = f"bv{k}"
        fc_parts.append(
            f"[{t_inp}:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
            f"setsar=1,format=gbrp,"
            f"tpad=start_duration={t_start:.3f}:start_mode=add:color=black:"
            f"stop_duration={spec.total_dur:.3f}:stop_mode=add,"
            f"trim=duration={spec.total_dur:.3f},setpts=PTS-STARTPTS[{tr_lbl}]"
        )
        fc_parts.append(
            f"[{cur_v}][{tr_lbl}]blend=all_mode=screen:all_opacity=0.72:shortest=1[{out_v}]"
        )
        cur_v = out_v

    # 4. Master fade-in/out + strict BT.709 TV-range yuv420p output
    fc_parts.append(
        f"[{cur_v}]trim=duration={spec.total_dur:.3f},setpts=PTS-STARTPTS,"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={spec.total_dur - 0.65:.3f}:d=0.65,"
        f"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"
    )

    # 5. Master audio mix: ducked ambience + full stereo instrumental BGM + 4 cut-synced SFX
    fc_parts.append(
        f"[9:a]aformat=sample_rates=48000:channel_layouts=stereo,"
        f"atrim=0:{spec.total_dur:.3f},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.40,afade=t=out:st={spec.total_dur - 0.85:.3f}:d=0.85,"
        f"volume=0.82[bgm]"
    )
    sfx_labels: list[str] = []
    for k in range(n_shots - 1):
        s_inp = 10 + k
        delay_ms = max(0, int(round((cut_centers[k] - 0.18) * 1000)))
        s_lbl = f"sfx{k}"
        fc_parts.append(
            f"[{s_inp}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"volume=0.68,adelay={delay_ms}|{delay_ms}[{s_lbl}]"
        )
        sfx_labels.append(f"[{s_lbl}]")

    mix_inputs = f"[{prev_a}][bgm]" + "".join(sfx_labels)
    fc_parts.append(
        f"{mix_inputs}amix=inputs={2 + len(sfx_labels)}:duration=longest:dropout_transition=0:normalize=0,"
        f"alimiter=limit=0.95:attack=3:release=40,"
        f"atrim=0:{spec.total_dur:.3f},asetpts=PTS-STARTPTS,"
        f"afade=t=out:st={spec.total_dur - 0.50:.3f}:d=0.50[aout]"
    )

    out_path = DEMO_DIR / spec.out_name
    tmp_path = DEMO_DIR / f".tmp_{spec.out_name}"

    cmd += [
        "-filter_complex",
        ";".join(fc_parts),
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        "-t",
        f"{spec.total_dur:.3f}",
        "-r",
        str(FPS),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-color_range",
        "tv",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-profile:v",
        "high",
        "-crf",
        "18",
        "-movflags",
        "+faststart",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-threads",
        "4",
        str(tmp_path),
    ]

    t0 = time.monotonic()
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        if tmp_path.exists():
            tmp_path.unlink()
        raise RuntimeError(f"FFmpeg showcase build failed on {spec.out_name}:\n{res.stderr}")

    tmp_path.replace(out_path)
    elapsed = time.monotonic() - t0
    kb = out_path.stat().st_size // 1024
    print(f"[DEMO OK] {out_path.name} ({kb} KB, {elapsed:.1f}s)")
    return out_path


def verify_outputs(broll_specs: list[BrollSpec], showcase_specs: list[ShowcaseSpec]) -> None:
    errors: list[str] = []

    for spec in broll_specs:
        p = BROLL_DIR / spec.out_name
        if not p.exists() or p.stat().st_size < 100_000:
            errors.append(f"Missing/small B-roll: {p.name}")
            continue
        info = probe_video(p)
        vs = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
        aus = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
        if not vs or not aus:
            errors.append(f"Missing stream(s): {p.name}")
            continue
        v, a = vs[0], aus[0]
        if (v.get("width"), v.get("height")) != spec.size:
            errors.append(f"Wrong size {p.name}: {v.get('width')}x{v.get('height')} != {spec.size}")
        if v.get("codec_name") != "h264" or v.get("pix_fmt") != "yuv420p" or v.get("profile") != "High":
            errors.append(f"Bad video spec {p.name}: {v.get('codec_name')} {v.get('pix_fmt')} {v.get('profile')}")
        if v.get("r_frame_rate") != f"{FPS}/1":
            errors.append(f"Wrong FPS {p.name}: {v.get('r_frame_rate')}")
        if a.get("codec_name") != "aac" or int(a.get("sample_rate", 0)) != 48000 or int(a.get("channels", 0)) != 2:
            errors.append(f"Bad audio spec {p.name}: {a.get('codec_name')} {a.get('channels')}ch {a.get('sample_rate')}Hz")
        dur = float(info.get("format", {}).get("duration", 0.0))
        if not (5.85 <= dur <= 6.15):
            errors.append(f"Unexpected duration {p.name}: {dur:.3f}s")
        mean_db = check_audio_non_silent(p)
        if mean_db < -60.0:
            errors.append(f"Silent audio {p.name}: {mean_db} dB")
        print(
            f"[VERIFY BROLL] {p.name}: {v.get('width')}x{v.get('height')} {v.get('pix_fmt')} "
            f"{v.get('profile')} {v.get('r_frame_rate')} | aac {a.get('channels')}ch "
            f"{a.get('sample_rate')}Hz ({mean_db:.1f} dB) | {dur:.2f}s"
        )

    for spec in showcase_specs:
        p = DEMO_DIR / spec.out_name
        if not p.exists() or p.stat().st_size < 500_000:
            errors.append(f"Missing/small Demo: {p.name}")
            continue
        info = probe_video(p)
        vs = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
        aus = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
        if not vs or not aus:
            errors.append(f"Missing stream(s) in demo: {p.name}")
            continue
        v, a = vs[0], aus[0]
        if (v.get("width"), v.get("height")) != spec.size:
            errors.append(f"Wrong demo size {p.name}: {v.get('width')}x{v.get('height')} != {spec.size}")
        if v.get("codec_name") != "h264" or v.get("pix_fmt") != "yuv420p" or v.get("profile") != "High":
            errors.append(f"Bad demo video {p.name}: {v.get('codec_name')} {v.get('pix_fmt')} {v.get('profile')}")
        if v.get("r_frame_rate") != f"{FPS}/1":
            errors.append(f"Wrong demo FPS {p.name}: {v.get('r_frame_rate')}")
        if a.get("codec_name") != "aac" or int(a.get("sample_rate", 0)) != 48000 or int(a.get("channels", 0)) != 2:
            errors.append(f"Bad demo audio {p.name}: {a.get('codec_name')} {a.get('channels')}ch {a.get('sample_rate')}Hz")
        dur = float(info.get("format", {}).get("duration", 0.0))
        if not (spec.total_dur - 0.3 <= dur <= spec.total_dur + 0.3):
            errors.append(f"Unexpected demo duration {p.name}: {dur:.3f}s (expected ~{spec.total_dur}s)")
        mean_db = check_audio_non_silent(p)
        if mean_db < -50.0:
            errors.append(f"Silent demo audio {p.name}: {mean_db} dB")
        print(
            f"[VERIFY DEMO]  {p.name}: {v.get('width')}x{v.get('height')} {v.get('pix_fmt')} "
            f"{v.get('profile')} {v.get('r_frame_rate')} | aac {a.get('channels')}ch "
            f"{a.get('sample_rate')}Hz ({mean_db:.1f} dB) | {dur:.2f}s"
        )

    total_brolls = sorted(p for p in BROLL_DIR.glob("*.mp4") if not p.name.startswith(".tmp_"))
    total_demos = sorted(p for p in DEMO_DIR.glob("*.mp4") if not p.name.startswith(".tmp_"))
    if len(total_brolls) != 96:
        errors.append(f"Expected 96 total B-rolls, found {len(total_brolls)}")
    if len(total_demos) != 6:
        errors.append(f"Expected 6 total Showcase Demos, found {len(total_demos)}")

    if errors:
        print("\n[FAIL] Round 6 verification errors:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(
        f"\n[PASS] All 14 Pack 6 B-rolls ({len(total_brolls)} total) + 4 Master Showcase Reels "
        f"({len(total_demos)} total) verified cleanly!"
    )


def main() -> None:
    BROLL_DIR.mkdir(parents=True, exist_ok=True)
    DEMO_DIR.mkdir(parents=True, exist_ok=True)

    broll_specs = get_pack6_broll_specs()
    t0 = time.monotonic()
    print(f"=== Step 1: Rendering {len(broll_specs)} B-rolls (broll_83..broll_96) ===")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futs = [pool.submit(render_pack3_clip, spec) for spec in broll_specs]
        for f in futs:
            f.result()
    print(f"Rendered {len(broll_specs)} B-rolls in {time.monotonic() - t0:.1f}s.\n")

    showcase_specs = get_showcase_specs()
    t1 = time.monotonic()
    print(f"=== Step 2: Rendering {len(showcase_specs)} Master Showcase Reels (demo_03..demo_06) ===")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(render_showcase_reel, spec) for spec in showcase_specs]
        for f in futs:
            f.result()
    print(f"Rendered {len(showcase_specs)} Showcase Reels in {time.monotonic() - t1:.1f}s.\n")

    print("=== Step 3: Running ffprobe + volumedetect verification ===")
    verify_outputs(broll_specs, showcase_specs)


if __name__ == "__main__":
    main()
