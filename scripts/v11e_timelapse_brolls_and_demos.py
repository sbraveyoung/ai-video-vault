#!/usr/bin/env python3
"""Master driver for Deliverable 5:
1) 36 Dynamic B-Rolls (broll_129..broll_164) via v11e_brolls_129_164
2) 6 Master Showcase Reels (demo_15..demo_20) in 07_showcase_demo_成片样片/
All strict BT.709 TV-range yuv420p H.264 High crf 18 +faststart with 48kHz 192k stereo AAC audio.
Zero humans, faces, animals, cartoons, or voices.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v11e_brolls_129_164 as br

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
DEMO_DIR = ROOT / "07_showcase_demo_成片样片"
BROLL_DIR = ROOT / "08_broll_videos_动态自然空镜视频"
VSET_DIR = ROOT / "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面"
COVER_DIR = ROOT / "21_cover_and_thumbnail_templates_高点击率封面模板与安全区"
NAT_DIR = ROOT / "01_images_图片素材/nature_scenery_自然风光与通用空镜"
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE"
TRACK_DIR = ROOT / "02_audio_音频素材/full_tracks_完整结构长配乐_60s"
STING_DIR = ROOT / "02_audio_音频素材/stingers_and_logos_片头片尾音效标识"
FFMPEG = "/opt/homebrew/bin/ffmpeg"
FONT_CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"


def find_one(directory: Path, prefix: str, suffix: str) -> Path:
    matches = sorted(directory.glob(f"{prefix}*{suffix}"))
    if not matches:
        raise FileNotFoundError(f"Missing {prefix}*{suffix} in {directory}")
    return matches[0]


def make_title_card_png(path: Path, w: int, h: int, top_tag: str, title_cn: str, sub_en: str,
                        accent: tuple[int, int, int] = (234, 194, 114)) -> None:
    """Create a sleek translucent lower-third/opener overlay PNG (RGBA) for showcase reels."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f_tag = ImageFont.truetype(FONT_CJK, size=24 if w > h else 22, index=1)
    f_main = ImageFont.truetype(FONT_CJK, size=44 if w > h else 40, index=1)
    f_sub = ImageFont.truetype(FONT_CJK, size=22 if w > h else 20, index=0)

    bx0 = 72 if w > h else 54
    by0 = h - 186 if w > h else h - 310
    bw = 740 if w > h else w - 108
    bh = 128 if w > h else 142
    d.rounded_rectangle((bx0, by0, bx0 + bw, by0 + bh), radius=14, fill=(10, 14, 24, 182),
                        outline=(*accent, 215), width=2)
    d.rectangle((bx0 + 18, by0 + 20, bx0 + 25, by0 + bh - 20), fill=(*accent, 255))
    d.text((bx0 + 42, by0 + 16), top_tag, font=f_tag, fill=(*accent, 245))
    d.text((bx0 + 42, by0 + 46), title_cn, font=f_main, fill=(248, 250, 252, 255))
    d.text((bx0 + 42, by0 + 96 if w > h else by0 + 102), sub_en, font=f_sub, fill=(203, 213, 225, 235))
    img.save(path, "PNG")


def build_xfade_reel(
    out_name: str,
    clips: list[Path],
    clip_dur: float,
    fade_dur: float,
    w: int,
    h: int,
    track_wav: Path,
    sting_out: Path,
    overlay_png: Path,
    sting_in: Path | None = None,
    cover_frame_png: Path | None = None,
) -> str:
    """Assemble multi-shot showcase reel via FFmpeg xfade + full_track + stinger audio mix."""
    n = len(clips)
    total_dur = n * clip_dur - (n - 1) * fade_dur
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error"]
    for c in clips:
        cmd += ["-i", str(c)]
    idx_overlay = n
    cmd += ["-loop", "1", "-t", f"{total_dur:.2f}", "-i", str(overlay_png)]
    idx_track = n + 1
    cmd += ["-i", str(track_wav)]
    idx_sout = n + 2
    cmd += ["-i", str(sting_out)]
    next_idx = n + 3
    idx_sin = None
    if sting_in is not None:
        idx_sin = next_idx
        cmd += ["-i", str(sting_in)]
        next_idx += 1
    idx_cov = None
    if cover_frame_png is not None:
        idx_cov = next_idx
        cmd += ["-loop", "1", "-t", f"{total_dur:.2f}", "-i", str(cover_frame_png)]
        next_idx += 1

    fc = []
    # Trim & normalize each clip to exact wxh 30fps
    for i in range(n):
        fc.append(
            f"[{i}:v]trim=0:{clip_dur:.2f},setpts=PTS-STARTPTS,"
            f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
            f"fps=30,format=rgb24[v{i}]"
        )
    # Chain xfade dissolves
    cur = "v0"
    offset = clip_dur - fade_dur
    transitions = ["fade", "smoothleft", "dissolve", "smoothright"]
    for i in range(1, n):
        nxt = f"xf{i}"
        tr = transitions[(i - 1) % len(transitions)]
        fc.append(f"[{cur}][v{i}]xfade=transition={tr}:duration={fade_dur:.2f}:offset={offset:.2f}[{nxt}]")
        cur = nxt
        offset += clip_dur - fade_dur

    # Optional cover frame overlay (fade in/out on opener & closer)
    if idx_cov is not None:
        fc.append(f"[{idx_cov}:v]scale={w}:{h},format=rgba,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st=4.2:d=0.6:alpha=1[covf]")
        fc.append(f"[{cur}][covf]overlay=0:0:shortest=1:format=rgb[vcov]")
        cur = "vcov"

    # Lower-third showcase badge overlay (visible 0.5s .. 4.8s, clean fade)
    fc.append(f"[{idx_overlay}:v]format=rgba,fade=t=in:st=0.4:d=0.5:alpha=1,fade=t=out:st=4.6:d=0.6:alpha=1[ov]")
    fc.append(
        f"[{cur}][ov]overlay=0:0:shortest=1:format=rgb,"
        f"fade=t=in:st=0:d=0.35,fade=t=out:st={total_dur - 0.5:.2f}:d=0.5,"
        f"scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p[vout]"
    )

    # Audio mix: full 60s track bed + stinger outro (+ optional stinger intro)
    st_out_delay_ms = int(max(0.0, (total_dur - 3.6)) * 1000)
    fc.append(
        f"[{idx_track}:a]atrim=0:{total_dur:.2f},asetpts=PTS-STARTPTS,"
        f"aformat=sample_rates=48000:channel_layouts=stereo,"
        f"volume=0.82,afade=t=in:st=0:d=0.5,afade=t=out:st={total_dur - 0.9:.2f}:d=0.9[amain]"
    )
    fc.append(
        f"[{idx_sout}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
        f"volume=0.72,adelay={st_out_delay_ms}|{st_out_delay_ms}[asout]"
    )
    mix_inputs = "[amain][asout]"
    mix_n = 2
    if idx_sin is not None:
        fc.append(
            f"[{idx_sin}:a]atrim=0:3.5,asetpts=PTS-STARTPTS,"
            f"aformat=sample_rates=48000:channel_layouts=stereo,volume=0.75[asin]"
        )
        mix_inputs += "[asin]"
        mix_n = 3
    fc.append(
        f"{mix_inputs}amix=inputs={mix_n}:duration=first:normalize=0,"
        f"alimiter=limit=0.92,atrim=0:{total_dur:.2f}[aout]"
    )

    out_mp4 = DEMO_DIR / out_name
    cmd += [
        "-filter_complex", ";".join(fc),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18",
        "-preset", "medium", "-threads", "4",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", f"{total_dur:.2f}", "-movflags", "+faststart", str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Demo ffmpeg failed for {out_name}: {res.stderr}")
    return f"DEMO {out_name} ({w}x{h} {total_dur:.1f}s)"


def build_demo_19_lut_compare(tmp_dir: Path) -> str:
    """demo_19: 16s 16:9 Technical Log-to-Cinema Grade Showcase with real animated wipe comparisons."""
    out_name = "demo_19_专业摄影机Log调色对比样片_16x9_16s.mp4"
    w, h = 1920, 1080
    shots = [
        ("nat_26_", "lut_70_", "LUT 70  DAY-FOR-NIGHT CINEMA BLUE"),
        ("nat_69_", "lut_71_", "LUT 71  BLEACH BYPASS HIGH CONTRAST"),
        ("nat_09_", "lut_75_", "LUT 75  WARM HALATION CINEMA"),
        ("nat_24_", "lut_80_", "LUT 80  GOLDEN DOCUMENTARY BALANCE"),
    ]
    seg_paths: list[Path] = []
    for idx, (nat_p, lut_p, label) in enumerate(shots):
        nat = find_one(NAT_DIR, nat_p, ".png")
        lut = find_one(LUT_DIR, lut_p, ".cube")
        # Generate graded PNG via ffmpeg lut3d so split-screen shows exact 3D LUT accuracy!
        graded_png = tmp_dir / f"d19_graded_{idx}.png"
        subprocess.run([
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(nat), "-vf", f"scale={w}:{h},lut3d='{str(lut)}'", str(graded_png),
        ], check=True)

        with Image.open(nat) as io, Image.open(graded_png) as ig:
            orig_u8 = np.asarray(io.convert("RGB").resize((w, h), Image.Resampling.LANCZOS), dtype=np.uint8)
            grad_u8 = np.asarray(ig.convert("RGB"), dtype=np.uint8)

        # Render a 4.6s wipe segment (138 frames) with sleek moving divider line + top LUT tag
        seg_mp4 = tmp_dir / f"d19_seg_{idx}.mp4"
        tag_img = Image.new("RGBA", (w, 90), (0, 0, 0, 0))
        td = ImageDraw.Draw(tag_img)
        f_lbl = ImageFont.truetype(FONT_CJK, size=24, index=1)
        td.rounded_rectangle((46, 22, 410, 74), radius=10, fill=(15, 23, 42, 200))
        td.text((66, 34), "ORIGINAL / FLAT LOG", font=f_lbl, fill=(226, 232, 240, 255))
        td.rounded_rectangle((w - 610, 22, w - 46, 74), radius=10, fill=(15, 23, 42, 210), outline=(56, 189, 248, 225), width=2)
        td.text((w - 586, 34), label, font=f_lbl, fill=(56, 189, 248, 255))
        tag_arr = np.asarray(tag_img, dtype=np.float32)
        tag_a = tag_arr[:, :, 3:4] / 255.0
        tag_rgb = tag_arr[:, :, :3]

        cmd = [
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "30", "-i", "pipe:0",
            "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "16",
            "-preset", "fast", "-threads", "4", str(seg_mp4),
        ]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert p.stdin is not None
        for f in range(138):
            u = f / 137.0
            # Sweep divider from 80% -> 18% smoothly so viewer watches the 3D LUT transform sweep across!
            e = br.ease_in_out(u)
            split_x = int(w * (0.82 - 0.64 * e))
            frame = orig_u8.copy()
            frame[:, split_x:] = grad_u8[:, split_x:]
            # Crisp 4px glowing white/cyan divider bar
            x0, x1 = max(0, split_x - 2), min(w, split_x + 3)
            frame[:, x0:x1] = [56, 220, 255]
            # Composite top tag bar
            top = frame[:90].astype(np.float32)
            frame[:90] = np.clip(top * (1.0 - tag_a) + tag_rgb * tag_a, 0, 255).astype(np.uint8)
            p.stdin.write(frame.tobytes())
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError(f"d19 seg {idx} failed")
        seg_paths.append(seg_mp4)

    ov = tmp_dir / "ov_demo19.png"
    make_title_card_png(ov, w, h, "TECHNICAL 3D LUT SUITE · 80 CUBES", "专业摄影机 Log 与电影胶片调色", "SONY · CANON · ARRI · RED · APPLE LOG · FILM PRINT", (56, 189, 248))
    return build_xfade_reel(
        out_name, seg_paths, clip_dur=4.45, fade_dur=0.6, w=w, h=h,
        track_wav=find_one(TRACK_DIR, "track_18_", ".wav"),
        sting_out=find_one(STING_DIR, "sting_16_", ".wav"),
        overlay_png=ov,
    )


def run_all_demos() -> None:
    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    print("=== Rendering 6 Master Showcase Reels (demo_15..demo_20) ===")
    with tempfile.TemporaryDirectory(prefix="v11e_demos_") as td:
        tmp = Path(td)

        # demo_15: Day-to-Night Time-Lapse Cinema Reel (16x9, 16s)
        ov15 = tmp / "ov15.png"
        make_title_card_png(ov15, 1920, 1080, "SAME-CAMERA TIME-LAPSE · 18_", "同机位昼夜气象延时史诗空镜", "DAY-TO-NIGHT · AURORA · LANTERN RAIN · ALPENGLOW", (234, 194, 114))
        print(" ", build_xfade_reel(
            "demo_15_同机位昼夜延时史诗样片_16x9_16s.mp4",
            [find_one(BROLL_DIR, p, ".mp4") for p in ("broll_137_", "broll_139_", "broll_141_", "broll_143_")],
            clip_dur=4.45, fade_dur=0.6, w=1920, h=1080,
            track_wav=find_one(TRACK_DIR, "track_14_", ".wav"),
            sting_out=find_one(STING_DIR, "sting_13_", ".wav"),
            overlay_png=ov15,
        ))

        # demo_16: Four-Seasons Weather Transformation Reel (9x16, 16s)
        ov16 = tmp / "ov16.png"
        make_title_card_png(ov16, 1080, 1920, "FOUR SEASONS MORPH · 9:16", "四季气象同机位变幻空镜", "SUNRISE · STORM · WINTER SNOW · GOLDEN HOUR", (110, 231, 183))
        print(" ", build_xfade_reel(
            "demo_16_四季气象同机位变幻样片_9x16_16s.mp4",
            [find_one(BROLL_DIR, p, ".mp4") for p in ("broll_129_", "broll_131_", "broll_133_", "broll_134_")],
            clip_dur=4.45, fade_dur=0.6, w=1080, h=1920,
            track_wav=find_one(TRACK_DIR, "track_09_", ".wav"),
            sting_out=find_one(STING_DIR, "sting_10_", ".wav"),
            overlay_png=ov16,
        ))

        # demo_17: Virtual Broadcast Studio Showcase (16x9, 16s)
        ov17 = tmp / "ov17.png"
        make_title_card_png(ov17, 1920, 1080, "VIRTUAL BROADCAST SETS · 19_", "虚拟演播厅与无影棚动态循环", "NEWSROOM · ACOUSTIC WOOD · HOLO SCIENCE · CYCLORAMA", (56, 189, 248))
        print(" ", build_xfade_reel(
            "demo_17_虚拟演播厅动态舞美展示样片_16x9_16s.mp4",
            [find_one(VSET_DIR, p, ".mp4") for p in ("vset_01_", "vset_02_", "vset_04_", "vset_05_")],
            clip_dur=4.45, fade_dur=0.6, w=1920, h=1080,
            track_wav=find_one(TRACK_DIR, "track_07_", ".wav"),
            sting_out=find_one(STING_DIR, "sting_08_", ".wav"),
            overlay_png=ov17,
        ))

        # demo_18: Flat-Lay Commercial Stage Reel (9x16, 15s)
        ov18 = tmp / "ov18.png"
        make_title_card_png(ov18, 1080, 1920, "PBR COMMERCIAL FLAT-LAY · 19_", "商业俯拍台面与奢华展台光影", "ACRYLIC LIGHTBOX · OBSIDIAN · VELVET · TERRAZZO", (251, 191, 36))
        print(" ", build_xfade_reel(
            "demo_18_商业俯拍台面光影展陈样片_9x16_15s.mp4",
            [find_one(BROLL_DIR, p, ".mp4") for p in ("broll_150_", "broll_151_", "broll_152_", "broll_153_")],
            clip_dur=4.2, fade_dur=0.6, w=1080, h=1920,
            track_wav=find_one(TRACK_DIR, "track_10_", ".wav"),
            sting_out=find_one(STING_DIR, "sting_09_", ".wav"),
            overlay_png=ov18,
        ))

        # demo_19: Technical Log-to-Cinema Grade Showcase (16x9, 16s)
        print(" ", build_demo_19_lut_compare(tmp))

        # demo_20: Full 60s Score Short-Drama Teaser Cut (9x16, 18s)
        ov20 = tmp / "ov20.png"
        make_title_card_png(ov20, 1080, 1920, "FULL 60S SCORE + STINGERS · TEASER", "短剧预告高燃混剪与完整长配乐", "TRACK 03 EPIC SCORE · TRAILER HITS · COVER FRAME 28", (244, 184, 86))
        print(" ", build_xfade_reel(
            "demo_20_完整长配乐短剧预告混剪样片_9x16_18s.mp4",
            [find_one(BROLL_DIR, p, ".mp4") for p in ("broll_135_", "broll_136_", "broll_155_", "broll_158_", "broll_161_")],
            clip_dur=4.0, fade_dur=0.5, w=1080, h=1920,
            track_wav=find_one(TRACK_DIR, "track_03_", ".wav"),
            sting_in=find_one(STING_DIR, "sting_07_", ".wav"),
            sting_out=find_one(STING_DIR, "sting_01_", ".wav"),
            overlay_png=ov20,
            cover_frame_png=find_one(COVER_DIR, "cover_28_", ".png"),
        ))

    print(f"Total Demos in {DEMO_DIR.name}: {len(list(DEMO_DIR.glob('*.mp4')))}")


def main() -> None:
    br.run_all_brolls()
    run_all_demos()


if __name__ == "__main__":
    main()
