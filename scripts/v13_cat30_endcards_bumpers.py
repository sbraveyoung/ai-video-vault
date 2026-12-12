#!/usr/bin/env python3
"""Build Deliverable 3: 30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/
- 24 universal non-text/structural 3.5-5.0s chapter bumpers, cliffhanger freeze-frame
  impact borders & end-card backdrops (bumper_01..bumper_24.mp4: 12x 1080x1920 + 12x
  1920x1080, 60fps, BT.709 TV-range H.264 High CRF 18 +faststart), ALL muxed with
  matching 48kHz stereo AAC stingers from 02_audio_音频素材/stingers_and_logos_片头片尾音效标识/.
- 8 VP9 yuva420p Alpha .webm companions (4 vertical + 4 horizontal).
- Exports canonical BUMPER_SPECS with exact text_safe_bbox_px & endcard_slot_bboxes_px.
Strictly ZERO humans, faces, animals, or baked text.
"""
from __future__ import annotations

import concurrent.futures
import json
import math
import subprocess
import tempfile
import time
import wave
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
FFMPEG = "/opt/homebrew/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"
STING_DIR = ROOT / "02_audio_音频素材/stingers_and_logos_片头片尾音效标识"
OUT_DIR = ROOT / "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡"
FPS = 60
SR = 48000


def _b(x: int, y: int, w: int, h: int) -> dict[str, int]:
    return {"x": x, "y": y, "w": w, "h": h}


def _eslots(rects: list[tuple[int, int, int, int, str]]) -> list[dict[str, Any]]:
    return [{"slot": i + 1, "x": x, "y": y, "w": w, "h": h, "aspect": ar} for i, (x, y, w, h, ar) in enumerate(rects)]


BUMPER_SPECS: list[dict[str, Any]] = [
    # --- 12 Vertical 9:16 (1080x1920), 4 with Alpha WebM ---
    {"stem": "bumper_01_暗夜磨砂玻璃章节开场卡_DarkGlassChapter_9x16_4s", "w": 1080, "h": 1920, "dur": 4.0, "webm": True,
     "kind": "dark_glass", "sting": "sting_10", "c1": (165, 215, 255), "c2": (240, 206, 138), "bg": (10, 14, 24),
     "text_safe": _b(140, 740, 800, 440), "end_slots": None, "desc_zh": "暗夜磨砂玻璃悬浮章节开场卡"},
    {"stem": "bumper_02_黑金流光高奢章节卡_BlackGoldChapter_9x16_4s", "w": 1080, "h": 1920, "dur": 4.0, "webm": False,
     "kind": "gold_epic", "sting": "sting_09", "c1": (246, 208, 122), "c2": (184, 126, 46), "bg": (12, 10, 8),
     "text_safe": _b(120, 720, 840, 480), "end_slots": None, "desc_zh": "黑金流光棱镜高奢章节卡"},
    {"stem": "bumper_03_猩红悬念定格脉冲边框_CrimsonCliffhangerPulse_9x16_4s", "w": 1080, "h": 1920, "dur": 4.0, "webm": True,
     "kind": "cliffhanger", "sting": "sting_01", "c1": (255, 42, 62), "c2": (255, 168, 82), "bg": (0, 0, 0),
     "text_safe": _b(140, 1380, 800, 260), "end_slots": None, "desc_zh": "猩红集尾悬念定格脉冲边框"},
    {"stem": "bumper_04_暗金宿命反转定格边框_GoldTwistCliffhanger_9x16_4.5s", "w": 1080, "h": 1920, "dur": 4.5, "webm": True,
     "kind": "cliffhanger", "sting": "sting_02", "c1": (248, 198, 86), "c2": (224, 72, 58), "bg": (0, 0, 0),
     "text_safe": _b(140, 1380, 800, 260), "end_slots": None, "desc_zh": "暗金宿命反转定格冲击边框"},
    {"stem": "bumper_05_古风朱印水墨转章卡_InkSealChapterWipe_9x16_4.5s", "w": 1080, "h": 1920, "dur": 4.5, "webm": True,
     "kind": "ink_seal", "sting": "sting_36", "c1": (208, 56, 46), "c2": (232, 192, 114), "bg": (18, 16, 15),
     "text_safe": _b(160, 700, 760, 520), "end_slots": None, "desc_zh": "古风朱印水墨晕染转章卡"},
    {"stem": "bumper_06_仙侠玉光流云章节卡_XianxiaCloudChapter_9x16_3.8s", "w": 1080, "h": 1920, "dur": 3.8, "webm": False,
     "kind": "ink_seal", "sting": "sting_51", "c1": (118, 232, 206), "c2": (244, 212, 138), "bg": (10, 22, 26),
     "text_safe": _b(150, 710, 780, 500), "end_slots": None, "desc_zh": "仙侠玉光流云同心环章节卡"},
    {"stem": "bumper_07_赛博故障能量开场面板_CyberGlitchOpener_9x16_3.5s", "w": 1080, "h": 1920, "dur": 3.5, "webm": False,
     "kind": "cyber_glitch", "sting": "sting_35", "c1": (0, 240, 255), "c2": (255, 46, 168), "bg": (8, 10, 20),
     "text_safe": _b(120, 740, 840, 440), "end_slots": None, "desc_zh": "赛博故障色散全息开场面板"},
    {"stem": "bumper_08_AI矩阵脉冲片头定版卡_AIMatrixIdentCard_9x16_3.5s", "w": 1080, "h": 1920, "dur": 3.5, "webm": False,
     "kind": "cyber_glitch", "sting": "sting_32", "c1": (72, 186, 255), "c2": (122, 255, 198), "bg": (7, 13, 24),
     "text_safe": _b(120, 740, 840, 440), "end_slots": None, "desc_zh": "AI矩阵脉冲科技片头定版卡"},
    {"stem": "bumper_09_抖音竖屏下集预告双框片尾_DouyinNextEpOutro_9x16_4s", "w": 1080, "h": 1920, "dur": 4.0, "webm": False,
     "kind": "endcard_vert", "sting": "sting_08", "c1": (108, 214, 255), "c2": (188, 134, 255), "bg": (11, 14, 26),
     "text_safe": _b(120, 1260, 840, 220), "end_slots": _eslots([(108, 340, 864, 486, "16:9")]), "desc_zh": "抖音竖屏下集预告与关注片尾底卡"},
    {"stem": "bumper_10_抖音高能关注引导暗金片尾_DouyinGoldFollowOutro_9x16_4s", "w": 1080, "h": 1920, "dur": 4.0, "webm": False,
     "kind": "endcard_vert", "sting": "sting_56", "c1": (246, 204, 114), "c2": (255, 118, 72), "bg": (16, 12, 10),
     "text_safe": _b(120, 1260, 840, 220), "end_slots": _eslots([(108, 340, 864, 486, "16:9")]), "desc_zh": "抖音黑金高能关注引导片尾底卡"},
    {"stem": "bumper_11_法庭冷峻悬念转场定版卡_CourtroomTensionCard_9x16_3.5s", "w": 1080, "h": 1920, "dur": 3.5, "webm": False,
     "kind": "atmo_card", "sting": "sting_41", "c1": (146, 186, 228), "c2": (224, 188, 118), "bg": (10, 14, 20),
     "text_safe": _b(130, 740, 820, 440), "end_slots": None, "desc_zh": "法庭冷峻建筑光柱章节定版卡"},
    {"stem": "bumper_12_柔和光晕治愈收尾底卡_HealingGlowOutro_9x16_4.5s", "w": 1080, "h": 1920, "dur": 4.5, "webm": False,
     "kind": "atmo_card", "sting": "sting_39", "c1": (252, 208, 152), "c2": (136, 212, 204), "bg": (16, 18, 22),
     "text_safe": _b(130, 730, 820, 460), "end_slots": None, "desc_zh": "暖金柔光治愈系收尾定版底卡"},
    # --- 12 Horizontal 16:9 (1920x1080), 4 with Alpha WebM ---
    {"stem": "bumper_13_横屏暗夜磨砂玻璃章节卡_DarkGlassChapter_16x9_4s", "w": 1920, "h": 1080, "dur": 4.0, "webm": True,
     "kind": "dark_glass", "sting": "sting_10", "c1": (168, 218, 255), "c2": (244, 208, 138), "bg": (10, 14, 24),
     "text_safe": _b(360, 320, 1200, 440), "end_slots": None, "desc_zh": "16:9暗夜磨砂玻璃悬浮章节卡"},
    {"stem": "bumper_14_横屏宽银幕史诗黑金片头卡_EpicGoldChapter_16x9_4.5s", "w": 1920, "h": 1080, "dur": 4.5, "webm": False,
     "kind": "gold_epic", "sting": "sting_13", "c1": (248, 210, 124), "c2": (188, 128, 48), "bg": (12, 10, 8),
     "text_safe": _b(340, 310, 1240, 460), "end_slots": None, "desc_zh": "16:9宽银幕史诗黑金片头卡"},
    {"stem": "bumper_15_横屏猩红定格冲击悬念边框_CrimsonCliffhanger_16x9_4s", "w": 1920, "h": 1080, "dur": 4.0, "webm": True,
     "kind": "cliffhanger", "sting": "sting_01", "c1": (255, 42, 62), "c2": (255, 162, 76), "bg": (0, 0, 0),
     "text_safe": _b(460, 780, 1000, 180), "end_slots": None, "desc_zh": "16:9猩红悬念定格脉冲冲击边框"},
    {"stem": "bumper_16_横屏预告黑场三连重击边框_TrailerTriplePulse_16x9_4s", "w": 1920, "h": 1080, "dur": 4.0, "webm": False,
     "kind": "cliffhanger", "sting": "sting_07", "c1": (255, 188, 66), "c2": (255, 62, 52), "bg": (0, 0, 0),
     "text_safe": _b(460, 780, 1000, 180), "end_slots": None, "desc_zh": "16:9预告片三连重击能量冲击边框"},
    {"stem": "bumper_17_横屏古风宣纸朱印转章卡_InkSealChapterWipe_16x9_4.2s", "w": 1920, "h": 1080, "dur": 4.2, "webm": True,
     "kind": "ink_seal", "sting": "sting_40", "c1": (208, 56, 46), "c2": (234, 194, 114), "bg": (18, 16, 15),
     "text_safe": _b(420, 310, 1080, 460), "end_slots": None, "desc_zh": "16:9古风朱印水墨转章擦除卡"},
    {"stem": "bumper_18_横屏赛博故障全息过场面板_CyberGlitchPanel_16x9_3.5s", "w": 1920, "h": 1080, "dur": 3.5, "webm": True,
     "kind": "cyber_glitch", "sting": "sting_35", "c1": (0, 240, 255), "c2": (255, 48, 172), "bg": (8, 10, 20),
     "text_safe": _b(360, 320, 1200, 440), "end_slots": None, "desc_zh": "16:9赛博故障全息过场面板"},
    {"stem": "bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s", "w": 1920, "h": 1080, "dur": 5.0, "webm": False,
     "kind": "endcard_horiz", "sting": "sting_04", "c1": (118, 212, 255), "c2": (168, 138, 255), "bg": (11, 15, 26),
     "text_safe": _b(420, 74, 1080, 136),
     "end_slots": _eslots([(132, 286, 768, 432, "16:9"), (1020, 286, 768, 432, "16:9")]), "desc_zh": "B站/视频号暗调双推荐窗片尾底板"},
    {"stem": "bumper_20_横屏黑金双推荐窗高奢片尾_DualEndcardGold_16x9_4.5s", "w": 1920, "h": 1080, "dur": 4.5, "webm": False,
     "kind": "endcard_horiz", "sting": "sting_57", "c1": (246, 206, 118), "c2": (214, 146, 62), "bg": (15, 12, 9),
     "text_safe": _b(420, 74, 1080, 136),
     "end_slots": _eslots([(132, 286, 768, 432, "16:9"), (1020, 286, 768, 432, "16:9")]), "desc_zh": "黑金高奢双视频推荐窗片尾底板"},
    {"stem": "bumper_21_横屏赛博霓虹双推荐窗片尾_DualEndcardCyber_16x9_4s", "w": 1920, "h": 1080, "dur": 4.0, "webm": False,
     "kind": "endcard_horiz", "sting": "sting_21", "c1": (0, 236, 255), "c2": (255, 62, 168), "bg": (8, 10, 22),
     "text_safe": _b(420, 74, 1080, 136),
     "end_slots": _eslots([(132, 286, 768, 432, "16:9"), (1020, 286, 768, 432, "16:9")]), "desc_zh": "赛博霓虹双视频推荐窗片尾底板"},
    {"stem": "bumper_22_横屏财经科普极简白金章节卡_FinanceMinimalCard_16x9_3.5s", "w": 1920, "h": 1080, "dur": 3.5, "webm": False,
     "kind": "dark_glass", "sting": "sting_46", "c1": (224, 234, 248), "c2": (96, 186, 255), "bg": (12, 18, 30),
     "text_safe": _b(340, 320, 1240, 440), "end_slots": None, "desc_zh": "财经科普极简深蓝白金章节卡"},
    {"stem": "bumper_23_横屏悲情留白大提琴定版卡_TragicMinimalCard_16x9_4.5s", "w": 1920, "h": 1080, "dur": 4.5, "webm": False,
     "kind": "atmo_card", "sting": "sting_06", "c1": (196, 208, 224), "c2": (132, 152, 182), "bg": (11, 13, 18),
     "text_safe": _b(380, 330, 1160, 420), "end_slots": None, "desc_zh": "悲情冷调雾光电影留白定版卡"},
    {"stem": "bumper_24_横屏终章宿命宏大落幕底卡_SeasonFinaleOutro_16x9_5s", "w": 1920, "h": 1080, "dur": 5.0, "webm": False,
     "kind": "gold_epic", "sting": "sting_58", "c1": (252, 198, 102), "c2": (214, 68, 56), "bg": (14, 9, 10),
     "text_safe": _b(340, 310, 1240, 460), "end_slots": None, "desc_zh": "季终宿命地平线宏大落幕底卡"},
]


def resolve_stinger(prefix: str) -> Path:
    ms = sorted(STING_DIR.glob(f"{prefix}_*.wav"))
    if len(ms) != 1:
        raise FileNotFoundError(f"Expected 1 stinger for {prefix}, got {len(ms)}")
    return ms[0]


def prepare_stinger_wav(src: Path, target_dur: float, dst: Path) -> float:
    """Fit 48kHz stereo stinger cleanly to target_dur and return exact RMS sync_peak_sec."""
    with wave.open(str(src), "rb") as wf:
        ch, sr, nf = wf.getnchannels(), wf.getframerate(), wf.getnframes()
        raw = wf.readframes(nf)
    arr = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    st = arr.reshape(-1, 2) if ch == 2 else np.column_stack([arr, arr])
    tgt_n = int(round(target_dur * SR))
    out = np.zeros((tgt_n, 2), dtype=np.float32)
    n_copy = min(len(st), tgt_n)
    out[:n_copy] = st[:n_copy]
    fo = int(0.18 * SR)
    if n_copy == tgt_n:
        out[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    # Compute 20ms RMS sync peak
    mono_sq = np.mean(out * out, axis=1)
    win = int(0.02 * SR)
    n_w = max(1, len(mono_sq) // win)
    rms = np.mean(mono_sq[: n_w * win].reshape(n_w, win), axis=1)
    peak_sec = round((int(np.argmax(rms)) + 0.5) * 0.02, 3)
    i16 = np.clip(np.round(out * 32767.0), -32767, 32767).astype("<i2")
    with wave.open(str(dst), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(i16.tobytes())
    return peak_sec


def _build_static_layers(spec: dict[str, Any]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (bg_rgba, fg_rgba, hi_rgba) float32 arrays of shape (H, W, 4)."""
    w, h, kind = spec["w"], spec["h"], spec["kind"]
    c1, c2, bgc = spec["c1"], spec["c2"], spec["bg"]
    ts = spec["text_safe"]
    yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    r2 = xx * xx + yy * yy

    bg_arr = np.zeros((h, w, 4), dtype=np.float32)
    if kind != "cliffhanger" and not spec["webm"]:
        # Rich atmospheric radial studio backdrop
        glow = np.exp(-r2 * 1.45)
        for ch in range(3):
            bg_arr[:, :, ch] = np.clip(bgc[ch] * (0.55 + 0.65 * glow) + c1[ch] * 0.14 * glow + c2[ch] * 0.06 * np.exp(-((xx - 0.35) ** 2 + (yy + 0.25) ** 2) * 2.2), 0, 255)
        bg_arr[:, :, 3] = 255.0

    fg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hi = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(fg)
    hd = ImageDraw.Draw(hi)
    x0, y0, tw, th = ts["x"], ts["y"], ts["w"], ts["h"]

    if kind == "dark_glass":
        box = [x0 - 48, y0 - 36, x0 + tw + 48, y0 + th + 36]
        d.rounded_rectangle(box, radius=32, fill=(bgc[0] + 10, bgc[1] + 14, bgc[2] + 22, 218), outline=(*c1, 220), width=3)
        d.rounded_rectangle([box[0] + 10, box[1] + 10, box[2] - 10, box[3] - 10], radius=24, outline=(*c2, 130), width=2)
        hd.rounded_rectangle(box, radius=32, outline=(255, 255, 255, 255), width=4)
        # Elegant top & bottom accent hairlines
        mx = x0 + tw // 2
        d.line([(mx - 120, box[1] + 24), (mx + 120, box[1] + 24)], fill=(*c2, 240), width=4)
        d.line([(mx - 70, box[3] - 24), (mx + 70, box[3] - 24)], fill=(*c1, 200), width=3)
    elif kind == "gold_epic":
        # Cinema rails + double gold architectural title frame
        rail = 100 if h == 1080 else 190
        d.rectangle([0, 0, w, rail], fill=(4, 4, 5, 250))
        d.rectangle([0, h - rail, w, h], fill=(4, 4, 5, 250))
        d.line([(0, rail), (w, rail)], fill=(*c1, 210), width=3)
        d.line([(0, h - rail), (w, h - rail)], fill=(*c1, 210), width=3)
        box = [x0 - 36, y0 - 28, x0 + tw + 36, y0 + th + 28]
        d.rounded_rectangle(box, radius=14, outline=(*c1, 240), width=4)
        d.rounded_rectangle([box[0] - 14, box[1] - 14, box[2] + 14, box[3] + 14], radius=18, outline=(*c2, 150), width=2)
        hd.rounded_rectangle(box, radius=14, outline=(255, 244, 212, 255), width=5)
        mx = x0 + tw // 2
        d.polygon([(mx, box[1] - 14), (mx + 14, box[1]), (mx, box[1] + 14), (mx - 14, box[1])], fill=(*c1, 255))
        d.polygon([(mx, box[3] - 14), (mx + 14, box[3]), (mx, box[3] + 14), (mx - 14, box[3])], fill=(*c1, 255))
    elif kind == "cliffhanger":
        # Intense outer dramatic pulse frame; interior strictly transparent/black!
        m = 44 if w == 1920 else 36
        d.rectangle([m, m, w - m, h - m], outline=(*c1, 255), width=12)
        d.rectangle([m + 20, m + 20, w - m - 20, h - m - 20], outline=(*c2, 210), width=4)
        hd.rectangle([m, m, w - m, h - m], outline=(255, 232, 218, 255), width=8)
        ln = 110
        for (ax, ay, bx, by, cx, cy) in [
            (m - 12, m + ln, m - 12, m - 12, m + ln, m - 12),
            (w - m - ln, m - 12, w - m + 12, m - 12, w - m + 12, m + ln),
            (m - 12, h - m - ln, m - 12, h - m + 12, m + ln, h - m + 12),
            (w - m - ln, h - m + 12, w - m + 12, h - m + 12, w - m + 12, h - m - ln),
        ]:
            d.line([(ax, ay), (bx, by), (cx, cy)], fill=(*c2, 255), width=10)
            hd.line([(ax, ay), (bx, by), (cx, cy)], fill=(255, 255, 255, 255), width=6)
    elif kind == "ink_seal":
        # Oriental circular ink-wash aura + vermilion/jade double-line seal border
        mx, my = w // 2, h // 2
        rad_c = min(w, h) // 3
        d.ellipse([mx - rad_c, my - rad_c, mx + rad_c, my + rad_c], fill=(bgc[0] + 18, bgc[1] + 18, bgc[2] + 20, 215), outline=(*c2, 180), width=4)
        d.ellipse([mx - rad_c - 26, my - rad_c - 26, mx + rad_c + 26, my + rad_c + 26], outline=(*c1, 165), width=3)
        box = [x0 - 30, y0 - 26, x0 + tw + 30, y0 + th + 26]
        d.rectangle(box, fill=(bgc[0] + 8, bgc[1] + 8, bgc[2] + 10, 224), outline=(*c1, 245), width=6)
        d.rectangle([box[0] + 12, box[1] + 12, box[2] - 12, box[3] - 12], outline=(*c2, 210), width=3)
        hd.rectangle(box, outline=(255, 234, 196, 255), width=4)
        for cx, cy in [(box[0] - 8, box[1] - 8), (box[2] - 20, box[1] - 8), (box[0] - 8, box[3] - 20), (box[2] - 20, box[3] - 20)]:
            d.rectangle([cx, cy, cx + 28, cy + 28], outline=(*c2, 255), width=3)
    elif kind == "cyber_glitch":
        box = [x0 - 34, y0 - 28, x0 + tw + 34, y0 + th + 28]
        d.rounded_rectangle(box, radius=10, fill=(bgc[0] + 6, bgc[1] + 12, bgc[2] + 24, 216), outline=(*c1, 250), width=5)
        d.rounded_rectangle([box[0] - 12, box[1] - 12, box[2] + 12, box[3] + 12], radius=14, outline=(*c2, 195), width=3)
        hd.rounded_rectangle(box, radius=10, outline=(255, 255, 255, 255), width=4)
        for tx in range(box[0] + 40, box[2] - 40, 32):
            d.line([(tx, box[1] - 22), (tx, box[1] - 14)], fill=(*c1, 210), width=3)
            d.line([(tx, box[3] + 14), (tx, box[3] + 22)], fill=(*c2, 210), width=3)
    elif kind in ("endcard_vert", "endcard_horiz"):
        # End-card slots + circular avatar-emblem ring (pure geometric circle, zero face!) + caption pill
        for sl in (spec["end_slots"] or []):
            sx, sy, sw, sh = sl["x"], sl["y"], sl["w"], sl["h"]
            d.rounded_rectangle([sx - 8, sy - 8, sx + sw + 8, sy + sh + 8], radius=22, outline=(*c1, 245), width=7)
            d.rounded_rectangle([sx - 18, sy - 18, sx + sw + 18, sy + sh + 18], radius=28, outline=(*c2, 155), width=3)
            hd.rounded_rectangle([sx - 8, sy - 8, sx + sw + 8, sy + sh + 8], radius=22, outline=(255, 255, 255, 255), width=4)
        # Glowing circular emblem ring (empty inside, zero icon face)
        if kind == "endcard_vert":
            cx, cy, cr = w // 2, 1040, 108
        else:
            cx, cy, cr = w // 2, 875, 86
        d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], outline=(*c2, 245), width=7)
        d.ellipse([cx - cr - 14, cy - cr - 14, cx + cr + 14, cy + cr + 14], outline=(*c1, 165), width=3)
        hd.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], outline=(255, 255, 255, 255), width=4)
        # Clean empty pill framing text_safe_bbox
        d.rounded_rectangle([x0 - 20, y0 - 12, x0 + tw + 20, y0 + th + 12], radius=26,
                            fill=(bgc[0] + 12, bgc[1] + 16, bgc[2] + 28, 170), outline=(*c1, 170), width=3)
    else:  # atmo_card
        box = [x0 - 36, y0 - 26, x0 + tw + 36, y0 + th + 26]
        d.rounded_rectangle(box, radius=20, fill=(bgc[0] + 8, bgc[1] + 10, bgc[2] + 14, 185), outline=(*c1, 210), width=3)
        hd.rounded_rectangle(box, radius=20, outline=(255, 255, 255, 245), width=4)
        mx = x0 + tw // 2
        d.line([(mx - 180, box[1] - 28), (mx + 180, box[1] - 28)], fill=(*c2, 220), width=3)
        d.line([(mx - 180, box[3] + 28), (mx + 180, box[3] + 28)], fill=(*c2, 220), width=3)

    # Soft half-res bloom
    sm = fg.resize((w // 2, h // 2), Image.Resampling.BILINEAR)
    gl = sm.filter(ImageFilter.GaussianBlur(radius=11.0)).resize((w, h), Image.Resampling.BILINEAR)
    fa, ga, ha = np.asarray(fg, dtype=np.float32), np.asarray(gl, dtype=np.float32), np.asarray(hi, dtype=np.float32)
    out_fg = np.empty_like(fa)
    out_fg[:, :, :3] = np.clip(fa[:, :, :3] + ga[:, :, :3] * 0.78, 0, 255)
    a1, a2 = fa[:, :, 3] / 255.0, np.clip(ga[:, :, 3] * (0.78 / 255.0), 0, 1)
    out_fg[:, :, 3] = np.clip((1.0 - (1.0 - a1) * (1.0 - a2)) * 255.0, 0, 255)

    # Strict inner cutout for cliffhanger & endcard slots so footage sits cleanly inside!
    if kind == "cliffhanger":
        m = 74 if w == 1920 else 64
        out_fg[m : h - m, m : w - m, :] = 0.0
        ha[m : h - m, m : w - m, :] = 0.0
    elif spec["end_slots"]:
        for sl in spec["end_slots"]:
            sx, sy, sw, sh = sl["x"], sl["y"], sl["w"], sl["h"]
            out_fg[sy : sy + sh, sx : sx + sw, :] = 0.0
            ha[sy : sy + sh, sx : sx + sw, :] = 0.0
            bg_arr[sy : sy + sh, sx : sx + sw, :3] = 0.0

    return bg_arr, out_fg, ha


def render_one_bumper(spec: dict[str, Any]) -> str:
    stem, w, h, dur = spec["stem"], spec["w"], spec["h"], spec["dur"]
    kind, c1, c2 = spec["kind"], spec["c1"], spec["c2"]
    n_frames = int(round(dur * FPS))
    sting_src = resolve_stinger(spec["sting"])

    with tempfile.TemporaryDirectory(prefix="v13_bmp_") as td:
        wav_tmp = Path(td) / "stinger.wav"
        peak_sec = prepare_stinger_wav(sting_src, dur, wav_tmp)
        bg_arr, fg_arr, hi_arr = _build_static_layers(spec)

        yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
        diag = xx * 0.72 + yy * 0.58
        edge_vign = np.clip(((xx - 0.5) * 2.0) ** 2 + ((yy - 0.5) * 2.0) ** 2 - 0.52, 0.0, 1.5)
        hi_a = hi_arr[:, :, 3] / 255.0
        c_hi = np.array([min(255, c1[0] + 85), min(255, c1[1] + 85), min(255, c1[2] + 85)], dtype=np.float32)

        mp4_path = OUT_DIR / f"{stem}.mp4"
        webm_path = OUT_DIR / f"{stem}.webm" if spec["webm"] else None
        mp4_cmd = [
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "pipe:0",
            "-i", str(wav_tmp),
            "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18",
            "-preset", "medium", "-threads", "2",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest",
            "-movflags", "+faststart", str(mp4_path),
        ]
        p_mp4 = subprocess.Popen(mp4_cmd, stdin=subprocess.PIPE)
        p_webm = None
        if webm_path is not None:
            webm_cmd = [
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "pipe:0",
                "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "26",
                "-auto-alt-ref", "0", "-deadline", "realtime", "-cpu-used", "5", "-threads", "2",
                str(webm_path),
            ]
            p_webm = subprocess.Popen(webm_cmd, stdin=subprocess.PIPE)

        out_rgba = np.empty((h, w, 4), dtype=np.uint8)
        out_rgb = np.empty((h, w, 3), dtype=np.uint8)
        rng = np.random.default_rng(abs(hash(stem)) % (2**31))

        for fi in range(n_frames):
            t = fi / float(FPS)
            # Smooth intro/outro envelope + sharp impact flash synchronized to stinger sync_peak_sec!
            e_in = 1.0 - (1.0 - min(1.0, t / 0.42)) ** 3
            e_out = 1.0 if t < dur - 0.45 else max(0.0, 1.0 - ((t - (dur - 0.45)) / 0.45) ** 2)
            env = e_in * e_out
            dt_pk = t - peak_sec
            impact = math.exp(-((dt_pk) ** 2) / (0.014 if dt_pk < 0 else 0.095))
            sweep_p = ((t * 0.48) % 1.45) - 0.12
            glint = (np.exp(-((diag - sweep_p) ** 2) * 120.0) * hi_a * (0.9 + 0.9 * impact))[:, :, None]

            fg = fg_arr * (env * (0.86 + 0.28 * impact))
            fg[:, :, :3] = np.clip(fg[:, :, :3] + glint * c_hi[None, None, :], 0, 255)
            fg[:, :, 3] = np.clip(fg[:, :, 3] + glint[:, :, 0] * 140.0 * env, 0, 255)

            # Cliffhanger heartbeat vignette pulse strictly around outer perimeter
            if kind == "cliffhanger":
                hb = (0.35 + 0.65 * impact) * env
                vig_a = np.clip(edge_vign * 135.0 * hb, 0, 185)
                m = 74 if w == 1920 else 64
                vig_a[m : h - m, m : w - m] = 0.0
                fg[:, :, 0] = np.clip(fg[:, :, 0] + vig_a * (c1[0] / 255.0), 0, 255)
                fg[:, :, 1] = np.clip(fg[:, :, 1] + vig_a * (c1[1] / 255.0), 0, 255)
                fg[:, :, 2] = np.clip(fg[:, :, 2] + vig_a * (c1[2] / 255.0), 0, 255)
                fg[:, :, 3] = np.clip(np.maximum(fg[:, :, 3], vig_a), 0, 255)
            elif kind == "cyber_glitch" and abs(dt_pk) < 0.22:
                # Subtle horizontal chromatic slice glitch burst right at stinger peak
                for _ in range(5):
                    sy = int(rng.integers(0, h - 28))
                    sh_g = int(rng.integers(8, 26))
                    shift = int(rng.integers(-28, 29))
                    fg[sy : sy + sh_g, :, 0] = np.roll(fg[sy : sy + sh_g, :, 0], shift, axis=1)
                    fg[sy : sy + sh_g, :, 2] = np.roll(fg[sy : sy + sh_g, :, 2], -shift, axis=1)

            # Composite over atmospheric backdrop (if opaque backdrop) or keep transparent (if WebM)
            if spec["webm"]:
                comp = fg
            else:
                bg = bg_arr * (0.85 + 0.22 * impact) * (0.25 + 0.75 * env)
                # Subtle sweeping anamorphic light flare across backdrop
                flare = np.exp(-((yy - 0.5) ** 2) * 38.0) * (0.35 + 0.65 * impact) * env * 52.0
                bg[:, :, 0] = np.clip(bg[:, :, 0] + flare * (c1[0] / 255.0), 0, 255)
                bg[:, :, 1] = np.clip(bg[:, :, 1] + flare * (c1[1] / 255.0), 0, 255)
                bg[:, :, 2] = np.clip(bg[:, :, 2] + flare * (c1[2] / 255.0), 0, 255)
                if spec["end_slots"]:
                    for sl in spec["end_slots"]:
                        bg[sl["y"] : sl["y"] + sl["h"], sl["x"] : sl["x"] + sl["w"], :3] = 0.0
                fa_n = fg[:, :, 3:4] * (1.0 / 255.0)
                comp = np.empty_like(fg)
                comp[:, :, :3] = fg[:, :, :3] * fa_n + bg[:, :, :3] * (1.0 - fa_n)
                comp[:, :, 3] = 255.0

            np.clip(comp, 0.0, 255.0, out=comp)
            if p_webm is not None and p_webm.stdin is not None:
                out_rgba[:] = comp.astype(np.uint8)
                p_webm.stdin.write(out_rgba.tobytes())
            if spec["webm"]:
                al_f = comp[:, :, 3:4] * (1.0 / 255.0)
                out_rgb[:] = (comp[:, :, :3] * al_f).astype(np.uint8)
            else:
                out_rgb[:] = comp[:, :, :3].astype(np.uint8)
            assert p_mp4.stdin is not None
            p_mp4.stdin.write(out_rgb.tobytes())

        assert p_mp4.stdin is not None
        p_mp4.stdin.close()
        if p_mp4.wait() != 0:
            raise RuntimeError(f"MP4 encode failed: {mp4_path.name}")
        if p_webm is not None and p_webm.stdin is not None:
            p_webm.stdin.close()
            if p_webm.wait() != 0:
                raise RuntimeError(f"WebM encode failed: {webm_path}")
    return f"[OK] {stem} ({w}x{h}, {dur}s, peak={peak_sec}s, webm={spec['webm']})"


def verify_all() -> None:
    mp4s = sorted(OUT_DIR.glob("bumper_*.mp4"))
    webms = sorted(OUT_DIR.glob("bumper_*.webm"))
    assert len(mp4s) == 24 and len(webms) == 8, f"Counts mismatch: {len(mp4s)} mp4, {len(webms)} webm"
    for spec in BUMPER_SPECS:
        mp = OUT_DIR / f"{spec['stem']}.mp4"
        info = json.loads(subprocess.check_output([FFPROBE, "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(mp)]))
        vs = [s for s in info["streams"] if s.get("codec_type") == "video"][0]
        aus = [s for s in info["streams"] if s.get("codec_type") == "audio"]
        assert vs["codec_name"] == "h264" and vs["pix_fmt"] == "yuv420p" and vs.get("color_range") == "tv" and vs.get("color_space") == "bt709", vs
        assert (vs["width"], vs["height"]) == (spec["w"], spec["h"])
        assert aus and aus[0]["codec_name"] == "aac" and int(aus[0]["sample_rate"]) == 48000 and int(aus[0]["channels"]) == 2, aus
        d = float(info["format"]["duration"])
        assert 3.4 <= d <= 5.15, f"Dur OOB {mp.name}: {d}"
        if spec["webm"]:
            wp = OUT_DIR / f"{spec['stem']}.webm"
            wi = json.loads(subprocess.check_output([FFPROBE, "-v", "quiet", "-c:v", "libvpx-vp9", "-print_format", "json", "-show_streams", str(wp)]))
            wv = [s for s in wi["streams"] if s.get("codec_type") == "video"][0]
            assert wv["codec_name"] == "vp9" and wv["pix_fmt"] == "yuva420p", wv


def main() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as ex:
        for msg in ex.map(render_one_bumper, BUMPER_SPECS):
            print(msg, flush=True)
    verify_all()
    print(f"[VERIFIED 30_] 24 60fps muxed AAC MP4s + 8 VP9 yuva420p Alpha WebMs OK in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
