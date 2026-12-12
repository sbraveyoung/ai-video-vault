#!/usr/bin/env python3
"""Render 20 RGBA Platform Safe-Zone & Composition Crop Reference Masks (safe_01..20.png)."""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT_CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FONT_SANS = "/System/Library/Fonts/HelveticaNeue.ttc"


def get_font(size: int, cjk: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [(FONT_CJK, 1), (FONT_CJK, 0)] if cjk else [(FONT_SANS, 1), (FONT_SANS, 0)]
    for path, idx in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size, index=idx)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_dashed_rect(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int],
                     color: tuple[int, int, int, int], width: int = 3, dash: int = 18, gap: int = 12) -> None:
    x0, y0, x1, y1 = box
    step = dash + gap
    for x in range(x0, x1, step):
        draw.line([(x, y0), (min(x + dash, x1), y0)], fill=color, width=width)
        draw.line([(x, y1), (min(x + dash, x1), y1)], fill=color, width=width)
    for y in range(y0, y1, step):
        draw.line([(x0, y), (x0, min(y + dash, y1))], fill=color, width=width)
        draw.line([(x1, y), (x1, min(y + dash, y1))], fill=color, width=width)


def draw_badge(draw: ImageDraw.ImageDraw, x: int, y: int, text: str,
               bg: tuple[int, int, int, int] = (15, 23, 42, 215),
               fg: tuple[int, int, int, int] = (248, 250, 252, 255), size: int = 24) -> None:
    font = get_font(size, cjk=True)
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 14, 8
    draw.rounded_rectangle((x, y, x + tw + pad_x * 2, y + th + pad_y * 2), radius=8, fill=bg)
    draw.text((x + pad_x - bb[0], y + pad_y - bb[1]), text, font=font, fill=fg)


def draw_danger_zone(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], label: str,
                     tint: tuple[int, int, int, int] = (239, 68, 68, 86),
                     border: tuple[int, int, int, int] = (248, 113, 113, 215)) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=tint, outline=border, width=2)
    # Subtle diagonal warning hatch
    step = 36
    for k in range(-(y1 - y0), (x1 - x0) + (y1 - y0), step):
        px0 = max(x0, x0 + k)
        py0 = y0 + max(0, -k)
        px1 = min(x1, x0 + k + (y1 - y0))
        py1 = y0 + min(y1 - y0, (x1 - x0) - k)
        if px0 < px1 and py0 < py1:
            draw.line([(px0, py0), (px1, py1)], fill=(255, 255, 255, 34), width=2)
    if label:
        draw_badge(draw, x0 + 16, y0 + 14, label, bg=(153, 27, 27, 220), size=22)


def draw_corner_ticks(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int],
                      color: tuple[int, int, int, int], length: int = 38, width: int = 5) -> None:
    x0, y0, x1, y1 = box
    for (cx, cy, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        draw.line([(cx, cy), (cx + sx * length, cy)], fill=color, width=width)
        draw.line([(cx, cy), (cx, cy + sy * length)], fill=color, width=width)


SAFE_SPECS = [
    ("safe_01_抖音9比16全屏UI安全区遮罩_Douyin_9x16.png", 1080, 1920, "douyin_9x16"),
    ("safe_02_抖音个人主页3比4封面居中裁切框_DouyinProfileCrop_9x16.png", 1080, 1920, "douyin_3x4_crop"),
    ("safe_03_微信视频号9比16全屏安全区_WeChatChannels_9x16.png", 1080, 1920, "wechat_9x16"),
    ("safe_04_微信视频号6比7信息流居中裁切框_WeChatFeed6x7_9x16.png", 1080, 1920, "wechat_6x7_crop"),
    ("safe_05_微信视频号16比9横屏安全区_WeChatChannels_16x9.png", 1920, 1080, "wechat_16x9"),
    ("safe_06_微信视频号4比3横屏封面裁切参考_WeChat4x3Crop_16x9.png", 1920, 1080, "wechat_4x3_crop"),
    ("safe_07_小红书3比4封面黄金安全区_Xiaohongshu_3x4.png", 1080, 1440, "xhs_3x4"),
    ("safe_08_小红书9比16全屏笔记安全区_Xiaohongshu_9x16.png", 1080, 1920, "xhs_9x16"),
    ("safe_09_B站16比9封面时长角标避让安全区_Bilibili_16x9.png", 1920, 1080, "bili_16x9"),
    ("safe_10_YouTube与通用16比9缩略图安全区_YouTubeThumb_16x9.png", 1920, 1080, "yt_16x9"),
    ("safe_11_电视广电16比9动作与字幕安全框_BroadcastTitleActionSafe_16x9.png", 1920, 1080, "smpte_16x9"),
    ("safe_12_三分法黄金井字构图参考线_RuleOfThirds_16x9.png", 1920, 1080, "thirds_16x9"),
    ("safe_13_三分法竖屏构图参考线_RuleOfThirds_9x16.png", 1080, 1920, "thirds_9x16"),
    ("safe_14_斐波那契黄金螺旋构图线_GoldenSpiral_16x9.png", 1920, 1080, "golden_spiral"),
    ("safe_15_电影对角线与对称引导构图线_DiagonalCinemaGuide_16x9.png", 1920, 1080, "diagonal_cinema"),
    ("safe_16_宽银幕235比1遮幅与构图安全线_Scope235Guide_16x9.png", 1920, 1080, "scope_235"),
    ("safe_17_竖屏双分屏50比50上下对照参考线_DualSplitVertical_9x16.png", 1080, 1920, "dual_v"),
    ("safe_18_横屏双分屏50比50左右对照参考线_DualSplitHorizontal_16x9.png", 1920, 1080, "dual_h"),
    ("safe_19_三联屏宫格封面等分对齐参考线_TripleGridCover_16x9.png", 1920, 1080, "triple_16x9"),
    ("safe_20_竖屏三段式短剧封面黄金构图框_TripleBandDrama_9x16.png", 1080, 1920, "triple_drama"),
]


def render_safezone(fname: str, w: int, h: int, kind: str, out_dir: Path) -> str:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    GREEN = (52, 211, 153, 240)
    CYAN = (56, 189, 248, 240)
    GOLD = (251, 191, 36, 240)
    WHITE = (255, 255, 255, 225)

    if kind == "douyin_9x16":
        draw_danger_zone(d, (0, 0, w, 165), "TOP NAV / SEARCH (165px)")
        draw_danger_zone(d, (w - 175, 760, w, h - 420), "UI RAIL")
        draw_danger_zone(d, (0, h - 420, w, h), "CAPTION / AUDIO BAR (420px)")
        safe = (56, 190, w - 195, h - 445)
        draw_dashed_rect(d, safe, GREEN, width=4)
        draw_corner_ticks(d, safe, GREEN)
        draw_badge(d, safe[0] + 18, safe[1] + 18, "抖音 9:16 视觉安全区 SAFE ZONE", bg=(6, 95, 70, 230), size=26)
    elif kind == "douyin_3x4_crop":
        # Centered 1080x1440 3:4 crop + 1:1 inner preview
        y0, y1 = (h - 1440) // 2, (h + 1440) // 2
        d.rectangle((0, 0, w, y0), fill=(15, 23, 42, 130))
        d.rectangle((0, y1, w, h), fill=(15, 23, 42, 130))
        draw_dashed_rect(d, (24, y0, w - 24, y1), CYAN, width=5)
        draw_corner_ticks(d, (24, y0, w - 24, y1), CYAN, length=48, width=6)
        sq0, sq1 = (h - 1080) // 2, (h + 1080) // 2
        draw_dashed_rect(d, (40, sq0, w - 40, sq1), GOLD, width=3)
        draw_badge(d, 44, y0 + 24, "抖音主页 3:4 封面裁切框 (1080×1440)", bg=(12, 74, 110, 235), size=26)
        draw_badge(d, 56, sq0 + 20, "1:1 核心视觉区 (1080×1080)", bg=(146, 64, 14, 225), size=22)
    elif kind == "wechat_9x16":
        draw_danger_zone(d, (0, 0, w, 150), "微信视频号顶部状态栏 (150px)")
        draw_danger_zone(d, (w - 160, 820, w, h - 390), "互动区")
        draw_danger_zone(d, (0, h - 390, w, h), "底部文案/点赞/进度区 (390px)")
        safe = (54, 176, w - 180, h - 415)
        draw_dashed_rect(d, safe, GREEN, width=4)
        draw_corner_ticks(d, safe, GREEN)
        draw_badge(d, safe[0] + 18, safe[1] + 18, "微信视频号 9:16 安全区 SAFE AREA", bg=(6, 95, 70, 230), size=25)
    elif kind == "wechat_6x7_crop":
        # Centered 1080x1260 6:7 WeChat feed card
        y0, y1 = (h - 1260) // 2, (h + 1260) // 2
        d.rectangle((0, 0, w, y0), fill=(15, 23, 42, 135))
        d.rectangle((0, y1, w, h), fill=(15, 23, 42, 135))
        draw_dashed_rect(d, (20, y0, w - 20, y1), GREEN, width=5)
        draw_corner_ticks(d, (20, y0, w - 20, y1), GREEN, length=52, width=6)
        draw_badge(d, 40, y0 + 24, "视频号朋友圈/信息流 6:7 居中裁切框 (1080×1260)", bg=(6, 95, 70, 235), size=24)
    elif kind == "wechat_16x9":
        draw_danger_zone(d, (0, 0, w, 96), "顶部信息栏 (96px)")
        draw_danger_zone(d, (0, h - 165, w, h), "底部标题/进度/互动条 (165px)")
        draw_danger_zone(d, (w - 220, h - 255, w, h - 165), "角标区")
        safe = (96, 116, w - 96, h - 185)
        draw_dashed_rect(d, safe, GREEN, width=4)
        draw_corner_ticks(d, safe, GREEN)
        draw_badge(d, safe[0] + 18, safe[1] + 18, "视频号横屏 16:9 内容安全区", bg=(6, 95, 70, 230), size=26)
    elif kind == "wechat_4x3_crop":
        x0, x1 = (w - 1440) // 2, (w + 1440) // 2
        d.rectangle((0, 0, x0, h), fill=(15, 23, 42, 130))
        d.rectangle((x1, 0, w, h), fill=(15, 23, 42, 130))
        draw_dashed_rect(d, (x0, 24, x1, h - 24), CYAN, width=5)
        draw_corner_ticks(d, (x0, 24, x1, h - 24), CYAN, length=50, width=6)
        draw_badge(d, x0 + 26, 44, "横屏转 4:3 封面居中裁切框 (1440×1080)", bg=(12, 74, 110, 235), size=26)
    elif kind == "xhs_3x4":
        draw_danger_zone(d, (0, 0, w, 108), "顶部角标/返回避让 (108px)")
        draw_danger_zone(d, (0, h - 190, w, h), "底部标题/分页点避让 (190px)")
        safe = (54, 128, w - 54, h - 210)
        draw_dashed_rect(d, safe, GOLD, width=4)
        draw_corner_ticks(d, safe, GOLD)
        draw_badge(d, safe[0] + 18, safe[1] + 18, "小红书 3:4 封面黄金安全区 (1080×1440)", bg=(146, 64, 14, 235), size=25)
    elif kind == "xhs_9x16":
        draw_danger_zone(d, (0, 0, w, 155), "小红书顶部栏 (155px)")
        draw_danger_zone(d, (0, h - 340, w, h), "底部文案/评论交互栏 (340px)")
        y0, y1 = (h - 1440) // 2, (h + 1440) // 2
        draw_dashed_rect(d, (32, y0, w - 32, y1), GOLD, width=4)
        safe = (56, 180, w - 120, h - 365)
        draw_dashed_rect(d, safe, GREEN, width=4)
        draw_badge(d, 56, y0 + 18, "小红书 9:16 安全区 + 3:4 封面窗", bg=(6, 95, 70, 235), size=24)
    elif kind == "bili_16x9":
        draw_danger_zone(d, (w - 280, h - 140, w - 20, h - 20), "时长角标 (260×120)")
        draw_danger_zone(d, (20, 20, 280, 115), "左上角标区")
        draw_danger_zone(d, (w - 260, 20, w - 20, 115), "右上角标区")
        safe = (96, 128, w - 96, h - 155)
        draw_dashed_rect(d, safe, CYAN, width=4)
        draw_corner_ticks(d, safe, CYAN)
        draw_badge(d, safe[0] + 18, safe[1] + 18, "B站 16:9 封面视觉安全区 (避让时长与角标)", bg=(12, 74, 110, 235), size=26)
    elif kind == "yt_16x9":
        draw_danger_zone(d, (w - 310, h - 145, w - 18, h - 18), "TIMESTAMP (292×127)")
        action = (int(w * 0.05), int(h * 0.05), int(w * 0.95), int(h * 0.95))
        title = (int(w * 0.10), int(h * 0.10), int(w * 0.90), int(h * 0.90))
        draw_dashed_rect(d, action, CYAN, width=3)
        draw_dashed_rect(d, title, GREEN, width=4)
        draw_badge(d, title[0] + 16, title[1] + 16, "YouTube / 通用 16:9 缩略图安全区", bg=(6, 95, 70, 235), size=26)
    elif kind == "smpte_16x9":
        action = (int(w * 0.05), int(h * 0.05), int(w * 0.95), int(h * 0.95))
        title = (int(w * 0.10), int(h * 0.10), int(w * 0.90), int(h * 0.90))
        d.rectangle(action, outline=CYAN, width=3)
        draw_dashed_rect(d, title, GOLD, width=4)
        cx, cy = w // 2, h // 2
        d.line([(cx - 48, cy), (cx + 48, cy)], fill=WHITE, width=3)
        d.line([(cx, cy - 48), (cx, cy + 48)], fill=WHITE, width=3)
        d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), outline=WHITE, width=3)
        draw_badge(d, action[0] + 16, action[1] + 14, "ACTION SAFE 90% (SMPTE)", bg=(12, 74, 110, 230), size=22)
        draw_badge(d, title[0] + 16, title[1] + 14, "TITLE SAFE 80% 字幕安全框", bg=(146, 64, 14, 230), size=22)
    elif kind in ("thirds_16x9", "thirds_9x16"):
        for k in (1, 2):
            x = int(w * k / 3)
            y = int(h * k / 3)
            d.line([(x, 0), (x, h)], fill=(255, 255, 255, 195), width=3)
            d.line([(0, y), (w, y)], fill=(255, 255, 255, 195), width=3)
        for ix in (1, 2):
            for iy in (1, 2):
                px, py = int(w * ix / 3), int(h * iy / 3)
                d.ellipse((px - 22, py - 22, px + 22, py + 22), outline=GOLD, width=4)
                d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=GOLD)
        draw_badge(d, 36, 36, "RULE OF THIRDS 三分法黄金构图参考线", bg=(15, 23, 42, 225), size=24)
    elif kind == "golden_spiral":
        # Golden rectangle & logarithmic Fibonacci spiral
        phi = (1.0 + math.sqrt(5.0)) / 2.0
        gx0, gy0, gx1, gy1 = 86, 0, w - 86, h
        d.rectangle((gx0, gy0, gx1, gy1), outline=(251, 191, 36, 175), width=3)
        # Subdivide golden squares and draw circular quarter arcs
        x0, y0, x1, y1 = float(gx0), float(gy0), float(gx1), float(gy1)
        for step in range(7):
            rw, rh = x1 - x0, y1 - y0
            m = step % 4
            if m == 0:  # square on left
                s = rh
                d.line([(x0 + s, y0), (x0 + s, y1)], fill=(251, 191, 36, 130), width=2)
                d.arc((x0, y0, x0 + 2 * s, y0 + 2 * s), 180, 270, fill=GOLD, width=5)
                x0 += s
            elif m == 1:  # square on top
                s = rw
                d.line([(x0, y0 + s), (x1, y0 + s)], fill=(251, 191, 36, 130), width=2)
                d.arc((x0 - s, y0, x1, y0 + 2 * s), 270, 360, fill=GOLD, width=5)
                y0 += s
            elif m == 2:  # square on right
                s = rh
                d.line([(x1 - s, y0), (x1 - s, y1)], fill=(251, 191, 36, 130), width=2)
                d.arc((x1 - 2 * s, y0 - s, x1, y1), 0, 90, fill=GOLD, width=5)
                x1 -= s
            else:  # square on bottom
                s = rw
                d.line([(x0, y1 - s), (x1, y1 - s)], fill=(251, 191, 36, 130), width=2)
                d.arc((x0, y1 - 2 * s, x0 + 2 * s, y1), 90, 180, fill=GOLD, width=5)
                y1 -= s
        draw_badge(d, 110, 32, "GOLDEN SPIRAL 斐波那契黄金螺旋构图", bg=(15, 23, 42, 225), size=24)
    elif kind == "diagonal_cinema":
        d.line([(0, 0), (w, h)], fill=CYAN, width=3)
        d.line([(w, 0), (0, h)], fill=CYAN, width=3)
        d.line([(w // 2, 0), (w // 2, h)], fill=(255, 255, 255, 165), width=2)
        d.line([(0, h // 2), (w, h // 2)], fill=(255, 255, 255, 165), width=2)
        # Harmonic perpendicular diagonals
        d.line([(0, h), (int(w * 0.36), 0)], fill=GOLD, width=3)
        d.line([(w, 0), (int(w * 0.64), h)], fill=GOLD, width=3)
        draw_badge(d, 36, 36, "DIAGONAL & HARMONIC CINEMA GUIDE 电影对角线构图", bg=(15, 23, 42, 225), size=24)
    elif kind == "scope_235":
        bar = (h - 816) // 2  # 132px top and bottom for exact 2.35:1 inside 1920x1080
        d.rectangle((0, 0, w, bar), fill=(0, 0, 0, 175))
        d.rectangle((0, h - bar, w, h), fill=(0, 0, 0, 175))
        d.line([(0, bar), (w, bar)], fill=GOLD, width=4)
        d.line([(0, h - bar), (w, h - bar)], fill=GOLD, width=4)
        draw_dashed_rect(d, (96, bar + 36, w - 96, h - bar - 36), WHITE, width=3)
        draw_badge(d, 40, 40, "2.35:1 ANAMORPHIC SCOPE GUIDE (1920×816 ACTIVE)", bg=(15, 23, 42, 230), size=24)
    elif kind == "dual_v":
        mid = h // 2
        d.line([(0, mid), (w, mid)], fill=GOLD, width=6)
        draw_dashed_rect(d, (40, 120, w - 40, mid - 30), CYAN, width=4)
        draw_dashed_rect(d, (40, mid + 30, w - 40, h - 180), GREEN, width=4)
        draw_badge(d, 56, 138, "UPPER PANEL A (50%) 上画面区", bg=(12, 74, 110, 230), size=24)
        draw_badge(d, 56, mid + 48, "LOWER PANEL B (50%) 下画面区", bg=(6, 95, 70, 230), size=24)
    elif kind == "dual_h":
        mid = w // 2
        d.line([(mid, 0), (mid, h)], fill=GOLD, width=6)
        draw_dashed_rect(d, (48, 72, mid - 28, h - 72), CYAN, width=4)
        draw_dashed_rect(d, (mid + 28, 72, w - 48, h - 72), GREEN, width=4)
        draw_badge(d, 68, 92, "LEFT / BEFORE (50%)", bg=(12, 74, 110, 230), size=24)
        draw_badge(d, mid + 48, 92, "RIGHT / AFTER (50%)", bg=(6, 95, 70, 230), size=24)
    elif kind == "triple_16x9":
        cw = w // 3
        for idx, lbl in enumerate(["PANEL 1 (LEFT)", "PANEL 2 (CENTER)", "PANEL 3 (RIGHT)"]):
            x0, x1 = idx * cw + 14, (idx + 1) * cw - 14
            draw_dashed_rect(d, (x0, 54, x1, h - 54), CYAN if idx != 1 else GOLD, width=4)
            draw_badge(d, x0 + 20, 74, lbl, bg=(15, 23, 42, 230), size=22)
    elif kind == "triple_drama":
        # Top hook title band + middle 3:4 hero visual window + bottom episode badge band
        draw_dashed_rect(d, (48, 170, w - 48, 430), GOLD, width=4)
        draw_dashed_rect(d, (48, 455, w - 48, 1465), CYAN, width=5)
        draw_dashed_rect(d, (48, 1490, w - 48, 1675), GREEN, width=4)
        draw_badge(d, 68, 190, "顶部爆款三行标题区 HOOK HEADLINE BAND", bg=(146, 64, 14, 235), size=24)
        draw_badge(d, 68, 478, "居中核心视觉主窗 HERO VISUAL FRAME", bg=(12, 74, 110, 235), size=24)
        draw_badge(d, 68, 1510, "底部剧集标签/号召区 EPISODE BADGE BAND", bg=(6, 95, 70, 235), size=24)

    out = out_dir / fname
    img.save(out, "PNG", optimize=True)
    return f"{fname} ({w}x{h} RGBA)"
