#!/usr/bin/env python3
"""Render Round 3 (20 new) universal 1080p 30fps 6s dynamic nature B-roll MP4s (broll_33..broll_52)
into 08_broll_videos_动态自然空镜视频/ from freshly ingested nat_33..nat_62 scenes,
without modifying earlier scripts or broll_01..broll_32.
"""

from __future__ import annotations

import concurrent.futures
import subprocess
import sys
import time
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
    _even,
    check_audio_non_silent,
    probe_video,
)


def _pack3_motion_expr(motion: str, frames: int) -> tuple[str, str, str]:
    """Extended smooth Ken Burns camera moves: zoom, pan, tilt, diagonal drift, and breathing orbit."""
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
    if motion == "tilt_down":
        return (
            "if(eq(on,1),1.06,min(zoom+0.00045,1.14))",
            "iw/2-(iw/zoom/2)",
            f"(ih-ih/zoom)*(0.25+0.50*on/{frames})",
        )
    if motion == "diag_ne":
        return (
            "if(eq(on,1),1.06,min(zoom+0.00045,1.14))",
            f"(iw-iw/zoom)*(0.20+0.60*on/{frames})",
            f"(ih-ih/zoom)*(0.80-0.60*on/{frames})",
        )
    if motion == "diag_sw":
        return (
            "if(eq(on,1),1.14,max(zoom-0.00045,1.06))",
            f"(iw-iw/zoom)*(0.80-0.60*on/{frames})",
            f"(ih-ih/zoom)*(0.20+0.60*on/{frames})",
        )
    if motion == "breath_orbit":
        return (
            f"1.09+0.035*sin(6.2831853*on/{frames})",
            f"(iw-iw/zoom)*(0.50+0.32*sin(6.2831853*on/{frames}))",
            f"(ih-ih/zoom)*(0.50+0.32*cos(6.2831853*on/{frames}))",
        )
    return (
        "min(zoom+0.0008,1.14)",
        "iw/2-(iw/zoom/2)",
        "ih/2-(ih/zoom/2)",
    )


def render_pack3_clip(spec: BrollSpec, sky_fade: bool = False) -> Path:
    """Render one 6s 1080p 30fps B-roll MP4 in strict TV-range BT.709 yuv420p + stereo 48kHz AAC."""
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
    z_expr, x_expr, y_expr = _pack3_motion_expr(spec.motion, frames)

    out_path = BROLL_DIR / spec.out_name
    tmp_path = BROLL_DIR / f".tmp_{spec.out_name}"

    if sky_fade:
        fx_chain = (
            f"[1:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h},setsar=1,trim=duration={spec.dur},setpts=PTS-STARTPTS,format=gbrp[fx_raw];"
            f"color=c=black:s=2x64:r={FPS}:d={spec.dur},"
            f"geq=r='if(lt(Y,26),255,if(gt(Y,36),0,255*(36-Y)/10))':"
            f"g='if(lt(Y,26),255,if(gt(Y,36),0,255*(36-Y)/10))':"
            f"b='if(lt(Y,26),255,if(gt(Y,36),0,255*(36-Y)/10))',"
            f"scale={w}:{h}:flags=bilinear,format=gbrp[skymask];"
            f"[fx_raw][skymask]blend=all_mode=multiply,format=gbrp[fx];"
        )
    else:
        fx_chain = (
            f"[1:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h},setsar=1,trim=duration={spec.dur},setpts=PTS-STARTPTS,format=gbrp[fx];"
        )

    fc = (
        f"[0:v]format=rgb24,"
        f"scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
        f"crop={scale_w}:{scale_h}:(iw-{scale_w})/2:(ih-{scale_h})*{spec.crop_y_frac:.2f},"
        f"setsar=1,"
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s={w}x{h}:fps={FPS},"
        f"format=rgb24,lut3d='{lut_esc}',format=gbrp[base];"
        f"{fx_chain}"
        f"[base][fx]blend=all_mode=screen:all_opacity={spec.vfx_opacity:.2f},"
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
        raise RuntimeError(f"FFmpeg failed on {spec.out_name}:\n{res.stderr}")

    tmp_path.replace(out_path)
    elapsed = time.monotonic() - t0
    kb = out_path.stat().st_size // 1024
    print(f"[OK] {out_path.name} ({kb} KB, {elapsed:.1f}s) <- {spec.img_path.name}")
    return out_path


def get_pack3_specs() -> list[BrollSpec]:
    return [
        # --- 10 Vertical 9:16 (1080x1920) 6s Clips ---
        BrollSpec(
            out_name="broll_33_流金丝绸微距粒子奢华_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_36_微距液态流金丝绸质感背景_9x16.png",
            lut_path=LUT_DIR / "lut_11_黑金奢华商业质感_BlackGoldLuxury.cube",
            vfx_path=ANIM_DIR / "anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_19_高空云端气流呼啸_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.52,
            motion="diag_ne",
        ),
        BrollSpec(
            out_name="broll_34_清晨翠叶露珠丁达尔光_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_39_微距清晨翠叶晶莹露珠_9x16.png",
            lut_path=LUT_DIR / "lut_16_日系富士清新胶片_FujiPro400H.cube",
            vfx_path=ANIM_DIR / "anim_30_微尘浮游阳光粒子_DustMotes_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_14_清晨草甸微风虫鸣_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.55,
            motion="breath_orbit",
        ),
        BrollSpec(
            out_name="broll_35_冰岛黑沙滩白浪玄武岩_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_43_冰岛黑沙滩白浪玄武岩_9x16.png",
            lut_path=LUT_DIR / "lut_10_雪山冰川清冷极境_NordicGlacierClean.cube",
            vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_03_海岸浪花拍岸循环_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.52,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_36_敦煌雅丹月夜星轨风沙_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_44_敦煌雅丹地貌月夜星河_9x16.png",
            lut_path=LUT_DIR / "lut_17_大漠敦煌暖金赭石_DunhuangOchre.cube",
            vfx_path=ANIM_DIR / "anim_40_星轨慢速旋转夜空叠加_StarTrails_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_13_荒漠戈壁风沙吹拂_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.60,
            motion="tilt_up",
        ),
        BrollSpec(
            out_name="broll_37_深红枫叶禅意雨滴庭院_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_45_深红枫叶近景雨滴禅意庭院_9x16.png",
            lut_path=LUT_DIR / "lut_13_秋日暖棕焦糖胶片_AutumnCaramel.cube",
            vfx_path=ANIM_DIR / "anim_38_柔和雨滴镜头水珠反光_LensDroplets_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_20_雨滴轻敲荷叶清脆声_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.65,
            motion="diag_sw",
        ),
        BrollSpec(
            out_name="broll_38_神秘溶洞荧光蓝潭水滴_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_47_神秘钟乳石地下溶洞荧光蓝潭_9x16.png",
            lut_path=LUT_DIR / "lut_18_深海静谧冷蓝_DeepOceanBlue.cube",
            vfx_path=ANIM_DIR / "anim_22_梦幻紫蓝星尘上升微粒_CosmicStardust_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_10_空灵溶洞水滴回响_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.55,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_39_摩天幕墙晚霞光晕倒影_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_48_现代摩天楼玻璃幕墙晚霞倒影_9x16.png",
            lut_path=LUT_DIR / "lut_01_都市短剧青橙电影感_TealAndOrange.cube",
            vfx_path=ANIM_DIR / "anim_13_宽银幕蓝金变形镜头光晕_AnamorphicLensFlare_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_19_高空云端气流呼啸_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.52,
            motion="tilt_down",
        ),
        BrollSpec(
            out_name="broll_40_古寺石阶银杏红枫飘舞_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_54_古寺青石台阶银杏满地_9x16.png",
            lut_path=LUT_DIR / "lut_13_秋日暖棕焦糖胶片_AutumnCaramel.cube",
            vfx_path=ANIM_DIR / "anim_17_秋日红枫落叶飘舞_AutumnLeaves_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_16_秋风吹过落叶沙沙_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.78,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_41_暗夜暴雨城市俯瞰雨丝_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_58_暗夜暴雨城市高空俯瞰光影_9x16.png",
            lut_path=LUT_DIR / "lut_14_赛博紫青高饱和夜景_CyberVioletCyan.cube",
            vfx_path=ANIM_DIR / "anim_07_真实斜风细雨雨丝叠加层_RainStreaks_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_05_雷雨交加远处闷雷_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.75,
            motion="diag_ne",
        ),
        BrollSpec(
            out_name="broll_42_幽静苔藓溪石萤火微光_9x16_6s.mp4",
            img_path=IMG_NATURE / "nat_62_幽静苔藓溪石微距森林_9x16.png",
            lut_path=LUT_DIR / "lut_06_森系雨林苍翠胶片_MoodyEmeraldForest.cube",
            vfx_path=ANIM_DIR / "anim_29_漂浮金色萤火虫森林光点_Fireflies_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_07_山涧溪流潺潺流水_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.72,
            motion="breath_orbit",
        ),
        # --- 10 Widescreen 16:9 (1920x1080) 6s Clips ---
        BrollSpec(
            out_name="broll_43_纯白未来实验室全息网格_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_33_赛博纯白未来实验室走廊_16x9.png",
            lut_path=LUT_DIR / "lut_04_视频号通透人像质感_CleanEditorialSkin.cube",
            vfx_path=ANIM_DIR / "anim_35_赛博全息扫描网格地面_HoloGrid_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_17_极地冰川冰层低沉共鸣_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.52,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_44_雪夜木屋壁炉火星暖火_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_34_雪夜复古木屋壁炉暖火空镜_16x9.png",
            lut_path=LUT_DIR / "lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube",
            vfx_path=ANIM_DIR / "anim_37_烈焰底部上升热浪火星_BottomEmbers_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_04_篝火壁炉柴火噼啪_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.65,
            motion="breath_orbit",
        ),
        BrollSpec(
            out_name="broll_45_黑金大理石微距柔光光斑_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_37_微距黑金大理石高级纹理_16x9.png",
            lut_path=LUT_DIR / "lut_11_黑金奢华商业质感_BlackGoldLuxury.cube",
            vfx_path=ANIM_DIR / "anim_24_柔和七彩散景大光斑呼吸_SoftBokehGlow_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_18_静谧茶室沸水咕嘟声_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.45,
            motion="pan_left",
        ),
        BrollSpec(
            out_name="broll_46_碧波水面阳光焦散波光_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_38_微距碧波水面阳光焦散纹理_16x9.png",
            lut_path=LUT_DIR / "lut_08_纪录片清澈蓝天高透_CrispNatureDaylight.cube",
            vfx_path=ANIM_DIR / "anim_19_水下阳光焦散波纹光影_WaterCaustics_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_12_深海水下低频暗流_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.58,
            motion="diag_sw",
        ),
        BrollSpec(
            out_name="broll_47_高山茶园云雾缭绕晨风_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_42_苍翠高山茶园云雾梯垄_16x9.png",
            lut_path=LUT_DIR / "lut_16_日系富士清新胶片_FujiPro400H.cube",
            vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_09_竹林沙沙微风吹叶_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.54,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_48_金色麦浪田野清晨微尘_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_46_清晨麦浪金色田野逆光_16x9.png",
            lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            vfx_path=ANIM_DIR / "anim_30_微尘浮游阳光粒子_DustMotes_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_14_清晨草甸微风虫鸣_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.60,
            motion="pan_left",
        ),
        BrollSpec(
            out_name="broll_49_水墨青绿淡雾晕染意境_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_49_水墨青绿抽象流动渐变背景_16x9.png",
            lut_path=LUT_DIR / "lut_12_江南水墨青灰低饱和_InkWashDesat.cube",
            vfx_path=ANIM_DIR / "anim_33_水墨山水淡雾边缘晕染_InkMistEdge_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_09_竹林沙沙微风吹叶_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.58,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_50_黄昏雨后湿地金色光束_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_52_黄昏雨后湿地倒影金云_16x9.png",
            lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            vfx_path=ANIM_DIR / "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_02_温柔细雨淅沥环境音_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.48,
            motion="diag_ne",
        ),
        BrollSpec(
            out_name="broll_51_碧蓝冰湖松林极地寒霜_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_57_碧蓝冰湖松林航拍鸟瞰_16x9.png",
            lut_path=LUT_DIR / "lut_10_雪山冰川清冷极境_NordicGlacierClean.cube",
            vfx_path=ANIM_DIR / "anim_31_冰晶寒霜星芒闪烁_FrostSparkles_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_17_极地冰川冰层低沉共鸣_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.62,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_52_云海日落金色天际极光_16x9_6s.mp4",
            img_path=IMG_NATURE / "nat_61_云海日落金色天际线_16x9.png",
            lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            vfx_path=ANIM_DIR / "anim_34_梦幻极光彩带柔光飘动_AuroraRibbon_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_19_高空云端气流呼啸_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.46,
            motion="pan_right",
        ),
    ]


def verify_pack3(specs: list[BrollSpec]) -> None:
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
    if len(total_mp4s) != 52:
        errors.append(f"Expected 52 total B-roll MP4s in {BROLL_DIR.name}, found {len(total_mp4s)}")

    if errors:
        print("\n[FAIL] Pack 3 B-roll verification errors:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(f"\n[PASS] All {len(specs)} Pack 3 B-roll MP4s verified cleanly ({len(total_mp4s)} total B-rolls).")


def main() -> None:
    BROLL_DIR.mkdir(parents=True, exist_ok=True)
    specs = get_pack3_specs()

    t_start = time.monotonic()
    print(f"Rendering {len(specs)} Round 3 dynamic 1080p 30fps 6s B-roll clips (broll_33..broll_52) into {BROLL_DIR} ...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = [
            pool.submit(render_pack3_clip, spec, spec.out_name.startswith("broll_36_"))
            for spec in specs
        ]
        for fut in futures:
            fut.result()

    print(f"\nRendered all {len(specs)} clips in {time.monotonic() - t_start:.1f}s. Running ffprobe + volumedetect verification...")
    verify_pack3(specs)


if __name__ == "__main__":
    main()
