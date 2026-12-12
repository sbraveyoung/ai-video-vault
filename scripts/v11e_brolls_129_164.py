#!/usr/bin/env python3
"""Render 36 Dynamic 6.0s 1080p B-Rolls (broll_129..broll_164) in 08_broll_videos_动态自然空镜视频/:
- broll_129..144: 16 Day-to-Night & Weather Time-Lapse Cross-Morphs (pair_01..16)
- broll_145..154: 10 Animated PBR Studio/Tabletop B-Rolls (plate_01..24)
- broll_155..164: 10 Technical-LUT Graded Nature Atmospheric B-Rolls (lut_70..80 + nat_01..92)
All encoded BT.709 TV-range yuv420p H.264 High crf 18 +faststart with 48kHz 192k stereo AAC audio.
"""

from __future__ import annotations

import math
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
PAIR_DIR = ROOT / "18_matched_scene_pairs_同机位昼夜气象对照场景"
PLATE_DIR = ROOT / "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面"
NAT_DIR = ROOT / "01_images_图片素材/nature_scenery_自然风光与通用空镜"
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE"
AMB_DIR = ROOT / "02_audio_音频素材/ambience_自然环境底噪"
BROLL_DIR = ROOT / "08_broll_videos_动态自然空镜视频"
FFMPEG = "/opt/homebrew/bin/ffmpeg"


def find_one(directory: Path, prefix: str, suffix: str) -> Path:
    matches = sorted(directory.glob(f"{prefix}*{suffix}"))
    if not matches:
        raise FileNotFoundError(f"No file matching {prefix}*{suffix} in {directory}")
    return matches[0]


def zoom_crop(arr: np.ndarray, scale: float, pan_x: float, pan_y: float) -> np.ndarray:
    """Fast subpixel Ken Burns zoom+pan preserving exact (h, w) resolution."""
    h, w, _ = arr.shape
    cw, ch = w / scale, h / scale
    x0 = (w - cw) * (0.5 + pan_x)
    y0 = (h - ch) * (0.5 + pan_y)
    box = (max(0.0, x0), max(0.0, y0), min(float(w), x0 + cw), min(float(h), y0 + ch))
    im = Image.fromarray(arr, mode="RGB").crop(box).resize((w, h), Image.Resampling.BILINEAR)
    return np.asarray(im, dtype=np.uint8)


def ease_in_out(t: float) -> float:
    t = 0.0 if t <= 0.0 else (1.0 if t >= 1.0 else t)
    return t * t * (3.0 - 2.0 * t)


# 16 Day-to-Night & Weather Time-Lapse Cross-Morph B-Rolls (broll_129..144)
MORPH_SPECS = [
    ("broll_129_同机位延时日照金山转星河月夜_9x16_6s.mp4", "pair_01", "amb_19_", 0.06, 0.02, -0.02),
    ("broll_130_同机位延时迷雾森林转暗夜萤火_9x16_6s.mp4", "pair_02", "amb_01_", 0.06, -0.02, 0.01),
    ("broll_131_同机位延时晴朗海岸转雷暴雨夜_9x16_6s.mp4", "pair_03", "amb_34_", 0.06, 0.02, 0.02),
    ("broll_132_同机位延时春日樱花转暮光雨巷_9x16_6s.mp4", "pair_04", "amb_32_", 0.06, -0.02, -0.01),
    ("broll_133_同机位延时盛夏竹海转凛冬覆雪_9x16_6s.mp4", "pair_05", "amb_09_", 0.05, 0.01, -0.02),
    ("broll_134_同机位延时向日葵晴空转黄金日落_9x16_6s.mp4", "pair_06", "amb_14_", 0.06, -0.02, 0.01),
    ("broll_135_同机位延时摩天楼黄昏转赛博雨夜_9x16_6s.mp4", "pair_07", "amb_56_", 0.07, 0.01, -0.03),
    ("broll_136_同机位延时仙侠云海转月夜星穹_9x16_6s.mp4", "pair_08", "amb_49_", 0.06, -0.01, -0.02),
    ("broll_137_同机位延时江南水巷白昼转夜雨暖灯_16x9_6s.mp4", "pair_09", "amb_53_", 0.06, 0.02, 0.00),
    ("broll_138_同机位延时秋日红叶转初冬大雪山谷_16x9_6s.mp4", "pair_10", "amb_43_", 0.06, -0.02, -0.01),
    ("broll_139_同机位延时禅意茶室白昼转深夜烛影_16x9_6s.mp4", "pair_11", "amb_18_", 0.05, 0.01, 0.01),
    ("broll_140_同机位延时现代客厅晴日转雨夜蓝调_16x9_6s.mp4", "pair_12", "amb_27_", 0.05, -0.02, 0.00),
    ("broll_141_同机位延时川西晴空转日照金山晚霞_16x9_6s.mp4", "pair_13", "amb_06_", 0.06, 0.02, -0.01),
    ("broll_142_同机位延时纯白未来实验室转赛博警戒_16x9_6s.mp4", "pair_14", "amb_55_", 0.07, 0.00, 0.00),
    ("broll_143_同机位延时挪威峡湾晴日转极光星夜_16x9_6s.mp4", "pair_15", "amb_31_", 0.06, -0.02, -0.01),
    ("broll_144_同机位延时桂林山水晴岚转泼墨暴雨_16x9_6s.mp4", "pair_16", "amb_05_", 0.06, 0.02, 0.01),
]


def build_morph_broll(spec: tuple[str, str, str, float, float, float]) -> str:
    fname, pid, amb_pref, zoom_amp, pan_x_end, pan_y_end = spec
    pa = find_one(PAIR_DIR, f"{pid}a_", ".png")
    pb = find_one(PAIR_DIR, f"{pid}b_", ".png")
    amb = find_one(AMB_DIR, amb_pref, ".wav")

    with Image.open(pa) as ia, Image.open(pb) as ib:
        a_f = np.asarray(ia.convert("RGB"), dtype=np.float32)
        b_f = np.asarray(ib.convert("RGB"), dtype=np.float32)

    h, w, _ = a_f.shape
    # Sky-first top-to-bottom soft photometric transition wave
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    fps, n_frames = 30, 180
    out_mp4 = BROLL_DIR / fname

    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0",
        "-stream_loop", "-1", "-i", str(amb),
        "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
        "-af", "atrim=0:6,asetpts=PTS-STARTPTS,volume=1.1,afade=t=in:st=0:d=0.45,afade=t=out:st=5.4:d=0.6",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18",
        "-preset", "medium", "-threads", "2",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", "6.0", "-movflags", "+faststart", str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    for f in range(n_frames):
        u = f / (n_frames - 1)
        # Hold start briefly (0..0.10), smooth photometric morph (0.10..0.86), hold night/weather (0.86..1.0)
        m_t = ease_in_out((u - 0.08) / 0.78)
        # Top-down soft wave so sky transitions slightly ahead of foreground!
        alpha = np.clip((m_t * 1.32 - yy * 0.32), 0.0, 1.0)
        blended = (a_f * (1.0 - alpha) + b_f * alpha).astype(np.uint8)
        scale = 1.0 + zoom_amp * ease_in_out(u)
        frame = zoom_crop(blended, scale, pan_x_end * (u - 0.5), pan_y_end * (u - 0.5))
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed ({rc}) for {fname}")
    return f"MORPH {fname}"


# 10 Studio / Tabletop Dynamic B-Rolls (broll_145..154)
STUDIO_SPECS = [
    ("broll_145_俯拍暖胡桃木手作桌面光影漫游_16x9_6s.mp4", "plate_01_", "amb_57_", (1.0, 0.85, 0.62)),
    ("broll_146_俯拍卡拉拉白玉大理石美妆台柔光_16x9_6s.mp4", "plate_02_", "amb_64_", (0.92, 0.96, 1.0)),
    ("broll_147_俯拍暗哑科技桌垫青光脉冲扫掠_16x9_6s.mp4", "plate_03_", "amb_55_", (0.10, 0.88, 1.0)),
    ("broll_148_俯拍禅意竹席茶台斑驳日影微动_16x9_6s.mp4", "plate_04_", "amb_18_", (1.0, 0.88, 0.58)),
    ("broll_149_俯拍暖阳亚麻布艺台面自然晨光_16x9_6s.mp4", "plate_05_", "amb_14_", (1.0, 0.90, 0.72)),
    ("broll_150_竖屏磨砂亚克力摄影灯箱柔光展台_9x16_6s.mp4", "plate_13_", "amb_64_", (0.86, 0.94, 1.0)),
    ("broll_151_竖屏黑曜石奢华镜面展台流金扫光_9x16_6s.mp4", "plate_15_", "amb_64_", (1.0, 0.82, 0.44)),
    ("broll_152_竖屏高定祖母绿绒面珠宝俯拍扫光_9x16_6s.mp4", "plate_17_", "amb_64_", (0.35, 1.0, 0.72)),
    ("broll_153_竖屏北欧水磨石俯拍台面暖阳移光_9x16_6s.mp4", "plate_21_", "amb_57_", (1.0, 0.92, 0.76)),
    ("broll_154_竖屏深灰岩板咖啡吧台暖边柔光_9x16_6s.mp4", "plate_22_", "amb_18_", (1.0, 0.76, 0.44)),
]


def build_studio_broll(spec: tuple[str, str, str, tuple[float, float, float]]) -> str:
    fname, plate_pref, amb_pref, tint = spec
    pp = find_one(PLATE_DIR, plate_pref, ".png")
    amb = find_one(AMB_DIR, amb_pref, ".wav")
    with Image.open(pp) as im:
        base = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0

    h, w, _ = base.shape
    hw, hh = w // 2, h // 2
    yy = np.linspace(0.0, 1.0, hh, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, hw, dtype=np.float32)[None, :]
    col = np.array(tint, dtype=np.float32)[None, None, :]
    fps, n_frames = 30, 180
    out_mp4 = BROLL_DIR / fname

    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0",
        "-stream_loop", "-1", "-i", str(amb),
        "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
        "-af", "atrim=0:6,asetpts=PTS-STARTPTS,volume=1.15,afade=t=in:st=0:d=0.45,afade=t=out:st=5.4:d=0.6",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18",
        "-preset", "medium", "-threads", "2",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", "6.0", "-movflags", "+faststart", str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    for f in range(n_frames):
        u = f / (n_frames - 1)
        pos = 0.15 + 0.70 * ease_in_out(u)
        beam = np.exp(-(((xx * 0.75 + yy * 0.45 - pos) / 0.22) ** 2)) * 0.16
        beam_u8 = np.clip(beam * 255.0, 0, 255).astype(np.uint8)
        b_up = np.asarray(Image.fromarray(beam_u8, "L").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
        lit = np.clip(base + b_up[..., None] * col, 0.0, 1.0)
        frame = zoom_crop((lit * 255.0 + 0.5).astype(np.uint8), 1.0 + 0.065 * u, 0.025 * (u - 0.5), -0.02 * (u - 0.5))
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed ({rc}) for {fname}")
    return f"STUDIO {fname}"


# 10 Dramatic Technical-LUT Graded Nature Atmospheric B-Rolls (broll_155..164)
LUT_BROLL_SPECS = [
    ("broll_155_日转夜电影月光悬崖海岸航拍_9x16_6s.mp4", "nat_03_", "lut_70_", "amb_03_", 1080, 1920),
    ("broll_156_银留漂白高反差雷暴怒海史诗_16x9_6s.mp4", "nat_69_", "lut_71_", "amb_34_", 1920, 1080),
    ("broll_157_复古两色特艺胶片大漠沙丘落日_9x16_6s.mp4", "nat_05_", "lut_72_", "amb_13_", 1080, 1920),
    ("broll_158_正片负冲赛博青黄雨夜轻轨霓虹_9x16_6s.mp4", "nat_80_", "lut_73_", "amb_56_", 1080, 1920),
    ("broll_159_典藏棕褐历史胶片古寺银杏石阶_9x16_6s.mp4", "nat_54_", "lut_74_", "amb_44_", 1080, 1920),
    ("broll_160_胶片暖红高光光晕高原镜面盐湖_16x9_6s.mp4", "nat_09_", "lut_75_", "amb_51_", 1920, 1080),
    ("broll_161_冷峻刑侦临床暗黑悬疑地下车库_9x16_6s.mp4", "nat_83_", "lut_76_", "amb_68_", 1080, 1920),
    ("broll_162_高调明媚清透柔光白纱落地窗景_16x9_6s.mp4", "nat_18_", "lut_78_", "amb_14_", 1920, 1080),
    ("broll_163_深邃黑曜石低调高奢皇宫鎏金烛海_16x9_6s.mp4", "nat_79_", "lut_79_", "amb_65_", 1920, 1080),
    ("broll_164_暖金人文纪录片平衡色调云海日出_16x9_6s.mp4", "nat_24_", "lut_80_", "amb_49_", 1920, 1080),
]


def build_lut_broll(spec: tuple[str, str, str, str, int, int]) -> str:
    fname, nat_pref, lut_pref, amb_pref, w, h = spec
    nat = find_one(NAT_DIR, nat_pref, ".png")
    lut = find_one(LUT_DIR, lut_pref, ".cube")
    amb = find_one(AMB_DIR, amb_pref, ".wav")
    out_mp4 = BROLL_DIR / fname
    # Fast FFmpeg native zoompan (oversampled 1.5x for silky motion) + lut3d + BT.709 TV-range + stereo AAC
    sw, sh = int(w * 1.4), int(h * 1.4)
    vf = (
        f"scale={sw}:{sh}:flags=lanczos,"
        f"zoompan=z='min(zoom+0.00042,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=180:s={w}x{h}:fps=30,"
        f"lut3d='{str(lut)}',"
        f"scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p"
    )
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-loop", "1", "-t", "6.0", "-i", str(nat),
        "-stream_loop", "-1", "-i", str(amb),
        "-vf", vf,
        "-af", "atrim=0:6,asetpts=PTS-STARTPTS,volume=1.1,afade=t=in:st=0:d=0.45,afade=t=out:st=5.4:d=0.6",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18",
        "-preset", "medium", "-threads", "2",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", "6.0", "-movflags", "+faststart", str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {fname}: {res.stderr}")
    return f"LUT_BROLL {fname}"


def run_all_brolls() -> None:
    BROLL_DIR.mkdir(parents=True, exist_ok=True)
    print("=== Rendering broll_129..144 (16 Day-to-Night & Weather Time-Lapse Morphs) ===")
    with ProcessPoolExecutor(max_workers=6) as ex:
        for r in ex.map(build_morph_broll, MORPH_SPECS):
            print(" ", r)
    print("=== Rendering broll_145..154 (10 Studio & Tabletop PBR B-Rolls) ===")
    with ProcessPoolExecutor(max_workers=6) as ex:
        for r in ex.map(build_studio_broll, STUDIO_SPECS):
            print(" ", r)
    print("=== Rendering broll_155..164 (10 Technical-LUT Atmospheric B-Rolls) ===")
    with ProcessPoolExecutor(max_workers=6) as ex:
        for r in ex.map(build_lut_broll, LUT_BROLL_SPECS):
            print(" ", r)
    print(f"Total B-rolls in {BROLL_DIR.name}: {len(list(BROLL_DIR.glob('*.mp4')))}")


if __name__ == "__main__":
    run_all_brolls()
