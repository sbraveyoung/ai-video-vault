#!/usr/bin/env python3
"""Build Wave A Part 1: 40 scalable universal SVG vector assets (svg_01..svg_40)
- svg_01..20: Ancient / Xianxia cloud, seal, lattice, scroll & botanical frames/ornaments
- svg_21..40: Cyberpunk / Sci-Fi HUD reticles, brackets, telemetry rings & corner locks
Strictly ZERO human figures; all XML-validated via ElementTree.
"""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SVG_DIR = ROOT / "14_vector_svg_and_icons_矢量装饰与图标组件"


def wrap_svg(body: str, w: int = 512, h: int = 512, defs: str = "") -> str:
    d_blk = f"<defs>{defs}</defs>" if defs else ""
    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none">\n'
        f"{d_blk}\n{body}\n</svg>\n"
    )


def gold_grad(gid: str = "gGold") -> str:
    return (
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="512" y2="512">'
        f'<stop offset="0%" stop-color="#FFF0B8"/><stop offset="50%" stop-color="#E6B856"/>'
        f'<stop offset="100%" stop-color="#B07A22"/></linearGradient>'
    )


def cyber_grad(gid: str = "gCyber") -> str:
    return (
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="512" y2="512">'
        f'<stop offset="0%" stop-color="#00F5FF"/><stop offset="100%" stop-color="#C84BFF"/></linearGradient>'
    )


def glow_filter(fid: str = "glow", std: float = 4.0) -> str:
    return (
        f'<filter id="{fid}" x="-20%" y="-20%" width="140%" height="140%">'
        f'<feGaussianBlur stdDeviation="{std}" result="b"/>'
        f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )


def poly_pts(cx: float, cy: float, r: float, sides: int, rot: float = 0.0) -> str:
    return " ".join(
        f"{cx + r * math.cos(rot + 2 * math.pi * k / sides):.1f},{cy + r * math.sin(rot + 2 * math.pi * k / sides):.1f}"
        for k in range(sides)
    )


def build_ancient_svgs() -> dict[str, str]:
    out: dict[str, str] = {}
    gg = gold_grad()

    # 01 Cloud corner ornament
    corners = []
    for sx, sy, rot in [(48, 48, 0), (464, 48, 90), (464, 464, 180), (48, 464, 270)]:
        corners.append(
            f'<g transform="translate({sx},{sy}) rotate({rot})">'
            f'<path d="M0,120 L0,0 L120,0 M0,22 L22,22 L22,0 M28,68 C28,44 58,44 58,64 C58,78 42,78 42,66 M68,28 C92,28 92,58 72,58" '
            f'stroke="url(#gGold)" stroke-width="5" stroke-linecap="round"/></g>'
        )
    out["svg_01_古风祥云鎏金角饰_CloudCornerGold.svg"] = wrap_svg("".join(corners), defs=gg)

    # 02 Huiwen fretwork border frame
    frets = ['<rect x="28" y="28" width="456" height="456" stroke="url(#gGold)" stroke-width="6"/>',
             '<rect x="44" y="44" width="424" height="424" stroke="#D9A84A" stroke-width="2.5" opacity="0.8"/>']
    for cx, cy, dx, dy in [(28, 28, 1, 1), (484, 28, -1, 1), (28, 484, 1, -1), (484, 484, -1, -1)]:
        pts = [(cx, cy + dy * 88), (cx + dx * 32, cy + dy * 88), (cx + dx * 32, cy + dy * 58),
               (cx + dx * 58, cy + dy * 58), (cx + dx * 58, cy + dy * 32), (cx + dx * 88, cy + dy * 32), (cx + dx * 88, cy)]
        frets.append(f'<polyline points="{" ".join(f"{x},{y}" for x,y in pts)}" stroke="url(#gGold)" stroke-width="4.5"/>')
    out["svg_02_国风回纹古典边框_HuiwenBorderFrame.svg"] = wrap_svg("".join(frets), defs=gg)

    # 03 Vermilion hollowed seal frame
    out["svg_03_朱红镂空方印框_RedSealFrame.svg"] = wrap_svg(
        '<rect x="56" y="56" width="400" height="400" rx="28" fill="#B82926" fill-opacity="0.14" stroke="#C8322C" stroke-width="14"/>'
        '<rect x="82" y="82" width="348" height="348" rx="16" stroke="#D9453E" stroke-width="4" stroke-dasharray="14 8"/>'
        '<path d="M98,136 L98,98 L136,98 M376,98 L414,98 L414,136 M98,376 L98,414 L136,414 M376,414 L414,414 L414,376" stroke="#C8322C" stroke-width="8"/>'
    )

    # 04 Hexagonal Chinese lattice window
    hexes = [f'<polygon points="{poly_pts(256, 256, 210, 6, math.pi/6)}" stroke="url(#gGold)" stroke-width="8" fill="#182628" fill-opacity="0.22"/>',
             f'<polygon points="{poly_pts(256, 256, 178, 6, math.pi/6)}" stroke="#E6B856" stroke-width="3"/>']
    for k in range(6):
        a = math.pi / 6 + k * math.pi / 3
        hexes.append(f'<line x1="256" y1="256" x2="{256+178*math.cos(a):.1f}" y2="{256+178*math.sin(a):.1f}" stroke="#E6B856" stroke-width="3"/>')
        hexes.append(f'<polygon points="{poly_pts(256+96*math.cos(a), 256+96*math.sin(a), 42, 6, math.pi/6)}" stroke="url(#gGold)" stroke-width="3"/>')
    hexes.append('<circle cx="256" cy="256" r="46" stroke="url(#gGold)" stroke-width="5" fill="#0E1A1C" fill-opacity="0.35"/>')
    out["svg_04_中式六角花窗格纹_HexLatticeWindow.svg"] = wrap_svg("".join(hexes), defs=gg)

    # 05 Ruyi cloud auspicious ornament
    out["svg_05_古风如意云头纹饰_RuyiCloudOrnament.svg"] = wrap_svg(
        '<path d="M56,286 C56,232 108,214 148,236 C168,176 232,152 256,152 C280,152 344,176 364,236 C404,214 456,232 456,286 '
        'C456,334 406,356 364,336 C332,354 294,358 256,358 C218,358 180,354 148,336 C106,356 56,334 56,286 Z" '
        'stroke="url(#gGold)" stroke-width="9" fill="#E6B856" fill-opacity="0.12"/>'
        '<path d="M126,276 C148,240 198,240 216,272 M296,272 C314,240 364,240 386,276 M224,256 C236,220 276,220 288,256" '
        'stroke="#FFF0B8" stroke-width="5" stroke-linecap="round"/>',
        defs=gg,
    )

    # 06 Xianxia Bagua geometric array
    bg = [
        '<circle cx="256" cy="256" r="222" stroke="url(#gGold)" stroke-width="5"/>',
        f'<polygon points="{poly_pts(256, 256, 198, 8, math.pi/8)}" stroke="#00E8D8" stroke-width="3.5"/>',
        '<circle cx="256" cy="256" r="118" stroke="url(#gGold)" stroke-width="4"/>',
        '<circle cx="256" cy="256" r="52" stroke="#00E8D8" stroke-width="3"/>',
    ]
    trigs = [(1,1,1),(0,1,1),(1,0,1),(0,0,1),(1,1,0),(0,1,0),(1,0,0),(0,0,0)]
    for k, lines in enumerate(trigs):
        deg = k * 45
        g = [f'<g transform="translate(256,256) rotate({deg})">']
        for ri, solid in enumerate(lines):
            y = -138 - ri * 14
            if solid:
                g.append(f'<line x1="-26" y1="{y}" x2="26" y2="{y}" stroke="url(#gGold)" stroke-width="5"/>')
            else:
                g.append(f'<line x1="-26" y1="{y}" x2="-5" y2="{y}" stroke="url(#gGold)" stroke-width="5"/>'
                         f'<line x1="5" y1="{y}" x2="26" y2="{y}" stroke="url(#gGold)" stroke-width="5"/>')
        g.append("</g>")
        bg.append("".join(g))
    out["svg_06_仙侠太极八卦几何阵_BaguaGeomArray.svg"] = wrap_svg("".join(bg), defs=gg)

    # 07 Blue-green ink wave divider band
    waves = []
    for i, (y0, col, w_s) in enumerate([(196, "#1E7A74", 6), (228, "#38B0A0", 5), (260, "#E6B856", 4), (292, "#1E7A74", 5)]):
        d = f"M24,{y0} " + " ".join(f"Q{64+k*80},{y0-28 if k%2==0 else y0+28} {104+k*80},{y0}" for k in range(6))
        waves.append(f'<path d="{d}" stroke="{col}" stroke-width="{w_s}" stroke-linecap="round"/>')
    out["svg_07_青绿山水波纹分割带_InkWaveDivider.svg"] = wrap_svg("".join(waves), w=512, h=512)

    # 08 Full moon & plum blossom branch frame
    plum = [
        '<circle cx="256" cy="256" r="186" stroke="url(#gGold)" stroke-width="6" fill="#F8ECCE" fill-opacity="0.08"/>',
        '<path d="M90,368 C164,316 218,274 282,232 C328,202 368,184 416,144 M218,274 C240,224 274,190 296,142 M282,232 C330,242 368,262 402,282" '
        'stroke="#5E3524" stroke-width="9" stroke-linecap="round"/>',
    ]
    for bx, by, r in [(198,256,14),(268,172,16),(302,138,13),(366,174,15),(396,148,12),(354,254,14),(148,324,13)]:
        for k in range(5):
            a = 2 * math.pi * k / 5
            plum.append(f'<circle cx="{bx+r*0.7*math.cos(a):.1f}" cy="{by+r*0.7*math.sin(a):.1f}" r="{r*0.55:.1f}" fill="#D93644"/>')
        plum.append(f'<circle cx="{bx}" cy="{by}" r="{r*0.28:.1f}" fill="#FFE48A"/>')
    out["svg_08_古风圆月梅枝剪影框_MoonPlumBranch.svg"] = wrap_svg("".join(plum), defs=gg)

    # 09 Vertical Xuan title slip
    out["svg_09_宣纸题签竖版空框_VerticalTitleSlip.svg"] = wrap_svg(
        '<rect x="166" y="28" width="180" height="456" rx="8" fill="#F6EEDC" fill-opacity="0.92" stroke="#C8A258" stroke-width="6"/>'
        '<rect x="180" y="42" width="152" height="428" stroke="#B8322E" stroke-width="3"/>'
        '<rect x="190" y="52" width="132" height="408" stroke="#D2A85A" stroke-width="1.5"/>'
        '<rect x="234" y="408" width="44" height="44" rx="5" fill="#B8322E"/>'
        '<rect x="242" y="416" width="28" height="28" stroke="#F6EEDC" stroke-width="2"/>'
    )

    # 10 Blooming lotus blossom geometric emblem
    petals = []
    for k in range(12):
        deg = k * 30
        petals.append(f'<path d="M256,256 C222,190 226,112 256,64 C286,112 290,190 256,256 Z" transform="rotate({deg} 256 256)" '
                      f'fill="{"#3CC8AC" if k%2==0 else "#7CE8CF"}" fill-opacity="0.34" stroke="url(#gGold)" stroke-width="3"/>')
    petals.append('<circle cx="256" cy="256" r="44" fill="#E6B856" fill-opacity="0.45" stroke="#FFF0B8" stroke-width="4"/>')
    out["svg_10_莲花瓣盛开几何徽章_LotusBlossomEmblem.svg"] = wrap_svg("".join(petals), defs=gg)

    # 11 Folding fan vector
    fan = ['<path d="M256,396 L64,190 A268,268 0 0,1 448,190 Z" fill="#F5ECD4" fill-opacity="0.88" stroke="#5A2A1A" stroke-width="7"/>',
           '<path d="M126,256 A182,182 0 0,1 386,256 L448,190 A268,268 0 0,0 64,190 Z" fill="#2A8478" fill-opacity="0.58"/>']
    for k in range(1, 12):
        a = math.radians(-58 + k * (116 / 12))
        fan.append(f'<line x1="256" y1="396" x2="{256+266*math.sin(a):.1f}" y2="{396-266*math.cos(a):.1f}" stroke="#6A3420" stroke-width="2.5"/>')
    fan.append('<circle cx="256" cy="396" r="14" fill="url(#gGold)"/>')
    out["svg_11_古典折扇展开矢量图_FoldingFanVector.svg"] = wrap_svg("".join(fan), defs=gg)

    # 12 Palace lantern gold-crimson icon
    out["svg_12_宫灯剪影烫金吊饰_PalaceLanternIcon.svg"] = wrap_svg(
        '<line x1="256" y1="24" x2="256" y2="88" stroke="url(#gGold)" stroke-width="6"/>'
        '<rect x="196" y="88" width="120" height="24" rx="8" fill="url(#gGold)"/>'
        '<ellipse cx="256" cy="236" rx="146" ry="128" fill="#C81E24" fill-opacity="0.88" stroke="url(#gGold)" stroke-width="7"/>'
        '<ellipse cx="256" cy="236" rx="92" ry="126" stroke="url(#gGold)" stroke-width="4"/>'
        '<ellipse cx="256" cy="236" rx="38" ry="126" stroke="url(#gGold)" stroke-width="4"/>'
        '<rect x="196" y="360" width="120" height="24" rx="8" fill="url(#gGold)"/>'
        '<line x1="256" y1="384" x2="256" y2="486" stroke="#C81E24" stroke-width="16" stroke-linecap="round"/>'
        '<circle cx="256" cy="404" r="16" fill="url(#gGold)"/>',
        defs=gg,
    )

    # 13 Chinese knot geometric charm
    out["svg_13_中国结吉祥菱形挂件_ChineseKnotCharm.svg"] = wrap_svg(
        '<circle cx="256" cy="64" r="24" stroke="url(#gGold)" stroke-width="7"/>'
        f'<polygon points="{poly_pts(256, 236, 132, 4, 0)}" fill="#C41E22" fill-opacity="0.85" stroke="url(#gGold)" stroke-width="8"/>'
        f'<polygon points="{poly_pts(256, 236, 86, 4, 0)}" stroke="#FFE498" stroke-width="5"/>'
        '<line x1="196" y1="176" x2="316" y2="296" stroke="#FFE498" stroke-width="5"/>'
        '<line x1="316" y1="176" x2="196" y2="296" stroke="#FFE498" stroke-width="5"/>'
        '<line x1="256" y1="368" x2="256" y2="482" stroke="#C41E22" stroke-width="18" stroke-linecap="round"/>',
        defs=gg,
    )

    # 14 Horizontal blank scroll banner frame
    out["svg_14_古风卷轴横向空白框_ScrollBannerFrame.svg"] = wrap_svg(
        '<rect x="74" y="138" width="364" height="236" fill="#F4EBD6" fill-opacity="0.92" stroke="#C69D52" stroke-width="6"/>'
        '<rect x="92" y="156" width="328" height="200" stroke="#B6322C" stroke-width="3"/>'
        '<rect x="44" y="116" width="34" height="280" rx="14" fill="#4A2216" stroke="url(#gGold)" stroke-width="4"/>'
        '<rect x="434" y="116" width="34" height="280" rx="14" fill="#4A2216" stroke="url(#gGold)" stroke-width="4"/>'
        '<circle cx="61" cy="100" r="14" fill="#489882"/><circle cx="61" cy="412" r="14" fill="#489882"/>'
        '<circle cx="451" cy="100" r="14" fill="#489882"/><circle cx="451" cy="412" r="14" fill="#489882"/>',
        defs=gg,
    )

    # 15 Bamboo vertical decorative trim
    bam = []
    for x0 in (72, 440):
        for y0 in (40, 152, 264, 376):
            bam.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0+96}" stroke="#348E68" stroke-width="12" stroke-linecap="round"/>')
            bam.append(f'<line x1="{x0-12}" y1="{y0+104}" x2="{x0+12}" y2="{y0+104}" stroke="#72D4A4" stroke-width="5" stroke-linecap="round"/>')
        bam.append(f'<path d="M{x0},160 Q{x0+(42 if x0<256 else -42)},132 {x0+(76 if x0<256 else -76)},148 Q{x0+(36 if x0<256 else -36)},174 {x0},160 Z" fill="#48B284"/>')
        bam.append(f'<path d="M{x0},340 Q{x0+(44 if x0<256 else -44)},312 {x0+(82 if x0<256 else -82)},326 Q{x0+(38 if x0<256 else -38)},354 {x0},340 Z" fill="#48B284"/>')
    out["svg_15_竹节清风竖向装饰边_BambooVerticalTrim.svg"] = wrap_svg("".join(bam))

    # 16 Xianxia celestial constellation magic circle
    con = ['<circle cx="256" cy="256" r="218" stroke="url(#gGold)" stroke-width="4"/>',
           '<circle cx="256" cy="256" r="196" stroke="#8CEEFF" stroke-width="2" stroke-dasharray="10 8"/>',
           f'<polygon points="{poly_pts(256, 256, 174, 6, 0)}" stroke="url(#gGold)" stroke-width="3"/>',
           f'<polygon points="{poly_pts(256, 256, 174, 6, math.pi/6)}" stroke="#8CEEFF" stroke-width="2.5"/>']
    for k in range(12):
        a = k * math.pi / 6
        con.append(f'<circle cx="{256+207*math.cos(a):.1f}" cy="{256+207*math.sin(a):.1f}" r="6" fill="#FFF0B8"/>')
    out["svg_16_仙侠星宿连线法阵_ConstellationCircle.svg"] = wrap_svg("".join(con), defs=gg)

    # 17 Gilded ancient coin band
    coins = ['<line x1="24" y1="210" x2="488" y2="210" stroke="url(#gGold)" stroke-width="3"/>',
             '<line x1="24" y1="302" x2="488" y2="302" stroke="url(#gGold)" stroke-width="3"/>']
    for cx in range(64, 460, 76):
        coins.append(f'<circle cx="{cx}" cy="256" r="32" stroke="url(#gGold)" stroke-width="5"/>'
                     f'<rect x="{cx-11}" y="245" width="22" height="22" stroke="#FFF0B8" stroke-width="3"/>')
    out["svg_17_鎏金铜钱万字纹带_GoldCoinBand.svg"] = wrap_svg("".join(coins), defs=gg)

    # 18 Layered ink-wash mountain peaks silhouette
    out["svg_18_水墨远山层叠底饰_LayeredInkPeaks.svg"] = wrap_svg(
        '<path d="M0,410 L96,260 L190,340 L294,188 L398,324 L462,248 L512,352 L512,512 L0,512 Z" fill="#1F484A" fill-opacity="0.45"/>'
        '<path d="M0,446 L128,312 L226,386 L348,256 L454,376 L512,324 L512,512 L0,512 Z" fill="#163038" fill-opacity="0.68"/>'
        '<path d="M0,476 L156,368 L286,436 L412,348 L512,418 L512,512 L0,512 Z" fill="#0E1C22" fill-opacity="0.88"/>'
        '<circle cx="384" cy="138" r="44" fill="#F6D88C" fill-opacity="0.72"/>'
    )

    # 19 Classical archway window matte frame
    out["svg_19_古典拱门窗棂遮罩框_ArchWindowFrame.svg"] = wrap_svg(
        '<path d="M96,472 L96,220 A160,160 0 0,1 416,220 L416,472 Z" stroke="url(#gGold)" stroke-width="10" fill="#121820" fill-opacity="0.12"/>'
        '<path d="M116,456 L116,220 A140,140 0 0,1 396,220 L396,456 Z" stroke="#E6B856" stroke-width="3"/>'
        '<line x1="96" y1="220" x2="416" y2="220" stroke="url(#gGold)" stroke-width="4"/>'
        '<line x1="256" y1="60" x2="256" y2="220" stroke="#E6B856" stroke-width="3"/>',
        defs=gg,
    )

    # 20 Auspicious swirling cloud crest
    out["svg_20_仙鹤祥云抽象流线纹_AuspiciousSwirlCrest.svg"] = wrap_svg(
        '<path d="M52,316 C128,184 268,142 448,182 C368,218 296,246 254,316 C212,262 132,266 52,316 Z" '
        'fill="url(#gGold)" fill-opacity="0.22" stroke="url(#gGold)" stroke-width="6"/>'
        '<path d="M88,358 C186,280 318,268 456,288" stroke="#FFF0B8" stroke-width="5" stroke-linecap="round"/>'
        '<path d="M128,396 C220,342 328,332 424,352" stroke="#E6B856" stroke-width="3.5" stroke-linecap="round"/>',
        defs=gg,
    )
    return out


def build_cyber_svgs() -> dict[str, str]:
    out: dict[str, str] = {}
    cg = cyber_grad() + glow_filter()

    # 21 Cyber precision crosshair HUD
    out["svg_21_赛博精准十字瞄准镜_CyberCrosshairHUD.svg"] = wrap_svg(
        '<g filter="url(#glow)">'
        '<circle cx="256" cy="256" r="186" stroke="#00F0FF" stroke-width="4" stroke-dasharray="60 32"/>'
        '<circle cx="256" cy="256" r="126" stroke="#C84BFF" stroke-width="3"/>'
        '<path d="M256,36 L256,110 M256,402 L256,476 M36,256 L110,256 M402,256 L476,256" stroke="#00F0FF" stroke-width="5"/>'
        '<circle cx="256" cy="256" r="10" fill="#FFB838"/></g>',
        defs=cg,
    )

    # 22 Holo multi-ring radar
    ticks = []
    for k in range(24):
        a = k * math.pi / 12
        r1, r2 = 192, 214 if k % 3 == 0 else 204
        ticks.append(f'<line x1="{256+r1*math.cos(a):.1f}" y1="{256+r1*math.sin(a):.1f}" x2="{256+r2*math.cos(a):.1f}" y2="{256+r2*math.sin(a):.1f}" stroke="#00F0FF" stroke-width="3"/>')
    out["svg_22_全息多层旋转雷达环_HoloRadarRings.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="224" stroke="url(#gCyber)" stroke-width="4" stroke-dasharray="110 40"/>'
        '<circle cx="256" cy="256" r="168" stroke="#00F0FF" stroke-width="3" opacity="0.7"/>'
        '<circle cx="256" cy="256" r="96" stroke="#C84BFF" stroke-width="3" stroke-dasharray="24 16"/>'
        '<path d="M256,256 L256,88 A168,168 0 0,1 402,172 Z" fill="#00F0FF" fill-opacity="0.18"/>' + "".join(ticks),
        defs=cg,
    )

    # 23 Tech chamfered corner locks
    locks = []
    for sx, sy, dx, dy in [(36,36,1,1),(476,36,-1,1),(36,476,1,-1),(476,476,-1,-1)]:
        locks.append(f'<polyline points="{sx},{sy+dy*110} {sx},{sy+dy*24} {sx+dx*24},{sy} {sx+dx*110},{sy}" stroke="url(#gCyber)" stroke-width="7"/>'
                     f'<rect x="{min(sx,sx+dx*16)}" y="{min(sy,sy+dy*16)}" width="16" height="16" fill="#00F5FF"/>')
    out["svg_23_科技切角四角锁框_TechCornerLocks.svg"] = wrap_svg("".join(locks), defs=cg)

    # 24 Cyber hex honeycomb matrix
    hxs = []
    for row in range(3):
        for col in range(3):
            cx = 136 + col * 120 + (60 if row % 2 else 0) - 30
            cy = 148 + row * 106
            hxs.append(f'<polygon points="{poly_pts(cx, cy, 56, 6, math.pi/6)}" stroke="url(#gCyber)" stroke-width="4" fill="#00F0FF" fill-opacity="{0.08 + 0.06*((row+col)%3):.2f}"/>')
    out["svg_24_赛博六边形蜂巢矩阵_CyberHexMatrix.svg"] = wrap_svg("".join(hxs), defs=cg)

    # 25 Telemetry wave equalizer bars
    bars = []
    heights = [70, 140, 210, 120, 280, 190, 320, 240, 160, 290, 180, 110]
    for i, bh in enumerate(heights):
        x = 46 + i * 36
        bars.append(f'<rect x="{x}" y="{256-bh//2}" width="22" height="{bh}" rx="6" fill="url(#gCyber)" fill-opacity="0.88"/>')
    out["svg_25_数据脉冲波形条组_TelemetryWaveBars.svg"] = wrap_svg("".join(bars), defs=cg)

    # 26 Dual-arc target lock frame
    out["svg_26_双弧线目标追踪框_DualArcTargetLock.svg"] = wrap_svg(
        '<path d="M120,104 A200,200 0 0,0 120,408" stroke="#00F5FF" stroke-width="9" stroke-linecap="round"/>'
        '<path d="M392,104 A200,200 0 0,1 392,408" stroke="#C84BFF" stroke-width="9" stroke-linecap="round"/>'
        '<path d="M156,144 A154,154 0 0,0 156,368 M356,144 A154,154 0 0,1 356,368" stroke="#FFFFFF" stroke-width="3" opacity="0.7"/>'
        '<polygon points="62,256 90,242 90,270" fill="#FFB838"/><polygon points="450,256 422,242 422,270" fill="#FFB838"/>'
    )

    # 27 Sci-fi chamfered blank HUD panel
    out["svg_27_未来感切角空白面板_SciFiChamferPanel.svg"] = wrap_svg(
        '<polygon points="74,96 474,96 474,378 438,416 38,416 38,134" fill="#0B182E" fill-opacity="0.82" stroke="url(#gCyber)" stroke-width="5"/>'
        '<line x1="74" y1="138" x2="442" y2="138" stroke="#00F5FF" stroke-width="2" opacity="0.6"/>'
        '<rect x="76" y="112" width="76" height="12" rx="4" fill="#00F5FF"/>'
        '<circle cx="420" cy="118" r="6" fill="#C84BFF"/><circle cx="442" cy="118" r="6" fill="#00F5FF"/>',
        defs=cg,
    )

    # 28 Circuit trace corner ornament
    out["svg_28_电路板发光走线角饰_CircuitTraceCorner.svg"] = wrap_svg(
        '<path d="M40,460 L40,140 L140,40 L460,40 M40,340 L110,270 L110,160 L160,110 L320,110 M110,210 L210,210 L256,164" '
        'stroke="url(#gCyber)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="460" cy="40" r="11" fill="#00F5FF"/><circle cx="320" cy="110" r="10" fill="#C84BFF"/>'
        '<circle cx="256" cy="164" r="10" fill="#00F5FF"/><circle cx="40" cy="460" r="11" fill="#C84BFF"/>',
        defs=cg,
    )

    # 29 Holo semicircular telemetry gauge dial
    out["svg_29_全息刻度半圆仪表盘_HoloGaugeDial.svg"] = wrap_svg(
        '<path d="M68,340 A188,188 0 0,1 444,340" stroke="#1E3454" stroke-width="26" stroke-linecap="round"/>'
        '<path d="M68,340 A188,188 0 0,1 372,190" stroke="url(#gCyber)" stroke-width="26" stroke-linecap="round"/>'
        '<line x1="256" y1="340" x2="352" y2="214" stroke="#FFB838" stroke-width="8" stroke-linecap="round"/>'
        '<circle cx="256" cy="340" r="22" fill="#0E1A30" stroke="#00F5FF" stroke-width="6"/>',
        defs=cg,
    )

    # 30 Neon glitch RGB offset frame
    out["svg_30_霓虹故障RGB错位框_GlitchRGBFrame.svg"] = wrap_svg(
        '<rect x="44" y="48" width="416" height="416" stroke="#00F5FF" stroke-width="6"/>'
        '<rect x="56" y="40" width="416" height="416" stroke="#FF2A9D" stroke-width="6"/>'
        '<rect x="50" y="44" width="416" height="416" stroke="#FFFFFF" stroke-width="3"/>'
        '<rect x="20" y="136" width="96" height="10" fill="#00F5FF"/><rect x="396" y="346" width="102" height="10" fill="#FF2A9D"/>'
    )

    # 31 Tech scanline badge
    sl = ['<polygon points="96,156 416,156 456,256 416,356 96,356 56,256" fill="#0A182D" fill-opacity="0.82" stroke="url(#gCyber)" stroke-width="6"/>']
    for y in range(184, 340, 18):
        sl.append(f'<line x1="108" y1="{y}" x2="404" y2="{y}" stroke="#00F5FF" stroke-width="2" opacity="0.28"/>')
    out["svg_31_科技扫描线光栅徽章_ScanlineBadge.svg"] = wrap_svg("".join(sl), defs=cg)

    # 32 3D perspective synthwave grid patch
    grid = []
    for k in range(9):
        x_b = 24 + k * 58
        x_t = 160 + k * 24
        grid.append(f'<line x1="{x_t}" y1="168" x2="{x_b}" y2="444" stroke="#00F5FF" stroke-width="2.5"/>')
    for j in range(7):
        y = 168 + int((j / 6) ** 1.65 * 276)
        grid.append(f'<line x1="{160 - int(136*(y-168)/276)}" y1="{y}" x2="{352 + int(136*(y-168)/276)}" y2="{y}" stroke="#C84BFF" stroke-width="2.5"/>')
    out["svg_32_三维透视科技网格片_PerspectiveGridPatch.svg"] = wrap_svg("".join(grid))

    # 33 Laser energy charge ring
    out["svg_33_激光能量蓄力圆环_LaserChargeRing.svg"] = wrap_svg(
        '<g filter="url(#glow)">'
        '<circle cx="256" cy="256" r="190" stroke="#00F5FF" stroke-width="14" stroke-dasharray="140 24 46 24"/>'
        '<circle cx="256" cy="256" r="154" stroke="#FFFFFF" stroke-width="4" stroke-dasharray="80 50"/>'
        '<circle cx="256" cy="256" r="118" stroke="#C84BFF" stroke-width="10" stroke-dasharray="60 40"/></g>',
        defs=cg,
    )

    # 34 Orbital satellite track diagram
    out["svg_34_太空轨道卫星路径图_OrbitalTrackDiagram.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="82" fill="#0F2E58" fill-opacity="0.72" stroke="#00F5FF" stroke-width="5"/>'
        '<ellipse cx="256" cy="256" rx="224" ry="88" transform="rotate(-24 256 256)" stroke="url(#gCyber)" stroke-width="4" stroke-dasharray="14 8"/>'
        '<ellipse cx="256" cy="256" rx="212" ry="74" transform="rotate(32 256 256)" stroke="#00F5FF" stroke-width="3" opacity="0.7"/>'
        '<circle cx="438" cy="176" r="14" fill="#FFB838"/><circle cx="92" cy="186" r="10" fill="#00F5FF"/>',
        defs=cg,
    )

    # 35 Minimalist mechanical tech gear icon
    gear = ['<circle cx="256" cy="256" r="142" stroke="url(#gCyber)" stroke-width="22"/>',
            '<circle cx="256" cy="256" r="76" stroke="#00F5FF" stroke-width="6"/>']
    for k in range(12):
        deg = k * 30
        gear.append(f'<rect x="240" y="64" width="32" height="44" rx="6" fill="url(#gCyber)" transform="rotate({deg} 256 256)"/>')
    out["svg_35_极简机械齿轮科技标_MechGearTechIcon.svg"] = wrap_svg("".join(gear), defs=cg)

    # 36 Cyber dual-tone progress status strip
    segs = ['<rect x="28" y="216" width="456" height="80" rx="16" fill="#0B162C" fill-opacity="0.86" stroke="#00F5FF" stroke-width="4"/>']
    for i in range(10):
        col = "#00F5FF" if i < 6 else ("#C84BFF" if i < 8 else "#243A5E")
        segs.append(f'<rect x="{48+i*42}" y="234" width="32" height="44" rx="6" fill="{col}"/>')
    out["svg_36_赛博双色进度状态条_CyberProgressStrip.svg"] = wrap_svg("".join(segs))

    # 37 Signal wave broadcast icon
    out["svg_37_信号发射塔波纹图标_SignalWaveIcon.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="26" fill="#00F5FF"/>'
        '<path d="M188,188 A96,96 0 0,0 188,324 M324,188 A96,96 0 0,1 324,324" stroke="#00F5FF" stroke-width="12" stroke-linecap="round"/>'
        '<path d="M138,138 A166,166 0 0,0 138,374 M374,138 A166,166 0 0,1 374,374" stroke="#C84BFF" stroke-width="10" stroke-linecap="round"/>'
        '<path d="M90,90 A234,234 0 0,0 90,422 M422,90 A234,234 0 0,1 422,422" stroke="#00F5FF" stroke-width="7" stroke-linecap="round" opacity="0.65"/>'
    )

    # 38 Prism refractive triangle emblem
    out["svg_38_棱镜折射三角几何标_PrismTriangleEmblem.svg"] = wrap_svg(
        '<polygon points="256,64 446,412 66,412" fill="#0F203C" fill-opacity="0.45" stroke="url(#gCyber)" stroke-width="8"/>'
        '<polygon points="256,136 382,368 130,368" stroke="#FFFFFF" stroke-width="3" opacity="0.8"/>'
        '<line x1="24" y1="274" x2="188" y2="274" stroke="#FFFFFF" stroke-width="7"/>'
        '<line x1="324" y1="256" x2="488" y2="216" stroke="#FF4A6E" stroke-width="6"/>'
        '<line x1="330" y1="274" x2="488" y2="274" stroke="#FFD648" stroke-width="6"/>'
        '<line x1="324" y1="292" x2="488" y2="332" stroke="#00F5FF" stroke-width="6"/>',
        defs=cg,
    )

    # 39 Sci-fi camera focus bracket frame
    out["svg_39_科幻镜头取景对焦框_SciFiFocusFrame.svg"] = wrap_svg(
        '<path d="M56,168 L56,56 L168,56 M344,56 L456,56 L456,168 M56,344 L56,456 L168,456 M344,456 L456,456 L456,344" '
        'stroke="#00F5FF" stroke-width="8" stroke-linecap="square"/>'
        '<rect x="196" y="196" width="120" height="120" stroke="#FFB838" stroke-width="3" stroke-dasharray="18 12"/>'
        '<line x1="234" y1="256" x2="278" y2="256" stroke="#FFFFFF" stroke-width="3"/>'
        '<line x1="256" y1="234" x2="256" y2="278" stroke="#FFFFFF" stroke-width="3"/>'
    )

    # 40 Quantum core concentric halo
    out["svg_40_量子核心同心光环_QuantumCoreHalo.svg"] = wrap_svg(
        '<g filter="url(#glow)">'
        f'<polygon points="{poly_pts(256, 256, 78, 4, 0)}" fill="#00F5FF" fill-opacity="0.85"/>'
        '<ellipse cx="256" cy="256" rx="210" ry="74" stroke="#00F5FF" stroke-width="5"/>'
        '<ellipse cx="256" cy="256" rx="210" ry="74" transform="rotate(60 256 256)" stroke="#C84BFF" stroke-width="5"/>'
        '<ellipse cx="256" cy="256" rx="210" ry="74" transform="rotate(120 256 256)" stroke="#FFFFFF" stroke-width="4"/></g>',
        defs=cg,
    )
    return out


def main() -> None:
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    all_svgs = {}
    all_svgs.update(build_ancient_svgs())
    all_svgs.update(build_cyber_svgs())
    for fname, content in all_svgs.items():
        p = SVG_DIR / fname
        p.write_text(content, encoding="utf-8")
        ET.parse(p)
    print(f"[OK] Generated & XML-verified {len(all_svgs)} SVGs (svg_01..svg_40) in {SVG_DIR}")


if __name__ == "__main__":
    main()
