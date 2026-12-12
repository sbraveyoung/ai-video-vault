#!/usr/bin/env python3
"""Render Round 2 (12 more) universal 1080p 30fps 6s dynamic nature B-roll MP4s (broll_21..broll_32)
into 08_broll_videos_动态自然空镜视频/ without modifying broll_01..broll_20.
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
    _motion_expr,
    check_audio_non_silent,
    probe_video,
)


def render_pack2_clip(spec: BrollSpec) -> Path:
    """Render one 6s 1080p 30fps B-roll MP4 strictly in TV-range BT.709 yuv420p
    (avoids JPEG full-range yuvj420p propagation in FFmpeg 9+)."""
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

    fc = (
        f"[0:v]format=rgb24,"
        f"scale={scale_w}:{scale_h}:force_original_aspect_ratio=increase,"
        f"crop={scale_w}:{scale_h}:(iw-{scale_w})/2:(ih-{scale_h})*{spec.crop_y_frac:.2f},"
        f"setsar=1,"
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s={w}x{h}:fps={FPS},"
        f"format=rgb24,lut3d='{lut_esc}',format=gbrp[base];"
        f"[1:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},setsar=1,trim=duration={spec.dur},setpts=PTS-STARTPTS,format=gbrp[fx];"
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

RAW_BRAIN_DIR = Path(
    "/Users/sbraveyoung/.gemini/antigravity-cli/brain/3bd30486-a67a-4e2d-9226-05d299113bfc"
)


def resolve_nature_image(key: str) -> Path:
    """Resolve nat_XX image safely: prefer finalized raw JPG (avoids concurrent ingest races),
    with fallback to ingested PNG in 01_images_图片素材/nature_scenery_自然风光与通用空镜/."""
    raw_matches = sorted(RAW_BRAIN_DIR.glob(f"{key}_*.jpg")) + sorted(
        RAW_BRAIN_DIR.glob(f"{key}_*.png")
    )
    if raw_matches:
        return raw_matches[-1]
    ingested = sorted(IMG_NATURE.glob(f"{key}_*.png"))
    if ingested:
        return ingested[-1]
    raise FileNotFoundError(f"Could not resolve source image for {key} in {RAW_BRAIN_DIR} or {IMG_NATURE}")


def get_pack2_specs() -> list[BrollSpec]:
    return [
        BrollSpec(
            out_name="broll_21_桂林漓江烟雨峰林白雾_9x16_6s.mp4",
            img_path=resolve_nature_image("nat_21"),
            lut_path=LUT_DIR / "lut_02_古风仙侠温润胶片_GuofengWarmJade.cube",
            vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_07_山涧溪流潺潺流水_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.56,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_22_盛夏向日葵花海暖阳_9x16_6s.mp4",
            img_path=resolve_nature_image("nat_22"),
            lut_path=LUT_DIR / "lut_08_纪录片清澈蓝天高透_CrispNatureDaylight.cube",
            vfx_path=ANIM_DIR / "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.48,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_23_火山熔岩裂纹飞舞火星_16x9_6s.mp4",
            img_path=resolve_nature_image("nat_23"),
            lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            vfx_path=ANIM_DIR / "anim_12_战场篝火火星余烬飞舞_FireSparksEmbers_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_04_篝火壁炉柴火噼啪_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.68,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_24_云端群山日出流金光束_16x9_6s.mp4",
            img_path=resolve_nature_image("nat_24"),
            lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            vfx_path=ANIM_DIR / "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.48,
            motion="pan_left",
        ),
        BrollSpec(
            out_name="broll_25_紫色薰衣草夕阳微粒_9x16_6s.mp4",
            img_path=resolve_nature_image("nat_25"),
            lut_path=LUT_DIR / "lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube",
            vfx_path=ANIM_DIR / "anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.50,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_26_川西雪山草甸溪流清风_16x9_6s.mp4",
            img_path=resolve_nature_image("nat_26"),
            lut_path=LUT_DIR / "lut_08_纪录片清澈蓝天高透_CrispNatureDaylight.cube",
            vfx_path=ANIM_DIR / "anim_13_宽银幕蓝金变形镜头光晕_AnamorphicLensFlare_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_07_山涧溪流潺潺流水_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.46,
            motion="pan_right",
        ),
        BrollSpec(
            out_name="broll_27_金色白桦林秋日红枫落叶_9x16_6s.mp4",
            img_path=resolve_nature_image("nat_27"),
            lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            vfx_path=ANIM_DIR / "anim_17_秋日红枫落叶飘舞_AutumnLeaves_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.82,
            motion="tilt_up",
        ),
        BrollSpec(
            out_name="broll_28_梯田云雾日出流云航拍_16x9_6s.mp4",
            img_path=resolve_nature_image("nat_28"),
            lut_path=LUT_DIR / "lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube",
            vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.55,
            motion="zoom_out",
        ),
        BrollSpec(
            out_name="broll_29_深空宇宙紫蓝星云星尘_9x16_6s.mp4",
            img_path=resolve_nature_image("nat_40"),
            lut_path=LUT_DIR / "lut_07_赛博夜景霓虹增强_CyberNeonNight.cube",
            vfx_path=ANIM_DIR / "anim_22_梦幻紫蓝星尘上升微粒_CosmicStardust_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.72,
            motion="zoom_in",
        ),
        BrollSpec(
            out_name="broll_30_挪威峡湾静水白雾黎明_16x9_6s.mp4",
            img_path=resolve_nature_image("nat_41"),
            lut_path=LUT_DIR / "lut_10_雪山冰川清冷极境_NordicGlacierClean.cube",
            vfx_path=ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_03_海岸浪花拍岸循环_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.55,
            motion="pan_left",
        ),
        BrollSpec(
            out_name="broll_31_雪松雾凇林海漫天飘雪_9x16_6s.mp4",
            img_path=resolve_nature_image("nat_51"),
            lut_path=LUT_DIR / "lut_10_雪山冰川清冷极境_NordicGlacierClean.cube",
            vfx_path=ANIM_DIR / "anim_08_唯美漫天飘雪景深雪花_SnowfallBokeh_9x16_5s.mp4",
            amb_path=AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            size=(1080, 1920),
            vfx_opacity=0.80,
            motion="tilt_up",
        ),
        BrollSpec(
            out_name="broll_32_红岩大峡谷晨光金色光晕_16x9_6s.mp4",
            img_path=resolve_nature_image("nat_55"),
            lut_path=LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            vfx_path=ANIM_DIR / "anim_13_宽银幕蓝金变形镜头光晕_AnamorphicLensFlare_16x9_5s.mp4",
            amb_path=AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            size=(1920, 1080),
            vfx_opacity=0.50,
            motion="zoom_in",
        ),
    ]


def verify_pack2(specs: list[BrollSpec]) -> None:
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
    if len(total_mp4s) != 32:
        errors.append(f"Expected 32 total B-roll MP4s in {BROLL_DIR.name}, found {len(total_mp4s)}")

    if errors:
        print("\n[FAIL] Pack 2 B-roll verification errors:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(f"\n[PASS] All {len(specs)} Pack 2 B-roll MP4s verified cleanly ({len(total_mp4s)} total B-rolls).")


def main() -> None:
    BROLL_DIR.mkdir(parents=True, exist_ok=True)
    specs = get_pack2_specs()

    t_start = time.monotonic()
    print(f"Rendering {len(specs)} Round 2 dynamic 1080p 30fps 6s B-roll clips (broll_21..broll_32) into {BROLL_DIR} ...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(render_pack2_clip, spec) for spec in specs]
        for fut in futures:
            fut.result()

    print(f"\nRendered all {len(specs)} clips in {time.monotonic() - t_start:.1f}s. Running ffprobe + volumedetect verification...")
    verify_pack2(specs)


if __name__ == "__main__":
    main()
