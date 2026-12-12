#!/usr/bin/env python3
"""Round 8 — 16 Cinematic Split-Screen / 2.35:1 Anamorphic Letterbox / Parallax Atmospheric B-Rolls
(broll_113..broll_128 -> 128 total) + 4 Master Showcase Reels (demo_11..demo_14 -> 14 total).
Strictly zero people, zero faces, zero vocals/speech.
Does NOT touch earlier scripts or broll_01..broll_112 / demo_01..demo_10.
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
    DURATION,
    FFMPEG,
    FPS,
    IMG_NATURE,
    LUT_DIR,
    BrollSpec,
    _even,
    check_audio_non_silent,
    probe_video,
)
from build_v5_brolls_pack3 import _pack3_motion_expr, render_pack3_clip
from build_v8_brolls_scifi_and_demos import (
    BGM_DIR,
    DEMO_DIR,
    SFX_DIR,
    TRANS_DIR,
    ShowcaseSpec,
    render_showcase_reel,
)


@dataclass(frozen=True)
class SplitBrollSpec:
    out_name: str
    img_a: Path
    lut_a: Path
    motion_a: str
    img_b: Path
    lut_b: Path
    motion_b: str
    vfx_path: Path
    amb_path: Path
    size: tuple[int, int]
    orientation: str  # "vertical_stack" (top/bottom for 9:16) or "horizontal_stack" (left/right for 16:9)
    vfx_opacity: float = 0.50
    dur: float = DURATION


def _esc_lut(p: Path) -> str:
    return str(p).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def render_split_broll(spec: SplitBrollSpec) -> Path:
    """Render a sleek 2-panel split-screen dynamic comparison B-roll with opposing Ken Burns moves,
    independent 3D LUTs, hairline luminous divider, Screen VFX, and stereo 48kHz ambience."""
    for label, p in (
        ("img_a", spec.img_a),
        ("lut_a", spec.lut_a),
        ("img_b", spec.img_b),
        ("lut_b", spec.lut_b),
        ("vfx", spec.vfx_path),
        ("audio", spec.amb_path),
    ):
        if not p.exists():
            raise FileNotFoundError(f"Missing {label} input for {spec.out_name}: {p}")

    w, h = spec.size
    frames = int(round(spec.dur * FPS))
    bar = 4  # crisp 4px hairline divider

    if spec.orientation == "vertical_stack":
        pw, ph = w, (h - bar) // 2
        div_w, div_h = w, bar
        stack_op = "vstack=inputs=3"
    else:
        pw, ph = (w - bar) // 2, h
        div_w, div_h = bar, h
        stack_op = "hstack=inputs=3"

    sw, sh = _even(pw * 1.16), _even(ph * 1.16)
    za, xa, ya = _pack3_motion_expr(spec.motion_a, frames)
    zb, xb, yb = _pack3_motion_expr(spec.motion_b, frames)

    out_path = BROLL_DIR / spec.out_name
    tmp_path = BROLL_DIR / f".tmp_{spec.out_name}"

    fc = (
        f"[0:v]format=rgb24,scale={sw}:{sh}:force_original_aspect_ratio=increase,"
        f"crop={sw}:{sh}:(iw-{sw})/2:(ih-{sh})/2,setsar=1,"
        f"zoompan=z='{za}':x='{xa}':y='{ya}':d={frames}:s={pw}x{ph}:fps={FPS},"
        f"format=rgb24,lut3d='{_esc_lut(spec.lut_a)}',format=gbrp[pa];"
        f"[1:v]format=rgb24,scale={sw}:{sh}:force_original_aspect_ratio=increase,"
        f"crop={sw}:{sh}:(iw-{sw})/2:(ih-{sh})/2,setsar=1,"
        f"zoompan=z='{zb}':x='{xb}':y='{yb}':d={frames}:s={pw}x{ph}:fps={FPS},"
        f"format=rgb24,lut3d='{_esc_lut(spec.lut_b)}',format=gbrp[pb];"
        f"color=c=0xE8DCC8:s={div_w}x{div_h}:r={FPS}:d={spec.dur},format=gbrp[div];"
        f"[pa][div][pb]{stack_op},setsar=1,format=gbrp[base];"
        f"[2:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},setsar=1,trim=duration={spec.dur},setpts=PTS-STARTPTS,format=gbrp[fx];"
        f"[base][fx]blend=all_mode=screen:all_opacity={spec.vfx_opacity:.2f},"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={spec.dur - 0.55:.2f}:d=0.55,"
        f"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vout];"
        f"[3:a]aformat=sample_rates=48000:channel_layouts=stereo,"
        f"atrim=0:{spec.dur},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.50,afade=t=out:st={spec.dur - 0.70:.2f}:d=0.70,"
        f"volume=0.92[aout]"
    )

    cmd = [
        FFMPEG,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(spec.img_a),
        "-i",
        str(spec.img_b),
        "-stream_loop",
        "-1",
        "-i",
        str(spec.vfx_path),
        "-stream_loop",
        "-1",
        "-i",
        str(spec.amb_path),
        "-filter_complex",
        fc,
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        "-t",
        f"{spec.dur:.2f}",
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
        raise RuntimeError(f"FFmpeg split render failed on {spec.out_name}:\n{res.stderr}")
    tmp_path.replace(out_path)
    print(f"[SPLIT OK] {out_path.name} ({out_path.stat().st_size // 1024} KB, {time.monotonic() - t0:.1f}s)")
    return out_path


def render_letterbox_broll(spec: BrollSpec) -> Path:
    """Render a true 2.35:1 anamorphic letterbox epic establishing B-roll inside 1920x1080
    (active scope window 1920x816 + matte cinema bars 132px top/bottom + subtle inner hairline)."""
    for label, p in (
        ("image", spec.img_path),
        ("lut", spec.lut_path),
        ("vfx", spec.vfx_path),
        ("audio", spec.amb_path),
    ):
        if not p.exists():
            raise FileNotFoundError(f"Missing {label} input for {spec.out_name}: {p}")

    w, h = spec.size
    bar_h = 132  # 1080 - 2*132 = 816 -> 1920/816 = 2.353:1 cinema scope!
    scale_w, scale_h = _even(w * 1.16), _even(h * 1.16)
    frames = int(round(spec.dur * FPS))
    z_expr, x_expr, y_expr = _pack3_motion_expr(spec.motion, frames)

    out_path = BROLL_DIR / spec.out_name
    tmp_path = BROLL_DIR / f".tmp_{spec.out_name}"

    fc = (
        f"[0:v]format=rgb24,scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
        f"crop={scale_w}:{scale_h}:(iw-{scale_w})/2:(ih-{scale_h})/2,setsar=1,"
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s={w}x{h}:fps={FPS},"
        f"format=rgb24,lut3d='{_esc_lut(spec.lut_path)}',format=gbrp[base];"
        f"[1:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},setsar=1,trim=duration={spec.dur},setpts=PTS-STARTPTS,format=gbrp[fx];"
        f"[base][fx]blend=all_mode=screen:all_opacity={spec.vfx_opacity:.2f},"
        f"drawbox=x=0:y=0:w={w}:h={bar_h}:color=black:t=fill,"
        f"drawbox=x=0:y={h - bar_h}:w={w}:h={bar_h}:color=black:t=fill,"
        f"drawbox=x=0:y={bar_h}:w={w}:h=1:color=0xC8B896@0.38:t=fill,"
        f"drawbox=x=0:y={h - bar_h - 1}:w={w}:h=1:color=0xC8B896@0.38:t=fill,"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={spec.dur - 0.55:.2f}:d=0.55,"
        f"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vout];"
        f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo,"
        f"atrim=0:{spec.dur},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.50,afade=t=out:st={spec.dur - 0.70:.2f}:d=0.70,"
        f"volume=0.92[aout]"
    )

    cmd = [
        FFMPEG,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(spec.img_path),
        "-stream_loop",
        "-1",
        "-i",
        str(spec.vfx_path),
        "-stream_loop",
        "-1",
        "-i",
        str(spec.amb_path),
        "-filter_complex",
        fc,
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        "-t",
        f"{spec.dur:.2f}",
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
        raise RuntimeError(f"FFmpeg letterbox render failed on {spec.out_name}:\n{res.stderr}")
    tmp_path.replace(out_path)
    print(f"[SCOPE OK] {out_path.name} ({out_path.stat().st_size // 1024} KB, {time.monotonic() - t0:.1f}s)")
    return out_path


def get_split_specs() -> list[SplitBrollSpec]:
    return [
        SplitBrollSpec(
            out_name="broll_113_双屏对比昼夜山河日照极光_9x16_6s.mp4",
            img_a=IMG_NATURE / "nat_01_日照金山云海翻涌_9x16.png",
            lut_a=LUT_DIR / "lut_40_大漠鎏金高反差_DesertMoltenGoldContrast.cube",
            motion_a="zoom_in",
            img_b=IMG_NATURE / "nat_06_极光雪原银河夜空_9x16.png",
            lut_b=LUT_DIR / "lut_38_哥特暗黑冷青低光_GothicDarkColdCyan.cube",
            motion_b="zoom_out",
            vfx_path=ANIM_DIR / "anim_81_极光波纹动态光幕叠加_AuroraWaveCurtain_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_52_高山松林阵风松涛_10s.wav",
            size=(1080, 1920),
            orientation="vertical_stack",
            vfx_opacity=0.38,
        ),
        SplitBrollSpec(
            out_name="broll_114_双屏对比暖春樱花冬雪红墙_9x16_6s.mp4",
            img_a=IMG_NATURE / "nat_66_樱花飘落古石桥溪流_9x16.png",
            lut_a=LUT_DIR / "lut_37_暖阳蜂蜜奶油人像_WarmHoneyCreamSkin.cube",
            motion_a="pan_right",
            img_b=IMG_NATURE / "nat_73_朱红宫墙飞雪傲梅古韵_9x16.png",
            lut_b=LUT_DIR / "lut_33_仙侠云海柔光青白_XianxiaEtherealCyanWhite.cube",
            motion_b="pan_left",
            vfx_path=ANIM_DIR / "anim_73_红梅花瓣飘雪混合叠加_PlumSnowMix_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_53_古镇深夜细雨滴落石板_10s.wav",
            size=(1080, 1920),
            orientation="vertical_stack",
            vfx_opacity=0.68,
        ),
        SplitBrollSpec(
            out_name="broll_115_双屏对比自然林海赛博都市_16x9_6s.mp4",
            img_a=IMG_NATURE / "nat_42_苍翠高山茶园云雾梯垄_16x9.png",
            lut_a=LUT_DIR / "lut_41_北欧森系墨绿深沉_NordicDeepForestGreen.cube",
            motion_a="diag_ne",
            img_b=IMG_NATURE / "nat_85_全息蓝金未来数据中枢_16x9.png",
            lut_b=LUT_DIR / "lut_34_赛博霓虹粉青高饱和_CyberNeonPinkCyan.cube",
            motion_b="diag_sw",
            vfx_path=ANIM_DIR / "anim_87_全息雷达网格扫描波_HoloRadarGridWave_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_55_机房数据中心极简电子嗡鸣_10s.wav",
            size=(1920, 1080),
            orientation="horizontal_stack",
            vfx_opacity=0.42,
        ),
        SplitBrollSpec(
            out_name="broll_116_双屏对比江南烟雨大漠星河_16x9_6s.mp4",
            img_a=IMG_NATURE / "nat_71_桂林喀斯特山水晨雾倒影_16x9.png",
            lut_a=LUT_DIR / "lut_32_古风工笔画低饱和青绿_GuofengGongbiJade.cube",
            motion_a="pan_right",
            img_b=IMG_NATURE / "nat_29_星空沙漠银河拱桥夜空_16x9.png",
            lut_b=LUT_DIR / "lut_40_大漠鎏金高反差_DesertMoltenGoldContrast.cube",
            motion_b="pan_left",
            vfx_path=ANIM_DIR / "anim_76_银河星云光带流动叠加_MilkyWayFlow_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_54_沙漠夜风沙砾低吟_10s.wav",
            size=(1920, 1080),
            orientation="horizontal_stack",
            vfx_opacity=0.45,
        ),
    ]


def get_letterbox_specs() -> list[BrollSpec]:
    return [
        BrollSpec(
            out_name="broll_117_宽银幕235仙侠敦煌圣光史诗_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_77_敦煌大漠石窟光束奇观_16x9.png",
            lut_path=LUT_DIR / "lut_40_大漠鎏金高反差_DesertMoltenGoldContrast.cube",
            vfx_path=ANIM_DIR / "anim_80_电影胶片漏光暖橙渐变_WarmOrangeLightLeak_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_54_沙漠夜风沙砾低吟_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.48,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_118_宽银幕235好莱坞雷暴怒海_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_69_雷暴乌云闪电怒海宽幅_16x9.png",
            lut_path=LUT_DIR / "lut_31_青橙好莱坞重度电影_HollywoodHeavyTealOrange.cube",
            vfx_path=ANIM_DIR / "anim_82_闪电高压电流边缘画框_LightningEdgeFrame_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_34_暴风骤雨怒海远雷_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.62,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_119_宽银幕235极光银河星云宇宙_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_84_太空空间站舷窗蔚蓝地球_16x9.png",
            lut_path=LUT_DIR / "lut_45_梦幻柔焦浪漫紫金_DreamyRomanticVioletGold.cube",
            vfx_path=ANIM_DIR / "anim_76_银河星云光带流动叠加_MilkyWayFlow_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_46_太空飞船舰桥微弱雷达脉冲_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.52,
            motion="breath_orbit",
        ),
        BrollSpec(
            out_name="broll_120_宽银幕235皇宫鎏金烛海史诗_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_79_皇宫鎏金长廊摇曳烛海_16x9.png",
            lut_path=LUT_DIR / "lut_42_秋日红枫暖琥珀_AutumnCrimsonAmber.cube",
            vfx_path=ANIM_DIR / "anim_86_暖金烛光萤火飘浮叠加_WarmCandleFireflies_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_60_雪夜炉火微弱噼啪暖意_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.62,
            motion="zoom_out",
        ),
    ]


def get_atmospheric_specs() -> list[BrollSpec]:
    return [
        # --- 6 Vertical 9:16 (1080x1920) ---
        BrollSpec(
            out_name="broll_121_古风香炉青烟禅意竹刹_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_78_翠竹林海雾霭石阶古刹_9x16.png",
            lut_path=LUT_DIR / "lut_32_古风工笔画低饱和青绿_GuofengGongbiJade.cube",
            vfx_path=ANIM_DIR / "anim_75_古风金色香炉袅袅青烟_GoldenIncenseSmoke_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_44_古刹清晨木鱼远钟微风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.65,
            motion="tilt_up",
        ),
        BrollSpec(
            out_name="broll_122_仙侠云海魔法粒子螺旋升腾_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_72_仙侠云海浮峰飞瀑亭台_9x16.png",
            lut_path=LUT_DIR / "lut_33_仙侠云海柔光青白_XianxiaEtherealCyanWhite.cube",
            vfx_path=ANIM_DIR / "anim_77_金色魔法粒子螺旋升腾_GoldMagicSpiral_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_52_高山松林阵风松涛_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.68,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_123_赛博霓虹粉青斜雨轻轨_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_80_赛博雨夜高架轻轨霓虹_9x16.png",
            lut_path=LUT_DIR / "lut_34_赛博霓虹粉青高饱和_CyberNeonPinkCyan.cube",
            vfx_path=ANIM_DIR / "anim_74_赛博霓虹雨滴斜落叠加_CyberNeonRain_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_56_霓虹雨夜远处车流模糊白噪_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.72,
            motion="diag_ne",
        ),
        BrollSpec(
            out_name="broll_124_奢华商务黑金落地窗星芒_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_81_摩天顶层总裁落地窗空景_9x16.png",
            lut_path=LUT_DIR / "lut_35_高级灰黑金商务_ExecutiveGreyBlackGold.cube",
            vfx_path=ANIM_DIR / "anim_62_璀璨钻石星芒闪烁叠加_DiamondStarGlints_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_55_机房数据中心极简电子嗡鸣_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.62,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_125_日系淡蓝水晶展台柔光慢镜_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_90_水晶棱镜彩虹折射展台_9x16.png",
            lut_path=LUT_DIR / "lut_36_日系清透淡蓝胶片_JapaneseAiryLightBlue.cube",
            vfx_path=ANIM_DIR / "anim_84_抽象水墨云雾飘散叠加_AbstractInkMist_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_51_晨雾湖面轻柔微波水拍岸_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.45,
            motion="breath_orbit",
        ),
        BrollSpec(
            out_name="broll_126_复古CRT胶片暗黑哥特古堡_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_87_雾夜中世纪哥特古堡铁门_9x16.png",
            lut_path=LUT_DIR / "lut_39_复古VHS磁带褪色偏绿_RetroVHSFadedGreen.cube",
            vfx_path=ANIM_DIR / "anim_88_复古CRT噪点胶片边框_RetroCRTFilmFrame_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_57_老图书馆纸页微响安静底噪_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.58,
            motion="zoom_out",
        ),
        # --- 2 Widescreen 16:9 (1920x1080) ---
        BrollSpec(
            out_name="broll_127_深海水下通透上升气泡奇观_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_60_深海蓝金光线水下抽象光幕_16x9.png",
            lut_path=LUT_DIR / "lut_43_水下蓝绿通透校正_UnderwaterAquaClarity.cube",
            vfx_path=ANIM_DIR / "anim_79_水下上升气泡群光斑_UnderwaterBubbles_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_59_溶洞地下暗河流水回声_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.66,
            motion="tilt_up",
        ),
        BrollSpec(
            out_name="broll_128_高级杂志黑白水墨山河钻石光_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_71_桂林喀斯特山水晨雾倒影_16x9.png",
            lut_path=LUT_DIR / "lut_44_极简高对比杂志黑白_EditorialMagazineBW.cube",
            vfx_path=ANIM_DIR / "anim_83_横屏璀璨钻石星芒闪烁_DiamondGlintsWide_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_51_晨雾湖面轻柔微波水拍岸_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.58,
            motion="pan_left",
        ),
    ]


def get_pack8_showcase_specs() -> list[ShowcaseSpec]:
    """4 new Master Showcase Reels (demo_11..demo_14), strictly zero people/vocals."""
    return [
        ShowcaseSpec(
            out_name="demo_11_国风古韵水墨建筑混剪样片_16x9_18s.mp4",
            size=(1920, 1080),
            total_dur=18.0,
            shot_dur=3.92,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_75_桂林喀斯特山水晨雾倒影_16x9_6s.mp4",
                BROLL_DIR / "broll_80_荷塘月色古典水榭萤火_16x9_6s.mp4",
                BROLL_DIR / "broll_120_宽银幕235皇宫鎏金烛海史诗_16x9_6s.mp4",
                BROLL_DIR / "broll_117_宽银幕235仙侠敦煌圣光史诗_16x9_6s.mp4",
                BROLL_DIR / "broll_128_高级杂志黑白水墨山河钻石光_16x9_6s.mp4",
            ),
            xfades=("fade", "dissolve", "smoothleft", "fadewhite"),
            trans_overlays=(
                TRANS_DIR / "trans_77_火焰旋涡吞噬转场_FlameVortexEngulf_16x9_60fps.mp4",
                TRANS_DIR / "trans_82_星尘银河斜向横扫_StardustGalaxySweep_16x9_60fps.mp4",
                TRANS_DIR / "trans_60_电影片门微颤闪白转场_FilmGateWeaveFlash_16x9_60fps.mp4",
                TRANS_DIR / "trans_01_胶片漏光烧灼闪白_LightLeakBurn_1080p60.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_57_国潮古筝电子鼓点_126bpm_16s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_175_清脆竹板节奏单敲_BambooClapperHit.wav",
                SFX_DIR / "sfx_180_清亮单滴水珠入潭_SinglePondDrop.wav",
                SFX_DIR / "sfx_151_电影预告超低频撞击_TrailerSubImpact.wav",
                SFX_DIR / "sfx_165_极速倒放回拉风声_ReversePullWhoosh.wav",
            ),
        ),
        ShowcaseSpec(
            out_name="demo_12_极简高端品牌视觉TVC空镜样片_9x16_15s.mp4",
            size=(1080, 1920),
            total_dur=15.0,
            shot_dur=3.32,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_124_奢华商务黑金落地窗星芒_9x16_6s.mp4",
                BROLL_DIR / "broll_125_日系淡蓝水晶展台柔光慢镜_9x16_6s.mp4",
                BROLL_DIR / "broll_95_白玉大理石树影光斑展台_9x16_6s.mp4",
                BROLL_DIR / "broll_57_奶油石膏极简弧墙柔光_9x16_6s.mp4",
                BROLL_DIR / "broll_33_流金丝绸微距粒子奢华_9x16_6s.mp4",
            ),
            xfades=("smoothleft", "fade", "dissolve", "smoothup"),
            trans_overlays=(
                TRANS_DIR / "trans_80_棱镜万花筒旋转闪切_PrismKaleidoFlash_9x16_60fps.mp4",
                TRANS_DIR / "trans_86_光晕色散推进闪白_ChromaticHaloPush_9x16_60fps.mp4",
                TRANS_DIR / "trans_79_老电影胶片过曝融白_VintageFilmMeltWhite_9x16_60fps.mp4",
                TRANS_DIR / "trans_65_金色散景光斑幕帘横扫_GoldBokehCurtain_9x16_60fps.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_58_极简轻奢钢琴大提琴_84bpm_18s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_170_冰晶碰撞清脆叮当_IceCrystalClink.wav",
                SFX_DIR / "sfx_188_解锁成功明快三连_UIUnlockBright.wav",
                SFX_DIR / "sfx_190_柔和任务完成余韵_UICompleteGlow.wav",
                SFX_DIR / "sfx_165_极速倒放回拉风声_ReversePullWhoosh.wav",
            ),
        ),
        ShowcaseSpec(
            out_name="demo_13_奇幻星河极光史诗预告样片_16x9_18s.mp4",
            size=(1920, 1080),
            total_dur=18.0,
            shot_dur=3.92,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_119_宽银幕235极光银河星云宇宙_16x9_6s.mp4",
                BROLL_DIR / "broll_106_太空地球全息线框扫描_16x9_6s.mp4",
                BROLL_DIR / "broll_116_双屏对比江南烟雨大漠星河_16x9_6s.mp4",
                BROLL_DIR / "broll_61_星空沙漠银河拱桥苍凉_16x9_6s.mp4",
                BROLL_DIR / "broll_52_云海日落金色天际极光_16x9_6s.mp4",
            ),
            xfades=("zoomin", "smoothright", "fade", "dissolve"),
            trans_overlays=(
                TRANS_DIR / "trans_82_星尘银河斜向横扫_StardustGalaxySweep_16x9_60fps.mp4",
                TRANS_DIR / "trans_81_脉冲波纹镜头冲击_PulseRippleImpact_16x9_60fps.mp4",
                TRANS_DIR / "trans_76_全息数据流横向扫描_HoloDataStreamScan_16x9_60fps.mp4",
                TRANS_DIR / "trans_40_高能白光雷达横扫_RadarSweepFlash_1080p60.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_66_星空冥想氛围合成水晶钵_64bpm_20s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_151_电影预告超低频撞击_TrailerSubImpact.wav",
                SFX_DIR / "sfx_155_重低音地震碎裂冲击_SeismicCrackHit.wav",
                SFX_DIR / "sfx_160_赛博电弧电流断讯_CyberArcGlitch.wav",
                SFX_DIR / "sfx_185_闪电劈裂空气震荡_LightningStrikeZap.wav",
            ),
        ),
        ShowcaseSpec(
            out_name="demo_14_都市霓虹雨夜氛围短剧片头样片_9x16_16s.mp4",
            size=(1080, 1920),
            total_dur=16.0,
            shot_dur=3.52,
            xfade_dur=0.40,
            shots=(
                BROLL_DIR / "broll_123_赛博霓虹粉青斜雨轻轨_9x16_6s.mp4",
                BROLL_DIR / "broll_86_午夜暴雨霓虹无人街角_9x16_6s.mp4",
                BROLL_DIR / "broll_100_赛博霓虹暗巷矩阵光柱雨_9x16_6s.mp4",
                BROLL_DIR / "broll_126_复古CRT胶片暗黑哥特古堡_9x16_6s.mp4",
                BROLL_DIR / "broll_113_双屏对比昼夜山河日照极光_9x16_6s.mp4",
            ),
            xfades=("wipeleft", "fadeblack", "zoomin", "smoothdown"),
            trans_overlays=(
                TRANS_DIR / "trans_75_霓虹玻璃碎裂光闪_NeonGlassShatter_9x16_60fps.mp4",
                TRANS_DIR / "trans_85_闪电劈裂双半开合_LightningSplitHalves_9x16_60fps.mp4",
                TRANS_DIR / "trans_56_复古VHS磁带故障撕裂_VHSGlitchTear_9x16_60fps.mp4",
                TRANS_DIR / "trans_02_赛博故障RGB撕裂_CyberGlitch_1080p60.mp4",
            ),
            bgm_path=BGM_DIR / "bgm_59_未来赛博工业电子脉冲_130bpm_16s.wav",
            sfx_cuts=(
                SFX_DIR / "sfx_160_赛博电弧电流断讯_CyberArcGlitch.wav",
                SFX_DIR / "sfx_185_闪电劈裂空气震荡_LightningStrikeZap.wav",
                SFX_DIR / "sfx_155_重低音地震碎裂冲击_SeismicCrackHit.wav",
                SFX_DIR / "sfx_151_电影预告超低频撞击_TrailerSubImpact.wav",
            ),
        ),
    ]


def verify_pack8(
    expected_brolls: list[tuple[str, tuple[int, int]]],
    showcase_specs: list[ShowcaseSpec],
) -> None:
    errors: list[str] = []

    for out_name, exp_size in expected_brolls:
        p = BROLL_DIR / out_name
        if not p.exists() or p.stat().st_size < 100_000:
            errors.append(f"Missing/small B-roll: {out_name}")
            continue
        info = probe_video(p)
        vs = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
        aus = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
        if not vs or not aus:
            errors.append(f"Missing stream(s): {out_name}")
            continue
        v, a = vs[0], aus[0]
        if (v.get("width"), v.get("height")) != exp_size:
            errors.append(f"Wrong size {out_name}: {v.get('width')}x{v.get('height')} != {exp_size}")
        if v.get("codec_name") != "h264" or v.get("pix_fmt") != "yuv420p" or v.get("profile") != "High":
            errors.append(f"Bad video spec {out_name}: {v.get('codec_name')} {v.get('pix_fmt')} {v.get('profile')}")
        if v.get("r_frame_rate") != f"{FPS}/1":
            errors.append(f"Wrong FPS {out_name}: {v.get('r_frame_rate')}")
        if a.get("codec_name") != "aac" or int(a.get("sample_rate", 0)) != 48000 or int(a.get("channels", 0)) != 2:
            errors.append(f"Bad audio spec {out_name}: {a.get('codec_name')} {a.get('channels')}ch {a.get('sample_rate')}Hz")
        dur = float(info.get("format", {}).get("duration", 0.0))
        if not (5.85 <= dur <= 6.15):
            errors.append(f"Unexpected duration {out_name}: {dur:.3f}s")
        mean_db = check_audio_non_silent(p)
        if mean_db < -60.0:
            errors.append(f"Silent audio {out_name}: {mean_db} dB")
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
    if len(total_brolls) != 128:
        errors.append(f"Expected 128 total B-rolls, found {len(total_brolls)}")
    if len(total_demos) != 14:
        errors.append(f"Expected 14 total Showcase Demos, found {len(total_demos)}")

    if errors:
        print("\n[FAIL] Round 8 verification errors:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(
        f"\n[PASS] All 16 Pack 8 B-rolls ({len(total_brolls)} total) + 4 Master Showcase Reels "
        f"({len(total_demos)} total) verified cleanly!"
    )


def main() -> None:
    BROLL_DIR.mkdir(parents=True, exist_ok=True)
    DEMO_DIR.mkdir(parents=True, exist_ok=True)

    splits = get_split_specs()
    scopes = get_letterbox_specs()
    atmos = get_atmospheric_specs()

    t0 = time.monotonic()
    print("=== Step 1: Rendering 16 Round 8 B-rolls (4 Split-Screen + 4 2.35:1 Scope + 8 Parallax Atmospheric) ===")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futs = [pool.submit(render_split_broll, s) for s in splits]
        futs += [pool.submit(render_letterbox_broll, s) for s in scopes]
        futs += [pool.submit(render_pack3_clip, s) for s in atmos]
        for f in futs:
            f.result()
    print(f"Rendered 16 B-rolls in {time.monotonic() - t0:.1f}s.\n")

    showcases = get_pack8_showcase_specs()
    t1 = time.monotonic()
    print("=== Step 2: Rendering 4 Master Showcase Reels (demo_11..demo_14) ===")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(render_showcase_reel, s) for s in showcases]
        for f in futs:
            f.result()
    print(f"Rendered 4 Showcase Reels in {time.monotonic() - t1:.1f}s.\n")

    print("=== Step 3: Running ffprobe + volumedetect verification ===")
    expected_brolls = (
        [(s.out_name, s.size) for s in splits]
        + [(s.out_name, s.size) for s in scopes]
        + [(s.out_name, s.size) for s in atmos]
    )
    verify_pack8(expected_brolls, showcases)


if __name__ == "__main__":
    main()
