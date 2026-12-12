#!/usr/bin/env python3
"""Round 7 — 16 Alternate-Mood & Weather-Transformed Dynamic B-Rolls (broll_97..broll_112)
+ 4 Master Showcase Reels (demo_07..demo_10).
Strictly zero people, zero faces, zero vocals/speech.
Does NOT touch earlier scripts or broll_01..broll_96 / demo_01..demo_06.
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
from build_v8_brolls_scifi_and_demos import (
    BGM_DIR,
    DEMO_DIR,
    SFX_DIR,
    TRANS_DIR,
    ShowcaseSpec,
    render_showcase_reel,
)


def get_pack7_broll_specs() -> list[BrollSpec]:
    """16 alternate-mood & weather-transformed dynamic B-rolls (8x 9:16 + 8x 16:9)."""
    return [
        # --- 8 Vertical 9:16 (1080x1920) ---
        BrollSpec(
            out_name="broll_97_雪山日照银盐黑白暴风雪_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_01_日照金山云海翻涌_9x16.png",
            lut_path=LUT_DIR / "lut_26_徕卡高质感黑白银盐_LeicaMonochrome.cube",
            vfx_path=ANIM_DIR / "anim_26_暴风雪横向急雪叠加层_BlizzardWind_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_43_暴风雪呼啸山脊_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.72,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_98_古风竹海流沙笔韵禅烟_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_15_翡翠竹海石阶迷雾空镜_9x16.png",
            lut_path=LUT_DIR / "lut_24_敦煌大漠苍凉橙青_DunhuangDesert.cube",
            vfx_path=ANIM_DIR / "anim_70_古风暗金流沙笔韵气场_GoldCalligraphyAura_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_44_古刹清晨木鱼远钟微风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.68,
            motion="tilt_up",
        ),
        BrollSpec(
            out_name="broll_99_宫墙雪夜温暖烛火散景_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_14_古风朱红宫墙飞雪空镜_9x16.png",
            lut_path=LUT_DIR / "lut_30_复古褪色红棕老电影_VintageFadedRed.cube",
            vfx_path=ANIM_DIR / "anim_61_温暖烛火摇曳散景光晕_CandleFlickerBokeh_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_41_深夜雨打芭蕉庭院_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.66,
            motion="breath_orbit",
        ),
        BrollSpec(
            out_name="broll_100_赛博霓虹暗巷矩阵光柱雨_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_80_赛博雨夜高架轻轨霓虹_9x16.png",
            lut_path=LUT_DIR / "lut_25_赛博暗夜高反差紫青_CyberNightContrast.cube",
            vfx_path=ANIM_DIR / "anim_60_赛博无字霓虹光柱雨流_CyberMatrixBars_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_45_未来城市雨夜远景低噪_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.62,
            motion="diag_ne",
        ),
        BrollSpec(
            out_name="broll_101_大漠沙丘炽焰龙卷风暴_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_05_大漠孤烟金色沙丘落日_9x16.png",
            lut_path=LUT_DIR / "lut_28_末日废土电影黄绿_WastelandOlive.cube",
            vfx_path=ANIM_DIR / "anim_43_炽焰火星龙卷风暴叠加_EmberTornado_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_49_高空云海呼啸风声_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.68,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_102_冰川蓝洞璀璨钻石星芒_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_16_冰川蓝洞晶莹冰壁奇观_9x16.png",
            lut_path=LUT_DIR / "lut_29_极地冰雪冷冽蓝银_ArcticIceCold.cube",
            vfx_path=ANIM_DIR / "anim_62_璀璨钻石星芒闪烁叠加_DiamondStarGlints_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_29_冰川裂冰深沉微响_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.72,
            motion="diag_sw",
        ),
        BrollSpec(
            out_name="broll_103_古风仙山青烟水墨晕染_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_72_仙侠云海浮峰飞瀑亭台_9x16.png",
            lut_path=LUT_DIR / "lut_22_阿莱LogC电影还原_ArriRec709.cube",
            vfx_path=ANIM_DIR / "anim_63_空灵青烟袅袅上升叠加_MysticalSmokeTendrils_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_44_古刹清晨木鱼远钟微风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.65,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_104_樱花古道七彩轻盈光泡_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_10_樱花纷飞古道春光空镜_9x16.png",
            lut_path=LUT_DIR / "lut_21_柯达Portra暖肤胶片_KodakPortra400.cube",
            vfx_path=ANIM_DIR / "anim_69_七彩霓虹轻盈光泡泡_FloatingSoapBubbles_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_42_山谷溪水潺潺远鸟_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.62,
            motion="pan_left",
        ),
        # --- 8 Widescreen 16:9 (1920x1080) ---
        BrollSpec(
            out_name="broll_105_江南烟雨锦鲤流光古韵_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_07_江南烟雨石桥水巷空镜_16x9.png",
            lut_path=LUT_DIR / "lut_23_王家卫霓虹绿黄港风_WKW_NeonGreen.cube",
            vfx_path=ANIM_DIR / "anim_58_流光锦鲤抽象光带游动_KoiLightRibbons_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_41_深夜雨打芭蕉庭院_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.65,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_106_太空地球全息线框扫描_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_84_太空空间站舷窗蔚蓝地球_16x9.png",
            lut_path=LUT_DIR / "lut_25_赛博暗夜高反差紫青_CyberNightContrast.cube",
            vfx_path=ANIM_DIR / "anim_68_全息科技地球线框旋转_HoloGlobeWireframe_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_46_太空飞船舰桥微弱雷达脉冲_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.58,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_107_数据中枢故障扫描电弧_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_85_全息蓝金未来数据中枢_16x9.png",
            lut_path=LUT_DIR / "lut_27_日系夏日海风通透蓝_SummerSeaBlue.cube",
            vfx_path=ANIM_DIR / "anim_71_赛博故障RGB扫描线脉冲_GlitchRGBScanBursts_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_46_太空飞船舰桥微弱雷达脉冲_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.58,
            motion="breath_orbit",
        ),
        BrollSpec(
            out_name="broll_108_高原盐湖变形炫光横扫_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_09_高原镜面盐湖晚霞倒影_16x9.png",
            lut_path=LUT_DIR / "lut_24_敦煌大漠苍凉橙青_DunhuangDesert.cube",
            vfx_path=ANIM_DIR / "anim_72_电影宽幅变形炫光横扫_AnamorphicFlareSweep_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_49_高空云海呼啸风声_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.56,
            motion="pan_left",
        ),
        BrollSpec(
            out_name="broll_109_深海珊瑚潜艇高压电环_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_12_海底珊瑚阳光折射空镜_16x9.png",
            lut_path=LUT_DIR / "lut_29_极地冰雪冷冽蓝银_ArcticIceCold.cube",
            vfx_path=ANIM_DIR / "anim_64_高压电流脉冲扩散光环_ElectricShockRings_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_50_深海潜艇声呐静谧水压_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.52,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_110_木屋雪夜水晶球细雪纷飞_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_34_雪夜复古木屋壁炉暖火空镜_16x9.png",
            lut_path=LUT_DIR / "lut_21_柯达Portra暖肤胶片_KodakPortra400.cube",
            vfx_path=ANIM_DIR / "anim_66_水晶雪花球浪漫细雪_SnowGlobeCrystals_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_48_篝火晚会无人柴火噼啪虫鸣_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.66,
            motion="diag_ne",
        ),
        BrollSpec(
            out_name="broll_111_秋日红叶丁达尔微尘光柱_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_08_秋日层林尽染红叶山谷_16x9.png",
            lut_path=LUT_DIR / "lut_22_阿莱LogC电影还原_ArriRec709.cube",
            vfx_path=ANIM_DIR / "anim_59_丁达尔体积光与浮游微尘_GodRaysDustMotes_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_47_秋夜风吹稻浪沙沙_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.60,
            motion="diag_sw",
        ),
        BrollSpec(
            out_name="broll_112_跨海大桥银盐黑白心电波_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_19_深夜跨海大桥车流光轨航拍_16x9.png",
            lut_path=LUT_DIR / "lut_26_徕卡高质感黑白银盐_LeicaMonochrome.cube",
            vfx_path=ANIM_DIR / "anim_67_霓虹心电图律动示波线_NeonHeartbeatWave_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_45_未来城市雨夜远景低噪_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.56,
            motion="zoom_in",
        ),
    ]


def get_pack7_showcase_specs() -> list[ShowcaseSpec]:
    """4 new Master Showcase Reels (demo_07..demo_10), strictly zero people/vocals."""
    return [
        ShowcaseSpec(
            out_name="demo_07_暗夜悬疑惊悚空镜混剪样片_9x16_15s.mp4",
            size=(1080, 1920),
            total_dur=15.0,
            shot_dur=3.32,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_87_悬疑雾夜暗黑地下车库_9x16_6s.mp4",
                BROLL_DIR / "broll_91_雾夜中世纪哥特古堡铁门_9x16_6s.mp4",
                BROLL_DIR / "broll_41_暗夜暴雨城市俯瞰雨丝_9x16_6s.mp4",
                BROLL_DIR / "broll_97_雪山日照银盐黑白暴风雪_9x16_6s.mp4",
                BROLL_DIR / "broll_100_赛博霓虹暗巷矩阵光柱雨_9x16_6s.mp4",
            ),
            xfades=("fadeblack", "wipeleft", "zoomin", "smoothdown"),
            trans_overlays=(
                TRANS_DIR / "trans_52_高能分形闪电劈落闪白_LightningBoltFlash_9x16_60fps.mp4",
                TRANS_DIR / "trans_56_复古VHS磁带故障撕裂_VHSGlitchTear_9x16_60fps.mp4",
                TRANS_DIR / "trans_58_炽烈火环中心爆发转场_FireRingBurst_9x16_60fps.mp4",
                TRANS_DIR / "trans_02_赛博故障RGB撕裂_CyberGlitch_1080p60.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_49_悬疑心跳钟摆渐强_100bpm_18s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_111_深沉史诗预告铜管_TrailerBraamDeep.wav",
                SFX_DIR / "sfx_120_极速808低频骤降_Heavy808Drop.wav",
                SFX_DIR / "sfx_145_千军万马战鼓三连击_WarDrumTripleHit.wav",
                SFX_DIR / "sfx_125_极速甩镜鞭响转场_WhipPanWhoosh.wav",
            ),
        ),
        ShowcaseSpec(
            out_name="demo_08_治愈自然诗意慢生活样片_16x9_18s.mp4",
            size=(1920, 1080),
            total_dur=18.0,
            shot_dur=3.92,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_17_侘寂茶室竹影温暖晨光_16x9_6s.mp4",
                BROLL_DIR / "broll_18_阳光白纱客厅柔光粒子_16x9_6s.mp4",
                BROLL_DIR / "broll_47_高山茶园云雾缭绕晨风_16x9_6s.mp4",
                BROLL_DIR / "broll_110_木屋雪夜水晶球细雪纷飞_16x9_6s.mp4",
                BROLL_DIR / "broll_111_秋日红叶丁达尔微尘光柱_16x9_6s.mp4",
            ),
            xfades=("fade", "dissolve", "smoothright", "fade"),
            trans_overlays=(
                TRANS_DIR / "trans_12_梦幻彩虹棱镜眩光扫掠_PrismFlareSweep_1080p60.mp4",
                TRANS_DIR / "trans_60_电影片门微颤闪白转场_FilmGateWeaveFlash_16x9_60fps.mp4",
                TRANS_DIR / "trans_31_镜头焦外散景闪切_BokehFlash_1080p60.mp4",
                TRANS_DIR / "trans_01_胶片漏光烧灼闪白_LightLeakBurn_1080p60.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_50_温暖竖琴摇篮治愈_66bpm_20s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_50_空灵竖琴琶音转场_HarpSweep.wav",
                SFX_DIR / "sfx_130_短促切镜清脆滑风_ShortCutSwoosh.wav",
                SFX_DIR / "sfx_115_史诗弦乐齐奏渐强_EpicStringSwell.wav",
                SFX_DIR / "sfx_11_柔顺低频空气滑过_SoftAirSwoosh.wav",
            ),
        ),
        ShowcaseSpec(
            out_name="demo_09_前沿科技数据宇宙发布样片_16x9_16s.mp4",
            size=(1920, 1080),
            total_dur=16.0,
            shot_dur=3.52,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_89_全息蓝金未来数据中枢_16x9_6s.mp4",
                BROLL_DIR / "broll_63_暗青科技磨砂全息雷达_16x9_6s.mp4",
                BROLL_DIR / "broll_106_太空地球全息线框扫描_16x9_6s.mp4",
                BROLL_DIR / "broll_107_数据中枢故障扫描电弧_16x9_6s.mp4",
                BROLL_DIR / "broll_43_纯白未来实验室全息网格_16x9_6s.mp4",
            ),
            xfades=("smoothleft", "zoomin", "wiperight", "fadewhite"),
            trans_overlays=(
                TRANS_DIR / "trans_42_碎裂玻璃RGB色散爆发_ShatteredGlassRGB_16x9_60fps.mp4",
                TRANS_DIR / "trans_57_液态铬金金属水波转场_LiquidChromeRipple_16x9_60fps.mp4",
                TRANS_DIR / "trans_66_翡翠激光斜切光刃转场_EmeraldLaserSlice_16x9_60fps.mp4",
                TRANS_DIR / "trans_40_高能白光雷达横扫_RadarSweepFlash_1080p60.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_54_未来科技极速Arp脉冲_134bpm_16s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_148_全息护盾展开脉冲_HoloShieldPulse.wav",
                SFX_DIR / "sfx_150_科幻飞船低频掠过_SciFiFlybyWhoosh.wav",
                SFX_DIR / "sfx_108_激光束极速掠过_LaserZapPass.wav",
                SFX_DIR / "sfx_120_极速808低频骤降_Heavy808Drop.wav",
            ),
        ),
        ShowcaseSpec(
            out_name="demo_10_复古港风胶片质感混剪样片_9x16_15s.mp4",
            size=(1080, 1920),
            total_dur=15.0,
            shot_dur=3.32,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_86_午夜暴雨霓虹无人街角_9x16_6s.mp4",
                BROLL_DIR / "broll_60_暗夜霓虹赛博脉冲港风_9x16_6s.mp4",
                BROLL_DIR / "broll_55_古风藏书阁烛光老胶片_9x16_6s.mp4",
                BROLL_DIR / "broll_99_宫墙雪夜温暖烛火散景_9x16_6s.mp4",
                BROLL_DIR / "broll_104_樱花古道七彩轻盈光泡_9x16_6s.mp4",
            ),
            xfades=("fade", "smoothup", "dissolve", "fadewhite"),
            trans_overlays=(
                TRANS_DIR / "trans_46_竖屏胶片灼烧齿孔滚过_FilmBurnSprocket_9x16_60fps.mp4",
                TRANS_DIR / "trans_65_金色散景光斑幕帘横扫_GoldBokehCurtain_9x16_60fps.mp4",
                TRANS_DIR / "trans_56_复古VHS磁带故障撕裂_VHSGlitchTear_9x16_60fps.mp4",
                TRANS_DIR / "trans_45_竖屏鎏金粒子星尘横扫_GoldDustSweep_9x16_60fps.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_48_复古港风电音怀旧_114bpm_16s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_135_老式开关金属拨动_MetalSwitchFlip.wav",
                SFX_DIR / "sfx_125_极速甩镜鞭响转场_WhipPanWhoosh.wav",
                SFX_DIR / "sfx_130_短促切镜清脆滑风_ShortCutSwoosh.wav",
                SFX_DIR / "sfx_140_轻柔滴答菜单切换_SoftMenuTick.wav",
            ),
        ),
    ]


def verify_pack7(broll_specs: list[BrollSpec], showcase_specs: list[ShowcaseSpec]) -> None:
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
    if len(total_brolls) != 112:
        errors.append(f"Expected 112 total B-rolls, found {len(total_brolls)}")
    if len(total_demos) != 10:
        errors.append(f"Expected 10 total Showcase Demos, found {len(total_demos)}")

    if errors:
        print("\n[FAIL] Round 7 verification errors:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(
        f"\n[PASS] All 16 Pack 7 B-rolls ({len(total_brolls)} total) + 4 Master Showcase Reels "
        f"({len(total_demos)} total) verified cleanly!"
    )


def main() -> None:
    BROLL_DIR.mkdir(parents=True, exist_ok=True)
    DEMO_DIR.mkdir(parents=True, exist_ok=True)

    broll_specs = get_pack7_broll_specs()
    t0 = time.monotonic()
    print(f"=== Step 1: Rendering {len(broll_specs)} Alt-Mood B-rolls (broll_97..broll_112) ===")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futs = [pool.submit(render_pack3_clip, spec) for spec in broll_specs]
        for f in futs:
            f.result()
    print(f"Rendered {len(broll_specs)} B-rolls in {time.monotonic() - t0:.1f}s.\n")

    showcase_specs = get_pack7_showcase_specs()
    t1 = time.monotonic()
    print(f"=== Step 2: Rendering {len(showcase_specs)} Master Showcase Reels (demo_07..demo_10) ===")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(render_showcase_reel, spec) for spec in showcase_specs]
        for f in futs:
            f.result()
    print(f"Rendered {len(showcase_specs)} Showcase Reels in {time.monotonic() - t1:.1f}s.\n")

    print("=== Step 3: Running ffprobe + volumedetect verification ===")
    verify_pack7(broll_specs, showcase_specs)


if __name__ == "__main__":
    main()
