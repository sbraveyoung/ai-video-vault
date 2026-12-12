#!/usr/bin/env python3
"""Build Wave A Part 2: 40 scalable universal SVG vector assets (svg_41..svg_80)
- svg_41..60: Douyin / commercial callout arrows, badges, price-cards, stars, progress & highlight strokes
- svg_61..80: Minimalist editorial dividers, quote-frames, split-grids & cinema film-borders
Strictly ZERO human figures; XML-validates all 80 SVGs (svg_01..svg_80).
"""

from __future__ import annotations

import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_v9a_svg_ancient_cyber import SVG_DIR, gold_grad, poly_pts, wrap_svg


def star_pts(cx: float, cy: float, r_o: float, r_i: float) -> str:
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = r_o if k % 2 == 0 else r_i
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def warm_grad(gid: str = "gWarm") -> str:
    return (
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="512" y2="0">'
        f'<stop offset="0%" stop-color="#FF3D5A"/><stop offset="100%" stop-color="#FFB238"/></linearGradient>'
    )


def build_douyin_svgs() -> dict[str, str]:
    out: dict[str, str] = {}
    wg = warm_grad() + gold_grad()

    # 41 Curved hand-drawn callout arrow
    out["svg_41_抖音弯曲手绘指引箭头_CurvedCalloutArrow.svg"] = wrap_svg(
        '<path d="M68,402 C122,196 276,128 428,176" stroke="#FFE042" stroke-width="20" stroke-linecap="round"/>'
        '<polyline points="354,104 438,178 344,232" stroke="#FFE042" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # 42 Dashed elbow pointer arrow
    out["svg_42_虚线折角指向箭头_DashedElbowArrow.svg"] = wrap_svg(
        '<circle cx="76" cy="396" r="18" fill="#00E8FF"/>'
        '<polyline points="76,396 196,210 426,210" stroke="#00E8FF" stroke-width="12" stroke-dasharray="22 14" stroke-linecap="round" stroke-linejoin="round"/>'
        '<polyline points="366,158 434,210 366,262" stroke="#00E8FF" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # 43 Double lightning bounce arrow
    out["svg_43_高能双折线冲刺箭头_DoubleChevronArrow.svg"] = wrap_svg(
        '<polygon points="44,196 248,196 248,108 468,256 248,404 248,316 44,316" fill="url(#gWarm)" stroke="#FFF2D6" stroke-width="8" stroke-linejoin="round"/>',
        defs=wg,
    )

    # 44 Ribbon corner banner badge (blank)
    out["svg_44_爆款渐变丝带角标框_RibbonCornerBadge.svg"] = wrap_svg(
        '<rect x="36" y="168" width="440" height="176" rx="88" fill="#18141A" fill-opacity="0.90" stroke="url(#gGold)" stroke-width="8"/>'
        '<rect x="52" y="184" width="188" height="144" rx="72" fill="url(#gWarm)"/>'
        '<circle cx="146" cy="256" r="26" fill="#FFFFFF" fill-opacity="0.28"/>',
        defs=wg,
    )

    # 45 Luxury price tag card (blank)
    out["svg_45_电商红金价格对比空卡_PriceTagCard.svg"] = wrap_svg(
        '<rect x="56" y="72" width="400" height="384" rx="34" fill="#6E0D18" fill-opacity="0.92" stroke="url(#gGold)" stroke-width="9"/>'
        '<rect x="136" y="38" width="240" height="68" rx="34" fill="url(#gGold)"/>'
        '<rect x="92" y="148" width="328" height="106" rx="18" fill="#2A060B" fill-opacity="0.72" stroke="#E8B866" stroke-width="3"/>'
        '<rect x="92" y="282" width="328" height="138" rx="22" fill="url(#gWarm)" stroke="#FFE8A8" stroke-width="5"/>',
        defs=wg,
    )

    # 46 Five-star rating bar
    stars = ['<rect x="24" y="176" width="464" height="160" rx="80" fill="#141824" fill-opacity="0.88" stroke="url(#gGold)" stroke-width="6"/>']
    for k in range(5):
        stars.append(f'<polygon points="{star_pts(96 + k * 80, 256, 32, 14)}" fill="#FFD038"/>')
    out["svg_46_五星好评金星评分条_FiveStarRatingBar.svg"] = wrap_svg("".join(stars), defs=wg)

    # 47 Capsule progress frame
    out["svg_47_胶囊渐变进度条框_CapsuleProgressBar.svg"] = wrap_svg(
        '<rect x="28" y="216" width="456" height="80" rx="40" fill="#121826" fill-opacity="0.85" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="4"/>'
        '<rect x="44" y="232" width="286" height="48" rx="24" fill="url(#gWarm)"/>'
        '<circle cx="330" cy="256" r="28" fill="#FFFFFF" stroke="#FFB238" stroke-width="7"/>',
        defs=wg,
    )

    # 48 Hand-drawn fluorescent highlighter circle
    out["svg_48_荧光笔手绘重点圆圈_HighlighterCircle.svg"] = wrap_svg(
        '<path d="M96,178 C178,108 386,118 442,216 C482,292 384,394 236,390 C92,386 38,296 86,204 C122,138 242,118 338,136" '
        'stroke="#FFE838" stroke-width="18" stroke-linecap="round" fill="none"/>'
    )

    # 49 Fluorescent wave underline
    out["svg_49_荧光波浪重点下划线_WaveHighlightStroke.svg"] = wrap_svg(
        '<path d="M36,268 Q96,216 156,268 T276,268 T396,268 T476,252" stroke="#FFE038" stroke-width="22" stroke-linecap="round"/>'
        '<path d="M64,316 Q256,292 448,312" stroke="#FF4A64" stroke-width="12" stroke-linecap="round"/>'
    )

    # 50 Burst starburst sticker badge
    pts = []
    for k in range(24):
        a = k * math.pi / 12
        r = 216 if k % 2 == 0 else 164
        pts.append(f"{256+r*math.cos(a):.1f},{256+r*math.sin(a):.1f}")
    out["svg_50_促销爆炸星芒空白贴纸_StarburstPromoBadge.svg"] = wrap_svg(
        f'<polygon points="{" ".join(pts)}" fill="url(#gWarm)" stroke="#FFF2B8" stroke-width="8" stroke-linejoin="round"/>'
        '<circle cx="256" cy="256" r="132" stroke="#FFFFFF" stroke-width="4" stroke-dasharray="14 10" opacity="0.8"/>',
        defs=wg,
    )

    # 51 Rounded blank speech callout bubble
    out["svg_51_圆角发光对话空白气泡_SpeechBubbleBlank.svg"] = wrap_svg(
        '<path d="M84,104 H428 A44,44 0 0,1 472,148 V312 A44,44 0 0,1 428,356 H204 L116,424 L140,356 H84 A44,44 0 0,1 40,312 V148 A44,44 0 0,1 84,104 Z" '
        'fill="#141C2E" fill-opacity="0.88" stroke="#00E8FF" stroke-width="8" stroke-linejoin="round"/>'
        '<line x1="92" y1="142" x2="188" y2="142" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" opacity="0.65"/>'
    )

    # 52 Heart like vector icon
    out["svg_52_心动点赞矢量图标_LikeHeartIcon.svg"] = wrap_svg(
        '<path d="M256,424 C256,424 64,306 64,182 C64,116 116,74 174,74 C214,74 242,96 256,124 '
        'C270,96 298,74 338,74 C396,74 448,116 448,182 C448,306 256,424 256,424 Z" '
        'fill="url(#gWarm)" stroke="#FFD6DE" stroke-width="8"/>',
        defs=wg,
    )

    # 53 Bookmark ribbon collect icon
    out["svg_53_收藏书签鎏金图标_BookmarkIcon.svg"] = wrap_svg(
        '<path d="M126,64 H386 A24,24 0 0,1 410,88 V446 L256,356 L102,446 V88 A24,24 0 0,1 126,64 Z" '
        'fill="url(#gGold)" fill-opacity="0.90" stroke="#FFF4C8" stroke-width="8" stroke-linejoin="round"/>'
        f'<polygon points="{star_pts(256, 206, 56, 24)}" fill="#FFFFFF" fill-opacity="0.92"/>',
        defs=wg,
    )

    # 54 Forward share curved arrow icon
    out["svg_54_转发分享箭头图标_ShareArrowIcon.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="208" fill="#0D2238" fill-opacity="0.86" stroke="#00E8FF" stroke-width="8"/>'
        '<path d="M138,324 C146,232 206,196 286,196 V136 L402,238 L286,340 V280 C224,280 176,292 138,324 Z" fill="#00E8FF"/>'
    )

    # 55 Plus follow action button
    out["svg_55_关注加号圆形按钮_FollowPlusIcon.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="196" fill="url(#gWarm)" stroke="#FFF2D6" stroke-width="10"/>'
        '<rect x="148" y="232" width="216" height="48" rx="24" fill="#FFFFFF"/>'
        '<rect x="232" y="148" width="48" height="216" rx="24" fill="#FFFFFF"/>',
        defs=wg,
    )

    # 56 Warning hazard triangle alert icon
    out["svg_56_高能警示三角图标_HazardAlertIcon.svg"] = wrap_svg(
        '<polygon points="256,64 464,424 48,424" fill="#FFCE2E" stroke="#181214" stroke-width="14" stroke-linejoin="round"/>'
        '<rect x="236" y="184" width="40" height="128" rx="20" fill="#181214"/>'
        '<circle cx="256" cy="364" r="24" fill="#181214"/>'
    )

    # 57 Crown VIP badge icon
    out["svg_57_尊享皇冠徽章图标_CrownVIPBadge.svg"] = wrap_svg(
        '<polygon points="68,368 48,162 162,248 256,112 350,248 464,162 444,368" fill="url(#gGold)" stroke="#FFF4C8" stroke-width="8" stroke-linejoin="round"/>'
        '<rect x="68" y="384" width="376" height="36" rx="12" fill="url(#gGold)"/>'
        '<circle cx="48" cy="144" r="18" fill="#FFF2B8"/><circle cx="256" cy="92" r="22" fill="#FFF2B8"/><circle cx="464" cy="144" r="18" fill="#FFF2B8"/>',
        defs=wg,
    )

    # 58 Checkmark verify seal badge
    out["svg_58_品质认证勾选盾牌_VerifiedShieldIcon.svg"] = wrap_svg(
        '<path d="M256,48 L428,116 V248 C428,358 352,428 256,464 C160,428 84,358 84,248 V116 Z" '
        'fill="#12382E" fill-opacity="0.90" stroke="#36E8A6" stroke-width="10" stroke-linejoin="round"/>'
        '<polyline points="168,262 232,326 352,192" stroke="#36E8A6" stroke-width="24" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # 59 Circular countdown dial ring
    out["svg_59_环形倒计时表盘框_CountdownDialRing.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="186" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="26"/>'
        '<path d="M256,70 A186,186 0 1,1 70,256" stroke="url(#gWarm)" stroke-width="26" stroke-linecap="round"/>'
        '<circle cx="256" cy="70" r="14" fill="#FFFFFF"/>',
        defs=wg,
    )

    # 60 Lightning flash hot badge
    out["svg_60_高燃闪电能量图标_LightningBoltIcon.svg"] = wrap_svg(
        '<polygon points="292,40 108,284 242,284 208,472 404,218 268,218" fill="url(#gWarm)" stroke="#FFF4C8" stroke-width="8" stroke-linejoin="round"/>',
        defs=wg,
    )
    return out


def build_editorial_svgs() -> dict[str, str]:
    out: dict[str, str] = {}
    gg = gold_grad()

    # 61 Minimalist starburst horizontal divider
    out["svg_61_极简星芒金色分割线_StarburstDivider.svg"] = wrap_svg(
        '<line x1="24" y1="256" x2="216" y2="256" stroke="url(#gGold)" stroke-width="4"/>'
        '<line x1="296" y1="256" x2="488" y2="256" stroke="url(#gGold)" stroke-width="4"/>'
        '<polygon points="256,216 268,244 296,256 268,268 256,296 244,268 216,256 244,244" fill="#FFF0B8"/>',
        defs=gg,
    )

    # 62 Double diamond editorial divider
    out["svg_62_双菱形极简排版分割线_DoubleDiamondDivider.svg"] = wrap_svg(
        '<line x1="24" y1="248" x2="488" y2="248" stroke="#FFFFFF" stroke-width="2" opacity="0.65"/>'
        '<line x1="24" y1="264" x2="488" y2="264" stroke="#FFFFFF" stroke-width="2" opacity="0.65"/>'
        f'<polygon points="{poly_pts(256, 256, 24, 4, 0)}" fill="#141822" stroke="url(#gGold)" stroke-width="4"/>'
        f'<polygon points="{poly_pts(216, 256, 12, 4, 0)}" fill="url(#gGold)"/>'
        f'<polygon points="{poly_pts(296, 256, 12, 4, 0)}" fill="url(#gGold)"/>',
        defs=gg,
    )

    # 63 Minimalist quote card frame
    out["svg_63_极简金句引用留白框_MinimalQuoteFrame.svg"] = wrap_svg(
        '<rect x="44" y="96" width="424" height="320" rx="24" fill="#141824" fill-opacity="0.72" stroke="url(#gGold)" stroke-width="5"/>'
        '<path d="M88,162 C88,136 108,122 128,122 M88,162 H114 V188 H88 Z M136,162 C136,136 156,122 176,122 M136,162 H162 V188 H136 Z" fill="#E6B856" stroke="#E6B856" stroke-width="4"/>'
        '<line x1="176" y1="364" x2="336" y2="364" stroke="#E6B856" stroke-width="3" opacity="0.7"/>',
        defs=gg,
    )

    # 64 Two-column vertical split grid
    out["svg_64_双栏竖屏对比网格框_DualSplitGrid.svg"] = wrap_svg(
        '<rect x="32" y="48" width="212" height="416" rx="18" stroke="#38C8E8" stroke-width="6"/>'
        '<rect x="268" y="48" width="212" height="416" rx="18" stroke="url(#gGold)" stroke-width="6"/>',
        defs=gg,
    )

    # 65 Three-row horizontal split grid
    out["svg_65_三格水平拼贴画框_TripleRowSplitGrid.svg"] = wrap_svg(
        '<rect x="44" y="32" width="424" height="134" rx="14" stroke="#222838" stroke-width="10"/>'
        '<rect x="44" y="32" width="424" height="134" rx="14" stroke="url(#gGold)" stroke-width="4"/>'
        '<rect x="44" y="189" width="424" height="134" rx="14" stroke="#222838" stroke-width="10"/>'
        '<rect x="44" y="189" width="424" height="134" rx="14" stroke="url(#gGold)" stroke-width="4"/>'
        '<rect x="44" y="346" width="424" height="134" rx="14" stroke="#222838" stroke-width="10"/>'
        '<rect x="44" y="346" width="424" height="134" rx="14" stroke="url(#gGold)" stroke-width="4"/>',
        defs=gg,
    )

    # 66 Four-quadrant showcase grid
    out["svg_66_四宫格对比展示框_QuadGridFrame.svg"] = wrap_svg(
        '<rect x="36" y="36" width="208" height="208" rx="16" stroke="#222838" stroke-width="10"/>'
        '<rect x="36" y="36" width="208" height="208" rx="16" stroke="#E8C06A" stroke-width="4"/>'
        '<rect x="268" y="36" width="208" height="208" rx="16" stroke="#222838" stroke-width="10"/>'
        '<rect x="268" y="36" width="208" height="208" rx="16" stroke="#E8C06A" stroke-width="4"/>'
        '<rect x="36" y="268" width="208" height="208" rx="16" stroke="#222838" stroke-width="10"/>'
        '<rect x="36" y="268" width="208" height="208" rx="16" stroke="#E8C06A" stroke-width="4"/>'
        '<rect x="268" y="268" width="208" height="208" rx="16" stroke="#222838" stroke-width="10"/>'
        '<rect x="268" y="268" width="208" height="208" rx="16" stroke="#E8C06A" stroke-width="4"/>'
    )

    # 67 35mm cinema film border
    holes = ['<rect x="24" y="56" width="464" height="400" rx="12" stroke="#181A20" stroke-width="32"/>',
             '<rect x="64" y="88" width="384" height="336" rx="8" stroke="#E6B856" stroke-width="3"/>']
    for x in range(44, 468, 48):
        holes.append(f'<rect x="{x}" y="46" width="26" height="18" rx="4" fill="#FFFFFF"/>')
        holes.append(f'<rect x="{x}" y="448" width="26" height="18" rx="4" fill="#FFFFFF"/>')
    out["svg_67_35mm电影胶片齿孔框_FilmSprocketBorder.svg"] = wrap_svg("".join(holes))

    # 68 Polaroid blank frame
    out["svg_68_拍立得留白极简相框_PolaroidVectorFrame.svg"] = wrap_svg(
        '<path fill-rule="evenodd" d="M76,36 H436 V476 H76 Z M108,68 V364 H404 V68 Z" fill="#F6F3EC" stroke="#D8D2C6" stroke-width="4"/>'
    )

    # 69 Rule-of-thirds composition guide
    out["svg_69_摄影三分法构图网格_RuleOfThirdsVector.svg"] = wrap_svg(
        '<rect x="24" y="84" width="464" height="344" stroke="#364258" stroke-width="5"/>'
        '<line x1="179" y1="84" x2="179" y2="428" stroke="#364258" stroke-width="3"/>'
        '<line x1="333" y1="84" x2="333" y2="428" stroke="#364258" stroke-width="3"/>'
        '<line x1="24" y1="199" x2="488" y2="199" stroke="#364258" stroke-width="3"/>'
        '<line x1="24" y1="313" x2="488" y2="313" stroke="#364258" stroke-width="3"/>'
        '<circle cx="179" cy="199" r="10" stroke="#E8B238" stroke-width="4"/><circle cx="333" cy="199" r="10" stroke="#E8B238" stroke-width="4"/>'
        '<circle cx="179" cy="313" r="10" stroke="#E8B238" stroke-width="4"/><circle cx="333" cy="313" r="10" stroke="#E8B238" stroke-width="4"/>'
    )

    # 70 Golden spiral vector guide
    out["svg_70_黄金螺旋构图矢量线_GoldenSpiralVector.svg"] = wrap_svg(
        '<rect x="36" y="106" width="440" height="272" stroke="#E6B856" stroke-width="3" opacity="0.7"/>'
        '<line x1="308" y1="106" x2="308" y2="378" stroke="#E6B856" stroke-width="2" opacity="0.55"/>'
        '<line x1="308" y1="274" x2="476" y2="274" stroke="#E6B856" stroke-width="2" opacity="0.55"/>'
        '<path d="M36,378 A272,272 0 0,1 308,106 A168,168 0 0,1 476,274 A104,104 0 0,1 372,378 A64,64 0 0,1 308,314 A40,40 0 0,1 348,274" '
        'stroke="#FFE082" stroke-width="6" stroke-linecap="round"/>'
    )

    # 71 Minimalist glass lower-third bar
    out["svg_71_极简毛玻璃空白字幕条_MinimalLowerThird.svg"] = wrap_svg(
        '<rect x="32" y="186" width="448" height="140" rx="22" fill="#121826" fill-opacity="0.80" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="3"/>'
        '<rect x="52" y="208" width="14" height="96" rx="7" fill="url(#gGold)"/>'
        '<line x1="88" y1="262" x2="432" y2="262" stroke="#FFFFFF" stroke-opacity="0.28" stroke-width="2"/>',
        defs=gg,
    )

    # 72 Arch minimalist gallery frame
    out["svg_72_极简拱门画廊留白框_MinimalArchFrame.svg"] = wrap_svg(
        '<path d="M88,468 V216 A168,168 0 0,1 424,216 V468 Z" stroke="#FFFFFF" stroke-width="6"/>'
        '<path d="M104,452 V216 A152,152 0 0,1 408,216 V452 Z" stroke="url(#gGold)" stroke-width="2.5"/>',
        defs=gg,
    )

    # 73 Circular laurel gallery frame
    out["svg_73_极简月桂圆环留白框_LaurelCircleFrame.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="204" stroke="url(#gGold)" stroke-width="4"/>'
        '<circle cx="256" cy="256" r="184" stroke="#FFFFFF" stroke-width="2" stroke-dasharray="10 8" opacity="0.75"/>'
        f'<polygon points="{star_pts(256, 52, 18, 7)}" fill="#FFF0B8"/>'
        f'<polygon points="{star_pts(256, 460, 18, 7)}" fill="#FFF0B8"/>',
        defs=gg,
    )

    # 74 Minimalist diagonal split divider
    out["svg_74_斜切双画面分割条_DiagonalSplitBar.svg"] = wrap_svg(
        '<polygon points="0,308 512,172 512,216 0,352" fill="#121620"/>'
        '<line x1="0" y1="308" x2="512" y2="172" stroke="#00E8FF" stroke-width="6"/>'
        '<line x1="0" y1="352" x2="512" y2="216" stroke="#FF5848" stroke-width="6"/>'
        f'<polygon points="{poly_pts(256, 262, 54, 4, 0)}" fill="#141824" stroke="url(#gGold)" stroke-width="6"/>',
        defs=gg,
    )

    # 75 Editorial magazine masthead rule
    out["svg_75_杂志级双线标题装饰框_MagazineHeaderRule.svg"] = wrap_svg(
        '<line x1="28" y1="156" x2="484" y2="156" stroke="#1E2434" stroke-width="9"/>'
        '<line x1="28" y1="172" x2="484" y2="172" stroke="url(#gGold)" stroke-width="4"/>'
        '<line x1="28" y1="340" x2="484" y2="340" stroke="url(#gGold)" stroke-width="4"/>'
        '<line x1="28" y1="356" x2="484" y2="356" stroke="#1E2434" stroke-width="9"/>',
        defs=gg,
    )

    # 76 Camera viewfinder minimalist corners
    out["svg_76_极简摄影取景四角框_MinimalViewfinder.svg"] = wrap_svg(
        '<path d="M48,148 V48 H148 M364,48 H464 V148 M48,364 V464 H148 M364,464 H464 V364" stroke="#222A3C" stroke-width="11"/>'
        '<path d="M48,148 V48 H148 M364,48 H464 V148 M48,364 V464 H148 M364,464 H464 V364" stroke="#FFFFFF" stroke-width="5"/>'
        '<circle cx="98" cy="98" r="12" fill="#FF3A44"/>'
        '<line x1="230" y1="256" x2="282" y2="256" stroke="#222A3C" stroke-width="4"/><line x1="256" y1="230" x2="256" y2="282" stroke="#222A3C" stroke-width="4"/>'
    )

    # 77 Minimal chapter badge quartet
    out["svg_77_章节序号几何空白徽章_ChapterBadgeSet.svg"] = wrap_svg(
        f'<polygon points="{poly_pts(136, 136, 84, 6, math.pi/6)}" fill="#161A24" fill-opacity="0.86" stroke="url(#gGold)" stroke-width="6"/>'
        f'<polygon points="{poly_pts(376, 136, 86, 4, 0)}" fill="#161A24" fill-opacity="0.86" stroke="url(#gGold)" stroke-width="6"/>'
        f'<polygon points="{poly_pts(136, 376, 84, 8, math.pi/8)}" fill="#161A24" fill-opacity="0.86" stroke="#00E8FF" stroke-width="6"/>'
        '<circle cx="376" cy="376" r="82" fill="#161A24" fill-opacity="0.86" stroke="#FFFFFF" stroke-width="6"/>',
        defs=gg,
    )

    # 78 Audio playbar minimalist icon strip
    out["svg_78_极简播放器控制条_MinimalPlayerControls.svg"] = wrap_svg(
        '<rect x="32" y="196" width="448" height="120" rx="60" fill="#141824" fill-opacity="0.82" stroke="#FFFFFF" stroke-opacity="0.35" stroke-width="3"/>'
        '<polygon points="154,232 114,256 154,280" fill="#FFFFFF"/><rect x="104" y="232" width="10" height="48" fill="#FFFFFF"/>'
        '<circle cx="256" cy="256" r="40" fill="url(#gGold)"/><polygon points="244,236 278,256 244,276" fill="#141824"/>'
        '<polygon points="358,232 398,256 358,280" fill="#FFFFFF"/><rect x="398" y="232" width="10" height="48" fill="#FFFFFF"/>',
        defs=gg,
    )

    # 79 Fine platinum double hairline frame
    out["svg_79_极简白金双细线画框_PlatinumHairlineFrame.svg"] = wrap_svg(
        '<rect x="36" y="36" width="440" height="440" stroke="#FFFFFF" stroke-width="3"/>'
        '<rect x="52" y="52" width="408" height="408" stroke="url(#gGold)" stroke-width="2"/>'
        '<circle cx="36" cy="36" r="7" fill="#FFF0B8"/><circle cx="476" cy="36" r="7" fill="#FFF0B8"/>'
        '<circle cx="36" cy="476" r="7" fill="#FFF0B8"/><circle cx="476" cy="476" r="7" fill="#FFF0B8"/>',
        defs=gg,
    )

    # 80 Cinema 2.35:1 minimalist scope bars
    out["svg_80_电影235宽银幕遮幅框_CinemaScopeBars.svg"] = wrap_svg(
        '<rect x="0" y="0" width="512" height="82" fill="#08090C"/>'
        '<rect x="0" y="430" width="512" height="82" fill="#08090C"/>'
        '<line x1="0" y1="82" x2="512" y2="82" stroke="url(#gGold)" stroke-width="3"/>'
        '<line x1="0" y1="430" x2="512" y2="430" stroke="url(#gGold)" stroke-width="3"/>',
        defs=gg,
    )
    return out


def main() -> None:
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    svgs = {}
    svgs.update(build_douyin_svgs())
    svgs.update(build_editorial_svgs())
    for fname, content in svgs.items():
        p = SVG_DIR / fname
        p.write_text(content, encoding="utf-8")
        ET.parse(p)

    # Full verification across ALL 80 SVGs (svg_01..svg_80)
    all_files = sorted(SVG_DIR.glob("svg_*.svg"))
    assert len(all_files) == 80, f"Expected 80 SVGs, found {len(all_files)}"
    for f in all_files:
        root = ET.parse(f).getroot()
        assert root.tag.endswith("svg"), f"Invalid root tag in {f.name}: {root.tag}"
    print(f"[OK] Generated svg_41..svg_80 and XML-verified ALL {len(all_files)}/80 SVGs in {SVG_DIR}")


if __name__ == "__main__":
    main()
