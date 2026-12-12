#!/usr/bin/env python3
"""Generate per-asset AI-editing sidecar metadata (.meta.json) for:
- 03_transitions_视频转场/ (100 MP4 files)
- 04_animations_动画特效/ (100 MP4 + 25 Alpha WebM = 125 files)
Also exposes shared measurement & semantic helpers for v13_meta_09_11_13_motion.py.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
FFPROBE = "/opt/homebrew/bin/ffprobe"
FFMPEG = "/opt/homebrew/bin/ffmpeg"

THEME_RULES: list[tuple[tuple[str, ...], list[str], list[str], list[str], str]] = [
    (("水墨", "墨", "笔触", "山水", "宣纸", "竹影", "泼墨", "丹青", "卷轴"),
     ["东方意境", "诗意克制", "水墨晕染", "古典留白"],
     ["古风剧场", "文化纪录片", "仙侠转场", "国潮视觉"],
     ["guofeng_xianxia", "documentary_culture", "short_drama_9x16", "wechat_mid_16x9"],
     "东方水墨国风"),
    (("仙侠", "法阵", "青霜剑", "灵石", "香炉", "莲花", "玉佩", "八卦", "宝塔", "宫灯", "红灯笼", "亭台", "月洞门", "石阶", "窗棂", "古风", "古典", "青花瓷", "竹简", "折扇", "敦煌"),
     ["古风雅致", "仙侠神秘", "东方史诗", "仪式感"],
     ["古装短剧", "仙侠剧集", "非遗文化", "国风片头"],
     ["guofeng_xianxia", "short_drama_9x16", "documentary_culture", "wechat_mid_16x9"],
     "古风仙侠国潮"),
    (("赛博", "故障", "RGB", "全息", "霓虹", "激光", "数据", "HUD", "雷达", "扫描", "电路", "脉冲", "EMP", "像素", "CRT", "VHS", "电视", "Matrix", "Holo", "Cyber", "Glitch"),
     ["科技前沿", "冷峻紧凑", "高能电子", "赛博潮流"],
     ["科技测评", "赛博悬疑", "数据科普", "快节奏卡点"],
     ["tech_review_16x9", "scifi_cyberpunk", "douyin_short", "bilibili_16x9"],
     "赛博科技故障"),
    (("胶片", "漏光", "老电影", "齿孔", "8毫米", "Super8", "过曝", "烧灼", "复古", "幻灯片", "快门", "片门", "怀旧", "暖褐", "打字机", "黑胶"),
     ["复古胶片", "怀旧温暖", "电影质感", "情绪留白"],
     ["回忆闪回", "情感叙事", "Vlog旅拍", "人文纪录片"],
     ["cinematic_vlog", "emotional_drama", "documentary_culture", "wechat_mid_16x9"],
     "复古电影胶片"),
    (("火焰", "烈焰", "火星", "余烬", "燃烧", "火环", "炽焰", "熔岩", "爆炸", "闪电", "雷电", "电弧", "电流", "冲击波", "碎裂", "速度线", "能量"),
     ["高能爆发", "冲突激烈", "燃向热血", "强冲击力"],
     ["高潮反转", "动作对决", "情绪爆发", "预告片剪辑"],
     ["short_drama_9x16", "action_trailer", "douyin_short", "gaming_montage"],
     "高能火焰雷电冲击"),
    (("鎏金", "金色", "香槟", "金箔", "金沙", "黑金", "皇冠", "奖杯", "钻石", "星芒", "奢华", "红丝绒", "丝带", "宝石", "金币"),
     ["奢华尊贵", "精致璀璨", "仪式高光", "商业高级感"],
     ["品牌宣传", "高端电商", "颁奖片头", "都市爽剧"],
     ["luxury_tvc", "ecommerce_promo", "short_drama_9x16", "brand_opener"],
     "黑金奢华星芒"),
    (("樱花", "桃花", "花瓣", "红梅", "银杏", "红枫", "蒲公英", "萤火虫", "飘雪", "雪花", "暴风雪", "细雨", "雨丝", "雨滴", "水珠", "冰霜", "冰晶", "极光", "星尘", "银河", "星轨", "云雾", "烟雾", "水波", "气泡", "焦散", "彩虹", "散景", "烛火", "丁达尔", "微尘"),
     ["自然氛围", "浪漫治愈", "细腻光影", "情绪渲染"],
     ["自然空镜", "情感抒情", "季节交代", "唯美氛围层"],
     ["emotional_drama", "cinematic_vlog", "short_drama_9x16", "wechat_mid_16x9"],
     "自然气象光影氛围"),
    (("倒计时", "字幕条", "标题底卡", "进度条", "步骤", "频谱", "声波", "遮幅", "分屏", "下划线", "标注", "取景器", "片头", "片尾", "章节", "对比", "点赞", "播放键", "徽章", "边框"),
     ["节奏明快", "信息清晰", "专业包装", "强引导性"],
     ["开场定版", "章节切换", "知识科普", "自媒体互动包装"],
     ["knowledge_explainer", "wechat_mid_16x9", "douyin_short", "bilibili_16x9"],
     "动效包装与信息组件"),
]


def aspect_str(w: int, h: int) -> str:
    if not w or not h:
        return "unknown"
    r = w / h
    if abs(r - 16 / 9) < 0.04:
        return "16:9"
    if abs(r - 9 / 16) < 0.04:
        return "9:16"
    if abs(r - 1.0) < 0.04:
        return "1:1"
    g = math.gcd(w, h)
    return f"{w // g}:{h // g}"


def parse_fps(rate_str: str) -> float:
    if not rate_str or rate_str == "0/0":
        return 30.0
    if "/" in rate_str:
        a, b = rate_str.split("/", 1)
        return round(float(a) / max(float(b), 1.0), 3)
    return round(float(rate_str), 3)


def probe_video(path: Path) -> dict[str, Any]:
    out = subprocess.check_output(
        [FFPROBE, "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(path)]
    )
    info = json.loads(out)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    w = int(v.get("width") or 0)
    h = int(v.get("height") or 0)
    fps = parse_fps(v.get("avg_frame_rate") or v.get("r_frame_rate") or "30/1")
    dur = float(v.get("duration") or info.get("format", {}).get("duration") or 0.0)
    tags = v.get("tags") or {}
    alpha_mode = str(tags.get("alpha_mode", ""))
    is_webm_alpha = path.suffix.lower() == ".webm" and (alpha_mode == "1" or "yuva" in str(v.get("pix_fmt", "")))
    pix_fmt = "yuva420p" if is_webm_alpha else str(v.get("pix_fmt") or "yuv420p")
    return {
        "file_size_bytes": path.stat().st_size,
        "width": w,
        "height": h,
        "aspect_ratio": aspect_str(w, h),
        "fps": fps,
        "duration_sec": round(dur, 3),
        "video_codec": str(v.get("codec_name") or ""),
        "pix_fmt": pix_fmt,
        "alpha_mode": alpha_mode if alpha_mode else None,
        "has_audio": a is not None,
        "audio_codec": str(a.get("codec_name")) if a else None,
        "audio_sample_rate": int(a.get("sample_rate")) if a and a.get("sample_rate") else None,
        "audio_channels": int(a.get("channels")) if a and a.get("channels") else None,
    }


def measure_audio_peak(path: Path) -> dict[str, float]:
    sr = 16000
    raw = subprocess.check_output(
        [FFMPEG, "-v", "quiet", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"]
    )
    if not raw:
        return {"sync_peak_sec": 0.0, "audio_rms_db": -96.0, "audio_peak_db": -96.0}
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    rms = float(np.sqrt(np.mean(samples * samples)))
    peak = float(np.max(np.abs(samples)))
    rms_db = round(20.0 * math.log10(max(rms, 1e-6)), 2)
    peak_db = round(20.0 * math.log10(max(peak, 1e-6)), 2)
    win = 400  # 25ms
    hop = 80   # 5ms
    if len(samples) <= win:
        peak_sec = round(float(np.argmax(np.abs(samples))) / sr, 3)
    else:
        sq = samples * samples
        cs = np.concatenate([[0.0], np.cumsum(sq)])
        starts = np.arange(0, len(samples) - win, hop)
        win_rms = np.sqrt(np.maximum((cs[starts + win] - cs[starts]) / win, 0.0))
        best_idx = int(np.argmax(win_rms))
        peak_sec = round((starts[best_idx] + win * 0.5) / sr, 3)
    return {"sync_peak_sec": peak_sec, "audio_rms_db": rms_db, "audio_peak_db": peak_db}


def dominant_colors_from_rgb(pixels: np.ndarray, top_k: int = 4) -> list[str]:
    if pixels.size == 0:
        return ["#000000"]
    q = (pixels // 16) * 16 + 8
    q = np.clip(q, 0, 255).astype(np.uint8)
    packed = (q[:, 0].astype(np.int32) << 16) | (q[:, 1].astype(np.int32) << 8) | q[:, 2].astype(np.int32)
    vals, counts = np.unique(packed, return_counts=True)
    order = np.argsort(-counts)
    chosen: list[tuple[int, int, int]] = []
    for idx in order:
        c = int(vals[idx])
        rgb = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
        if all(sum((a - b) ** 2 for a, b in zip(rgb, prev)) >= 36 * 36 for prev in chosen):
            chosen.append(rgb)
            if len(chosen) >= top_k:
                break
    if len(chosen) < top_k:
        for idx in order:
            c = int(vals[idx])
            rgb = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
            if rgb not in chosen:
                chosen.append(rgb)
                if len(chosen) >= top_k:
                    break
    return [f"#{r:02X}{g:02X}{b:02X}" for r, g, b in chosen]


def temp_feel(rgb_mean: np.ndarray) -> str:
    diff = float(rgb_mean[0]) - float(rgb_mean[2])
    if diff >= 14.0:
        return "warm"
    if diff <= -14.0:
        return "cool"
    return "neutral"


def analyze_video_frame(
    path: Path, sample_sec: float, is_webm_alpha: bool, ignore_dark_bg: bool = False
) -> dict[str, Any]:
    cmd = [FFMPEG, "-v", "quiet"]
    if is_webm_alpha:
        cmd += ["-c:v", "libvpx-vp9"]
    cmd += ["-ss", f"{max(sample_sec, 0.0):.3f}", "-i", str(path), "-vframes", "1"]
    pix = "rgba" if is_webm_alpha else "rgb24"
    cmd += ["-vf", f"scale=160:90:force_original_aspect_ratio=decrease,format={pix}", "-f", "rawvideo", "-"]
    raw = subprocess.check_output(cmd)
    ch = 4 if is_webm_alpha else 3
    if not raw or len(raw) < ch:
        return {"dominant_hex_colors": ["#000000"], "mean_luma": 0.0, "color_temp_feel": "neutral"}
    arr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, ch)
    rgb = arr[:, :3]
    luma_all = 0.299 * rgb[:, 0] + 0.587 * rgb[:, 1] + 0.114 * rgb[:, 2]
    res: dict[str, Any] = {}
    if is_webm_alpha:
        alpha = arr[:, 3]
        mask = alpha >= 16
        res["midframe_transparent_ratio"] = round(float((~mask).mean()), 4)
        sample_rgb = rgb[mask] if int(mask.sum()) >= 20 else rgb
        res["mean_luma"] = round(float((0.299 * sample_rgb[:, 0] + 0.587 * sample_rgb[:, 1] + 0.114 * sample_rgb[:, 2]).mean()), 2)
    else:
        res["mean_luma"] = round(float(luma_all.mean()), 2)
        if ignore_dark_bg:
            lit = rgb.max(axis=1) > 22
            sample_rgb = rgb[lit] if int(lit.sum()) >= 20 else rgb
        else:
            sample_rgb = rgb
    res["dominant_hex_colors"] = dominant_colors_from_rgb(sample_rgb, 4)
    res["color_temp_feel"] = temp_feel(sample_rgb.mean(axis=0))
    return res


def analyze_transition_luma(path: Path, fps: float) -> dict[str, Any]:
    raw = subprocess.check_output(
        [FFMPEG, "-v", "quiet", "-i", str(path), "-vf", "scale=64:36,format=gray", "-f", "rawvideo", "-"]
    )
    arr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 36, 64)
    lumas = arr.mean(axis=(1, 2))
    n = len(lumas)
    start_l, end_l, max_l = float(lumas[0]), float(lumas[-1]), float(lumas.max())
    is_luma_matte = bool(end_l > 200.0 and start_l < 30.0)
    if is_luma_matte:
        thr = max(248.0, max_l * 0.985)
        full_idx = int(np.argmax(lumas >= thr))
        mid_idx = int(np.argmin(np.abs(lumas - 127.5)))
        peak_sec = round(full_idx / max(fps, 1.0), 3)
        return {
            "is_luma_matte": True,
            "frame_count": n,
            "luma_start": round(start_l, 2),
            "luma_end": round(end_l, 2),
            "luma_max": round(max_l, 2),
            "visual_cut_peak_sec": peak_sec,
            "matte_midpoint_50pct_sec": round(mid_idx / max(fps, 1.0), 3),
            "matte_full_white_sec": peak_sec,
        }
    peak_indices = np.where(lumas >= max_l * 0.985)[0]
    peak_idx = int(round(float(np.median(peak_indices)))) if len(peak_indices) else int(np.argmax(lumas))
    return {
        "is_luma_matte": False,
        "frame_count": n,
        "luma_start": round(start_l, 2),
        "luma_end": round(end_l, 2),
        "luma_max": round(max_l, 2),
        "visual_cut_peak_sec": round(peak_idx / max(fps, 1.0), 3),
        "peak_frame_index": peak_idx,
    }


def split_tokens(stem: str) -> tuple[str, str, str]:
    parts = stem.split("_")
    prefix = "_".join(parts[:2]) if len(parts) >= 2 else stem
    zh_parts = [p for p in parts[2:] if re.search(r"[\u4e00-\u9fff]", p) and p not in ("透明通道", "绿幕抠图", "黑底滤色")]
    en_parts = [p for p in parts[2:] if re.fullmatch(r"[A-Za-z][A-Za-z0-9]+", p) and p not in ("LumaMatte", "Matte", "1080p60", "60fps")]
    zh_label = " ".join(zh_parts) if zh_parts else stem
    en_raw = " ".join(en_parts) if en_parts else prefix
    en_label = re.sub(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", en_raw).strip()
    return prefix, zh_label, en_label


def classify_semantics(text: str, aspect: str) -> tuple[list[str], list[str], list[str], str]:
    moods: list[str] = []
    scenes: list[str] = []
    genres: list[str] = []
    style_zh = "通用影视视觉"
    for keys, m, s, g, label in THEME_RULES:
        if any(k.lower() in text.lower() for k in keys):
            if style_zh == "通用影视视觉":
                style_zh = label
            for x in m:
                if x not in moods:
                    moods.append(x)
            for x in s:
                if x not in scenes:
                    scenes.append(x)
            for x in g:
                if x not in genres:
                    genres.append(x)
    if not moods:
        moods = ["通用百搭", "节奏流畅", "影视质感", "专业制作"]
        scenes = ["通用短视频", "转场衔接", "画面氛围增强"]
    if aspect == "9:16":
        genres = [g for g in genres if "16x9" not in g and g != "youtube_landscape"]
        for g in ("short_drama_9x16", "douyin_short", "vertical_reels"):
            if g not in genres:
                genres.insert(0, g)
    elif aspect == "16:9":
        genres = [g for g in genres if "9x16" not in g and g != "vertical_reels"]
        for g in ("wechat_mid_16x9", "bilibili_16x9", "youtube_landscape"):
            if g not in genres:
                genres.insert(0, g)
    elif aspect == "1:1":
        for g in ("universal_overlay_1x1", "short_drama_9x16", "wechat_mid_16x9"):
            if g not in genres:
                genres.insert(0, g)
    return moods[:6], scenes[:6], genres[:6], style_zh


def temp_zh(feel: str) -> str:
    return {"warm": "偏暖色调", "cool": "偏冷色调"}.get(feel, "色温中性")


def write_meta(asset_path: Path, payload: dict[str, Any]) -> Path:
    meta_path = asset_path.parent / f"{asset_path.name}.meta.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return meta_path


def process_03_transition(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    prefix, zh, en = split_tokens(path.stem)
    tech = probe_video(path)
    luma = analyze_transition_luma(path, tech["fps"])
    is_matte = luma.pop("is_luma_matte")
    tech.update(luma)
    sample_t = tech.get("matte_midpoint_50pct_sec", tech["visual_cut_peak_sec"]) if is_matte else tech["visual_cut_peak_sec"]
    frame_info = analyze_video_frame(path, sample_t, False, ignore_dark_bg=not is_matte)
    tech.update(frame_info)
    if tech["has_audio"]:
        tech.update(measure_audio_peak(path))
    moods, scenes, genres, style_zh = classify_semantics(path.name, tech["aspect_ratio"])
    ar = tech["aspect_ratio"]
    dur = tech["duration_sec"]
    peak = tech["visual_cut_peak_sec"]
    audio_note = f"自带同步音效（峰值 {tech['sync_peak_sec']}s，RMS {tech['audio_rms_db']} dB）" if tech["has_audio"] else "无内置音轨（建议按峰值叠加 whoosh/hit 音效）"
    if is_matte:
        mode = "luma_matte"
        subcat = "luma_matte_transition"
        atype = "video_transition_luma_matte"
        mid50 = tech["matte_midpoint_50pct_sec"]
        snippet = (
            f'{FFMPEG} -i shot_a.mp4 -i shot_b.mp4 -i "{rel}" '
            f'-filter_complex "[1:v][2:v]alphamerge[b_masked];[0:v][b_masked]overlay=shortest=1:format=auto[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_transition.mp4'
        )
        summary_zh = f"{ar} 60fps {style_zh}亮度遮罩转场「{zh}」（时长 {dur}s），画面由纯黑平稳推进至纯白完成全屏显影，50% 过渡中点 {mid50}s、全白定格 {peak}s，{audio_note}。"
        summary_en = f"{ar} 60fps {en} black-to-white luma matte transition ({dur}s, 50% wipe at {mid50}s, full reveal at {peak}s; {'with sync audio' if tech['has_audio'] else 'silent'})."
        director_zh = f"将镜头A置于底轨、镜头B与本遮罩在转场区间（总长 {dur}s）执行 alphamerge 合成，使镜头B沿「{zh}」形态自然切入；如需配音效可将冲刺/翻页音效峰值对齐 50% 中点 {mid50}s。"
        when_zh = f"适合 {ar} 成片中场景切换、时间流逝、章节推进及「{style_zh}」叙事段落的平滑过渡。"
        avoid_zh = f"勿直接用滤色（Screen）叠加本文件（末尾为纯白会过曝）；{ar} 比例请勿直接硬拉伸至相反横竖屏。"
    else:
        mode = "screen_blend"
        subcat = "screen_overlay_transition"
        atype = "video_transition_screen_overlay"
        colors = "、".join(tech["dominant_hex_colors"][:3])
        offset = round(max(3.0 - peak, 0.0), 3)
        snippet = (
            f'{FFMPEG} -i cut_ab.mp4 -itsoffset {offset:.3f} -i "{rel}" '
            f'-filter_complex "[0:v][1:v]blend=all_mode=screen:eof_action=pass[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_transition.mp4'
        )
        summary_zh = f"{ar} 60fps {style_zh}黑底光效叠加转场「{zh}」（时长 {dur}s），实测视觉闪爆/遮挡峰值在 {peak}s（主色 {colors}，{temp_zh(tech['color_temp_feel'])}），{audio_note}。"
        summary_en = f"{ar} 60fps {en} black-backed screen-blend flash/VFX transition ({dur}s, visual cut peak at {peak}s, dominant colors {', '.join(tech['dominant_hex_colors'][:3])})."
        director_zh = f"将镜头A→镜头B硬切点精确对齐本素材第 {peak}s 峰值帧（{tech.get('peak_frame_index', 0)} 帧），混合模式设为 Screen（滤色）滤除纯黑底；{audio_note}。"
        when_zh = f"适合 {ar} 强节奏卡点切镜、高能反转、情绪爆发及「{style_zh}」无缝炫光衔接。"
        avoid_zh = f"勿在硬切点偏离 {peak}s 超过 ±0.08s（否则露馅）；勿在纯白极亮镜头上强叠高爆闪；{ar} 请勿跨横竖屏硬拉。"
    payload = {
        "schema_version": "1.0",
        "asset_id": f"{prefix}_mp4",
        "file_name": path.name,
        "relative_path": rel,
        "category": "03_transitions_视频转场",
        "subcategory": subcat,
        "asset_type": atype,
        "summary_zh": summary_zh,
        "summary_en": summary_en,
        "ai_director_notes_zh": director_zh,
        "when_to_use_zh": when_zh,
        "avoid_when_zh": avoid_zh,
        "narrative_role": "scene_transition",
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": mode,
            "has_alpha": False,
            "loopable": False,
            "recommended_gain_db": -10.0 if tech["has_audio"] else None,
            "ffmpeg_snippet": snippet,
        },
        "measured_tech": tech,
    }
    write_meta(path, payload)
    return rel


ANIM_EN_FALLBACK = {
    "anim_05": "Like Follow Triple Sticker",
    "anim_06": "Audio Spectrum Waveform Bars",
    "anim_15": "Chapter Reading Progress Bar",
}


def process_04_anim(path: Path, companions: dict[str, dict[str, str]]) -> str:
    rel = path.relative_to(ROOT).as_posix()
    prefix, zh, en = split_tokens(path.stem)
    is_webm = path.suffix.lower() == ".webm"
    pair = companions.get(prefix, {})
    if en == prefix and "mp4" in pair:
        _, _, mp4_en = split_tokens(Path(pair["mp4"]).stem)
        if mp4_en != prefix:
            en = mp4_en
    if en == prefix:
        en = ANIM_EN_FALLBACK.get(prefix, en)
    tech = probe_video(path)
    is_chroma = (not is_webm) and ("绿幕抠图" in path.name)
    is_matte = (not is_webm) and ("Matte" in path.name or "遮罩" in path.name)
    frame_info = analyze_video_frame(
        path, tech["duration_sec"] * 0.5, is_webm, ignore_dark_bg=(not is_webm and not is_chroma and not is_matte)
    )
    tech.update(frame_info)
    if tech["has_audio"]:
        tech.update(measure_audio_peak(path))
    if is_webm and "mp4" in pair:
        tech["companion_mp4_path"] = pair["mp4"]
    elif (not is_webm) and "webm" in pair:
        tech["companion_webm_path"] = pair["webm"]
    moods, scenes, genres, style_zh = classify_semantics(path.name, tech["aspect_ratio"])
    ar, dur = tech["aspect_ratio"], tech["duration_sec"]
    loopable = not any(k in path.name for k in ("倒计时", "Countdown", "点赞", "进度条", "遮罩", "Matte", "显影", "Reveal"))
    if is_webm:
        mode, has_alpha, subcat, atype = "alpha_over", True, "vfx_overlay_alpha_webm", "video_vfx_alpha"
        snippet = (
            f'{FFMPEG} -i base.mp4 -c:v libvpx-vp9 -i "{rel}" '
            f'-filter_complex "[0:v][1:v]overlay=0:0:shortest=1:format=auto[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_vfx.mp4'
        )
        mode_zh = f"VP9 透明通道直叠（实测中帧透明占比 {round(tech.get('midframe_transparent_ratio', 0.0)*100, 1)}%，免抠图）"
    elif is_chroma:
        mode, has_alpha, subcat, atype = "chroma_key", False, "vfx_overlay_chromakey_mp4", "video_vfx_chromakey"
        snippet = (
            f'{FFMPEG} -i base.mp4 -i "{rel}" '
            f'-filter_complex "[1:v]chromakey=0x00FE00:0.18:0.08[fg];[0:v][fg]overlay=0:0:shortest=1[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_vfx.mp4'
        )
        mode_zh = f"纯绿幕（#00FE00）色度抠像版，若剪辑引擎支持 VP9 Alpha 优先改用同伴透明文件 {pair.get('webm', '')}"
    elif is_matte:
        mode, has_alpha, subcat, atype = "luma_matte", False, "vfx_overlay_luma_matte_mp4", "video_vfx_luma_matte"
        snippet = (
            f'{FFMPEG} -i shot_a.mp4 -i shot_b.mp4 -i "{rel}" '
            f'-filter_complex "[1:v][2:v]alphamerge[b_m];[0:v][b_m]overlay=shortest=1:format=auto[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_matte.mp4'
        )
        mode_zh = "黑白亮度遮罩动画，通过 alphamerge 驱动前景/背景显影揭示"
    else:
        mode, has_alpha, subcat, atype = "screen_blend", False, "vfx_overlay_screen_mp4", "video_vfx_overlay"
        snippet = (
            f'{FFMPEG} -i base.mp4 -i "{rel}" '
            f'-filter_complex "[0:v][1:v]blend=all_mode=screen:all_opacity=0.85:shortest=1[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_vfx.mp4'
        )
        mode_zh = "纯黑底色叠加版，滤色（Screen）混合即可去除黑底保留光效粒子"
    colors = "、".join(tech["dominant_hex_colors"][:3])
    audio_note = f"自带音效（峰值 {tech['sync_peak_sec']}s）" if tech["has_audio"] else "纯画面无音轨"
    comp_note = f"；同款透明 WebM 伴侣：{pair['webm']}" if (not is_webm and "webm" in pair) else (f"；同款 MP4 兼容版：{pair['mp4']}" if (is_webm and "mp4" in pair) else "")
    payload = {
        "schema_version": "1.0",
        "asset_id": f"{prefix}_{'webm' if is_webm else 'mp4'}",
        "file_name": path.name,
        "relative_path": rel,
        "category": "04_animations_动画特效",
        "subcategory": subcat,
        "asset_type": atype,
        "summary_zh": f"{ar} {tech['fps']:.0f}fps {style_zh}动态特效层「{zh}」（{dur}s），{mode_zh}；主色调 {colors}（平均亮度 {tech['mean_luma']}，{temp_zh(tech['color_temp_feel'])}），{audio_note}{comp_note}。",
        "summary_en": f"{ar} {tech['fps']:.0f}fps {en} VFX overlay ({dur}s, mode={mode}, dominant colors {', '.join(tech['dominant_hex_colors'][:3])}).",
        "ai_director_notes_zh": f"作为顶层氛围/功能动效叠于主画面之上；{mode_zh}。{'FFmpeg 解码 WebM 透明层时必须在 -i 前加 -c:v libvpx-vp9。' if is_webm else '建议根据底片亮度将不透明度微调至 65%–90% 避免抢夺主体视线。'}",
        "when_to_use_zh": f"适合 {ar} 画面增强「{style_zh}」层次感、情绪烘托或节奏强调节点。",
        "avoid_when_zh": f"避免在画面已极度杂乱或高密度字幕区域满不透明度硬叠；{ar} 画幅勿直接拉伸至相反横竖屏。",
        "narrative_role": "vfx_atmosphere_overlay" if loopable else "vfx_accent_cue",
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": mode,
            "has_alpha": has_alpha,
            "loopable": loopable,
            "recommended_gain_db": -10.0 if tech["has_audio"] else None,
            "ffmpeg_snippet": snippet,
        },
        "measured_tech": tech,
    }
    write_meta(path, payload)
    return rel


def main() -> None:
    d03 = ROOT / "03_transitions_视频转场"
    d04 = ROOT / "04_animations_动画特效"
    files03 = sorted(p for p in d03.iterdir() if p.is_file() and p.suffix.lower() == ".mp4")
    files04 = sorted(p for p in d04.iterdir() if p.is_file() and p.suffix.lower() in (".mp4", ".webm"))
    companions: dict[str, dict[str, str]] = {}
    for p in files04:
        m = re.match(r"^(anim_\d+)_", p.name)
        if m:
            companions.setdefault(m.group(1), {})[p.suffix.lower().lstrip(".")] = p.relative_to(ROOT).as_posix()
    with ThreadPoolExecutor(max_workers=8) as ex:
        r03 = list(ex.map(process_03_transition, files03))
        r04 = list(ex.map(lambda p: process_04_anim(p, companions), files04))
    print(f"[v13_meta_03_04_vfx] Generated {len(r03)} for 03_, {len(r04)} for 04_ (total {len(r03)+len(r04)}).")


if __name__ == "__main__":
    main()
