#!/usr/bin/env python3
"""Generate SVG Pack 3 Part B (svg_171..svg_200):
- Minimalist geometric corner brackets (10: svg_171..svg_180)
- Luxury gold laurel wreaths & crests (10: svg_181..svg_190)
- Scientific / tech circuit borders (10: svg_191..svg_200)
Strictly zero humans, faces, animals, or cartoon characters.
"""
from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from pathlib import Path

OUT_DIR = Path("/Users/sbraveyoung/Downloads/AI/video/14_vector_svg_and_icons_矢量装饰与图标组件")

GOLD_DEF = (
    '<defs><linearGradient id="goldGrad" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0%" stop-color="#FEF08A"/><stop offset="48%" stop-color="#F59E0B"/><stop offset="100%" stop-color="#B45309"/>'
    "</linearGradient></defs>"
)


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


def laurel_arc(side: int, cx: float = 256, cy: float = 268, r: float = 162, count: int = 9) -> str:
    parts = []
    # side = -1 (left), +1 (right)
    for i in range(count):
        t = i / (count - 1)
        deg = (112 + t * 126) if side == -1 else (68 - t * 126)
        x, y = polar(cx, cy, r, deg)
        rot = deg + (28 if side == -1 else -28)
        parts.append(
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="26" ry="11" transform="rotate({rot:.1f} {x:.1f} {y:.1f})" fill="url(#goldGrad)" fill-opacity="0.88"/>'
        )
        x2, y2 = polar(cx, cy, r - 18, deg + (6 if side == -1 else -6))
        rot2 = deg - (32 if side == -1 else -32)
        parts.append(
            f'<ellipse cx="{x2:.1f}" cy="{y2:.1f}" rx="20" ry="8" transform="rotate({rot2:.1f} {x2:.1f} {y2:.1f})" fill="url(#goldGrad)" fill-opacity="0.55"/>'
        )
    return "".join(parts)


def build_part_b() -> dict[str, str]:
    svgs: dict[str, str] = {}

    # --- 171..180: Minimalist Geometric Corner Brackets ---
    svgs["svg_171_极简纤细L型四角括号_MinimalHairlineCorners.svg"] = wrap_svg(
        '<path d="M56,148 V56 H148 M364,56 H456 V148 M456,364 V456 H364 M148,456 H56 V364" stroke="#F8FAFC" stroke-width="8" stroke-linecap="square"/>'
    )
    svgs["svg_172_双线建筑对称角框_DoubleArchCorners.svg"] = wrap_svg(
        '<path d="M48,156 V48 H156 M356,48 H464 V156 M464,356 V464 H356 M156,464 H48 V356" stroke="#E2E8F0" stroke-width="7"/>'
        '<path d="M74,142 V74 H142 M370,74 H438 V142 M438,370 V438 H370 M142,438 H74 V370" stroke="#38BDF8" stroke-width="4"/>'
    )
    svgs["svg_173_赛博斜切机甲角框_CyberChamferCorners.svg"] = wrap_svg(
        '<path d="M56,156 V92 L92,56 H166 M346,56 H420 L456,92 V156 M456,356 V420 L420,456 H346 M166,456 H92 L56,420 V356" stroke="#38BDF8" stroke-width="9" stroke-linejoin="miter"/>'
        '<circle cx="92" cy="92" r="7" fill="#F59E0B"/><circle cx="420" cy="92" r="7" fill="#F59E0B"/>'
        '<circle cx="420" cy="420" r="7" fill="#F59E0B"/><circle cx="92" cy="420" r="7" fill="#F59E0B"/>'
    )
    svgs["svg_174_虚线精密取景角框_DashedViewfinderCorners.svg"] = wrap_svg(
        '<path d="M52,148 V52 H148 M364,52 H460 V148 M460,364 V460 H364 M148,460 H52 V364" stroke="#E2E8F0" stroke-width="8"/>'
        '<rect x="84" y="84" width="344" height="344" stroke="#38BDF8" stroke-width="3" stroke-dasharray="12 10"/>'
    )
    svgs["svg_175_鎏金奢华折角装饰框_GoldLuxuryCornerFrame.svg"] = wrap_svg(
        GOLD_DEF
        + '<path d="M52,168 V52 H168 M344,52 H460 V168 M460,344 V460 H344 M168,460 H52 V344" stroke="url(#goldGrad)" stroke-width="8"/>'
        '<path d="M84,136 V84 H136 M376,84 H428 V136 M428,376 V428 H376 M136,428 H84 V376" stroke="url(#goldGrad)" stroke-width="4"/>'
        '<polygon points="84,84 102,84 84,102" fill="url(#goldGrad)"/><polygon points="428,84 410,84 428,102" fill="url(#goldGrad)"/>'
        '<polygon points="428,428 410,428 428,410" fill="url(#goldGrad)"/><polygon points="84,428 102,428 84,410" fill="url(#goldGrad)"/>'
    )
    svgs["svg_176_圆弧柔角极简边框_CurvedArcCorners.svg"] = wrap_svg(
        '<path d="M56,156 V108 A52,52 0 0 1 108,56 H156 M356,56 H404 A52,52 0 0 1 456,108 V156 '
        'M456,356 V404 A52,52 0 0 1 404,456 H356 M156,456 H108 A52,52 0 0 1 56,404 V356" stroke="#F8FAFC" stroke-width="10" stroke-linecap="round"/>'
    )
    svgs["svg_177_十字校准坐标角框_CrosshairCalibrationFrame.svg"] = wrap_svg(
        '<path d="M64,136 V64 H136 M376,64 H448 V136 M448,376 V448 H376 M136,448 H64 V376" stroke="#38BDF8" stroke-width="7"/>'
        '<path d="M256,44 V78 M256,434 V468 M44,256 H78 M434,256 H468" stroke="#F59E0B" stroke-width="6"/>'
        '<path d="M236,256 H276 M256,236 V276" stroke="#E2E8F0" stroke-width="4"/>'
    )
    svgs["svg_178_错位重叠几何双角框_OffsetStackedCorners.svg"] = wrap_svg(
        '<path d="M48,140 V48 H140 M372,48 H464 V140 M464,372 V464 H372 M140,464 H48 V372" stroke="#F43F5E" stroke-width="7"/>'
        '<path d="M68,160 V68 H160 M352,68 H444 V160 M444,352 V444 H352 M160,444 H68 V352" stroke="#38BDF8" stroke-width="7"/>'
    )
    svgs["svg_179_宽银幕内凹角标框_NotchedCinemaCorners.svg"] = wrap_svg(
        '<path d="M48,112 H464 M48,400 H464" stroke="#E2E8F0" stroke-opacity="0.35" stroke-width="3"/>'
        '<path d="M48,168 V112 H128 M384,112 H464 V168 M464,344 V400 H384 M128,400 H48 V344" stroke="#F8FAFC" stroke-width="9"/>'
    )
    svgs["svg_180_菱形端点头饰角框_DiamondTipCorners.svg"] = wrap_svg(
        GOLD_DEF
        + '<path d="M72,162 V72 H162 M350,72 H440 V162 M440,350 V440 H350 M162,440 H72 V350" stroke="url(#goldGrad)" stroke-width="7"/>'
        + "".join(
            f'<polygon points="{x},{y-12} {x+12},{y} {x},{y+12} {x-12},{y}" fill="url(#goldGrad)"/>'
            for x, y in [(72, 72), (440, 72), (440, 440), (72, 440)]
        )
    )

    # --- 181..190: Luxury Gold Laurel Wreaths & Crests ---
    svgs["svg_181_经典黑金双枝月桂花环_ClassicGoldLaurelWreath.svg"] = wrap_svg(
        GOLD_DEF + laurel_arc(-1) + laurel_arc(1)
        + '<path d="M206,422 Q256,448 306,422" stroke="url(#goldGrad)" stroke-width="8" stroke-linecap="round"/>'
    )
    svgs["svg_182_电影节星冠鎏金花环_FestivalStarLaurel.svg"] = wrap_svg(
        GOLD_DEF + laurel_arc(-1, cy=276, r=156) + laurel_arc(1, cy=276, r=156)
        + '<polygon points="256,64 268,98 304,98 274,118 286,152 256,132 226,152 238,118 208,98 244,98" fill="url(#goldGrad)"/>'
        + '<line x1="172" y1="268" x2="340" y2="268" stroke="url(#goldGrad)" stroke-width="4" stroke-opacity="0.7"/>'
    )
    oct_pts = " ".join(f"{polar(256,256,192,a+22.5)[0]:.1f},{polar(256,256,192,a+22.5)[1]:.1f}" for a in range(0, 360, 45))
    oct_in = " ".join(f"{polar(256,256,164,a+22.5)[0]:.1f},{polar(256,256,164,a+22.5)[1]:.1f}" for a in range(0, 360, 45))
    svgs["svg_183_八角鎏金荣耀家徽框_OctagonalGoldCrest.svg"] = wrap_svg(
        GOLD_DEF + f'<polygon points="{oct_pts}" stroke="url(#goldGrad)" stroke-width="10"/>'
        f'<polygon points="{oct_in}" stroke="url(#goldGrad)" stroke-width="4" stroke-dasharray="14 8"/>'
        '<polygon points="256,136 286,226 376,256 286,286 256,376 226,286 136,256 226,226" fill="url(#goldGrad)" fill-opacity="0.22" stroke="url(#goldGrad)" stroke-width="6"/>'
    )
    svgs["svg_184_双丝带荣誉奖章圆印_RibbonMedalSeal.svg"] = wrap_svg(
        GOLD_DEF
        + '<polygon points="184,332 146,456 208,424 246,456 246,356" fill="url(#goldGrad)" fill-opacity="0.7"/>'
        + '<polygon points="328,332 366,456 304,424 266,456 266,356" fill="url(#goldGrad)" fill-opacity="0.7"/>'
        + '<circle cx="256" cy="212" r="136" fill="#0F172A" stroke="url(#goldGrad)" stroke-width="12"/>'
        + '<circle cx="256" cy="212" r="106" stroke="url(#goldGrad)" stroke-width="4" stroke-dasharray="10 6"/>'
    )
    burst = "".join(
        f'<line x1="{polar(256,256,136,a)[0]:.1f}" y1="{polar(256,256,136,a)[1]:.1f}" x2="{polar(256,256,204 if i%2==0 else 174,a)[0]:.1f}" y2="{polar(256,256,204 if i%2==0 else 174,a)[1]:.1f}" stroke="url(#goldGrad)" stroke-width="{7 if i%2==0 else 4}" stroke-linecap="round"/>'
        for i, a in enumerate(range(0, 360, 15))
    )
    svgs["svg_185_光芒四射鎏金勋章标_SunburstGoldMedal.svg"] = wrap_svg(
        GOLD_DEF + burst + '<circle cx="256" cy="256" r="118" stroke="url(#goldGrad)" stroke-width="10"/>'
    )
    fans = "".join(
        f'<line x1="256" y1="364" x2="{polar(256,364,228,a)[0]:.1f}" y2="{polar(256,364,228,a)[1]:.1f}" stroke="url(#goldGrad)" stroke-width="6"/>'
        for a in range(-150, -29, 15)
    )
    svgs["svg_186_装饰艺术鎏金折扇徽标_ArtDecoGoldCrest.svg"] = wrap_svg(
        GOLD_DEF + fans
        + '<path d="M58,250 A228,228 0 0 1 454,250" stroke="url(#goldGrad)" stroke-width="10"/>'
        + '<polygon points="256,288 318,350 256,412 194,350" fill="#0F172A" stroke="url(#goldGrad)" stroke-width="9"/>'
    )
    svgs["svg_187_极简鎏金盾形徽章框_MinimalGoldShieldCrest.svg"] = wrap_svg(
        GOLD_DEF
        + '<path d="M116,96 H396 V246 C396,348 332,404 256,442 C180,404 116,348 116,246 Z" fill="url(#goldGrad)" fill-opacity="0.12" stroke="url(#goldGrad)" stroke-width="11" stroke-linejoin="round"/>'
        + '<path d="M148,128 H364 V242 C364,322 314,368 256,400 C198,368 148,322 148,242 Z" stroke="url(#goldGrad)" stroke-width="4"/>'
        + '<polygon points="256,166 286,236 256,306 226,236" fill="url(#goldGrad)"/>'
    )
    scallops = "".join(
        f'<circle cx="{polar(256,256,184,a)[0]:.1f}" cy="{polar(256,256,184,a)[1]:.1f}" r="22" fill="url(#goldGrad)" fill-opacity="0.82"/>'
        for a in range(0, 360, 24)
    )
    svgs["svg_188_鎏金花边火漆印章标_GoldWaxSealEmblem.svg"] = wrap_svg(
        GOLD_DEF + scallops
        + '<circle cx="256" cy="256" r="172" fill="#0B0E14" stroke="url(#goldGrad)" stroke-width="9"/>'
        + '<circle cx="256" cy="256" r="138" stroke="url(#goldGrad)" stroke-width="4" stroke-dasharray="8 8"/>'
    )
    svgs["svg_189_极简橄榄枝金环徽标_MinimalOliveWreath.svg"] = wrap_svg(
        GOLD_DEF + laurel_arc(-1, cy=256, r=172, count=7) + laurel_arc(1, cy=256, r=172, count=7)
        + '<circle cx="256" cy="256" r="128" stroke="url(#goldGrad)" stroke-width="4"/>'
    )
    svgs["svg_190_横向鎏金月桂分隔饰条_GoldLaurelDivider.svg"] = wrap_svg(
        GOLD_DEF
        + '<line x1="48" y1="256" x2="212" y2="256" stroke="url(#goldGrad)" stroke-width="7" stroke-linecap="round"/>'
        + '<line x1="300" y1="256" x2="464" y2="256" stroke="url(#goldGrad)" stroke-width="7" stroke-linecap="round"/>'
        + '<polygon points="256,222 290,256 256,290 222,256" fill="url(#goldGrad)"/>'
        + "".join(f'<ellipse cx="{x}" cy="{256-18}" rx="18" ry="7" transform="rotate(-24 {x} 238)" fill="url(#goldGrad)"/><ellipse cx="{x}" cy="{256+18}" rx="18" ry="7" transform="rotate(24 {x} 274)" fill="url(#goldGrad)"/>' for x in (116, 164, 348, 396))
    )

    # --- 191..200: Scientific / Tech Circuit Borders ---
    svgs["svg_191_PCB电路走线科技边框_PCBCircuitBorder.svg"] = wrap_svg(
        '<rect x="64" y="64" width="384" height="384" rx="18" stroke="#38BDF8" stroke-width="7"/>'
        '<path d="M64,160 H112 L144,128 H220 M448,160 H400 L368,128 H292 M64,352 H112 L144,384 H220 M448,352 H400 L368,384 H292" stroke="#22D3EE" stroke-width="5"/>'
        + "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="#0F172A" stroke="#F59E0B" stroke-width="5"/>' for x, y in [(220, 128), (292, 128), (220, 384), (292, 384)])
    )
    pins = "".join(
        f'<line x1="{x}" y1="64" x2="{x}" y2="112" stroke="#38BDF8" stroke-width="8" stroke-linecap="round"/>'
        f'<line x1="{x}" y1="400" x2="{x}" y2="448" stroke="#38BDF8" stroke-width="8" stroke-linecap="round"/>'
        f'<line x1="64" y1="{x}" x2="112" y2="{x}" stroke="#38BDF8" stroke-width="8" stroke-linecap="round"/>'
        f'<line x1="400" y1="{x}" x2="448" y2="{x}" stroke="#38BDF8" stroke-width="8" stroke-linecap="round"/>'
        for x in (156, 206, 256, 306, 356)
    )
    svgs["svg_192_微芯片引脚阵列框_MicrochipPinFrame.svg"] = wrap_svg(
        f'{pins}<rect x="112" y="112" width="288" height="288" rx="22" stroke="#E2E8F0" stroke-width="10"/>'
        '<rect x="164" y="164" width="184" height="184" rx="12" stroke="#F59E0B" stroke-width="6"/>'
    )
    hex_cells = []
    for cx, cy in [(148, 148), (256, 148), (364, 148), (148, 364), (256, 364), (364, 364)]:
        pts = " ".join(f"{polar(cx,cy,44,a)[0]:.1f},{polar(cx,cy,44,a)[1]:.1f}" for a in range(30, 390, 60))
        hex_cells.append(f'<polygon points="{pts}" stroke="#38BDF8" stroke-width="5"/>')
    svgs["svg_193_六边形蜂窝科技边框_HexHoneycombTechBorder.svg"] = wrap_svg(
        "".join(hex_cells) + '<rect x="64" y="212" width="384" height="88" rx="12" stroke="#E2E8F0" stroke-width="6"/>'
    )
    svgs["svg_194_并行数据总线科技分割条_DataBusTechDivider.svg"] = wrap_svg(
        '<path d="M48,224 H184 L216,256 H296 L328,224 H464" stroke="#38BDF8" stroke-width="7" stroke-linecap="round"/>'
        '<path d="M48,288 H184 L216,256 H296 L328,288 H464" stroke="#A855F7" stroke-width="7" stroke-linecap="round"/>'
        '<circle cx="48" cy="224" r="10" fill="#38BDF8"/><circle cx="464" cy="224" r="10" fill="#38BDF8"/>'
        '<circle cx="48" cy="288" r="10" fill="#A855F7"/><circle cx="464" cy="288" r="10" fill="#A855F7"/>'
        '<rect x="234" y="234" width="44" height="44" rx="8" fill="#0F172A" stroke="#F59E0B" stroke-width="7"/>'
    )
    svgs["svg_195_量子轨道科学圆环标_QuantumOrbitalEmblem.svg"] = wrap_svg(
        '<ellipse cx="256" cy="256" rx="194" ry="74" stroke="#38BDF8" stroke-width="7"/>'
        '<ellipse cx="256" cy="256" rx="194" ry="74" transform="rotate(60 256 256)" stroke="#A855F7" stroke-width="7"/>'
        '<ellipse cx="256" cy="256" rx="194" ry="74" transform="rotate(120 256 256)" stroke="#2DD4BF" stroke-width="7"/>'
        '<circle cx="256" cy="256" r="24" fill="#F59E0B"/>'
    )
    grid = "".join(f'<line x1="{x}" y1="112" x2="{x}" y2="400" stroke="#38BDF8" stroke-opacity="0.22" stroke-width="2"/>' for x in range(112, 412, 48))
    grid += "".join(f'<line x1="64" y1="{y}" x2="448" y2="{y}" stroke="#38BDF8" stroke-opacity="0.22" stroke-width="2"/>' for y in range(160, 400, 48))
    svgs["svg_196_示波器精密网格遥测框_OscilloscopeGridFrame.svg"] = wrap_svg(
        f'{grid}<rect x="64" y="112" width="384" height="288" rx="16" stroke="#E2E8F0" stroke-width="9"/>'
        '<path d="M76,256 L136,256 L168,176 L212,336 L256,196 L300,312 L338,256 L436,256" stroke="#22C55E" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    svgs["svg_197_光纤节点拓扑标题栏框_FiberNodeHeaderBar.svg"] = wrap_svg(
        '<polygon points="64,196 100,160 412,160 448,196 448,316 412,352 100,352 64,316" stroke="#38BDF8" stroke-width="9"/>'
        '<line x1="112" y1="184" x2="216" y2="184" stroke="#F59E0B" stroke-width="8" stroke-linecap="round"/>'
        '<circle cx="388" cy="184" r="8" fill="#22C55E"/><circle cx="358" cy="184" r="8" fill="#38BDF8"/>'
    )
    svgs["svg_198_等轴测电路立方体徽标_IsometricCircuitCube.svg"] = wrap_svg(
        '<polygon points="256,64 416,156 416,348 256,440 96,348 96,156" stroke="#38BDF8" stroke-width="10" stroke-linejoin="round"/>'
        '<path d="M256,252 V440 M256,252 L416,156 M256,252 L96,156" stroke="#E2E8F0" stroke-width="8"/>'
        '<circle cx="256" cy="252" r="22" fill="#F59E0B"/>'
    )
    svgs["svg_199_六角节点遥测括号框_HexNodeTelemetryBracket.svg"] = wrap_svg(
        '<path d="M128,88 L72,144 V368 L128,424 M384,88 L440,144 V368 L384,424" stroke="#38BDF8" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="72" cy="256" r="14" fill="#F59E0B"/><circle cx="440" cy="256" r="14" fill="#F59E0B"/>'
        '<line x1="156" y1="88" x2="356" y2="88" stroke="#E2E8F0" stroke-opacity="0.4" stroke-width="4" stroke-dasharray="14 10"/>'
        '<line x1="156" y1="424" x2="356" y2="424" stroke="#E2E8F0" stroke-opacity="0.4" stroke-width="4" stroke-dasharray="14 10"/>'
    )
    svgs["svg_200_未来双轨HUD科技全屏框_FuturisticDualRailHUD.svg"] = wrap_svg(
        '<path d="M52,132 L96,88 H416 L460,132 V380 L416,424 H96 L52,380 Z" stroke="#38BDF8" stroke-width="9"/>'
        '<path d="M84,152 L114,122 H398 L428,152 V360 L398,390 H114 L84,360 Z" stroke="#A855F7" stroke-width="4"/>'
        '<line x1="168" y1="88" x2="344" y2="88" stroke="#F59E0B" stroke-width="14" stroke-linecap="round"/>'
        '<line x1="168" y1="424" x2="344" y2="424" stroke="#F59E0B" stroke-width="14" stroke-linecap="round"/>'
    )

    return svgs


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    svgs = build_part_b()
    for fname, content in svgs.items():
        ET.fromstring(content)
        (OUT_DIR / fname).write_text(content, encoding="utf-8")
    print(f"Generated & XML-verified {len(svgs)} SVGs (171..200) in {OUT_DIR}")


if __name__ == "__main__":
    main()
