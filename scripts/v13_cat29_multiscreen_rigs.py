#!/usr/bin/env python3
"""Build Deliverable 2: 29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板/
- 24 pre-rendered 60fps 4.0s animated multi-screen, PIP, phone-bezel & comparison-grid
  rigs (rig_01..rig_24.mp4: 12x 1080x1920 + 12x 1920x1080, pure black Screen-ready,
  BT.709 TV-range H.264 High CRF 18 +faststart).
- 12 true VP9 yuva420p Alpha .webm companions (6 vertical + 6 horizontal).
- Exports canonical RIG_SPECS with pixel-exact slot_bboxes_px for AI compositors.
Strictly geometric/structural UI — ZERO humans, animals, faces, or baked text.
"""
from __future__ import annotations

import concurrent.futures
import json
import math
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
FFMPEG = "/opt/homebrew/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"
OUT_DIR = ROOT / "29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板"
FPS = 60
DUR = 4.0
N_FRAMES = int(FPS * DUR)


def _ar(w: int, h: int) -> str:
    g = math.gcd(w, h)
    r = w / float(h)
    for lbl, tgt in [("16:9", 16 / 9), ("9:16", 9 / 16), ("1:1", 1.0), ("4:3", 4 / 3), ("3:4", 3 / 4), ("4:5", 0.8), ("2:3", 2 / 3), ("3:2", 1.5)]:
        if abs(r - tgt) < 0.035:
            return lbl
    return f"{w // g}:{h // g}"


def _slots(rects: list[tuple[int, int, int, int]]) -> list[dict[str, Any]]:
    return [{"slot": i + 1, "x": x, "y": y, "w": w, "h": h, "aspect": _ar(w, h)} for i, (x, y, w, h) in enumerate(rects)]


# (stem, W, H, with_webm, style, radius, c1_rgb, c2_rgb, slots_rects, pip_mode, layout_zh)
RIG_SPECS: list[dict[str, Any]] = [
    # --- 12 Vertical 9:16 (1080x1920), 6 with Alpha WebM ---
    {"stem": "rig_01_竖屏上下双拼霓虹流光框_Vert2PanelNeonSplit_9x16_4s", "w": 1080, "h": 1920, "webm": True,
     "style": "neon", "rad": 26, "c1": (0, 232, 255), "c2": (255, 42, 168), "pip": False,
     "slots": _slots([(60, 140, 960, 790), (60, 990, 960, 790)]), "desc_zh": "上下双拼霓虹流光分屏框"},
    {"stem": "rig_02_竖屏上下双拼鎏金电影框_Vert2PanelGoldSplit_9x16_4s", "w": 1080, "h": 1920, "webm": True,
     "style": "gold", "rad": 18, "c1": (245, 206, 122), "c2": (196, 138, 52), "pip": False,
     "slots": _slots([(64, 150, 952, 780), (64, 990, 952, 780)]), "desc_zh": "上下双拼鎏金双线电影框"},
    {"stem": "rig_03_竖屏三格漫画分镜展开框_Vert3PanelComicStrip_9x16_4s", "w": 1080, "h": 1920, "webm": True,
     "style": "comic", "rad": 12, "c1": (255, 255, 255), "c2": (255, 204, 48), "pip": False,
     "slots": _slots([(64, 120, 952, 520), (64, 700, 952, 520), (64, 1280, 952, 520)]), "desc_zh": "三格漫画逐格展开分镜框"},
    {"stem": "rig_04_竖屏左右对比分屏框_VertSideBySideCompare_9x16_4s", "w": 1080, "h": 1920, "webm": False,
     "style": "neon", "rad": 20, "c1": (56, 224, 255), "c2": (255, 118, 64), "pip": False,
     "slots": _slots([(44, 240, 480, 1440), (556, 240, 480, 1440)]), "desc_zh": "竖屏左右A/B对比激光分屏框"},
    {"stem": "rig_05_竖屏右上角流光画中画框_VertPIPTopRightGlow_9x16_4s", "w": 1080, "h": 1920, "webm": True,
     "style": "pip_glow", "rad": 28, "c1": (96, 215, 255), "c2": (152, 118, 255), "pip": True,
     "slots": _slots([(0, 0, 1080, 1920), (676, 160, 344, 540)]), "desc_zh": "右上角圆角流光画中画框"},
    {"stem": "rig_06_竖屏右下角双层画中画框_VertPIPBottomRight_9x16_4s", "w": 1080, "h": 1920, "webm": False,
     "style": "pip_glow", "rad": 28, "c1": (248, 214, 138), "c2": (255, 148, 88), "pip": True,
     "slots": _slots([(0, 0, 1080, 1920), (676, 1010, 344, 520)]), "desc_zh": "右下角避让安全区流光画中画框"},
    {"stem": "rig_07_竖屏2x2四宫格监控矩阵框_Vert2x2QuadGrid_9x16_4s", "w": 1080, "h": 1920, "webm": True,
     "style": "cctv", "rad": 6, "c1": (108, 245, 168), "c2": (255, 72, 72), "pip": False,
     "slots": _slots([(48, 220, 476, 720), (556, 220, 476, 720), (48, 980, 476, 720), (556, 980, 476, 720)]), "desc_zh": "2x2四宫格多机位监控矩阵框"},
    {"stem": "rig_08_竖屏赛博HUD双窗对比框_VertCyberHUDCompare_9x16_4s", "w": 1080, "h": 1920, "webm": False,
     "style": "hud", "rad": 8, "c1": (0, 244, 212), "c2": (255, 168, 36), "pip": False,
     "slots": _slots([(72, 160, 936, 760), (72, 1000, 936, 760)]), "desc_zh": "赛博全息HUD双窗对比视窗"},
    {"stem": "rig_09_竖屏古风卷轴双画窗框_VertAncientScrollDual_9x16_4s", "w": 1080, "h": 1920, "webm": True,
     "style": "scroll", "rad": 8, "c1": (228, 184, 102), "c2": (184, 52, 44), "pip": False,
     "slots": _slots([(84, 180, 912, 740), (84, 1000, 912, 740)]), "desc_zh": "古风朱金卷轴回纹双画窗"},
    {"stem": "rig_10_竖屏黄金比例主副双框_VertGoldenRatioDual_9x16_4s", "w": 1080, "h": 1920, "webm": False,
     "style": "editorial", "rad": 16, "c1": (244, 236, 218), "c2": (214, 174, 96), "pip": False,
     "slots": _slots([(56, 130, 968, 1040), (56, 1218, 968, 560)]), "desc_zh": "黄金比例杂志主副双框"},
    {"stem": "rig_11_竖屏主画面加底部双缩略图框_VertHeroPlus2Thumbs_9x16_4s", "w": 1080, "h": 1920, "webm": False,
     "style": "neon", "rad": 22, "c1": (124, 198, 255), "c2": (186, 136, 255), "pip": False,
     "slots": _slots([(56, 130, 968, 1080), (56, 1254, 466, 480), (558, 1254, 466, 480)]), "desc_zh": "一主两副多细节联动展演框"},
    {"stem": "rig_12_竖屏胶片三联画框_VertFilmTriptych_9x16_4s", "w": 1080, "h": 1920, "webm": False,
     "style": "film", "rad": 8, "c1": (242, 194, 124), "c2": (176, 112, 54), "pip": False,
     "slots": _slots([(108, 120, 864, 520), (108, 700, 864, 520), (108, 1280, 864, 520)]), "desc_zh": "35mm复古电影胶片三联画框"},
    # --- 12 Horizontal 16:9 (1920x1080), 6 with Alpha WebM ---
    {"stem": "rig_13_横屏左右双栏霓虹对比框_Horiz2ColNeonSplit_16x9_4s", "w": 1920, "h": 1080, "webm": True,
     "style": "neon", "rad": 24, "c1": (0, 228, 255), "c2": (176, 78, 255), "pip": False,
     "slots": _slots([(70, 96, 864, 888), (986, 96, 864, 888)]), "desc_zh": "16:9左右双栏霓虹对比框"},
    {"stem": "rig_14_横屏三栏动感展示分屏框_Horiz3ColShowcase_16x9_4s", "w": 1920, "h": 1080, "webm": True,
     "style": "comic", "rad": 20, "c1": (245, 248, 255), "c2": (76, 206, 255), "pip": False,
     "slots": _slots([(66, 110, 572, 860), (674, 110, 572, 860), (1282, 110, 572, 860)]), "desc_zh": "16:9三栏阶梯展开展示框"},
    {"stem": "rig_15_横屏2x2四屏监控多视角框_Horiz2x2QuadGrid_16x9_4s", "w": 1920, "h": 1080, "webm": True,
     "style": "cctv", "rad": 6, "c1": (102, 245, 172), "c2": (255, 76, 76), "pip": False,
     "slots": _slots([(72, 54, 868, 468), (980, 54, 868, 468), (72, 558, 868, 468), (980, 558, 868, 468)]), "desc_zh": "16:9四宫格监控多视角矩阵框"},
    {"stem": "rig_16_横屏右上角科技画中画框_HorizPIPTopRight_16x9_4s", "w": 1920, "h": 1080, "webm": False,
     "style": "pip_glow", "rad": 24, "c1": (78, 224, 255), "c2": (96, 134, 255), "pip": True,
     "slots": _slots([(0, 0, 1920, 1080), (1340, 64, 512, 288)]), "desc_zh": "横屏右上角科技圆角画中画框"},
    {"stem": "rig_17_横屏右下角流光画中画框_HorizPIPBottomRight_16x9_4s", "w": 1920, "h": 1080, "webm": True,
     "style": "pip_glow", "rad": 24, "c1": (246, 212, 138), "c2": (132, 218, 255), "pip": True,
     "slots": _slots([(0, 0, 1920, 1080), (1340, 728, 512, 288)]), "desc_zh": "横屏右下角流光画中画框"},
    {"stem": "rig_18_横屏双画中画并列解说框_HorizDualPIPSideBySide_16x9_4s", "w": 1920, "h": 1080, "webm": False,
     "style": "gold", "rad": 28, "c1": (244, 210, 132), "c2": (118, 198, 255), "pip": False,
     "slots": _slots([(96, 190, 824, 700), (1000, 190, 824, 700)]), "desc_zh": "双悬浮圆角画中画并列解说框"},
    {"stem": "rig_19_横屏嵌入竖版手机机身框_HorizPhoneBezelOverlay_16x9_4s", "w": 1920, "h": 1080, "webm": True,
     "style": "phone", "rad": 52, "c1": (224, 232, 244), "c2": (92, 196, 255), "pip": False,
     "slots": _slots([(708, 76, 504, 928)]), "desc_zh": "横屏居中钛金属竖版手机机身框"},
    {"stem": "rig_20_横屏双手机对比展示机身框_HorizDualPhoneBezel_16x9_4s", "w": 1920, "h": 1080, "webm": False,
     "style": "phone", "rad": 46, "c1": (232, 238, 248), "c2": (245, 196, 108), "pip": False,
     "slots": _slots([(380, 90, 460, 900), (1080, 90, 460, 900)]), "desc_zh": "横屏双竖版手机并列对比机身框"},
    {"stem": "rig_21_横屏黄金比例杂志双画框_HorizGoldenRatioEditorial_16x9_4s", "w": 1920, "h": 1080, "webm": False,
     "style": "editorial", "rad": 14, "c1": (248, 240, 224), "c2": (218, 176, 98), "pip": False,
     "slots": _slots([(64, 90, 1096, 900), (1200, 90, 656, 900)]), "desc_zh": "16:9黄金分割杂志主副双画框"},
    {"stem": "rig_22_横屏赛博HUD双窗分析框_HorizCyberHUDSplit_16x9_4s", "w": 1920, "h": 1080, "webm": True,
     "style": "hud", "rad": 8, "c1": (0, 244, 220), "c2": (255, 148, 42), "pip": False,
     "slots": _slots([(76, 110, 856, 860), (988, 110, 856, 860)]), "desc_zh": "赛博全息HUD双窗分析对比框"},
    {"stem": "rig_23_横屏古风画卷双开窗框_HorizAncientScrollDual_16x9_4s", "w": 1920, "h": 1080, "webm": False,
     "style": "scroll", "rad": 8, "c1": (232, 188, 108), "c2": (188, 56, 46), "pip": False,
     "slots": _slots([(116, 112, 816, 856), (988, 112, 816, 856)]), "desc_zh": "古风木轴画卷双开窗框"},
    {"stem": "rig_24_横屏一主两副多视角演播框_HorizHeroPlus2Side_16x9_4s", "w": 1920, "h": 1080, "webm": False,
     "style": "neon", "rad": 20, "c1": (106, 212, 255), "c2": (244, 198, 108), "pip": False,
     "slots": _slots([(64, 84, 1168, 912), (1272, 84, 584, 436), (1272, 560, 584, 436)]), "desc_zh": "一主两副多视角演播室分屏框"},
]


def _draw_brackets(d: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, ln: int, col: tuple[int, ...], bw: int = 5) -> None:
    x2, y2 = x + w, y + h
    for (ax, ay, bx, by, cx, cy) in [
        (x, y + ln, x, y, x + ln, y), (x2 - ln, y, x2, y, x2, y + ln),
        (x, y2 - ln, x, y2, x + ln, y2), (x2 - ln, y2, x2, y2, x2, y2 - ln),
    ]:
        d.line([(ax, ay), (bx, by), (cx, cy)], fill=col, width=bw)


def _draw_slot_frame(
    base_d: ImageDraw.ImageDraw, hi_d: ImageDraw.ImageDraw,
    slot: dict[str, Any], style: str, rad: int, c1: tuple[int, int, int], c2: tuple[int, int, int], idx: int
) -> None:
    x, y, w, h = slot["x"], slot["y"], slot["w"], slot["h"]
    col = c1 if idx % 2 == 0 else c2
    alt = c2 if idx % 2 == 0 else c1
    pad = 8
    box_out = [x - pad, y - pad, x + w + pad, y + h + pad]
    box_in = [x - 2, y - 2, x + w + 2, y + h + 2]

    if style == "phone":
        # Sleek titanium phone body shell around screen viewport
        bezel = 22
        body = [x - bezel, y - bezel - 6, x + w + bezel, y + h + bezel + 6]
        base_d.rounded_rectangle(body, radius=rad + 18, fill=(24, 28, 36, 245), outline=(*c1, 255), width=6)
        base_d.rounded_rectangle([body[0] + 6, body[1] + 6, body[2] - 6, body[3] - 6],
                                 radius=rad + 12, outline=(96, 108, 126, 210), width=3)
        hi_d.rounded_rectangle(body, radius=rad + 18, outline=(255, 255, 255, 255), width=4)
        # Side titanium buttons + top dynamic-island pill (strictly above viewport cutout)
        base_d.rounded_rectangle([body[2], y + 170, body[2] + 6, y + 275], radius=3, fill=(*c1, 235))
        base_d.rounded_rectangle([body[0] - 6, y + 145, body[0], y + 210], radius=3, fill=(*c1, 220))
        base_d.rounded_rectangle([body[0] - 6, y + 230, body[0], y + 295], radius=3, fill=(*c1, 220))
        pw = 112
        px = x + (w - pw) // 2
        base_d.rounded_rectangle([px, y - 16, px + pw, y - 4], radius=6, fill=(52, 60, 74, 245), outline=(*c2, 180), width=1)
        return

    if style == "scroll":
        # Lacquered wood outer border + gold fretwork + end rollers
        base_d.rounded_rectangle([x - 16, y - 16, x + w + 16, y + h + 16], radius=10,
                                 outline=(*c2, 245), width=10)
        base_d.rounded_rectangle([x - 6, y - 6, x + w + 6, y + h + 6], radius=6,
                                 outline=(*c1, 255), width=4)
        hi_d.rounded_rectangle([x - 6, y - 6, x + w + 6, y + h + 6], radius=6, outline=(255, 238, 185, 255), width=3)
        # Corner Chinese cloud-fret squares
        for cx, cy in [(x - 14, y - 14), (x + w - 10, y - 14), (x - 14, y + h - 10), (x + w - 10, y + h - 10)]:
            base_d.rectangle([cx, cy, cx + 24, cy + 24], outline=(*c1, 255), width=3)
            base_d.rectangle([cx + 6, cy + 6, cx + 18, cy + 18], outline=(*c2, 230), width=2)
        # Wooden scroll rollers left/right (or top/bottom)
        base_d.rounded_rectangle([x - 28, y - 24, x - 14, y + h + 24], radius=6, fill=(108, 42, 34, 245), outline=(*c1, 235), width=2)
        base_d.rounded_rectangle([x + w + 14, y - 24, x + w + 28, y + h + 24], radius=6, fill=(108, 42, 34, 245), outline=(*c1, 235), width=2)
        return

    if style == "film":
        base_d.rectangle([x - 54, y - 14, x + w + 54, y + h + 14], fill=(18, 16, 14, 235), outline=(*c1, 210), width=3)
        base_d.rounded_rectangle(box_in, radius=rad, outline=(*c1, 255), width=4)
        hi_d.rounded_rectangle(box_in, radius=rad, outline=(255, 235, 190, 255), width=3)
        for sy in range(y + 18, y + h - 22, 54):
            base_d.rounded_rectangle([x - 42, sy, x - 16, sy + 28], radius=5, fill=(0, 0, 0, 0), outline=(*c2, 220), width=2)
            base_d.rounded_rectangle([x + w + 16, sy, x + w + 42, sy + 28], radius=5, fill=(0, 0, 0, 0), outline=(*c2, 220), width=2)
        return

    # Standard sleek neon / gold / comic / pip_glow / cctv / hud / editorial frames
    w_outer = 10 if style in ("neon", "pip_glow", "comic") else 6
    base_d.rounded_rectangle(box_out, radius=rad + 4, outline=(*col, 235), width=w_outer)
    base_d.rounded_rectangle(box_in, radius=rad, outline=(255, 255, 255, 235), width=3)
    hi_d.rounded_rectangle(box_out, radius=rad + 4, outline=(255, 255, 255, 255), width=5)

    if style in ("neon", "hud", "cctv"):
        _draw_brackets(base_d, x - 16, y - 16, w + 32, h + 32, 42, (*alt, 255), bw=5)
        _draw_brackets(hi_d, x - 16, y - 16, w + 32, h + 32, 42, (255, 255, 255, 255), bw=4)
    elif style in ("gold", "editorial"):
        base_d.rounded_rectangle([x - 16, y - 16, x + w + 16, y + h + 16], radius=rad + 8, outline=(*alt, 175), width=2)
        # Small corner diamond clasps
        for cx, cy in [(x - 16, y - 16), (x + w + 16, y - 16), (x - 16, y + h + 16), (x + w + 16, y + h + 16)]:
            base_d.polygon([(cx, cy - 8), (cx + 8, cy), (cx, cy + 8), (cx - 8, cy)], fill=(*c1, 255))
    elif style == "comic":
        base_d.rounded_rectangle([x - 14, y - 14, x + w + 14, y + h + 14], radius=rad + 4, outline=(*alt, 255), width=4)

    if style == "hud":
        # Decorative micro telemetry tick marks along top/bottom rim (zero text)
        for tx in range(x + 60, x + w - 60, 26):
            th = 10 if ((tx - x) // 26) % 4 == 0 else 5
            base_d.line([(tx, y - 18), (tx, y - 18 - th)], fill=(*c1, 210), width=2)
            base_d.line([(tx, y + h + 18), (tx, y + h + 18 + th)], fill=(*c2, 180), width=2)
    elif style == "cctv":
        # Subtle crosshair ticks on outer frame midpoints (strictly outside viewport!)
        mx, my = x + w // 2, y + h // 2
        base_d.line([(mx - 24, y - 14), (mx + 24, y - 14)], fill=(*c1, 230), width=3)
        base_d.line([(mx - 24, y + h + 14), (mx + 24, y + h + 14)], fill=(*c1, 230), width=3)
        base_d.line([(x - 14, my - 24), (x - 14, my + 24)], fill=(*c1, 230), width=3)
        base_d.line([(x + w + 14, my - 24), (x + w + 14, my + 24)], fill=(*c1, 230), width=3)


def render_one_rig(spec: dict[str, Any]) -> str:
    stem, w, h = spec["stem"], spec["w"], spec["h"]
    style, rad = spec["style"], spec["rad"]
    c1, c2 = spec["c1"], spec["c2"]
    pip = spec["pip"]
    slots = spec["slots"]
    # Framed slots: in PIP mode, skip Slot 1 (fullscreen main canvas) when drawing borders!
    framed_slots = slots[1:] if pip else slots

    # Build static base frame + highlight accent frame + exact cutout mask
    base_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hi_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base_d = ImageDraw.Draw(base_img)
    hi_d = ImageDraw.Draw(hi_img)

    # Subtle outer structural divider bar between multi-panel slots
    if not pip and len(framed_slots) == 2 and style in ("neon", "gold", "hud"):
        s0, s1 = framed_slots
        if s0["y"] == s1["y"]:  # left-right split
            mx = (s0["x"] + s0["w"] + s1["x"]) // 2
            base_d.line([(mx, s0["y"] - 28), (mx, s0["y"] + s0["h"] + 28)], fill=(*c1, 190), width=4)
            hi_d.line([(mx, s0["y"] - 28), (mx, s0["y"] + s0["h"] + 28)], fill=(255, 255, 255, 255), width=4)
        else:  # top-bottom split
            my = (s0["y"] + s0["h"] + s1["y"]) // 2
            base_d.line([(s0["x"] - 28, my), (s0["x"] + s0["w"] + 28, my)], fill=(*c1, 190), width=4)
            hi_d.line([(s0["x"] - 28, my), (s0["x"] + s0["w"] + 28, my)], fill=(255, 255, 255, 255), width=4)

    for i, s in enumerate(framed_slots):
        _draw_slot_frame(base_d, hi_d, s, style, rad, c1, c2, i)

    # Half-res Gaussian bloom for rich neon/gold/glass halo
    sm = base_img.resize((w // 2, h // 2), Image.Resampling.BILINEAR)
    glow = sm.filter(ImageFilter.GaussianBlur(radius=9.0)).resize((w, h), Image.Resampling.BILINEAR)

    # Build strict viewport cutout mask (0 inside EVERY framed slot, 1 outside)
    cut_img = Image.new("L", (w, h), 255)
    cut_d = ImageDraw.Draw(cut_img)
    for s in framed_slots:
        cut_d.rounded_rectangle([s["x"], s["y"], s["x"] + s["w"] - 1, s["y"] + s["h"] - 1], radius=rad, fill=0)
    cut = (np.asarray(cut_img, dtype=np.float32) * (1.0 / 255.0))[:, :, None]

    # Combine base + soft bloom and enforce exact zero-alpha cutout inside every slot
    b_arr = np.asarray(base_img, dtype=np.float32)
    g_arr = np.asarray(glow, dtype=np.float32)
    h_arr = np.asarray(hi_img, dtype=np.float32)
    glow_strength = 0.85 if style in ("neon", "pip_glow", "hud") else 0.55
    comp = np.empty((h, w, 4), dtype=np.float32)
    comp[:, :, :3] = np.clip(b_arr[:, :, :3] + g_arr[:, :, :3] * glow_strength, 0.0, 255.0)
    al1 = b_arr[:, :, 3] / 255.0
    al2 = np.clip(g_arr[:, :, 3] * (glow_strength / 255.0), 0.0, 1.0)
    comp[:, :, 3] = np.clip((1.0 - (1.0 - al1) * (1.0 - al2)) * 255.0, 0.0, 255.0)
    comp *= cut
    h_arr *= cut

    # Precompute diagonal phase grid for travelling metallic/neon specular glint
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    diag = (xx * 0.65 + yy * 0.65)
    hi_mask = (h_arr[:, :, 3] / 255.0)
    c_glint = np.array([min(255, c1[0] + 95), min(255, c1[1] + 95), min(255, c1[2] + 95)], dtype=np.float32)

    # Precompute per-panel region weights for staggered reveal animation (0.0 -> 0.72s)
    panel_boxes = []
    for s in framed_slots:
        panel_boxes.append((max(0, s["y"] - 64), min(h, s["y"] + s["h"] + 64),
                            max(0, s["x"] - 64), min(w, s["x"] + s["w"] + 64)))

    # Setup BT.709 H.264 MP4 + optional VP9 yuva420p Alpha WebM encoders
    mp4_path = OUT_DIR / f"{stem}.mp4"
    webm_path = OUT_DIR / f"{stem}.webm" if spec["webm"] else None
    mp4_cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "pipe:0",
        "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "18",
        "-preset", "medium", "-threads", "2",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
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

    # Pre-allocate per-frame working buffers
    frame_rgba = np.empty((h, w, 4), dtype=np.uint8)
    frame_rgb = np.empty((h, w, 3), dtype=np.uint8)
    stagger = 0.14 if len(framed_slots) >= 2 else 0.0

    for fi in range(N_FRAMES):
        t = fi / float(FPS)
        # Travelling specular beam sweeping across borders cleanly (2 smooth cycles over 4.0s)
        sweep_pos = ((t * 0.62) % 1.45) - 0.12
        band = np.exp(-((diag - sweep_pos) ** 2) * 145.0)
        pulse = 0.88 + 0.12 * math.sin(2.0 * math.pi * t * 1.0)
        glint_amt = (band * hi_mask * 1.15)[:, :, None]

        cur = comp * pulse
        cur[:, :, :3] = np.clip(cur[:, :, :3] + glint_amt * c_glint[None, None, :], 0.0, 255.0)
        cur[:, :, 3] = np.clip(cur[:, :, 3] + glint_amt[:, :, 0] * 140.0, 0.0, 255.0)

        # Kinetic staggered draw-in reveal during opening 0.0s .. 0.85s
        if t < 0.85:
            rev_mask = np.zeros((h, w), dtype=np.float32)
            for idx_p, (y0, y1, x0, x1) in enumerate(panel_boxes):
                u = max(0.0, min(1.0, (t - idx_p * stagger) / 0.42))
                e = 1.0 - (1.0 - u) ** 3
                if e > 0.0:
                    # Directional wipe-in from top-left + smooth opacity ramp
                    cx_lim = x0 + int((x1 - x0) * min(1.0, e * 1.15))
                    cy_lim = y0 + int((y1 - y0) * min(1.0, e * 1.15))
                    rev_mask[y0:cy_lim, x0:cx_lim] = np.maximum(rev_mask[y0:cy_lim, x0:cx_lim], e)
            cur[:, :, 3] *= rev_mask
            cur[:, :, :3] *= rev_mask[:, :, None]

        # Subtle CCTV/HUD live indicator pulse dot (strictly outside viewport!)
        if style in ("cctv", "hud"):
            blink = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(2.0 * math.pi * t * 2.0))
            s0 = framed_slots[0]
            dy0, dx0 = max(4, s0["y"] - 24), max(4, s0["x"] + 28)
            cur[dy0 : dy0 + 10, dx0 : dx0 + 10, 0] = c2[0] * blink
            cur[dy0 : dy0 + 10, dx0 : dx0 + 10, 1] = c2[1] * blink
            cur[dy0 : dy0 + 10, dx0 : dx0 + 10, 2] = c2[2] * blink
            cur[dy0 : dy0 + 10, dx0 : dx0 + 10, 3] = 255.0 * blink

        np.clip(cur, 0.0, 255.0, out=cur)
        if p_webm is not None and p_webm.stdin is not None:
            frame_rgba[:] = cur.astype(np.uint8)
            p_webm.stdin.write(frame_rgba.tobytes())
        # Premultiply onto pure black (0,0,0) for Screen-ready MP4
        alpha_f = cur[:, :, 3:4] * (1.0 / 255.0)
        frame_rgb[:] = (cur[:, :, :3] * alpha_f).astype(np.uint8)
        assert p_mp4.stdin is not None
        p_mp4.stdin.write(frame_rgb.tobytes())

    assert p_mp4.stdin is not None
    p_mp4.stdin.close()
    if p_mp4.wait() != 0:
        raise RuntimeError(f"MP4 encode failed: {mp4_path.name}")
    if p_webm is not None and p_webm.stdin is not None:
        p_webm.stdin.close()
        if p_webm.wait() != 0:
            raise RuntimeError(f"WebM encode failed: {webm_path}")
    return f"[OK] {stem} ({w}x{h}, slots={len(slots)}, webm={spec['webm']})"


def verify_all() -> None:
    mp4s = sorted(OUT_DIR.glob("rig_*.mp4"))
    webms = sorted(OUT_DIR.glob("rig_*.webm"))
    assert len(mp4s) == 24 and len(webms) == 12, f"Counts mismatch: {len(mp4s)} mp4, {len(webms)} webm"
    for spec in RIG_SPECS:
        mp = OUT_DIR / f"{spec['stem']}.mp4"
        info = json.loads(subprocess.check_output([FFPROBE, "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(mp)]))
        vs = [s for s in info["streams"] if s.get("codec_type") == "video"][0]
        assert vs["codec_name"] == "h264" and vs["pix_fmt"] == "yuv420p" and vs.get("color_range") == "tv" and vs.get("color_space") == "bt709", vs
        assert (vs["width"], vs["height"]) == (spec["w"], spec["h"])
        if spec["webm"]:
            wp = OUT_DIR / f"{spec['stem']}.webm"
            wi = json.loads(subprocess.check_output([FFPROBE, "-v", "quiet", "-c:v", "libvpx-vp9", "-print_format", "json", "-show_streams", str(wp)]))
            wv = [s for s in wi["streams"] if s.get("codec_type") == "video"][0]
            assert wv["codec_name"] == "vp9" and wv["pix_fmt"] == "yuva420p", wv
            # Verify midframe slot centers are strictly transparent (alpha == 0)
            raw = subprocess.check_output([FFMPEG, "-v", "error", "-c:v", "libvpx-vp9", "-ss", "2.0", "-i", str(wp),
                                           "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgba", "-"])
            arr = np.frombuffer(raw, dtype=np.uint8).reshape(spec["h"], spec["w"], 4)
            framed = spec["slots"][1:] if spec["pip"] else spec["slots"]
            for sl in framed:
                cx, cy = sl["x"] + sl["w"] // 2, sl["y"] + sl["h"] // 2
                patch = arr[cy - 20 : cy + 20, cx - 20 : cx + 20, 3]
                assert int(patch.max()) == 0, f"Non-transparent slot center in {wp.name}: max_a={int(patch.max())}"


def main() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as ex:
        for msg in ex.map(render_one_rig, RIG_SPECS):
            print(msg, flush=True)
    verify_all()
    print(f"[VERIFIED 29_] 24 60fps MP4s (12x 9:16 + 12x 16:9) + 12 VP9 yuva420p Alpha WebMs OK in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
