#!/usr/bin/env python3
"""Generate co-located <filename>.meta.json sidecars for all 724 assets in 02_audio_音频素材/."""

from __future__ import annotations

import math
import re
import subprocess
import time
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from meta_schema_common import (
    FFMPEG,
    ROOT,
    extract_semantics,
    ffprobe_media,
    load_manifest_index,
    make_slug,
    write_meta_json,
)

CAT_DIR = "02_audio_音频素材"

SUBCAT_CFG: dict[str, dict[str, Any]] = {
    "full_tracks_完整结构长配乐_60s": {
        "asset_type": "audio_score_60s",
        "narrative_role": "score_60s",
        "gain_db": -20.0,
        "loopable": False,
        "vocals": False,
        "has_bpm": True,
        "dup_ext": True,
    },
    "bgm_背景音乐": {
        "asset_type": "audio_bgm_loop",
        "narrative_role": "ducked_bgm",
        "gain_db": -20.0,
        "loopable": True,
        "vocals": False,
        "has_bpm": True,
        "dup_ext": True,
    },
    "rhythm_drums_卡点鼓组与节拍循环": {
        "asset_type": "audio_drum_loop",
        "narrative_role": "beat_drum_loop",
        "gain_db": -14.0,
        "loopable": True,
        "vocals": False,
        "has_bpm": True,
        "dup_ext": False,
    },
    "stingers_and_logos_片头片尾音效标识": {
        "asset_type": "audio_stinger",
        "narrative_role": "cliffhanger_stinger",
        "gain_db": -10.0,
        "loopable": False,
        "vocals": False,
        "has_bpm": False,
        "dup_ext": False,
    },
    "ambience_自然环境底噪": {
        "asset_type": "audio_ambience",
        "narrative_role": "ambience_bed",
        "gain_db": -26.0,
        "loopable": True,
        "vocals": False,
        "has_bpm": False,
        "dup_ext": False,
    },
    "sfx_高频音效": {
        "asset_type": "audio_sfx",
        "narrative_role": "foley_sfx",
        "gain_db": -10.0,
        "loopable": False,
        "vocals": False,
        "has_bpm": False,
        "dup_ext": False,
    },
    "vo_配音钩子模板": {
        "asset_type": "audio_vo_template",
        "narrative_role": "voiceover_hook",
        "gain_db": -6.0,
        "loopable": False,
        "vocals": True,
        "has_bpm": False,
        "dup_ext": False,
    },
}


def _pcm_metrics(mono_sq: np.ndarray, peak_abs: float, sr: int, dur: float) -> tuple[float, float, float]:
    n = len(mono_sq)
    if n == 0 or sr <= 0:
        return -96.0, -96.0, 0.0
    rms = math.sqrt(float(np.mean(mono_sq)))
    rms_db = round(20.0 * math.log10(max(rms, 1e-6)), 2)
    peak_db = round(20.0 * math.log10(max(peak_abs, 1e-6)), 2)
    win = min(max(int(sr * 0.04), 32), max(1, n // 2))
    hop = max(1, int(sr * 0.005))
    cs = np.empty(n + 1, dtype=np.float64)
    cs[0] = 0.0
    np.cumsum(mono_sq, dtype=np.float64, out=cs[1:])
    starts = np.arange(0, max(1, n - win + 1), hop)
    wsum = cs[starts + win] - cs[starts]
    best_i = int(np.argmax(wsum))
    center = float(starts[best_i]) + win * 0.5
    sync_peak_sec = round(min(dur, center / sr), 3)
    return rms_db, peak_db, sync_peak_sec


def _measure_audio(path: Path) -> dict[str, Any]:
    ext = path.suffix.lower()
    if ext == ".wav":
        with wave.open(str(path), "rb") as wf:
            ch = wf.getnchannels()
            sw = wf.getsampwidth()
            sr = wf.getframerate()
            nf = wf.getnframes()
            raw = wf.readframes(nf)
        dur = round(nf / sr, 3) if sr else 0.0
        if sw == 2:
            arr = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
            codec = "pcm_s16le"
        elif sw == 4:
            arr = np.frombuffer(raw, dtype="<i4").astype(np.float32) / 2147483648.0
            codec = "pcm_s32le"
        elif sw == 3:
            b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
            vals = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
            vals = np.where(vals >= 0x800000, vals - 0x1000000, vals)
            arr = vals.astype(np.float32) / 8388608.0
            codec = "pcm_s24le"
        else:
            arr = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
            codec = "pcm_u8"
        if ch > 1 and len(arr) >= ch:
            arr2 = arr[: (len(arr) // ch) * ch].reshape(-1, ch)
            mono_sq = np.mean(arr2 * arr2, axis=1)
            peak_abs = float(np.max(np.abs(arr2)))
        else:
            mono_sq = arr * arr
            peak_abs = float(np.max(np.abs(arr))) if len(arr) else 0.0
        rms_db, peak_db, sync_peak = _pcm_metrics(mono_sq, peak_abs, sr, dur)
        return {
            "file_size_bytes": path.stat().st_size,
            "duration_sec": dur,
            "sample_rate": sr,
            "channels": ch,
            "audio_codec": codec,
            "rms_db": rms_db,
            "peak_db": peak_db,
            "sync_peak_sec": sync_peak,
        }

    # MP3 or other compressed audio via ffprobe + ffmpeg PCM decode
    probe = ffprobe_media(path)
    sr = probe.get("sample_rate") or 48000
    ch = probe.get("channels") or 2
    dur = probe.get("duration_sec", 0.0)
    res = subprocess.run(
        [
            FFMPEG, "-hide_banner", "-loglevel", "error",
            "-i", str(path), "-f", "s16le", "-acodec", "pcm_s16le",
            "-ar", str(sr), "-ac", str(ch), "pipe:1",
        ],
        capture_output=True, check=True,
    )
    arr = np.frombuffer(res.stdout, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1 and len(arr) >= ch:
        arr2 = arr[: (len(arr) // ch) * ch].reshape(-1, ch)
        mono_sq = np.mean(arr2 * arr2, axis=1)
        peak_abs = float(np.max(np.abs(arr2)))
    else:
        mono_sq = arr * arr
        peak_abs = float(np.max(np.abs(arr))) if len(arr) else 0.0
    if dur <= 0 and sr > 0:
        dur = round(len(mono_sq) / sr, 3)
    rms_db, peak_db, sync_peak = _pcm_metrics(mono_sq, peak_abs, sr, dur)
    return {
        "file_size_bytes": probe["file_size_bytes"],
        "duration_sec": dur,
        "sample_rate": sr,
        "channels": ch,
        "audio_codec": probe.get("audio_codec") or ext.lstrip("."),
        "rms_db": rms_db,
        "peak_db": peak_db,
        "sync_peak_sec": sync_peak,
    }


def _section_cues(bpm: float, dur_s: float) -> dict[str, list[float]]:
    """Exact bar-aligned 5-section cue map matching v11_score_engine.py."""
    bar_s = 240.0 / bpm
    total_bars = max(12, int((dur_s - 2.4) / bar_s))
    b_intro = max(2, round(8.0 / bar_s))
    b_groove = max(4, round(16.0 / bar_s))
    b_break = max(3, round(12.0 / bar_s))
    b_climax = max(4, total_bars - b_intro - b_groove - b_break - 1)
    if b_intro + b_groove + b_break + b_climax >= total_bars:
        b_climax = max(3, total_bars - b_intro - b_groove - b_break - 1)
    s0 = 0.0
    s1 = round(min(dur_s, b_intro * bar_s), 2)
    s2 = round(min(dur_s, (b_intro + b_groove) * bar_s), 2)
    s3 = round(min(dur_s, (b_intro + b_groove + b_break) * bar_s), 2)
    s4 = round(min(dur_s, (b_intro + b_groove + b_break + b_climax) * bar_s), 2)
    end = round(dur_s, 2)
    return {
        "intro": [s0, s1],
        "groove": [s1, s2],
        "breakdown": [s2, s3],
        "climax": [s3, s4],
        "outro": [s4, end],
    }


def _zh_subject(name: str) -> str:
    stem = Path(name).stem
    parts = stem.split("_")
    core = parts[2:] if len(parts) >= 3 and parts[1].isdigit() else parts
    kept = []
    for p in core:
        if re.fullmatch(r"\d+(?:\.\d+)?s", p, re.I):
            continue
        if re.fullmatch(r"\d+bpm", p, re.I):
            continue
        if re.fullmatch(r"\d+bar", p, re.I):
            continue
        kept.append(p)
    return "·".join(kept) if kept else stem


def _audio_ffmpeg(rel: str, subcat: str, gain_db: float, sync_peak: float, dur: float) -> str:
    if subcat == "full_tracks_完整结构长配乐_60s":
        return (
            f"{FFMPEG} -i video.mp4 -i '{rel}' "
            f"-filter_complex \"[1:a]volume={gain_db}dB,afade=t=in:st=0:d=0.4,afade=t=out:st={max(0.5, round(dur - 1.5, 2))}:d=1.5[bgm];"
            f"[0:a][bgm]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[aout]\" -map 0:v -map '[aout]' -c:v copy out.mp4"
        )
    if subcat in {"bgm_背景音乐", "ambience_自然环境底噪", "rhythm_drums_卡点鼓组与节拍循环"}:
        return (
            f"{FFMPEG} -i video.mp4 -stream_loop -1 -i '{rel}' "
            f"-filter_complex \"[1:a]volume={gain_db}dB,afade=t=in:st=0:d=0.3[bed];"
            f"[0:a][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[aout]\" -map 0:v -map '[aout]' -c:v copy out.mp4"
        )
    if subcat in {"sfx_高频音效", "stingers_and_logos_片头片尾音效标识"}:
        # Align sync_peak_sec to an example cut at t=3.0s -> delay = max(0, (3.0 - sync_peak) * 1000)
        delay_ms = max(0, int(round((3.0 - sync_peak) * 1000)))
        return (
            f"{FFMPEG} -i video.mp4 -i '{rel}' "
            f"-filter_complex \"[1:a]adelay={delay_ms}|{delay_ms},volume={gain_db}dB[fx];"
            f"[0:a][fx]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[aout]\" -map 0:v -map '[aout]' -c:v copy out.mp4"
        )
    # vo_配音钩子模板
    return (
        f"{FFMPEG} -i video.mp4 -i '{rel}' "
        f"-filter_complex \"[1:a]highpass=f=80,volume={gain_db}dB,acompressor=threshold=-18dB:ratio=3[vo];"
        f"[0:a][vo]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[aout]\" -map 0:v -map '[aout]' -c:v copy out.mp4"
    )


def _genre_fit_audio(subcat: str, name: str) -> list[str]:
    base = ["short_drama_9x16", "douyin_short", "wechat_mid_16x9"]
    if subcat == "full_tracks_完整结构长配乐_60s":
        base.append("episode_narrative_60s")
    elif subcat == "rhythm_drums_卡点鼓组与节拍循环":
        base.append("fast_cut_montage")
    elif subcat == "ambience_自然环境底噪":
        base.extend(["documentary_16x9", "healing_vlog"])
    elif subcat == "stingers_and_logos_片头片尾音效标识":
        base.append("episode_cliffhanger")
    elif subcat == "vo_配音钩子模板":
        base = ["short_drama_9x16", "douyin_short", "wechat_mid_16x9", "v1_vo_demo"]
    if any(k in name for k in ("古风", "仙侠", "国风", "武侠", "古筝", "笛", "二胡", "战鼓")):
        base.append("costume_xianxia")
    if any(k in name for k in ("赛博", "科技", "故障", "电子", "电流")):
        base.append("tech_scifi")
    return list(dict.fromkeys(base))[:6]


def process_one(p: Path, manifest: dict[str, dict[str, Any]]) -> str:
    rel = p.relative_to(ROOT).as_posix()
    subcat = p.parent.name
    cfg = SUBCAT_CFG[subcat]
    m_item = manifest.get(rel, {})
    tech = _measure_audio(p)
    dur = tech["duration_sec"]
    sync_peak = tech["sync_peak_sec"]
    rms_db, peak_db = tech["rms_db"], tech["peak_db"]
    gain_db = cfg["gain_db"]

    m_bpm = re.search(r"(\d{2,3})bpm", p.name, re.I)
    bpm = int(m_bpm.group(1)) if m_bpm else None
    bar_s = round(240.0 / bpm, 4) if bpm else None
    tech["bpm"] = bpm
    tech["bar_duration_sec"] = bar_s

    if subcat == "full_tracks_完整结构长配乐_60s" and bpm:
        tech["section_cues_sec"] = _section_cues(bpm, dur)
    else:
        tech["section_cues_sec"] = None

    # Link companion WAV/MP3 if present
    other_ext = ".wav" if p.suffix.lower() == ".mp3" else ".mp3"
    comp_path = p.with_suffix(other_ext)
    if comp_path.exists():
        tech["companion_audio_path"] = comp_path.relative_to(ROOT).as_posix()

    zh_subj = _zh_subject(p.name)
    sem = extract_semantics(p.name, m_item.get("usage", ""))
    en_core = ", ".join(sem["en_terms"][:4]) if sem["en_terms"] else subcat.split("_")[0]
    fmt_tag = "无损母带 WAV" if p.suffix.lower() == ".wav" else "轻量分发 MP3"
    is_underbed = "铺底版" in p.name or "Underbed" in p.name

    if subcat == "full_tracks_完整结构长配乐_60s":
        cues = tech["section_cues_sec"]
        summary_zh = (
            f"60s 级五段完整结构纯音乐配乐「{zh_subj}」（{fmt_tag}，{dur}s，{bpm} BPM，每小节 {bar_s}s），"
            f"实测响度 RMS {rms_db} dBFS / 峰值 {peak_db} dBFS，能量峰值位于 {sync_peak}s；"
            f"含 Intro({cues['intro'][0]}-{cues['intro'][1]}s)/Groove/Breakdown/Climax({cues['climax'][0]}-{cues['climax'][1]}s)/Outro 完整起承转合。"
        )
        summary_en = (
            f"Full 5-section instrumental score ({en_core}, {p.suffix.lstrip('.').upper()}, {dur}s, {bpm} BPM, bar {bar_s}s); "
            f"measured RMS {rms_db} dBFS, peak {peak_db} dBFS at {sync_peak}s, no vocals."
        )
        director = (
            f"四轨混音归入配乐总线（推荐增益 {gain_db} dB）：将剧情开场钩子对齐 Intro，叙事铺陈落入 Groove，"
            f"对话反转对齐 Breakdown({cues['breakdown'][0]}s)，情绪爆发或爽点落入 Climax({cues['climax'][0]}s)，人声对白出现时使用侧链压缩闪避 4-6 dB。"
        )
        when_use = f"单集 45-60 秒 AI 短剧整集一轨到底配乐、中视频叙事起承转合、高能预告片完整情绪曲线铺底。"
        avoid = "非无缝循环素材，请勿直接粗暴首尾循环（如需延展请在 Outro 前交叉淡化）；对白密集段落切勿高于 -18 dB 掩盖人声清晰度。"
    elif subcat == "bgm_背景音乐":
        mix_note = "（已为口播人声预留中频凹槽的铺底版）" if is_underbed else ""
        summary_zh = (
            f"可无缝循环背景配乐「{zh_subj}」{mix_note}（{fmt_tag}，{dur}s，{bpm} BPM，每小节 {bar_s}s），"
            f"实测 RMS {rms_db} dBFS / 峰值 {peak_db} dBFS（峰值点 {sync_peak}s），纯音乐无人声。"
        )
        summary_en = (
            f"Loopable instrumental BGM ({en_core}, {p.suffix.lstrip('.').upper()}, {dur}s, {bpm} BPM, bar {bar_s}s); "
            f"measured RMS {rms_db} dBFS, peak {peak_db} dBFS, no vocals."
        )
        director = (
            f"作为情绪底轨以 {gain_db} dB 铺入并按 {bar_s}s 小节网格卡点切镜；支持 -stream_loop -1 长时循环，"
            f"接缝处加 0.15s 交叉淡化，口播/对白轨进入时自动 ducking 至 -24 dB。"
        )
        when_use = m_item.get("usage") or f"适合{zh_subj}对应情绪段落的连续垫乐、快节奏卡点混剪与短视频循环背景配乐。"
        avoid = "切勿与另一条带强旋律线的 BGM 叠加以免和声打架；请勿在无闪避处理下以 0 dB 覆盖人声对白。"
    elif subcat == "rhythm_drums_卡点鼓组与节拍循环":
        summary_zh = (
            f"纯打击乐卡点鼓组循环「{zh_subj}」（{dur}s，{bpm} BPM，每小节 {bar_s}s），"
            f"实测 RMS {rms_db} dBFS / 峰值 {peak_db} dBFS，主能量峰位于 {sync_peak}s，零旋律冲突。"
        )
        summary_en = (
            f"Loopable percussion & drum beat ({en_core}, {dur}s, {bpm} BPM, bar {bar_s}s); "
            f"measured RMS {rms_db} dBFS, peak {peak_db} dBFS at {sync_peak}s, pure rhythm no melody."
        )
        director = (
            f"卡点剪辑节拍骨架（推荐增益 {gain_db} dB）：按单拍 {round(60.0 / bpm, 3)}s 或半小节 {round(bar_s / 2, 3)}s 精准切镜，"
            f"可直接叠在纯氛围 Pad/环境音或无鼓 BGM 上拉升紧迫感，无需担心调性冲突。"
        )
        when_use = "抖音极速卡点变装/武器展示/爽剧打斗/悬疑追逐快剪，或为静态空镜快速赋予律动推进力。"
        avoid = "避免与已含重型鼓组的满编 BGM 同轨叠加导致低频相撞浑浊；抒情慢镜头中慎用高 BPM 鼓组。"
    elif subcat == "stingers_and_logos_片头片尾音效标识":
        summary_zh = (
            f"片头/片尾/集尾重音标识「{zh_subj}」（{dur}s），实测主冲击峰值精准位于 {sync_peak}s，"
            f"RMS {rms_db} dBFS / 峰值 {peak_db} dBFS，自带自然混响拖尾。"
        )
        summary_en = (
            f"Impact stinger / audio logo ({en_core}, {dur}s) with measured sync peak at {sync_peak}s; "
            f"RMS {rms_db} dBFS, peak {peak_db} dBFS, natural decay tail."
        )
        director = (
            f"帧级对齐指令（推荐增益 {gain_db} dB）：将本文件 {sync_peak}s 处峰值严格对齐黑屏切点、片名 Logo 弹出帧或『未完待续』印章落定帧，"
            f"计算公式 adelay = max(0, (目标切点秒数 - {sync_peak}) * 1000) ms，并让原 BGM 在切点前 0.2s 骤停留出尾音空间。"
        )
        when_use = "短剧每集结尾悬念黑屏定格、品牌片头 Logo 揭晓、重大反转揭示与章节大标题转场。"
        avoid = "不可用于循环背景铺底；切勿在未对齐 sync_peak_sec 的情况下随便放置，也不要截断尾部混响衰减。"
    elif subcat == "ambience_自然环境底噪":
        summary_zh = (
            f"沉浸式自然/空间环境底噪「{zh_subj}」（{dur}s 立体声循环底轨），实测 RMS {rms_db} dBFS / 峰值 {peak_db} dBFS，"
            f"声场均匀细腻、无人声干扰。"
        )
        summary_en = (
            f"Loopable stereo ambience bed ({en_core}, {dur}s); measured RMS {rms_db} dBFS, peak {peak_db} dBFS, clean no-vocal texture."
        )
        director = (
            f"四轨混音置于最底层环境轨（推荐增益 {gain_db} dB）：在场景建立前 0.5s 提前 L-cut 淡入建立空间真实感，"
            f"可无缝循环铺满整场戏，与配乐和 SFX 共存而不抢频段。"
        )
        when_use = f"为「{zh_subj}」对应室内外空镜、静态图 Ken Burns 镜头或无声 AI 生成视频补齐真实临场声景。"
        avoid = "严禁推高至 -14 dB 以上盖过人声或造成持续底噪疲劳；跨场景切镜时务必做 0.5-1.0s 交叉淡出，勿硬切。"
    elif subcat == "sfx_高频音效":
        summary_zh = (
            f"单点高频剪辑音效「{zh_subj}」（{dur}s），实测能量主峰精准位于 {sync_peak}s，"
            f"RMS {rms_db} dBFS / 峰值 {peak_db} dBFS，瞬态利落清晰。"
        )
        summary_en = (
            f"Punchy foley / editorial SFX ({en_core}, {dur}s) with measured transient peak at {sync_peak}s; "
            f"RMS {rms_db} dBFS, peak {peak_db} dBFS."
        )
        director = (
            f"帧级同步音效（推荐增益 {gain_db} dB）：务必以 sync_peak_sec={sync_peak}s 对齐视觉动作关键帧/转场峰值帧/字幕弹窗瞬间"
            f"（放置起点 = 目标视觉帧时间 - {sync_peak}s），提升剪辑打击感与信息反馈。"
        )
        when_use = f"用于「{zh_subj}」对应的镜头转场、文字/UI 贴纸弹出、动作拟音强化或剧情反转重音。"
        avoid = "切勿连续高频密集堆叠超过每秒 2 次以免听感吵杂；请勿当作持续背景轨循环播放。"
    else:  # vo_配音钩子模板
        summary_zh = (
            f"V1 中文人声配音钩子参考模板「{zh_subj}」（{dur}s，含清晰中文口播人声），"
            f"实测 RMS {rms_db} dBFS / 峰值 {peak_db} dBFS（主能量峰 {sync_peak}s）。"
        )
        summary_en = (
            f"V1 Chinese voiceover hook template ({en_core}, {dur}s, contains spoken vocals); "
            f"measured RMS {rms_db} dBFS, peak {peak_db} dBFS."
        )
        director = (
            f"人声主轨（推荐增益 {gain_db} dB）：前置 80Hz 高通滤除闷响并做 3:1 轻度压缩，"
            f"同步触发 BGM 轨侧链压缩降低 5-8 dB；仅用于需要中文样片旁白的演示或占位剪辑。"
        )
        when_use = "V1 样片快速组装、黄金 3 秒开场节奏测试、中视频口播配音响度基准参考。"
        avoid = "含固定中文人声（contains_vocals=true），严禁误混入『纯音乐/无对白空镜』成片或其他剧本文案的正片中！"

    moods = (sem["mood_tags"] + ["音画同步", "四轨标准", "即插即用"])[:5]
    scenes = (sem["scene_tags"] + [subcat.split("_")[0], "后期混音", "情绪渲染"])[:5]
    payload = {
        "schema_version": "1.0",
        "asset_id": make_slug("02", p.name, include_ext=cfg["dup_ext"]),
        "file_name": p.name,
        "relative_path": rel,
        "category": CAT_DIR,
        "subcategory": subcat,
        "asset_type": cfg["asset_type"],
        "summary_zh": summary_zh,
        "summary_en": summary_en,
        "ai_director_notes_zh": director,
        "when_to_use_zh": when_use,
        "avoid_when_zh": avoid,
        "narrative_role": cfg["narrative_role"],
        "mood_tags": list(dict.fromkeys(moods))[:5],
        "scene_tags": list(dict.fromkeys(scenes))[:5],
        "genre_fit": _genre_fit_audio(subcat, p.name),
        "contains_people": False,
        "contains_vocals": cfg["vocals"],
        "compositing": {
            "mode": "audio_bus",
            "has_alpha": False,
            "loopable": cfg["loopable"],
            "recommended_gain_db": gain_db,
            "ffmpeg_snippet": _audio_ffmpeg(rel, subcat, gain_db, sync_peak, dur),
        },
        "measured_tech": tech,
    }
    write_meta_json(p, payload)
    return rel


def main() -> None:
    t0 = time.time()
    manifest = load_manifest_index()
    base = ROOT / CAT_DIR
    files = sorted([
        x for x in base.rglob("*")
        if x.is_file() and x.name != ".DS_Store" and not x.name.endswith(".meta.json")
    ])
    with ThreadPoolExecutor(max_workers=8) as ex:
        done = list(ex.map(lambda p: process_one(p, manifest), files))
    print(f"[OK] 02_audio: generated {len(done)} sidecar .meta.json files in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
