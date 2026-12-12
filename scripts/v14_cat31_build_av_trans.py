#!/usr/bin/env python3
"""Build 20 Pre-Synced Audio+Visual Transition Impact Kits (av_trans_01..20.mp4)
and co-located .meta.json sidecars in:
31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import wave
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np

sys.dont_write_bytecode = True
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from v14_cat31_av_synth import make_grid, render_frame, synthesize_av_audio  # noqa: E402

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
CAT31_NAME = "31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件"
CAT31 = ROOT / CAT31_NAME
FFMPEG = "/opt/homebrew/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"
FPS = 60

# (idx, zh_name, en_slug, aspect, dur, peak_f, bpm, style, audio_kind, c1, c2, moods, scenes, genres)
AV_SPECS: list[tuple[Any, ...]] = [
    (1, "极速光刃闪白冲击套件", "LaserBladeFlash", "9:16", 1.2, 36, 128, "laser_blade", "laser",
     (0.15, 0.85, 1.0), (0.85, 0.98, 1.0), ["高能爆发", "卡点锐利", "科技锋芒"], ["快节奏卡点", "竖屏反转", "科技片头"], ["douyin_short", "short_drama_9x16", "tech_review_9x16"]),
    (2, "赛博故障RGB电弧冲击套件", "CyberGlitchArc", "9:16", 1.3, 39, 140, "cyber_glitch", "cyber",
     (0.10, 0.92, 1.0), (1.0, 0.16, 0.72), ["赛博潮流", "高能电子", "视觉冲击"], ["赛博悬疑", "极限卡点", "故障转场"], ["douyin_short", "scifi_cyberpunk", "short_drama_9x16"]),
    (3, "黑金流光脉冲重击套件", "BlackGoldPulseHit", "9:16", 1.4, 42, 122, "gold_pulse", "gold",
     (1.0, 0.78, 0.28), (1.0, 0.93, 0.65), ["奢华尊贵", "仪式高光", "质感流畅"], ["高奢电商", "黑金开场", "品牌宣传"], ["luxury_tvc", "ecommerce_promo", "short_drama_9x16"]),
    (4, "胶片过曝灼烧闪切套件", "FilmBurnFlashCut", "9:16", 1.3, 39, 112, "film_burn", "film",
     (1.0, 0.42, 0.10), (1.0, 0.82, 0.35), ["复古胶片", "情绪炙热", "电影质感"], ["回忆闪回", "都市短剧", "旅拍剪辑"], ["short_drama_9x16", "cinematic_vlog", "emotional_drama"]),
    (5, "中心冲击波光环震荡套件", "ShockwaveRingImpact", "9:16", 1.4, 42, 132, "shockwave", "shock",
     (0.20, 0.68, 1.0), (0.68, 0.35, 1.0), ["震撼爆发", "力量节奏", "高燃紧凑"], ["动作对决", "预告重击", "卡点切镜"], ["douyin_short", "action_trailer", "gaming_montage"]),
    (6, "分形闪电霹雳闪白套件", "LightningCrackFlash", "9:16", 1.2, 36, 145, "lightning", "lightning",
     (0.35, 0.75, 1.0), (0.85, 0.92, 1.0), ["霹雳高燃", "极致紧凑", "强冲突感"], ["悬疑惊雷", "极限反转", "燃向快剪"], ["short_drama_9x16", "douyin_short", "action_trailer"]),
    (7, "棱镜彩虹折射横扫套件", "PrismRainbowSweep", "9:16", 1.5, 45, 124, "prism_sweep", "prism",
     (0.98, 0.45, 0.82), (0.28, 0.88, 1.0), ["时尚灵动", "炫彩通透", "潮流质感"], ["美妆好物", "潮流时尚", "旅拍Vlog"], ["douyin_short", "ecommerce_promo", "cinematic_vlog"]),
    (8, "炽焰星火旋涡爆发套件", "EmberVortexBurst", "9:16", 1.5, 45, 136, "ember_vortex", "fire",
     (1.0, 0.34, 0.08), (1.0, 0.76, 0.22), ["炽烈燃向", "史诗张力", "高潮爆发"], ["武侠仙侠", "高潮转折", "预告片剪辑"], ["guofeng_xianxia", "action_trailer", "short_drama_9x16"]),
    (9, "星际曲速流光拉伸套件", "WarpStreakJump", "9:16", 1.4, 42, 128, "warp_streak", "holo",
     (0.18, 0.55, 1.0), (0.55, 0.92, 1.0), ["星际穿越", "速度失重", "科幻未来"], ["科幻时空", "数码发布", "极速转场"], ["scifi_cyberpunk", "tech_review_9x16", "douyin_short"]),
    (10, "冰晶极光柔光幕帘套件", "AuroraCrystalVeil", "9:16", 1.6, 48, 96, "aurora_veil", "aurora",
     (0.16, 0.92, 0.72), (0.45, 0.55, 1.0), ["梦幻空灵", "治愈唯美", "柔光衔接"], ["自然空镜", "昼夜延时", "情感抒情"], ["cinematic_vlog", "emotional_drama", "documentary_culture"]),
    (11, "横屏变形镜头蓝光横扫套件", "AnamorphicFlareSweep", "16:9", 1.4, 42, 120, "anamorphic_flare", "cinema",
     (0.16, 0.52, 1.0), (0.72, 0.94, 1.0), ["电影宽银幕", "冷峻大气", "科技光晕"], ["电影预告", "科技发布", "横屏科普"], ["wechat_mid_16x9", "tech_review_16x9", "cinema_trailer"]),
    (12, "横屏胶片漏光琥珀烧灼套件", "CinemaLightLeakBurn", "16:9", 1.5, 45, 108, "film_burn", "film",
     (1.0, 0.48, 0.14), (1.0, 0.85, 0.42), ["温暖胶片", "人文叙事", "时光穿梭"], ["人文纪录片", "情感闪回", "电影感Vlog"], ["documentary_culture", "cinematic_vlog", "wechat_mid_16x9"]),
    (13, "横屏全息激光矩阵扫描套件", "HoloLaserGridImpact", "16:9", 1.3, 39, 126, "holo_grid", "holo",
     (0.10, 0.92, 0.95), (0.35, 0.62, 1.0), ["精密数据", "全息未来", "干练锐利"], ["数据科普", "财经解说", "硬件发布"], ["knowledge_explainer", "tech_review_16x9", "bilibili_16x9"]),
    (14, "横屏极速甩镜光流模糊套件", "WhipPanLightStreak", "16:9", 1.2, 36, 135, "whip_pan", "laser",
     (0.32, 0.78, 1.0), (1.0, 0.72, 0.35), ["动感高速", "利落切镜", "明快节奏"], ["商业快剪", "产品展示", "高能混剪"], ["bilibili_16x9", "youtube_landscape", "ecommerce_promo"]),
    (15, "横屏史诗黑金星芒爆发套件", "EpicGoldStarburst", "16:9", 1.6, 48, 132, "gold_pulse", "gold",
     (1.0, 0.76, 0.22), (1.0, 0.95, 0.68), ["宏大史诗", "尊贵辉煌", "震撼落版"], ["史诗预告", "品牌片头", "年度盛典"], ["cinema_trailer", "luxury_tvc", "brand_opener"]),
    (16, "横屏赛博故障频谱撕裂套件", "CyberSpectrumTear", "16:9", 1.3, 39, 142, "cyber_glitch", "cyber",
     (0.12, 0.95, 0.95), (1.0, 0.18, 0.68), ["电子脉动", "赛博高压", "硬核故障"], ["电竞高燃", "赛博悬疑", "AI科技"], ["scifi_cyberpunk", "gaming_montage", "bilibili_16x9"]),
    (17, "横屏仙侠玉光流云穿幕套件", "JadeCloudFlash", "16:9", 1.5, 45, 92, "jade_cloud", "jade",
     (0.24, 0.88, 0.78), (0.94, 0.96, 0.88), ["东方雅韵", "仙侠飘逸", "诗意留白"], ["国风山水", "古风章节", "文化纪录片"], ["guofeng_xianxia", "documentary_culture", "wechat_mid_16x9"]),
    (18, "横屏双侧能量幕帘对撞套件", "DualCurtainCollide", "16:9", 1.4, 42, 128, "dual_curtain", "shock",
     (1.0, 0.28, 0.45), (0.18, 0.80, 1.0), ["双边对决", "能量碰撞", "节奏爆发"], ["对比评测", "多屏切换", "高能反转"], ["tech_review_16x9", "bilibili_16x9", "action_trailer"]),
    (19, "横屏霓虹散景流光漫溢套件", "NeonBokehFlood", "16:9", 1.5, 45, 118, "neon_bokeh", "prism",
     (1.0, 0.32, 0.68), (0.22, 0.85, 1.0), ["都市霓虹", "浪漫氛围", "柔和转场"], ["夜景旅拍", "复古港风", "时尚短片"], ["cinematic_vlog", "emotional_drama", "youtube_landscape"]),
    (20, "横屏星云超新星震荡闪切套件", "SupernovaShockCut", "16:9", 1.6, 48, 150, "supernova", "supernova",
     (0.52, 0.28, 1.0), (0.28, 0.86, 1.0), ["宇宙史诗", "超新星爆发", "终极高潮"], ["科幻大片", "预告片高潮", "星际转场"], ["scifi_cyberpunk", "cinema_trailer", "youtube_landscape"]),
]


def _write_wav(path: Path, stereo: np.ndarray, sr: int = 48000) -> None:
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _measure_encoded_mp4(mp4_path: Path) -> dict[str, Any]:
    """Measure true visual_cut_peak_sec, luma_start/end/max, colors, and audio sync_peak_sec."""
    info = json.loads(subprocess.check_output(
        [FFPROBE, "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(mp4_path)]
    ))
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    w, h = int(v["width"]), int(v["height"])
    fr = v.get("avg_frame_rate", "60/1").split("/")
    fps = round(float(fr[0]) / max(float(fr[1]), 1.0), 3)
    dur = round(float(v.get("duration") or info["format"]["duration"]), 3)

    # Full-clip luma curve at 64x36
    raw_y = subprocess.check_output([
        FFMPEG, "-v", "error", "-i", str(mp4_path),
        "-vf", "scale=64:36,format=gray", "-f", "rawvideo", "-"
    ])
    n_f = len(raw_y) // (64 * 36)
    frames = np.frombuffer(raw_y[: n_f * 64 * 36], dtype=np.uint8).reshape(n_f, 36, 64)
    lumas = frames.mean(axis=(1, 2))
    peak_idx = int(np.argmax(lumas))
    vpeak_sec = round(peak_idx / fps, 3)

    # Dominant colors from peak-2 frame (shows signature color tint right before white-out)
    col_t = max(0.05, (peak_idx - 3) / fps)
    raw_rgb = subprocess.check_output([
        FFMPEG, "-v", "error", "-ss", f"{col_t:.3f}", "-i", str(mp4_path),
        "-vframes", "1", "-vf", "scale=96:96:force_original_aspect_ratio=decrease,format=rgb24",
        "-f", "rawvideo", "-"
    ])
    rgb = np.frombuffer(raw_rgb, dtype=np.uint8).reshape(-1, 3)
    bright = rgb[rgb.mean(axis=1) > 22]
    pix = bright if len(bright) > 10 else rgb
    q = np.clip((pix // 16) * 16 + 8, 0, 255).astype(np.uint8)
    packed = (q[:, 0].astype(np.int32) << 16) | (q[:, 1].astype(np.int32) << 8) | q[:, 2].astype(np.int32)
    vals, counts = np.unique(packed, return_counts=True)
    order = np.argsort(-counts)
    hexes = []
    for idx in order[:4]:
        c = int(vals[idx])
        hexes.append(f"#{(c >> 16) & 255:02X}{(c >> 8) & 255:02X}{c & 255:02X}")
    rm = pix.mean(axis=0)
    temp = "warm" if (rm[0] - rm[2]) >= 14 else ("cool" if (rm[2] - rm[0]) >= 14 else "neutral")

    # Audio peak via exact 16kHz 25ms-window / 5ms-hop RMS
    sr = 16000
    raw_a = subprocess.check_output([
        FFMPEG, "-v", "error", "-i", str(mp4_path), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"
    ])
    samp = np.frombuffer(raw_a, dtype=np.int16).astype(np.float32) / 32768.0
    rms_db = round(20.0 * math.log10(max(float(np.sqrt(np.mean(samp * samp))), 1e-6)), 2)
    peak_db = round(20.0 * math.log10(max(float(np.max(np.abs(samp))), 1e-6)), 2)
    win, hop = 400, 80
    sq = samp * samp
    cs = np.concatenate([[0.0], np.cumsum(sq)])
    starts = np.arange(0, max(1, len(samp) - win), hop)
    w_rms = np.sqrt(np.maximum((cs[starts + win] - cs[starts]) / win, 0.0))
    apeak_sec = round(float((starts[int(np.argmax(w_rms))] + win * 0.5) / sr), 3)
    offset_ms = round((apeak_sec - vpeak_sec) * 1000.0, 2)

    return {
        "file_size_bytes": mp4_path.stat().st_size,
        "width": w,
        "height": h,
        "aspect_ratio": "9:16" if h > w else "16:9",
        "fps": fps,
        "duration_sec": dur,
        "video_codec": v["codec_name"],
        "video_profile": v.get("profile", "High"),
        "pix_fmt": v["pix_fmt"],
        "color_space": v.get("color_space", "bt709"),
        "color_range": v.get("color_range", "tv"),
        "has_audio": True,
        "audio_codec": a["codec_name"],
        "audio_sample_rate": int(a["sample_rate"]),
        "audio_channels": int(a["channels"]),
        "frame_count": int(n_f),
        "luma_start": round(float(lumas[0]), 2),
        "luma_end": round(float(lumas[-1]), 2),
        "luma_max": round(float(lumas[peak_idx]), 2),
        "mean_luma": round(float(lumas.mean()), 2),
        "peak_frame_index": peak_idx,
        "visual_cut_peak_sec": vpeak_sec,
        "sync_peak_sec": apeak_sec,
        "av_sync_offset_ms": offset_ms,
        "audio_rms_db": rms_db,
        "audio_peak_db": peak_db,
        "dominant_hex_colors": hexes,
        "color_temp_feel": temp,
    }


def _build_one(spec: tuple[Any, ...]) -> dict[str, Any]:
    (idx, zh, slug, aspect, dur, peak_f, bpm, style, akind, c1, c2, moods, scenes, genres) = spec
    out_w, out_h = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    rw, rh = out_w // 2, out_h // 2
    tag = "9x16" if aspect == "9:16" else "16x9"
    fname = f"av_trans_{idx:02d}_{zh}_{slug}_{tag}_60fps.mp4"
    out_mp4 = CAT31 / fname
    n_frames = int(round(dur * FPS))
    target_peak_sec = peak_f / float(FPS)

    with tempfile.TemporaryDirectory(prefix=f"avt_{idx:02d}_") as td:
        td_p = Path(td)
        v_only = td_p / "v.mp4"
        wav_p = td_p / "a.wav"

        # 1) Render pure-black Screen-ready 60fps H.264 BT.709 video stream
        g = make_grid(rw, rh, seed=3100 + idx)
        cmd_v = [
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{rw}x{rh}", "-r", str(FPS), "-i", "-",
            "-vf", f"scale={out_w}:{out_h}:flags=lanczos,format=yuv420p",
            "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.2",
            "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-r", str(FPS), str(v_only),
        ]
        proc = subprocess.Popen(cmd_v, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        for fi in range(n_frames):
            frm = render_frame(style, fi, n_frames, peak_f, c1, c2, g)
            proc.stdin.write(frm.tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"Video encode failed for {fname}")

        # 2) Synthesize audio & closed-loop sub-frame sync calibration (<= 10ms)
        shift = 0.0
        mt: dict[str, Any] = {}
        for attempt in range(3):
            stereo = synthesize_av_audio(akind, dur, target_peak_sec, seed=3100 + idx, shift_sec=shift)
            _write_wav(wav_p, stereo, sr=48000)
            subprocess.run([
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(v_only), "-i", str(wav_p),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                "-movflags", "+faststart", "-t", f"{dur:.4f}", str(out_mp4),
            ], check=True)
            mt = _measure_encoded_mp4(out_mp4)
            err = mt["sync_peak_sec"] - mt["visual_cut_peak_sec"]
            if abs(err) <= 0.010:
                break
            shift -= err

        if abs(mt["av_sync_offset_ms"]) >= 20.0:
            raise RuntimeError(f"AV sync out of spec for {fname}: {mt['av_sync_offset_ms']}ms")

    mt["bpm"] = bpm
    mt["target_peak_frame"] = peak_f
    mt["sub_frame_synced"] = abs(mt["av_sync_offset_ms"]) <= 16.7

    rel = f"{CAT31_NAME}/{fname}"
    vpk = mt["visual_cut_peak_sec"]
    apk = mt["sync_peak_sec"]
    off_ms = mt["av_sync_offset_ms"]
    cut_demo = round(max(0.0, 3.0 - vpk), 3)
    snippet = (
        f"/opt/homebrew/bin/ffmpeg -i cut_ab.mp4 -itsoffset {cut_demo:.3f} -i \"{rel}\" "
        f"-filter_complex \"[0:v]format=gbrp[bv];[1:v]format=gbrp[tv];"
        f"[bv][tv]blend=all_mode=screen:eof_action=pass,format=yuv420p[v];"
        f"[0:a][1:a]amix=inputs=2:duration=first:normalize=0[a]\" "
        f"-map \"[v]\" -map \"[a]\" -c:v libx264 -pix_fmt yuv420p -c:a aac -ar 48000 out_av_trans.mp4"
    )
    meta = {
        "schema_version": "1.0",
        "asset_id": f"cat31_av_trans_{idx:02d}_{slug.lower()}_{tag}",
        "file_name": fname,
        "relative_path": rel,
        "category": CAT31_NAME,
        "subcategory": "presynced_av_transition_kit",
        "asset_type": "video_av_transition_kit",
        "summary_zh": (
            f"{aspect} 60fps 帧级声画同步纯黑底 Screen 叠加转场套件「{zh}」（{dur:.1f}s，推荐 {bpm} BPM）："
            f"实测视觉闪爆峰值 {vpk:.3f}s（第 {mt['peak_frame_index']} 帧），"
            f"定制 48kHz 立体声铺垫+重击音效峰值 {apk:.3f}s，声画误差仅 {off_ms:+.1f} ms（< 1 帧）。"
        ),
        "summary_en": (
            f"{aspect} 60fps sub-frame-synced pure-black Screen-blend AV transition kit '{slug}' "
            f"({dur:.1f}s, rec {bpm} BPM): visual peak {vpk:.3f}s, audio peak {apk:.3f}s "
            f"(offset {off_ms:+.1f} ms, <1 frame) with bespoke 48kHz stereo riser+hit+whoosh."
        ),
        "ai_director_notes_zh": (
            f"硬切点 t_cut 前移 {vpk:.3f}s 叠放本素材（Screen 滤色去纯黑底）并直接混入自带音轨，"
            f"声画瞬态误差 {off_ms:+.1f} ms，无需再手工二次对点；适配 {bpm} BPM 附近卡点剪辑。"
        ),
        "when_to_use_zh": f"适合 {aspect} 高精度卡点切镜、情绪反转与一键音画同步转场，直接调用 ai_timeline_renderer.py 即可自动对齐。",
        "avoid_when_zh": f"画幅锁定 {aspect} 切勿跨横竖屏硬拉；避免叠在全白高曝镜头上，硬切点偏离 {vpk:.3f}s 超过 ±0.05s 会削弱卡点冲击。",
        "narrative_role": "presynced_av_transition",
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": "screen_blend",
            "has_alpha": False,
            "loopable": False,
            "recommended_gain_db": -8.0,
            "ffmpeg_snippet": snippet,
        },
        "measured_tech": mt,
    }
    meta_p = Path(f"{out_mp4}.meta.json")
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "file": fname,
        "aspect": aspect,
        "dur": mt["duration_sec"],
        "vpeak": vpk,
        "apeak": apk,
        "offset_ms": off_ms,
        "luma_se": (mt["luma_start"], mt["luma_end"], mt["luma_max"]),
    }


def main() -> int:
    CAT31.mkdir(parents=True, exist_ok=True)
    results = []
    with ProcessPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(_build_one, sp) for sp in AV_SPECS]
        for fut in as_completed(futs):
            results.append(fut.result())
    results.sort(key=lambda r: r["file"])
    for r in results:
        print(json.dumps(r, ensure_ascii=False))
    max_off = max(abs(r["offset_ms"]) for r in results)
    print(f"DONE {len(results)}/20 av_trans MP4s + sidecars | max_abs_av_offset_ms={max_off:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
