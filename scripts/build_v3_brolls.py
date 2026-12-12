#!/usr/bin/env python3
"""Render 20 universal 1080p 30fps 6s dynamic nature B-roll MP4s (broll_01..broll_20)
with Ken Burns motion, 3D LUT color grading, 60fps->30fps weather/light VFX Screen blend,
and stereo 48kHz natural ambience audio (strictly zero people, zero vocals/speech).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
IMG_NATURE = ROOT / "01_images_图片素材" / "nature_scenery_自然风光与通用空镜"
IMG_SCENES = ROOT / "01_images_图片素材" / "scenes_AI场景底图"
AMB_DIR = ROOT / "02_audio_音频素材" / "ambience_自然环境底噪"
ANIM_DIR = ROOT / "04_animations_动画特效"
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"
BROLL_DIR = ROOT / "08_broll_videos_动态自然空镜视频"

FFMPEG = "/opt/homebrew/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"

FPS = 30
DURATION = 6.0


@dataclass(frozen=True)
class BrollSpec:
    out_name: str
    img_path: Path
    lut_path: Path
    vfx_path: Path
    amb_path: Path
    size: tuple[int, int]
    vfx_opacity: float = 0.65
    motion: str = "zoom_in"
    crop_y_frac: float = 0.50
    dur: float = DURATION


def _even(n: float) -> int:
    val = int(round(n))
    return val if val % 2 == 0 else val + 1


def _motion_expr(motion: str, frames: int) -> tuple[str, str, str]:
    """Return (z_expr, x_expr, y_expr) for smooth Ken Burns camera movement."""
    if motion == "zoom_out":
        return (
            "if(eq(on,1),1.14,max(zoom-0.00078,1.0))",
            "iw/2-(iw/zoom/2)",
            "ih/2-(ih/zoom/2)",
        )
    if motion == "pan_right":
        return (
            "if(eq(on,1),1.06,min(zoom+0.00045,1.14))",
            f"(iw-iw/zoom)*(0.25+0.50*on/{frames})",
            "ih/2-(ih/zoom/2)",
        )
    if motion == "pan_left":
        return (
            "if(eq(on,1),1.06,min(zoom+0.00045,1.14))",
            f"(iw-iw/zoom)*(0.75-0.50*on/{frames})",
            "ih/2-(ih/zoom/2)",
        )
    if motion == "tilt_up":
        return (
            "if(eq(on,1),1.06,min(zoom+0.00045,1.14))",
            "iw/2-(iw/zoom/2)",
            f"(ih-ih/zoom)*(0.75-0.50*on/{frames})",
        )
    # Default: smooth centered push-in (proven recipe from build_v2_broll_and_manifest.py)
    return (
        "min(zoom+0.0008,1.14)",
        "iw/2-(iw/zoom/2)",
        "ih/2-(ih/zoom/2)",
    )


def render_broll_clip(spec: BrollSpec) -> Path:
    """Render one 6s 1080p 30fps B-roll MP4 with LUT, Screen-blended VFX, and stereo ambience."""
    for label, p in (
        ("image", spec.img_path),
        ("lut", spec.lut_path),
        ("vfx", spec.vfx_path),
        ("audio", spec.amb_path),
    ):
        if not p.exists():
            raise FileNotFoundError(f"Missing {label} input for {spec.out_name}: {p}")

    w, h = spec.size
    scale_w, scale_h = _even(w * 1.16), _even(h * 1.16)
    frames = int(round(spec.dur * FPS))
    lut_esc = str(spec.lut_path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    z_expr, x_expr, y_expr = _motion_expr(spec.motion, frames)

    out_path = BROLL_DIR / spec.out_name
    tmp_path = BROLL_DIR / f".tmp_{spec.out_name}"

    # Base image: preserve aspect ratio with cover-scale + clean crop (critical for 9:16 -> 16:9),
    # apply smooth zoompan, then apply 3D LUT in rgb24 and convert to gbrp for exact Screen blend.
    fc = (
        f"[0:v]scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
        f"crop={scale_w}:{scale_h}:(iw-{scale_w})/2:(ih-{scale_h})*{spec.crop_y_frac:.2f},"
        f"setsar=1,"
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s={w}x{h}:fps={FPS},"
        f"format=rgb24,lut3d='{lut_esc}',format=gbrp[base];"
        f"[1:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},setsar=1,trim=duration={spec.dur},setpts=PTS-STARTPTS,format=gbrp[fx];"
        f"[base][fx]blend=all_mode=screen:all_opacity={spec.vfx_opacity:.2f},"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={spec.dur - 0.55:.2f}:d=0.55,"
        f"format=yuv420p[vout];"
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
        raise RuntimeError(f"FFmpeg failed on {spec.out_name}:\n{res.stderr}")

    tmp_path.replace(out_path)
    elapsed = time.monotonic() - t0
    kb = out_path.stat().st_size // 1024
    print(f"[OK] {out_path.name} ({kb} KB, {elapsed:.1f}s) <- {spec.img_path.name}")
    return out_path


def get_specs() -> list[BrollSpec]:
    nat_13 = IMG_NATURE / "nat_13_雨夜车窗霓虹散景微距_9x16.png"
    rain_img = nat_13 if nat_13.exists() else IMG_SCENES / "scene_03_赛博霓虹雨夜暗巷_9x16.png"

    nat_11 = IMG_NATURE / "nat_11_雷暴乌云闪电旷野天际_9x16.png"
    if nat_11.exists():
        storm_img = nat_11
        # Frame towering supercell + full branching lightning strike + dark horizon band
        storm_crop_y = 0.68
    else:
        storm_img = IMG_NATURE / "nat_09_高原镜面盐湖晚霞倒影_16x9.png"
        storm_crop_y = 0.50

    return [
        # --- 8 Vertical 9:16 (1080x1920) 6s Clips ---
        BrollSpec(
            out_name="broll_01_日照金山云海流光空镜_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_01_日照金山云海翻涌_9x16.png",
            lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            vfx_path=ANIM_DIR / "anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.52,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_02_迷雾森林丁达尔晨光鸟鸣_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_02_迷雾森林丁达尔晨光_9x16.png",
            lut_path=LUT_DIR / "lut_06_森系雨林苍翠胶片_MoodyEmeraldForest.cube",
            vfx_path=ANIM_DIR / "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.55,
            motion="tilt_up",
        ),
        BrollSpec(
            out_name="broll_03_蔚蓝海岸悬崖白浪海风_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_03_蔚蓝海岸悬崖白浪俯拍_9x16.png",
            lut_path=LUT_DIR / "lut_08_纪录片清澈蓝天高透_CrispNatureDaylight.cube",
            vfx_path=ANIM_DIR / "anim_13_宽银幕蓝金变形镜头光晕_AnamorphicLensFlare_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_03_海岸浪花拍岸循环_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.46,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_04_深山飞瀑碧潭流雾溪声_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_04_深山飞瀑碧潭青苔_9x16.png",
            lut_path=LUT_DIR / "lut_06_森系雨林苍翠胶片_MoodyEmeraldForest.cube",
            vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_07_山涧溪流潺潺流水_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.55,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_05_大漠孤烟金色沙丘流火_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_05_大漠孤烟金色沙丘落日_9x16.png",
            lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            vfx_path=ANIM_DIR / "anim_12_战场篝火火星余烬飞舞_FireSparksEmbers_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.62,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_06_极光雪原银河漫天飘雪_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_06_极光雪原银河夜空_9x16.png",
            lut_path=LUT_DIR / "lut_10_雪山冰川清冷极境_NordicGlacierClean.cube",
            vfx_path=ANIM_DIR / "anim_08_唯美漫天飘雪景深雪花_SnowfallBokeh_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.78,
            motion="tilt_up",
        ),
        BrollSpec(
            out_name="broll_07_樱花古道花瓣纷飞春光_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_10_樱花纷飞古道春光空镜_9x16.png",
            lut_path=LUT_DIR / "lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube",
            vfx_path=ANIM_DIR / "anim_09_古风粉色樱花花瓣飘落_FallingPetals_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.85,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_08_暗夜暴雨霓虹细雨淅沥_9x16_6s.mp4",
            img_path=rain_img,
            lut_path=LUT_DIR / "lut_07_赛博夜景霓虹增强_CyberNeonNight.cube",
            vfx_path=ANIM_DIR / "anim_07_真实斜风细雨雨丝叠加层_RainStreaks_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_02_温柔细雨淅沥环境音_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.78,
            motion="zoom_out",
        ),
        # --- 4 Widescreen 16:9 (1920x1080) 6s Clips ---
        BrollSpec(
            out_name="broll_09_江南烟雨石桥流云细雨_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_07_江南烟雨石桥水巷空镜_16x9.png",
            lut_path=LUT_DIR / "lut_02_古风仙侠温润胶片_GuofengWarmJade.cube",
            vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_02_温柔细雨淅沥环境音_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.55,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_10_秋日红叶山谷晨光溪流_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_08_秋日层林尽染红叶山谷_16x9.png",
            lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            vfx_path=ANIM_DIR / "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_07_山涧溪流潺潺流水_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.48,
            motion="pan_left",
        ),
        BrollSpec(
            out_name="broll_11_高原镜面盐湖晚霞光晕_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_09_高原镜面盐湖晚霞倒影_16x9.png",
            lut_path=LUT_DIR / "lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube",
            vfx_path=ANIM_DIR / "anim_13_宽银幕蓝金变形镜头光晕_AnamorphicLensFlare_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.48,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_12_雷暴闪电惊雷氛围空镜_16x9_6s.mp4",
            img_path=storm_img,
            lut_path=LUT_DIR / "lut_03_悬疑冷调高反差_ThrillerColdNoir.cube",
            vfx_path=ANIM_DIR / "anim_16_雷电交加分形闪电劈落_LightningBolts_9x16_3s.mp4",
            amb_path=AMB_DIR / "amb_05_雷雨交加远处闷雷_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.88,
            motion="zoom_in",
            crop_y_frac=storm_crop_y,
        ),
        # --- Wave 2 Extended B-Rolls (broll_13..broll_20: 4 vertical 9:16 + 4 widescreen 16:9) ---
        BrollSpec(
            out_name="broll_13_海底珊瑚阳光折射深潜_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_12_海底珊瑚阳光折射空镜_16x9.png",
            lut_path=LUT_DIR / "lut_08_纪录片清澈蓝天高透_CrispNatureDaylight.cube",
            vfx_path=ANIM_DIR / "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_03_海岸浪花拍岸循环_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.45,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_14_古风朱红宫墙漫天飞雪_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_14_古风朱红宫墙飞雪空镜_9x16.png",
            lut_path=LUT_DIR / "lut_02_古风仙侠温润胶片_GuofengWarmJade.cube",
            vfx_path=ANIM_DIR / "anim_08_唯美漫天飘雪景深雪花_SnowfallBokeh_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.80,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_15_翡翠竹海石阶流动白雾_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_15_翡翠竹海石阶迷雾空镜_9x16.png",
            lut_path=LUT_DIR / "lut_06_森系雨林苍翠胶片_MoodyEmeraldForest.cube",
            vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.58,
            motion="tilt_up",
        ),
        BrollSpec(
            out_name="broll_16_冰川蓝洞极境晶莹光晕_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_16_冰川蓝洞晶莹冰壁奇观_9x16.png",
            lut_path=LUT_DIR / "lut_10_雪山冰川清冷极境_NordicGlacierClean.cube",
            vfx_path=ANIM_DIR / "anim_13_宽银幕蓝金变形镜头光晕_AnamorphicLensFlare_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.50,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_17_侘寂茶室竹影温暖晨光_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_17_侘寂禅意茶室竹影空镜_16x9.png",
            lut_path=LUT_DIR / "lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube",
            vfx_path=ANIM_DIR / "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.44,
            motion="pan_left",
        ),
        BrollSpec(
            out_name="broll_18_阳光白纱客厅柔光粒子_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_18_阳光白纱落地窗客厅空镜_16x9.png",
            lut_path=LUT_DIR / "lut_04_视频号通透人像质感_CleanEditorialSkin.cube",
            vfx_path=ANIM_DIR / "anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.45,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_19_深夜跨海大桥霓虹车轨_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_19_深夜跨海大桥车流光轨航拍_16x9.png",
            lut_path=LUT_DIR / "lut_07_赛博夜景霓虹增强_CyberNeonNight.cube",
            vfx_path=ANIM_DIR / "anim_13_宽银幕蓝金变形镜头光晕_AnamorphicLensFlare_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_03_海岸浪花拍岸循环_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.52,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_20_静谧荷塘月色夏夜虫鸣_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_20_静谧荷塘月色萤火空镜_9x16.png",
            lut_path=LUT_DIR / "lut_02_古风仙侠温润胶片_GuofengWarmJade.cube",
            vfx_path=ANIM_DIR / "anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_08_夏夜虫鸣静谧田野_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.50,
            motion="pan_right",
        ),
    ]


def probe_video(path: Path) -> dict:
    res = subprocess.run(
        [
            FFPROBE,
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)


def check_audio_non_silent(path: Path) -> float:
    res = subprocess.run(
        [
            FFMPEG,
            "-hide_banner",
            "-i",
            str(path),
            "-vn",
            "-af",
            "volumedetect",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", res.stderr)
    if not m:
        raise RuntimeError(f"Could not read mean_volume for {path.name}")
    return float(m.group(1))


def verify_all(specs: list[BrollSpec]) -> None:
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
        vs = vstreams[0]
        aus = astreams[0]
        exp_w, exp_h = spec.size
        if (vs.get("width"), vs.get("height")) != (exp_w, exp_h):
            errors.append(f"Wrong resolution {p.name}: {vs.get('width')}x{vs.get('height')} != {exp_w}x{exp_h}")
        if vs.get("codec_name") != "h264":
            errors.append(f"Wrong video codec {p.name}: {vs.get('codec_name')}")
        if vs.get("pix_fmt") != "yuv420p":
            errors.append(f"Wrong pix_fmt {p.name}: {vs.get('pix_fmt')}")
        if vs.get("profile") != "High":
            errors.append(f"Wrong H.264 profile {p.name}: {vs.get('profile')}")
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

    mp4s = sorted(BROLL_DIR.glob("*.mp4"))
    expected_names = {s.out_name for s in specs}
    actual_names = {p.name for p in mp4s}
    if actual_names != expected_names:
        errors.append(f"Unexpected MP4 set in {BROLL_DIR.name}: extra={actual_names - expected_names}, missing={expected_names - actual_names}")

    if errors:
        print("\n[FAIL] B-roll verification errors:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(f"\n[PASS] All {len(specs)} dynamic B-roll MP4s verified cleanly.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render & verify universal 1080p 30fps 6s dynamic B-roll MP4s.")
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip rendering outputs that already exist (still verifies all 20 MP4s).",
    )
    args = parser.parse_args()

    BROLL_DIR.mkdir(parents=True, exist_ok=True)
    specs = get_specs()
    # Clean any stale temporary files
    for stale in BROLL_DIR.glob(".tmp_*.mp4"):
        stale.unlink()

    to_render = [s for s in specs if not (args.skip_existing and (BROLL_DIR / s.out_name).exists())]
    t_start = time.monotonic()
    print(f"Rendering {len(to_render)}/{len(specs)} dynamic 1080p 30fps 6s B-roll clips into {BROLL_DIR} ...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(render_broll_clip, spec) for spec in to_render]
        for fut in futures:
            fut.result()

    print(f"\nRendered {len(to_render)} clip(s) in {time.monotonic() - t_start:.1f}s. Running ffprobe verification across all {len(specs)} clips...")
    verify_all(specs)


if __name__ == "__main__":
    main()
