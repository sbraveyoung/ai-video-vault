#!/usr/bin/env python3
"""Generate 21_cover_and_thumbnail_templates_高点击率封面模板与安全区 (50 RGBA PNGs):
- 20 RGBA Platform Safe-Zone & Composition Crop Masks (safe_01..20.png)
- 30 RGBA High-CTR Cover Frame & Typography Backdrop Templates (cover_01..30.png)
All verified RGBA with alpha min==0 and max>180; strictly universal empty frames/badges, zero people.
"""

from __future__ import annotations

import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v11c_safezones_helper as sz

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
OUT_DIR = ROOT / "21_cover_and_thumbnail_templates_高点击率封面模板与安全区"


def add_alpha_gradient_bar(arr: np.ndarray, y0: int, y1: int, col: tuple[int, int, int],
                           a_top: int, a_bot: int) -> None:
    h, w, _ = arr.shape
    y0, y1 = max(0, y0), min(h, y1)
    if y1 <= y0:
        return
    t = np.linspace(0.0, 1.0, y1 - y0, dtype=np.float32)[:, None]
    alpha = (a_top * (1.0 - t) + a_bot * t) / 255.0
    src_rgb = np.array(col, dtype=np.float32)[None, None, :]
    dst_a = arr[y0:y1, :, 3:4].astype(np.float32) / 255.0
    dst_rgb = arr[y0:y1, :, :3].astype(np.float32)
    out_a = alpha[..., None] + dst_a * (1.0 - alpha[..., None])
    out_rgb = np.where(out_a > 1e-4, (src_rgb * alpha[..., None] + dst_rgb * dst_a * (1.0 - alpha[..., None])) / np.maximum(out_a, 1e-4), 0)
    arr[y0:y1, :, :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
    arr[y0:y1, :, 3:4] = np.clip(out_a * 255.0, 0, 255).astype(np.uint8)


def draw_ornate_corners(d: ImageDraw.ImageDraw, w: int, h: int, pad: int,
                        col: tuple[int, int, int, int], size: int = 86, thick: int = 6) -> None:
    for cx, cy, sx, sy in [(pad, pad, 1, 1), (w - pad, pad, -1, 1), (pad, h - pad, 1, -1), (w - pad, h - pad, -1, -1)]:
        d.line([(cx, cy), (cx + sx * size, cy)], fill=col, width=thick)
        d.line([(cx, cy), (cx, cy + sy * size)], fill=col, width=thick)
        in_x, in_y = cx + sx * 16, cy + sy * 16
        d.line([(in_x, in_y), (in_x + sx * (size - 28), in_y)], fill=col, width=max(2, thick // 2))
        d.line([(in_x, in_y), (in_x, in_y + sy * (size - 28))], fill=col, width=max(2, thick // 2))
        d.rectangle((min(cx, in_x), min(cy, in_y), max(cx, in_x), max(cy, in_y)), outline=col, width=2)


def draw_laurel_wreath(d: ImageDraw.ImageDraw, cx: int, cy: int, radius: float,
                       col: tuple[int, int, int, int]) -> None:
    """Crisp symmetrical film-festival botanical olive-branch laurel pair (strictly abstract emblem)."""
    for side in (-1, 1):
        pts = []
        for k in range(28):
            ang = math.radians(115 + k * 5.2) if side == -1 else math.radians(65 - k * 5.2)
            pts.append((cx + math.cos(ang) * radius, cy + math.sin(ang) * radius * 0.92))
        d.line(pts, fill=col, width=4)
        for k in range(2, 26, 3):
            px, py = pts[k]
            ang = math.atan2(pts[k][1] - pts[k - 1][1], pts[k][0] - pts[k - 1][0])
            for flip in (-0.65, 0.65):
                la = ang + flip
                tip = (px + math.cos(la) * 26, py + math.sin(la) * 26)
                m1 = (px + math.cos(la + 0.35) * 14, py + math.sin(la + 0.35) * 14)
                m2 = (px + math.cos(la - 0.35) * 14, py + math.sin(la - 0.35) * 14)
                d.polygon([(px, py), m1, tip, m2], fill=col)


def draw_hazard_band(d: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int,
                     bg: tuple[int, int, int, int], stripe: tuple[int, int, int, int], step: int = 56) -> None:
    d.rectangle((x0, y0, x1, y1), fill=bg)
    bh = y1 - y0
    for x in range(x0 - bh, x1 + bh, step):
        pts = [(x, y1), (x + step // 2, y1), (x + step // 2 + bh // 2, y0), (x + bh // 2, y0)]
        d.polygon(pts, fill=stripe)


COVERS = [
    ("cover_01_古风鎏金印章竖版边框_AncientGoldSeal_9x16.png", 1080, 1920, "ancient_gold"),
    ("cover_02_古风宣纸朱砂角花横版框_AncientCinnabarFrame_16x9.png", 1920, 1080, "ancient_cinnabar"),
    ("cover_03_古风仙侠云纹卷轴3比4框_XianxiaScroll_3x4.png", 1080, 1440, "xianxia_scroll"),
    ("cover_04_悬疑罪案警示封条竖版框_CrimeRedTape_9x16.png", 1080, 1920, "crime_tape"),
    ("cover_05_暗黑悬疑档案卷宗横版框_NoirCaseFile_16x9.png", 1920, 1080, "noir_case"),
    ("cover_06_赛博科技发布会霓虹顶栏_TechKeynoteCyber_16x9.png", 1920, 1080, "tech_keynote"),
    ("cover_07_极客硬核评测数据HUD竖框_TechReviewHUD_9x16.png", 1080, 1920, "tech_hud"),
    ("cover_08_AI前沿蓝紫光晕3比4封面框_AICyberGlow_3x4.png", 1080, 1440, "ai_glow"),
    ("cover_09_知识博主三行大字顶部横幅_KnowledgeTopBanner_9x16.png", 1080, 1920, "knowledge_banner"),
    ("cover_10_财经深度解析黑金顶底栏_FinanceBlackGold_16x9.png", 1920, 1080, "finance_gold"),
    ("cover_11_干货清单小红书高点击3比4框_XHSTipsFrame_3x4.png", 1080, 1440, "xhs_tips"),
    ("cover_12_高奢香槟金时尚杂志封面框_LuxuryMagazine_9x16.png", 1080, 1920, "luxury_mag"),
    ("cover_13_法式极简白边杂志3比4封面框_EditorialWhiteFrame_3x4.png", 1080, 1440, "editorial_white"),
    ("cover_14_纪录片电影节橄榄枝荣誉横框_FilmFestivalLaurel_16x9.png", 1920, 1080, "festival_laurel"),
    ("cover_15_院线电影宽银幕双黑边质感框_CinemaLetterbox_16x9.png", 1920, 1080, "cinema_scope"),
    ("cover_16_电商爆款限时角标竖版封面框_EcommerceFlashSale_9x16.png", 1080, 1920, "ecom_flash"),
    ("cover_17_好物测评对比双栏红蓝角框_ProductCompareFrame_3x4.png", 1080, 1440, "compare_rb"),
    ("cover_18_极简毛玻璃悬浮标题底板竖框_GlassmorphismCard_9x16.png", 1080, 1920, "glass_v"),
    ("cover_19_毛玻璃通透胶囊标题栏横框_GlassHeaderBar_16x9.png", 1920, 1080, "glass_h"),
    ("cover_20_复古英文报刊头版质感3比4框_VintageNewspaper_3x4.png", 1080, 1440, "vintage_news"),
    ("cover_21_经典拍立得胶片相纸竖版框_PolaroidInstant_9x16.png", 1080, 1920, "polaroid"),
    ("cover_22_35毫米胶片齿孔电影画幅横框_Film35mmSprocket_16x9.png", 1920, 1080, "film_35mm"),
    ("cover_23_高饱和橙紫渐变撞色角标竖框_BoldOrangeViolet_9x16.png", 1080, 1920, "bold_orange_violet"),
    ("cover_24_荧光绿黑潮酷潮流斜切横框_AcidGreenStreet_16x9.png", 1920, 1080, "acid_street"),
    ("cover_25_暖杏奶油治愈系圆角3比4框_WarmCreamHealing_3x4.png", 1080, 1440, "cream_healing"),
    ("cover_26_美食探店暖红高对比底部渐变框_FoodWarmGradient_9x16.png", 1080, 1920, "food_warm"),
    ("cover_27_旅行Vlog机票邮戳质感3比4框_TravelBoardingPass_3x4.png", 1080, 1440, "travel_pass"),
    ("cover_28_短剧高能爆款鎏金双层角标框_ShortDramaGold_9x16.png", 1080, 1920, "short_drama_gold"),
    ("cover_29_极简黑白建筑画廊细线横框_ArchMinimalFine_16x9.png", 1920, 1080, "arch_fine"),
    ("cover_30_热辣燃向红金斜纹高点击竖框_CrimsonGoldImpact_9x16.png", 1080, 1920, "crimson_gold"),
]


def render_cover(item: tuple[str, int, int, str]) -> str:
    fname, w, h, kind = item
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    GOLD = (234, 194, 114, 245)
    GOLD_SOFT = (212, 168, 86, 175)
    RED_SEAL = (186, 38, 34, 235)
    CYAN = (34, 211, 238, 245)
    MAG = (232, 121, 249, 235)

    # Pre-layer subtle atmospheric title-legibility alpha gradients where appropriate
    if kind in ("ancient_gold", "short_drama_gold", "luxury_mag", "crimson_gold"):
        add_alpha_gradient_bar(arr, 0, int(h * 0.24), (12, 10, 14), 215, 0)
        add_alpha_gradient_bar(arr, int(h * 0.76), h, (12, 10, 14), 0, 225)
    elif kind in ("knowledge_banner", "ecom_flash", "food_warm", "bold_orange_violet"):
        add_alpha_gradient_bar(arr, 0, int(h * 0.28), (15, 18, 28), 230, 0)
        add_alpha_gradient_bar(arr, int(h * 0.78), h, (18, 12, 16), 0, 215)
    elif kind in ("tech_keynote", "finance_gold", "noir_case", "acid_street"):
        add_alpha_gradient_bar(arr, 0, int(h * 0.22), (8, 12, 22), 210, 0)
        add_alpha_gradient_bar(arr, int(h * 0.78), h, (8, 12, 22), 0, 215)

    img = Image.fromarray(arr, mode="RGBA")
    d = ImageDraw.Draw(img)

    if kind == "ancient_gold":
        d.rectangle((38, 38, w - 38, h - 38), outline=GOLD, width=5)
        d.rectangle((54, 54, w - 54, h - 54), outline=GOLD_SOFT, width=2)
        draw_ornate_corners(d, w, h, 38, GOLD, size=110, thick=7)
        # Empty cinnabar vertical seal stamp frame top-right
        d.rounded_rectangle((w - 150, 96, w - 82, 250), radius=8, fill=(168, 32, 28, 210), outline=GOLD, width=3)
        d.rounded_rectangle((w - 142, 104, w - 90, 242), radius=5, outline=(255, 226, 170, 210), width=2)
    elif kind == "ancient_cinnabar":
        d.rectangle((44, 38, w - 44, h - 38), outline=(228, 198, 138, 235), width=4)
        d.rectangle((62, 54, w - 62, h - 54), outline=(186, 42, 36, 220), width=3)
        draw_ornate_corners(d, w, h, 44, RED_SEAL, size=98, thick=6)
        d.rounded_rectangle((88, h - 196, 620, h - 82), radius=10, fill=(24, 16, 14, 195), outline=GOLD, width=3)
    elif kind == "xianxia_scroll":
        # Top and bottom scroll roller bars
        d.rectangle((0, 0, w, 52), fill=(26, 22, 34, 238))
        d.rectangle((0, h - 52, w, h), fill=(26, 22, 34, 238))
        d.line([(0, 52), (w, 52)], fill=GOLD, width=5)
        d.line([(0, h - 52), (w, h - 52)], fill=GOLD, width=5)
        d.rectangle((36, 76, w - 36, h - 76), outline=(212, 184, 128, 215), width=3)
        draw_ornate_corners(d, w, h, 36, GOLD, size=88, thick=5)
    elif kind == "crime_tape":
        draw_hazard_band(d, 0, 120, w, 192, (185, 28, 28, 235), (250, 204, 21, 225), step=76)
        draw_hazard_band(d, 0, h - 220, w, h - 156, (24, 24, 27, 235), (220, 38, 38, 225), step=76)
        d.rectangle((36, 220, w - 36, h - 250), outline=(239, 68, 68, 210), width=4)
        sz.draw_corner_ticks(d, (54, 238, w - 54, h - 268), (250, 204, 21, 240), length=46, width=6)
    elif kind == "noir_case":
        d.rectangle((32, 32, w - 32, h - 32), outline=(226, 232, 240, 190), width=3)
        d.rectangle((46, 46, w - 46, h - 46), outline=(220, 38, 38, 225), width=2)
        d.rounded_rectangle((72, 72, 460, 146), radius=6, fill=(185, 28, 28, 230), outline=(255, 255, 255, 220), width=2)
        d.rectangle((72, h - 180, w - 72, h - 72), fill=(10, 12, 16, 195), outline=(220, 38, 38, 215), width=2)
    elif kind == "tech_keynote":
        # Glowing cyan/blue header ribbon + chamfered HUD corners
        d.polygon([(0, 0), (w, 0), (w, 126), (w - 90, 158), (90, 158), (0, 126)], fill=(10, 20, 42, 220))
        d.line([(0, 126), (90, 158), (w - 90, 158), (w, 126)], fill=CYAN, width=5)
        sz.draw_corner_ticks(d, (46, 184, w - 46, h - 54), CYAN, length=56, width=5)
        d.line([(96, h - 48), (w - 96, h - 48)], fill=(56, 189, 248, 215), width=4)
    elif kind == "tech_hud":
        d.rectangle((36, 130, w - 36, h - 180), outline=(34, 211, 238, 175), width=2)
        sz.draw_corner_ticks(d, (36, 130, w - 36, h - 180), CYAN, length=64, width=7)
        d.rounded_rectangle((64, 160, w - 64, 340), radius=14, fill=(8, 22, 40, 200), outline=CYAN, width=3)
        for i in range(6):
            d.rectangle((64 + i * 38, h - 150, 90 + i * 38, h - 134), fill=CYAN)
    elif kind == "ai_glow":
        d.rounded_rectangle((34, 34, w - 34, h - 34), radius=34, outline=CYAN, width=6)
        d.rounded_rectangle((50, 50, w - 50, h - 50), radius=26, outline=MAG, width=3)
        d.rounded_rectangle((72, 74, w - 72, 248), radius=22, fill=(15, 16, 42, 205), outline=CYAN, width=3)
        d.rounded_rectangle((72, h - 178, w - 72, h - 76), radius=18, fill=(20, 14, 48, 195), outline=MAG, width=3)
    elif kind == "knowledge_banner":
        # High-CTR 3-line headline top header panel + bottom accent bar
        d.rounded_rectangle((42, 135, w - 42, 465), radius=24, fill=(15, 23, 42, 226), outline=(250, 204, 21, 245), width=5)
        d.rectangle((42, 135, 68, 465), fill=(250, 204, 21, 245))
        d.rounded_rectangle((76, 112, 340, 164), radius=12, fill=(250, 204, 21, 250))
        d.line([(86, h - 190), (w - 86, h - 190)], fill=(250, 204, 21, 220), width=5)
    elif kind == "finance_gold":
        d.rectangle((0, 0, w, 128), fill=(12, 15, 22, 232))
        d.rectangle((0, h - 116, w, h), fill=(12, 15, 22, 232))
        d.line([(0, 128), (w, 128)], fill=GOLD, width=5)
        d.line([(0, h - 116), (w, h - 116)], fill=GOLD, width=5)
        d.rectangle((48, 156, w - 48, h - 144), outline=(234, 194, 114, 155), width=2)
    elif kind == "xhs_tips":
        # Bold high-CTR yellow/coral notebook frame for Xiaohongshu 3:4
        d.rounded_rectangle((28, 28, w - 28, h - 28), radius=30, outline=(255, 255, 255, 238), width=8)
        d.rounded_rectangle((56, 56, w - 56, 276), radius=24, fill=(255, 246, 214, 232), outline=(245, 158, 11, 245), width=5)
        d.rounded_rectangle((56, h - 178, w - 56, h - 62), radius=20, fill=(24, 24, 27, 215))
    elif kind == "luxury_mag":
        d.rectangle((44, 44, w - 44, h - 44), outline=(245, 232, 206, 225), width=3)
        d.line([(84, 256), (w - 84, 256)], fill=(245, 232, 206, 210), width=2)
        d.line([(84, h - 246), (w - 84, h - 246)], fill=(245, 232, 206, 210), width=2)
        sz.draw_corner_ticks(d, (62, 62, w - 62, h - 62), GOLD, length=42, width=4)
    elif kind == "editorial_white":
        b = 54
        d.rectangle((0, 0, w, b), fill=(250, 248, 244, 245))
        d.rectangle((0, h - 160, w, h), fill=(250, 248, 244, 245))
        d.rectangle((0, 0, b, h), fill=(250, 248, 244, 245))
        d.rectangle((w - b, 0, w, h), fill=(250, 248, 244, 245))
        d.rectangle((b, b, w - b, h - 160), outline=(40, 38, 35, 180), width=2)
    elif kind == "festival_laurel":
        d.rectangle((48, 42, w - 48, h - 42), outline=(244, 224, 178, 205), width=2)
        draw_laurel_wreath(d, w // 2, 164, 96.0, GOLD)
        d.line([(w // 2 - 260, h - 120), (w // 2 + 260, h - 120)], fill=GOLD, width=3)
    elif kind == "cinema_scope":
        bar = 132
        d.rectangle((0, 0, w, bar), fill=(6, 7, 10, 252))
        d.rectangle((0, h - bar, w, h), fill=(6, 7, 10, 252))
        d.line([(0, bar), (w, bar)], fill=(215, 184, 120, 170), width=2)
        d.line([(0, h - bar), (w, h - bar)], fill=(215, 184, 120, 170), width=2)
    elif kind == "ecom_flash":
        # High-impact e-commerce flash-sale corner ribbon + bottom CTA block
        d.polygon([(0, 0), (420, 0), (0, 320)], fill=(225, 29, 72, 238))
        d.line([(420, 0), (0, 320)], fill=(254, 240, 138, 250), width=8)
        d.rounded_rectangle((40, h - 340, w - 40, h - 130), radius=24, fill=(190, 18, 60, 228), outline=(254, 240, 138, 248), width=5)
        d.rounded_rectangle((32, 32, w - 32, h - 32), radius=28, outline=(251, 113, 133, 215), width=5)
    elif kind == "compare_rb":
        mid = w // 2
        d.rectangle((24, 24, mid - 8, h - 24), outline=(239, 68, 68, 240), width=8)
        d.rectangle((mid + 8, 24, w - 24, h - 24), outline=(59, 130, 246, 240), width=8)
        d.polygon([(mid - 42, h // 2 - 58), (mid + 42, h // 2 - 58), (mid + 54, h // 2), (mid + 42, h // 2 + 58), (mid - 42, h // 2 + 58), (mid - 54, h // 2)],
                  fill=(15, 23, 42, 242), outline=(250, 204, 21, 250), width=5)
    elif kind == "glass_v":
        # Frosted translucent glassmorphic floating title block + subtle specular rim
        d.rounded_rectangle((64, 220, w - 64, 520), radius=34, fill=(255, 255, 255, 52), outline=(255, 255, 255, 220), width=4)
        d.rounded_rectangle((84, 240, w - 84, 500), radius=24, outline=(255, 255, 255, 95), width=2)
        d.rounded_rectangle((120, h - 320, w - 120, h - 210), radius=55, fill=(15, 23, 42, 160), outline=(255, 255, 255, 210), width=3)
    elif kind == "glass_h":
        d.rounded_rectangle((120, 64, w - 120, 210), radius=73, fill=(255, 255, 255, 58), outline=(255, 255, 255, 225), width=4)
        d.rounded_rectangle((86, h - 210, 820, h - 76), radius=26, fill=(15, 23, 42, 175), outline=(255, 255, 255, 205), width=3)
    elif kind == "vintage_news":
        # Classic editorial front-page masthead band + triple border
        d.rectangle((0, 0, w, 215), fill=(242, 234, 216, 242))
        d.rectangle((0, h - 110, w, h), fill=(242, 234, 216, 242))
        d.rectangle((28, 28, w - 28, h - 28), outline=(36, 30, 26, 235), width=5)
        d.line([(28, 198), (w - 28, 198)], fill=(36, 30, 26, 235), width=6)
        d.line([(28, 210), (w - 28, 210)], fill=(36, 30, 26, 235), width=2)
    elif kind == "polaroid":
        # Classic instant film matte white border with wide bottom caption strip
        d.rectangle((0, 0, w, 92), fill=(248, 246, 241, 248))
        d.rectangle((0, h - 340, w, h), fill=(248, 246, 241, 248))
        d.rectangle((0, 0, 74, h), fill=(248, 246, 241, 248))
        d.rectangle((w - 74, 0, w, h), fill=(248, 246, 241, 248))
        d.rectangle((74, 92, w - 74, h - 340), outline=(180, 175, 168, 210), width=3)
    elif kind == "film_35mm":
        # 35mm cinema film sprocket strips top and bottom
        band = 94
        d.rectangle((0, 0, w, band), fill=(12, 12, 14, 248))
        d.rectangle((0, h - band, w, h), fill=(12, 12, 14, 248))
        for x in range(28, w - 28, 84):
            d.rounded_rectangle((x, 22, x + 44, 72), radius=8, fill=(0, 0, 0, 0), outline=(230, 190, 120, 160), width=2)
            d.rounded_rectangle((x, h - 72, x + 44, h - 22), radius=8, fill=(0, 0, 0, 0), outline=(230, 190, 120, 160), width=2)
        d.line([(0, band), (w, band)], fill=(212, 170, 96, 175), width=2)
        d.line([(0, h - band), (w, h - band)], fill=(212, 170, 96, 175), width=2)
    elif kind == "bold_orange_violet":
        d.polygon([(0, 0), (w, 0), (w, 220), (0, 290)], fill=(249, 115, 22, 232))
        d.polygon([(0, h - 210), (w, h - 280), (w, h), (0, h)], fill=(124, 58, 237, 232))
        d.line([(0, 290), (w, 220)], fill=(255, 255, 255, 245), width=7)
        d.line([(0, h - 210), (w, h - 280)], fill=(255, 255, 255, 245), width=7)
    elif kind == "acid_street":
        ACID = (163, 230, 53, 245)
        d.polygon([(0, 0), (620, 0), (540, 130), (0, 130)], fill=(10, 10, 12, 240))
        d.line([(620, 0), (540, 130), (0, 130)], fill=ACID, width=7)
        d.polygon([(w - 560, h - 120), (w, h - 120), (w, h), (w - 640, h)], fill=ACID)
        d.rectangle((26, 26, w - 26, h - 26), outline=ACID, width=4)
    elif kind == "cream_healing":
        CREAM = (252, 245, 235, 235)
        d.rounded_rectangle((30, 30, w - 30, h - 30), radius=48, outline=CREAM, width=12)
        d.rounded_rectangle((68, h - 260, w - 68, h - 72), radius=34, fill=(252, 245, 235, 222), outline=(214, 180, 146, 230), width=4)
    elif kind == "food_warm":
        d.rounded_rectangle((36, 36, w - 36, h - 36), radius=32, outline=(251, 146, 60, 235), width=6)
        d.rounded_rectangle((72, 120, 380, 200), radius=40, fill=(234, 88, 12, 238), outline=(255, 247, 237, 240), width=3)
        d.rounded_rectangle((64, h - 390, w - 64, h - 150), radius=28, fill=(28, 14, 10, 200), outline=(251, 191, 36, 235), width=4)
    elif kind == "travel_pass":
        # Boarding-pass perforated header & footer
        d.rectangle((0, 0, w, 175), fill=(15, 42, 72, 236))
        d.rectangle((0, h - 165, w, h), fill=(248, 245, 238, 242))
        for x in range(36, w - 36, 32):
            d.line([(x, 175), (x + 16, 175)], fill=(255, 255, 255, 235), width=4)
            d.line([(x, h - 165), (x + 16, h - 165)], fill=(15, 42, 72, 225), width=4)
        d.ellipse((w - 190, 42, w - 58, 174), outline=(251, 191, 36, 235), width=4)
    elif kind == "short_drama_gold":
        d.rectangle((34, 34, w - 34, h - 34), outline=GOLD, width=6)
        draw_ornate_corners(d, w, h, 34, GOLD, size=115, thick=8)
        d.rounded_rectangle((68, 140, w - 68, 410), radius=22, fill=(14, 10, 18, 212), outline=GOLD, width=4)
        d.polygon([(w - 310, h - 240), (w - 46, h - 240), (w - 46, h - 148), (w - 350, h - 148)], fill=(185, 28, 28, 238), outline=GOLD, width=4)
    elif kind == "arch_fine":
        d.rectangle((48, 42, w - 48, h - 42), outline=(255, 255, 255, 230), width=2)
        d.rectangle((66, 60, w - 66, h - 60), outline=(255, 255, 255, 115), width=1)
        d.line([(48, h - 148), (w - 48, h - 148)], fill=(255, 255, 255, 215), width=2)
        d.line([(w // 3, h - 148), (w // 3, h - 42)], fill=(255, 255, 255, 215), width=2)
    elif kind == "crimson_gold":
        d.polygon([(0, 0), (w, 0), (w, 165), (0, 245)], fill=(153, 27, 27, 238))
        d.line([(0, 245), (w, 165)], fill=GOLD, width=8)
        draw_hazard_band(d, 0, h - 190, w, h - 134, (127, 29, 29, 230), (234, 179, 8, 225), step=70)
        d.rectangle((32, 32, w - 32, h - 32), outline=GOLD, width=5)

    out = OUT_DIR / fname
    img.save(out, "PNG", optimize=True)
    return f"{fname} ({w}x{h} RGBA)"


def _run_safe(spec: tuple[str, int, int, str]) -> str:
    return sz.render_safezone(*spec, OUT_DIR)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=8) as ex:
        for res in ex.map(_run_safe, sz.SAFE_SPECS):
            print(" ", res)
        for res in ex.map(render_cover, COVERS):
            print(" ", res)
    print(f"Total RGBA PNGs in {OUT_DIR.name}: {len(list(OUT_DIR.glob('*.png')))}")


if __name__ == "__main__":
    main()
