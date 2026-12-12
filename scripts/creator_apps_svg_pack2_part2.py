#!/usr/bin/env python3
"""Generate SVG Pack 2 Part 2 (svg_116..svg_140):
- Speech / callout pointer frames (10: svg_116..svg_125)
- Numbered chapter seals 01..10 (10: svg_126..svg_135)
- Platform aspect / safe-zone vector diagrams (5: svg_136..svg_140)
Strictly zero humans, faces, animals, or cartoon characters.
"""
from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from pathlib import Path

OUT_DIR = Path("/Users/sbraveyoung/Downloads/AI/video/14_vector_svg_and_icons_矢量装饰与图标组件")


def wrap_svg(body: str, vb: str = "0 0 512 512", w: int = 512, h: int = 512) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}" fill="none">\n'
        f"{body}\n"
        "</svg>\n"
    )


def polar(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    rad = math.radians(deg)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def build_part2() -> dict[str, str]:
    svgs: dict[str, str] = {}

    # 116: Minimal Callout Bubble
    svgs["svg_116_极简圆角对话气泡空框_MinimalCalloutBubble.svg"] = wrap_svg(
        '<path d="M72,116 H440 A28,28 0 0 1 468,144 V324 A28,28 0 0 1 440,352 H188 L112,418 V352 H72 A28,28 0 0 1 44,324 V144 A28,28 0 0 1 72,116 Z" fill="#0F172A" fill-opacity="0.72" stroke="#F8FAFC" stroke-width="6" stroke-linejoin="round"/>'
        '<line x1="96" y1="194" x2="368" y2="194" stroke="#38BDF8" stroke-width="6" stroke-linecap="round"/>'
        '<line x1="96" y1="246" x2="404" y2="246" stroke="#94A3B8" stroke-width="5" stroke-linecap="round"/>'
        '<line x1="96" y1="292" x2="294" y2="292" stroke="#94A3B8" stroke-width="5" stroke-linecap="round"/>'
    )

    # 117: Cyber Leader Callout
    svgs["svg_117_赛博折线锚点标注框_CyberLeaderCallout.svg"] = wrap_svg(
        '<circle cx="76" cy="406" r="18" stroke="#22D3EE" stroke-width="4"/><circle cx="76" cy="406" r="7" fill="#F59E0B"/>'
        '<polyline points="90,392 178,296 226,296" stroke="#22D3EE" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        '<polygon points="226,136 456,136 476,158 476,312 246,312 226,292" fill="#090D16" fill-opacity="0.78" stroke="#22D3EE" stroke-width="4"/>'
        '<rect x="248" y="156" width="68" height="10" rx="2" fill="#F59E0B"/>'
        '<line x1="248" y1="208" x2="444" y2="208" stroke="#E2E8F0" stroke-width="4"/>'
        '<line x1="248" y1="252" x2="404" y2="252" stroke="#94A3B8" stroke-width="3.5"/>'
    )

    # 118: Gold Bevel Annotation Box
    svgs["svg_118_双线流金斜切注解框_GoldBevelAnnotationBox.svg"] = wrap_svg(
        '<defs><linearGradient id="g118" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#FDE68A"/><stop offset="50%" stop-color="#D97706"/><stop offset="100%" stop-color="#FEF3C7"/></linearGradient></defs>'
        '<polygon points="68,128 444,128 472,156 472,356 444,384 68,384 40,356 40,156" fill="#0B0F19" fill-opacity="0.76" stroke="url(#g118)" stroke-width="5"/>'
        '<polygon points="82,144 430,144 454,168 454,344 430,368 82,368 58,344 58,168" stroke="#FDE68A" stroke-opacity="0.45" stroke-width="2"/>'
        '<polygon points="256,116 268,128 256,140 244,128" fill="#FDE68A"/>'
        '<polygon points="256,372 268,384 256,396 244,384" fill="#FDE68A"/>'
    )

    # 119: Left Pointer Tag Frame
    svgs["svg_119_左指三角悬浮标签框_LeftPointerTagFrame.svg"] = wrap_svg(
        '<polygon points="56,256 128,176 462,176 462,336 128,336" fill="#0F172A" fill-opacity="0.75" stroke="#38BDF8" stroke-width="6" stroke-linejoin="round"/>'
        '<circle cx="136" cy="256" r="14" fill="#F59E0B"/>'
        '<line x1="176" y1="234" x2="420" y2="234" stroke="#F8FAFC" stroke-width="6" stroke-linecap="round"/>'
        '<line x1="176" y1="278" x2="360" y2="278" stroke="#94A3B8" stroke-width="5" stroke-linecap="round"/>'
    )

    # 120: Top Right Pin Leader
    svgs["svg_120_右上引线聚焦圆点标_TopRightPinLeader.svg"] = wrap_svg(
        '<circle cx="104" cy="378" r="44" stroke="#F59E0B" stroke-opacity="0.35" stroke-width="3" stroke-dasharray="10 8"/>'
        '<circle cx="104" cy="378" r="14" fill="#F59E0B"/>'
        '<polyline points="116,366 232,164 456,164" stroke="#F8FAFC" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        '<line x1="252" y1="204" x2="432" y2="204" stroke="#38BDF8" stroke-width="4" stroke-linecap="round"/>'
        '<rect x="442" y="150" width="28" height="28" rx="6" fill="#38BDF8"/>'
    )

    # 121: Glass Info Card Frame
    svgs["svg_121_毛玻璃质感双层信息卡_GlassInfoCardFrame.svg"] = wrap_svg(
        '<defs><linearGradient id="g121" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.22"/><stop offset="100%" stop-color="#38BDF8" stop-opacity="0.06"/></linearGradient></defs>'
        '<rect x="64" y="120" width="400" height="284" rx="28" fill="#1E293B" fill-opacity="0.35" stroke="#38BDF8" stroke-opacity="0.4" stroke-width="2.5"/>'
        '<rect x="48" y="104" width="400" height="284" rx="28" fill="url(#g121)" stroke="#F8FAFC" stroke-opacity="0.65" stroke-width="3.5"/>'
        '<rect x="82" y="142" width="112" height="26" rx="13" fill="#38BDF8" fill-opacity="0.35" stroke="#38BDF8" stroke-width="2"/>'
        '<line x1="82" y1="212" x2="404" y2="212" stroke="#F8FAFC" stroke-opacity="0.8" stroke-width="5" stroke-linecap="round"/>'
        '<line x1="82" y1="260" x2="364" y2="260" stroke="#CBD5E1" stroke-opacity="0.55" stroke-width="4" stroke-linecap="round"/>'
        '<line x1="82" y1="306" x2="322" y2="306" stroke="#CBD5E1" stroke-opacity="0.45" stroke-width="4" stroke-linecap="round"/>'
    )

    # 122: Scroll Corner Callout
    svgs["svg_122_中式卷轴折角标注框_ScrollCornerCallout.svg"] = wrap_svg(
        '<rect x="64" y="128" width="384" height="256" fill="#1C1917" fill-opacity="0.72" stroke="#D97706" stroke-width="5"/>'
        '<rect x="80" y="144" width="352" height="224" stroke="#FDE68A" stroke-opacity="0.5" stroke-width="2"/>'
        '<path d="M44,128 V384 M468,128 V384" stroke="#F59E0B" stroke-width="10" stroke-linecap="round"/>'
        '<path d="M64,164 H100 V128 M448,164 H412 V128 M64,348 H100 V384 M448,348 H412 V384" stroke="#FDE68A" stroke-width="4"/>'
    )

    # 123: Bracket Compare Callout
    svgs["svg_123_双端连接比较标注括弧_BracketCompareCallout.svg"] = wrap_svg(
        '<path d="M88,332 V276 A24,24 0 0 1 112,252 H232 L256,220 L280,252 H400 A24,24 0 0 1 424,276 V332" stroke="#38BDF8" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<rect x="164" y="128" width="184" height="68" rx="14" fill="#0F172A" fill-opacity="0.78" stroke="#F59E0B" stroke-width="4"/>'
        '<circle cx="88" cy="346" r="10" fill="#38BDF8"/><circle cx="424" cy="346" r="10" fill="#38BDF8"/>'
    )

    # 124: Alert Diamond Callout
    svgs["svg_124_高亮警示菱形感叹标框_AlertDiamondCallout.svg"] = wrap_svg(
        '<polygon points="256,56 456,256 256,456 56,256" fill="#450A0A" fill-opacity="0.72" stroke="#EF4444" stroke-width="7" stroke-linejoin="round"/>'
        '<polygon points="256,88 424,256 256,424 88,256" stroke="#FCA5A5" stroke-opacity="0.5" stroke-width="2.5"/>'
        '<line x1="256" y1="160" x2="256" y2="288" stroke="#F8FAFC" stroke-width="18" stroke-linecap="round"/>'
        '<circle cx="256" cy="342" r="12" fill="#F59E0B"/>'
    )

    # 125: Ribbon Highlight Frame
    svgs["svg_125_顶部悬垂丝带重点标框_RibbonHighlightFrame.svg"] = wrap_svg(
        '<polygon points="48,184 96,184 96,312 48,312 72,248" fill="#B45309" stroke="#FDE68A" stroke-width="3"/>'
        '<polygon points="464,184 416,184 416,312 464,312 440,248" fill="#B45309" stroke="#FDE68A" stroke-width="3"/>'
        '<rect x="88" y="156" width="336" height="140" rx="12" fill="#0F172A" fill-opacity="0.85" stroke="#F59E0B" stroke-width="6"/>'
        '<rect x="106" y="174" width="300" height="104" rx="6" stroke="#FDE68A" stroke-opacity="0.5" stroke-width="2"/>'
    )

    # 126..135: Numbered Chapter Seals 01..10
    seal_palettes = [
        ("#F59E0B", "#FDE68A"), ("#38BDF8", "#BAE6FD"), ("#22C55E", "#BBF7D0"),
        ("#A855F7", "#E9D5FF"), ("#FB7185", "#FECDD3"), ("#14B8A6", "#99F6E4"),
        ("#F97316", "#FED7AA"), ("#6366F1", "#C7D2FE"), ("#EAB308", "#FEF08A"),
        ("#EC4899", "#FBCFE8"),
    ]
    for idx in range(1, 11):
        num = f"{idx:02d}"
        c1, c2 = seal_palettes[idx - 1]
        ticks = "".join(
            f'<line x1="{polar(256,256,190 if i%3==0 else 198,i*15)[0]:.1f}" y1="{polar(256,256,190 if i%3==0 else 198,i*15)[1]:.1f}" '
            f'x2="{polar(256,256,210,i*15)[0]:.1f}" y2="{polar(256,256,210,i*15)[1]:.1f}" stroke="{c2}" stroke-opacity="0.65" stroke-width="{3.5 if i%3==0 else 1.8}"/>'
            for i in range(24)
        )
        fname = f"svg_{125+idx}_章节鎏金圆印编号{num}_ChapterSeal{num}.svg"
        svgs[fname] = wrap_svg(
            f'<defs><linearGradient id="sg{num}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{c2}"/><stop offset="100%" stop-color="{c1}"/></linearGradient></defs>'
            f'<circle cx="256" cy="256" r="216" fill="#0B0F19" fill-opacity="0.82" stroke="url(#sg{num})" stroke-width="7"/>'
            f'<circle cx="256" cy="256" r="176" stroke="{c1}" stroke-opacity="0.55" stroke-width="3" stroke-dasharray="12 8"/>'
            + ticks
            + f'<polygon points="256,64 268,78 256,92 244,78" fill="{c2}"/>'
            + f'<polygon points="256,420 268,434 256,448 244,434" fill="{c2}"/>'
            + f'<text x="256" y="294" text-anchor="middle" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" font-size="146" font-weight="800" letter-spacing="4" fill="url(#sg{num})">{num}</text>'
            + f'<text x="256" y="348" text-anchor="middle" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" font-size="24" font-weight="700" letter-spacing="8" fill="{c2}" fill-opacity="0.85">CHAPTER</text>'
        )

    # 136..140: Platform Aspect / Safe-Zone Vector Diagrams
    # 136: Douyin 9:16 (1080x1920)
    svgs["svg_136_抖音9比16安全区规范图_Douyin9x16SafeZone.svg"] = wrap_svg(
        '<rect x="0" y="0" width="1080" height="1920" stroke="#475569" stroke-width="6"/>'
        '<rect x="0" y="0" width="1080" height="220" fill="#EF4444" fill-opacity="0.16"/>'
        '<rect x="0" y="1500" width="1080" height="420" fill="#EF4444" fill-opacity="0.16"/>'
        '<rect x="900" y="760" width="180" height="740" fill="#F59E0B" fill-opacity="0.18"/>'
        '<rect x="64" y="220" width="836" height="1280" stroke="#22C55E" stroke-width="6" stroke-dasharray="20 14"/>'
        '<rect x="0" y="240" width="1080" height="1440" stroke="#38BDF8" stroke-width="4" stroke-dasharray="14 14"/>'
        '<text x="540" y="128" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="38" font-weight="700" fill="#FCA5A5">TOP STATUS BAR DANGER (0-220px)</text>'
        '<text x="482" y="860" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="48" font-weight="800" fill="#4ADE80">DOUYIN 9:16 SAFE TITLE ZONE</text>'
        '<text x="482" y="924" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="32" fill="#BAE6FD">3:4 FEED COVER CROP: Y=240..1680</text>'
        '<text x="540" y="1720" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="38" font-weight="700" fill="#FCA5A5">BOTTOM CAPTION / UI OBSTACLE (1500-1920px)</text>',
        vb="0 0 1080 1920", w=1080, h=1920,
    )

    # 137: WeChat Video Channels 16:9 (1920x1080)
    svgs["svg_137_视频号16比9横屏安全区_WeChat16x9SafeZone.svg"] = wrap_svg(
        '<rect x="0" y="0" width="1920" height="1080" stroke="#475569" stroke-width="6"/>'
        '<rect x="68" y="38" width="1784" height="1004" stroke="#38BDF8" stroke-width="4" stroke-dasharray="16 12"/>'
        '<rect x="144" y="96" width="1632" height="824" stroke="#22C55E" stroke-width="6" stroke-dasharray="20 14"/>'
        '<rect x="0" y="920" width="1920" height="160" fill="#EF4444" fill-opacity="0.16"/>'
        '<rect x="240" y="0" width="1440" height="1080" stroke="#F59E0B" stroke-width="4" stroke-dasharray="12 12"/>'
        '<text x="960" y="510" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="54" font-weight="800" fill="#4ADE80">WECHAT CHANNELS 16:9 SAFE AREA</text>'
        '<text x="960" y="575" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="34" fill="#FDE68A">CENTER 4:3 CARD CROP: X=240..1680 (1440x1080)</text>'
        '<text x="960" y="1015" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="34" font-weight="700" fill="#FCA5A5">BOTTOM PLAYER BAR &amp; SUBTITLE CLEARANCE (Y=920..1080)</text>',
        vb="0 0 1920 1080", w=1920, h=1080,
    )

    # 138: Xiaohongshu 3:4 Cover Safe Zone (1200x1600)
    svgs["svg_138_小红书3比4封面安全区_Xiaohongshu3x4SafeZone.svg"] = wrap_svg(
        '<rect x="0" y="0" width="1200" height="1600" stroke="#475569" stroke-width="6"/>'
        '<rect x="84" y="108" width="1032" height="1384" stroke="#22C55E" stroke-width="6" stroke-dasharray="20 14"/>'
        '<rect x="0" y="200" width="1200" height="1200" stroke="#F59E0B" stroke-width="4" stroke-dasharray="14 14"/>'
        '<rect x="0" y="1492" width="1200" height="108" fill="#EF4444" fill-opacity="0.16"/>'
        '<text x="600" y="776" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="52" font-weight="800" fill="#4ADE80">XIAOHONGSHU 3:4 COVER SAFE ZONE</text>'
        '<text x="600" y="842" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="34" fill="#FDE68A">1:1 SQUARE PROFILE CROP: Y=200..1400</text>',
        vb="0 0 1200 1600", w=1200, h=1600,
    )

    # 139: WeChat 4:3 Center Crop Guide (1440x1080)
    svgs["svg_139_视频号4比3居中裁切参考_WeChat4x3CropGuide.svg"] = wrap_svg(
        '<rect x="0" y="0" width="1440" height="1080" stroke="#475569" stroke-width="6"/>'
        '<rect x="84" y="84" width="1272" height="912" stroke="#22C55E" stroke-width="6" stroke-dasharray="18 12"/>'
        '<rect x="0" y="135" width="1440" height="810" stroke="#38BDF8" stroke-width="4" stroke-dasharray="14 14"/>'
        '<text x="720" y="516" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="50" font-weight="800" fill="#4ADE80">4:3 FEED CARD SAFE ZONE (1440x1080)</text>'
        '<text x="720" y="582" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="32" fill="#BAE6FD">16:9 EMBEDDED LETTERBOX BAND: Y=135..945</text>',
        vb="0 0 1440 1080", w=1440, h=1080,
    )

    # 140: Bilibili 16:9 Safe Zone (1920x1080)
    svgs["svg_140_B站16比9播放器安全区_Bilibili16x9SafeZone.svg"] = wrap_svg(
        '<rect x="0" y="0" width="1920" height="1080" stroke="#475569" stroke-width="6"/>'
        '<rect x="0" y="0" width="1920" height="220" fill="#38BDF8" fill-opacity="0.14"/>'
        '<rect x="0" y="940" width="1920" height="140" fill="#EF4444" fill-opacity="0.16"/>'
        '<rect x="120" y="220" width="1680" height="720" stroke="#22C55E" stroke-width="6" stroke-dasharray="20 14"/>'
        '<text x="960" y="122" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="38" font-weight="700" fill="#7DD3FC">TOP DANMAKU FLOW CORRIDOR (Y=0..220)</text>'
        '<text x="960" y="585" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="54" font-weight="800" fill="#4ADE80">BILIBILI 16:9 CORE VISUAL &amp; INFOGRAPHIC ZONE</text>'
        '<text x="960" y="1025" text-anchor="middle" font-family="-apple-system, PingFang SC, sans-serif" font-size="34" font-weight="700" fill="#FCA5A5">BOTTOM SEEKBAR &amp; CONTROL CLEARANCE (Y=940..1080)</text>',
        vb="0 0 1920 1080", w=1920, h=1080,
    )

    return svgs


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    svgs = build_part2()
    assert len(svgs) == 25, f"Expected 25 SVGs, got {len(svgs)}"
    for name, content in svgs.items():
        path = OUT_DIR / name
        path.write_text(content, encoding="utf-8")
        ET.parse(path)
    print(f"OK: generated and XML-verified {len(svgs)} SVGs (svg_116..svg_140)")


if __name__ == "__main__":
    main()
