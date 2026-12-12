#!/usr/bin/env python3
"""Generate SVG Pack 2 Part 1 (svg_81..svg_115):
- Infographic axes / gauges / badges (15: svg_81..svg_95)
- Map pins / compasses / route icons (10: svg_96..svg_105)
- Camera viewfinder / HUD optical marks (10: svg_106..svg_115)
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


def build_part1() -> dict[str, str]:
    svgs: dict[str, str] = {}

    # 81: Axis Grid Frame
    grid_lines = "".join(
        f'<line x1="88" y1="{y}" x2="456" y2="{y}" stroke="#38BDF8" stroke-opacity="0.22" stroke-width="2" stroke-dasharray="6 8"/>'
        for y in range(112, 412, 60)
    ) + "".join(
        f'<line x1="{x}" y1="84" x2="{x}" y2="416" stroke="#38BDF8" stroke-opacity="0.18" stroke-width="2" stroke-dasharray="6 8"/>'
        for x in range(148, 456, 76)
    )
    ticks = "".join(f'<line x1="76" y1="{y}" x2="88" y2="{y}" stroke="#E2E8F0" stroke-width="3"/>' for y in range(112, 420, 60))
    ticks += "".join(f'<line x1="{x}" y1="416" x2="{x}" y2="428" stroke="#E2E8F0" stroke-width="3"/>' for x in range(148, 456, 76))
    svgs["svg_81_极简坐标轴网格线框_AxisGridFrame.svg"] = wrap_svg(
        f'{grid_lines}{ticks}<path d="M88,70 V416 H468" stroke="#F8FAFC" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        '<polygon points="88,52 78,76 98,76" fill="#38BDF8"/><polygon points="484,416 460,406 460,426" fill="#38BDF8"/>'
        '<circle cx="88" cy="416" r="7" fill="#F59E0B"/>'
    )

    # 82: Radar Pentagon Grid
    rings = []
    for scale in (1.0, 0.75, 0.5, 0.25):
        pts = " ".join(f"{polar(256, 256, 185 * scale, -90 + i * 72)[0]:.1f},{polar(256, 256, 185 * scale, -90 + i * 72)[1]:.1f}" for i in range(5))
        rings.append(f'<polygon points="{pts}" stroke="#38BDF8" stroke-opacity="{0.35 + scale * 0.45:.2f}" stroke-width="2.5"/>')
    spokes = "".join(
        f'<line x1="256" y1="256" x2="{polar(256,256,192,-90+i*72)[0]:.1f}" y2="{polar(256,256,192,-90+i*72)[1]:.1f}" stroke="#94A3B8" stroke-width="2"/>'
        f'<circle cx="{polar(256,256,192,-90+i*72)[0]:.1f}" cy="{polar(256,256,192,-90+i*72)[1]:.1f}" r="6" fill="#38BDF8"/>'
        for i in range(5)
    )
    data_vals = [0.88, 0.72, 0.92, 0.65, 0.80]
    dpts = " ".join(f"{polar(256,256,185*v,-90+i*72)[0]:.1f},{polar(256,256,185*v,-90+i*72)[1]:.1f}" for i, v in enumerate(data_vals))
    svgs["svg_82_五维雷达图极坐标网格_RadarPentagonGrid.svg"] = wrap_svg(
        "".join(rings) + spokes + f'<polygon points="{dpts}" fill="#38BDF8" fill-opacity="0.22" stroke="#F59E0B" stroke-width="4"/>'
        '<circle cx="256" cy="256" r="5" fill="#F8FAFC"/>'
    )

    # 83: Semi-circle Gauge Dial
    gauge_ticks = []
    for i in range(25):
        ang = 180 + i * 7.5
        r1 = 152 if i % 4 == 0 else 166
        x1, y1 = polar(256, 336, r1, ang)
        x2, y2 = polar(256, 336, 186, ang)
        col = "#F59E0B" if i >= 18 else "#38BDF8"
        gauge_ticks.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{4 if i%4==0 else 2}" stroke-linecap="round"/>')
    nx, ny = polar(256, 336, 138, 305)
    svgs["svg_83_半圆仪表盘刻度标尺_SemiGaugeDial.svg"] = wrap_svg(
        '<defs><linearGradient id="g83" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#38BDF8"/><stop offset="65%" stop-color="#22D3EE"/><stop offset="100%" stop-color="#F59E0B"/></linearGradient></defs>'
        '<path d="M62,336 A194,194 0 0 1 450,336" stroke="#1E293B" stroke-width="26" stroke-linecap="round"/>'
        '<path d="M62,336 A194,194 0 0 1 398,204" stroke="url(#g83)" stroke-width="18" stroke-linecap="round"/>'
        + "".join(gauge_ticks)
        + f'<line x1="256" y1="336" x2="{nx:.1f}" y2="{ny:.1f}" stroke="#F8FAFC" stroke-width="7" stroke-linecap="round"/>'
        '<circle cx="256" cy="336" r="18" fill="#0F172A" stroke="#F59E0B" stroke-width="5"/>'
        '<line x1="48" y1="376" x2="464" y2="376" stroke="#475569" stroke-width="3"/>'
    )

    # 84: Ring Progress Gauge
    svgs["svg_84_四分环占比环形表盘_RingProgressGauge.svg"] = wrap_svg(
        '<defs><linearGradient id="g84" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#A855F7"/></linearGradient></defs>'
        '<circle cx="256" cy="256" r="188" stroke="#1E293B" stroke-width="26"/>'
        '<circle cx="256" cy="256" r="188" stroke="url(#g84)" stroke-width="26" stroke-dasharray="885 1181" stroke-linecap="round" transform="rotate(-90 256 256)"/>'
        '<circle cx="256" cy="256" r="144" stroke="#38BDF8" stroke-opacity="0.35" stroke-width="3" stroke-dasharray="10 10"/>'
        '<circle cx="256" cy="256" r="118" stroke="#F59E0B" stroke-width="10" stroke-dasharray="480 742" stroke-linecap="round" transform="rotate(-90 256 256)"/>'
        '<circle cx="256" cy="256" r="80" stroke="#94A3B8" stroke-opacity="0.4" stroke-width="2"/>'
    )

    # 85: Trend Breakout Line
    svgs["svg_85_折线趋势上升箭头曲线_TrendBreakoutLine.svg"] = wrap_svg(
        '<defs><linearGradient id="g85" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#22D3EE" stop-opacity="0.4"/><stop offset="100%" stop-color="#22D3EE" stop-opacity="0"/></linearGradient></defs>'
        '<path d="M64,392 L148,334 L224,358 L314,228 L374,254 L444,116 L444,416 L64,416 Z" fill="url(#g85)"/>'
        '<path d="M64,392 L148,334 L224,358 L314,228 L374,254 L444,116" stroke="#22D3EE" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
        '<polygon points="454,96 420,118 446,136" fill="#F59E0B"/>'
        '<circle cx="148" cy="334" r="8" fill="#0F172A" stroke="#22D3EE" stroke-width="4"/>'
        '<circle cx="224" cy="358" r="8" fill="#0F172A" stroke="#22D3EE" stroke-width="4"/>'
        '<circle cx="314" cy="228" r="9" fill="#0F172A" stroke="#F59E0B" stroke-width="4"/>'
        '<line x1="52" y1="416" x2="462" y2="416" stroke="#E2E8F0" stroke-width="4" stroke-linecap="round"/>'
    )

    # 86: Bar Scale Ticks
    bars = [(94, 240, 176, "#38BDF8"), (166, 180, 236, "#22D3EE"), (238, 120, 296, "#818CF8"), (310, 155, 261, "#F59E0B"), (382, 82, 334, "#FB7185")]
    bar_svg = "".join(f'<rect x="{x}" y="{y}" width="46" height="{h}" rx="8" fill="{c}" fill-opacity="0.88" stroke="#F8FAFC" stroke-opacity="0.35" stroke-width="2"/>' for x, y, h, c in bars)
    svgs["svg_86_柱状对比刻度标尺组_BarScaleTicks.svg"] = wrap_svg(
        '<line x1="60" y1="416" x2="456" y2="416" stroke="#F8FAFC" stroke-width="5" stroke-linecap="round"/>'
        '<line x1="60" y1="316" x2="456" y2="316" stroke="#64748B" stroke-opacity="0.3" stroke-width="2" stroke-dasharray="8 8"/>'
        '<line x1="60" y1="216" x2="456" y2="216" stroke="#64748B" stroke-opacity="0.3" stroke-width="2" stroke-dasharray="8 8"/>'
        '<line x1="60" y1="116" x2="456" y2="116" stroke="#64748B" stroke-opacity="0.3" stroke-width="2" stroke-dasharray="8 8"/>'
        + bar_svg
    )

    # 87: Dual Compare VS Badge
    svgs["svg_87_双列对比VS数据徽章_DualCompareBadge.svg"] = wrap_svg(
        '<defs><linearGradient id="g87a" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#2563EB"/></linearGradient>'
        '<linearGradient id="g87b" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#F59E0B"/><stop offset="100%" stop-color="#EF4444"/></linearGradient></defs>'
        '<rect x="32" y="212" width="198" height="88" rx="14" fill="url(#g87a)" fill-opacity="0.24" stroke="#38BDF8" stroke-width="4"/>'
        '<rect x="282" y="212" width="198" height="88" rx="14" fill="url(#g87b)" fill-opacity="0.24" stroke="#F59E0B" stroke-width="4"/>'
        '<polygon points="256,158 318,256 256,354 194,256" fill="#0F172A" stroke="#F8FAFC" stroke-width="5"/>'
        '<polygon points="256,178 302,256 256,334 210,256" stroke="#F59E0B" stroke-width="2.5"/>'
        '<path d="M226,236 L242,276 L258,236 M288,242 C286,235 270,234 268,244 C266,254 290,256 288,268 C286,277 268,277 266,269" stroke="#F8FAFC" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # 88: Horizontal Timeline Track
    nodes = [86, 198, 314, 426]
    nsvg = "".join(
        f'<circle cx="{x}" cy="256" r="22" fill="#0F172A" stroke="{"#F59E0B" if i==2 else "#38BDF8"}" stroke-width="5"/>'
        f'<circle cx="{x}" cy="256" r="8" fill="{"#F59E0B" if i==2 else "#38BDF8"}"/>'
        f'<line x1="{x}" y1="{"234" if i%2==0 else "278"}" x2="{x}" y2="{"166" if i%2==0 else "346"}" stroke="#94A3B8" stroke-width="3" stroke-dasharray="5 5"/>'
        f'<rect x="{x-42}" y="{"118" if i%2==0 else "346"}" width="84" height="46" rx="10" stroke="#E2E8F0" stroke-width="3" fill="#0F172A" fill-opacity="0.6"/>'
        for i, x in enumerate(nodes)
    )
    svgs["svg_88_横向里程碑节点时间轴_HorizontalTimelineTrack.svg"] = wrap_svg(
        '<line x1="42" y1="256" x2="470" y2="256" stroke="#334155" stroke-width="8" stroke-linecap="round"/>'
        '<line x1="42" y1="256" x2="314" y2="256" stroke="#38BDF8" stroke-width="8" stroke-linecap="round"/>' + nsvg
    )

    # 89: Funnel Tier Diagram
    tiers = [
        ("72,96 440,96 400,168 112,168", "#38BDF8"),
        ("120,184 392,184 356,256 156,256", "#22D3EE"),
        ("164,272 348,272 316,344 196,344", "#818CF8"),
        ("204,360 308,360 288,424 224,424", "#F59E0B"),
    ]
    svgs["svg_89_阶梯增长漏斗层级框_FunnelTierDiagram.svg"] = wrap_svg(
        "".join(f'<polygon points="{pts}" fill="{c}" fill-opacity="0.24" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>' for pts, c in tiers)
    )

    # 90: Hex Metric Badge
    h_outer = " ".join(f"{polar(256,256,196,-90+i*60)[0]:.1f},{polar(256,256,196,-90+i*60)[1]:.1f}" for i in range(6))
    h_inner = " ".join(f"{polar(256,256,162,-90+i*60)[0]:.1f},{polar(256,256,162,-90+i*60)[1]:.1f}" for i in range(6))
    svgs["svg_90_六边形指标数据菱形章_HexMetricBadge.svg"] = wrap_svg(
        f'<polygon points="{h_outer}" fill="#0F172A" fill-opacity="0.72" stroke="#F59E0B" stroke-width="6" stroke-linejoin="round"/>'
        f'<polygon points="{h_inner}" stroke="#38BDF8" stroke-width="3" stroke-dasharray="14 8"/>'
        '<line x1="156" y1="256" x2="356" y2="256" stroke="#F59E0B" stroke-opacity="0.6" stroke-width="2.5"/>'
        '<polygon points="256,120 270,134 256,148 242,134" fill="#F59E0B"/>'
        '<polygon points="256,364 270,378 256,392 242,378" fill="#38BDF8"/>'
    )

    # 91: Five Star Rating Bar
    stars = []
    for idx in range(5):
        cx = 76 + idx * 90
        pts = []
        for k in range(10):
            r = 36 if k % 2 == 0 else 15
            x, y = polar(cx, 256, r, -90 + k * 36)
            pts.append(f"{x:.1f},{y:.1f}")
        fill = "#F59E0B" if idx < 4 else "none"
        stars.append(f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="#F59E0B" stroke-width="4" stroke-linejoin="round"/>')
    svgs["svg_91_星级评分五角星条组_FiveStarRatingBar.svg"] = wrap_svg(
        '<rect x="24" y="196" width="464" height="120" rx="24" fill="#0F172A" fill-opacity="0.65" stroke="#475569" stroke-width="3"/>' + "".join(stars)
    )

    # 92: Gold Percent Ring
    svgs["svg_92_流金质感百分比圆环标_GoldPercentRing.svg"] = wrap_svg(
        '<defs><linearGradient id="g92" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#FDE68A"/><stop offset="50%" stop-color="#D97706"/><stop offset="100%" stop-color="#FEF3C7"/></linearGradient></defs>'
        '<circle cx="256" cy="256" r="196" stroke="url(#g92)" stroke-width="5"/>'
        '<circle cx="256" cy="256" r="172" stroke="#1E293B" stroke-width="22"/>'
        '<circle cx="256" cy="256" r="172" stroke="url(#g92)" stroke-width="22" stroke-dasharray="810 1081" stroke-linecap="round" transform="rotate(-90 256 256)"/>'
        '<circle cx="256" cy="256" r="140" stroke="#FDE68A" stroke-opacity="0.45" stroke-width="2" stroke-dasharray="4 10"/>'
    )

    # 93: Signal Meter Bars
    sig = "".join(
        f'<rect x="{64+i*56}" y="{380-(i+1)*42}" width="38" height="{(i+1)*42}" rx="7" fill="{"#22D3EE" if i<5 else "#F59E0B"}" fill-opacity="{0.4+i*0.09:.2f}" stroke="#E2E8F0" stroke-opacity="0.4" stroke-width="2"/>'
        for i in range(7)
    )
    svgs["svg_93_信号强度阶梯频谱格_SignalMeterBars.svg"] = wrap_svg(
        sig + '<line x1="48" y1="404" x2="464" y2="404" stroke="#94A3B8" stroke-width="4" stroke-linecap="round"/>'
    )

    # 94: Node Constellation Graph
    pts94 = [(110, 140), (264, 96), (412, 168), (156, 334), (278, 256), (398, 358), (242, 412)]
    edges = [(0, 1), (1, 2), (0, 4), (1, 4), (2, 4), (2, 5), (3, 4), (4, 5), (3, 6), (5, 6), (4, 6)]
    esvg = "".join(f'<line x1="{pts94[a][0]}" y1="{pts94[a][1]}" x2="{pts94[b][0]}" y2="{pts94[b][1]}" stroke="#38BDF8" stroke-opacity="0.55" stroke-width="3"/>' for a, b in edges)
    nsvg = "".join(
        f'<circle cx="{x}" cy="{y}" r="{18 if i==4 else 12}" fill="#0F172A" stroke="{"#F59E0B" if i==4 else "#38BDF8"}" stroke-width="4"/>'
        f'<circle cx="{x}" cy="{y}" r="{6 if i==4 else 4}" fill="{"#F59E0B" if i==4 else "#E0F2FE"}"/>'
        for i, (x, y) in enumerate(pts94)
    )
    svgs["svg_94_节点拓扑网络连线图_NodeConstellationGraph.svg"] = wrap_svg(esvg + nsvg)

    # 95: Cyber Progress Meter
    segs = "".join(
        f'<polygon points="{64+i*32},224 {88+i*32},224 {78+i*32},288 {54+i*32},288" fill="{"#22D3EE" if i<9 else "#1E293B"}" stroke="#38BDF8" stroke-width="2"/>'
        for i in range(12)
    )
    svgs["svg_95_赛博刻度能量进度条_CyberProgressMeter.svg"] = wrap_svg(
        '<polygon points="44,206 476,206 462,306 30,306" fill="#090D16" stroke="#38BDF8" stroke-width="4"/>' + segs
    )

    # 96: Nautical Compass Rose
    cticks = "".join(
        f'<line x1="{polar(256,256,178 if i%9==0 else 190,i*10)[0]:.1f}" y1="{polar(256,256,178 if i%9==0 else 190,i*10)[1]:.1f}" '
        f'x2="{polar(256,256,204,i*10)[0]:.1f}" y2="{polar(256,256,204,i*10)[1]:.1f}" stroke="#CBD5E1" stroke-width="{3.5 if i%9==0 else 1.5}"/>'
        for i in range(36)
    )
    svgs["svg_96_精密航海八方指南针_NauticalCompassRose.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="204" stroke="#F59E0B" stroke-width="4"/>'
        '<circle cx="256" cy="256" r="168" stroke="#38BDF8" stroke-opacity="0.45" stroke-width="2"/>' + cticks +
        '<polygon points="256,82 282,230 256,256 230,230" fill="#EF4444" stroke="#F8FAFC" stroke-width="2"/>'
        '<polygon points="256,430 282,282 256,256 230,282" fill="#E2E8F0" stroke="#94A3B8" stroke-width="2"/>'
        '<polygon points="82,256 230,230 256,256 230,282" fill="#38BDF8" fill-opacity="0.7" stroke="#F8FAFC" stroke-width="2"/>'
        '<polygon points="430,256 282,230 256,256 282,282" fill="#38BDF8" fill-opacity="0.7" stroke="#F8FAFC" stroke-width="2"/>'
        '<circle cx="256" cy="256" r="14" fill="#0F172A" stroke="#F59E0B" stroke-width="4"/>'
    )

    # 97: Minimal Map Pin
    svgs["svg_97_极简定位坐标水滴针_MinimalMapPin.svg"] = wrap_svg(
        '<ellipse cx="256" cy="436" rx="84" ry="20" stroke="#38BDF8" stroke-opacity="0.5" stroke-width="3"/>'
        '<path d="M256,416 C256,416 382,286 382,190 C382,120 326,64 256,64 C186,64 130,120 130,190 C130,286 256,416 256,416 Z" fill="#0F172A" fill-opacity="0.7" stroke="#38BDF8" stroke-width="8" stroke-linejoin="round"/>'
        '<circle cx="256" cy="190" r="48" fill="#F59E0B" fill-opacity="0.25" stroke="#F59E0B" stroke-width="6"/>'
        '<circle cx="256" cy="190" r="14" fill="#F59E0B"/>'
    )

    # 98: Radar Beacon Pin
    svgs["svg_98_双环雷达脉冲定位点_RadarBeaconPin.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="196" stroke="#22D3EE" stroke-opacity="0.25" stroke-width="3" stroke-dasharray="16 12"/>'
        '<circle cx="256" cy="256" r="136" stroke="#22D3EE" stroke-opacity="0.5" stroke-width="4"/>'
        '<circle cx="256" cy="256" r="76" fill="#22D3EE" fill-opacity="0.16" stroke="#22D3EE" stroke-width="5"/>'
        '<circle cx="256" cy="256" r="24" fill="#F59E0B" stroke="#FFFFFF" stroke-width="4"/>'
        '<line x1="256" y1="36" x2="256" y2="96" stroke="#E2E8F0" stroke-width="3"/><line x1="256" y1="416" x2="256" y2="476" stroke="#E2E8F0" stroke-width="3"/>'
        '<line x1="36" y1="256" x2="96" y2="256" stroke="#E2E8F0" stroke-width="3"/><line x1="416" y1="256" x2="476" y2="256" stroke="#E2E8F0" stroke-width="3"/>'
    )

    # 99: Curved Route Arc
    svgs["svg_99_虚线贝塞尔航线轨迹_CurvedRouteArc.svg"] = wrap_svg(
        '<path d="M74,386 C140,148 336,112 438,176" stroke="#38BDF8" stroke-width="6" stroke-dasharray="16 12" stroke-linecap="round"/>'
        '<path d="M74,386 C188,320 318,290 438,176" stroke="#94A3B8" stroke-opacity="0.35" stroke-width="3" stroke-dasharray="6 8"/>'
        '<circle cx="74" cy="386" r="18" fill="#0F172A" stroke="#38BDF8" stroke-width="5"/><circle cx="74" cy="386" r="7" fill="#38BDF8"/>'
        '<circle cx="438" cy="176" r="22" fill="#0F172A" stroke="#F59E0B" stroke-width="5"/><circle cx="438" cy="176" r="8" fill="#F59E0B"/>'
        '<polygon points="274,158 242,148 250,174" fill="#F8FAFC"/>'
    )

    # 100: Vector Flight Chevron
    svgs["svg_100_极简几何飞行器航标_VectorFlightChevron.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="196" stroke="#38BDF8" stroke-opacity="0.3" stroke-width="3" stroke-dasharray="12 12"/>'
        '<polygon points="256,82 404,376 256,312 108,376" fill="#0F172A" fill-opacity="0.7" stroke="#38BDF8" stroke-width="7" stroke-linejoin="round"/>'
        '<polygon points="256,82 404,376 256,312" fill="#38BDF8" fill-opacity="0.22"/>'
        '<line x1="256" y1="82" x2="256" y2="312" stroke="#F59E0B" stroke-width="4"/>'
    )

    # 101: Globe Lat/Lon Wireframe
    ellipses = "".join(f'<ellipse cx="256" cy="256" rx="{rx}" ry="188" stroke="#38BDF8" stroke-opacity="0.55" stroke-width="2.5"/>' for rx in (52, 114, 162))
    lats = "".join(f'<ellipse cx="256" cy="{y}" rx="{rx}" ry="26" stroke="#38BDF8" stroke-opacity="0.45" stroke-width="2"/>' for y, rx in [(146, 152), (200, 179), (256, 188), (312, 179), (366, 152)])
    svgs["svg_101_地球经纬线网格球体_GlobeLatLonWireframe.svg"] = wrap_svg(
        f'<circle cx="256" cy="256" r="188" stroke="#F8FAFC" stroke-width="5"/>{ellipses}{lats}'
        '<line x1="256" y1="68" x2="256" y2="444" stroke="#F59E0B" stroke-opacity="0.65" stroke-width="2.5"/>'
        '<line x1="68" y1="256" x2="444" y2="256" stroke="#F59E0B" stroke-opacity="0.65" stroke-width="2.5"/>'
    )

    # 102: Topographic Contours
    contours = [
        "M72,268 C78,136 184,78 296,94 C394,108 446,192 432,294 C418,392 316,442 204,424 C112,410 66,356 72,268 Z",
        "M118,266 C124,174 202,126 288,138 C362,148 398,214 386,288 C374,358 298,392 214,378 C146,366 112,326 118,266 Z",
        "M164,264 C168,204 222,170 282,178 C332,186 354,230 344,282 C334,328 282,348 224,338 C180,330 160,302 164,264 Z",
        "M208,262 C212,230 242,212 276,218 C302,222 314,246 308,274 C302,298 274,308 242,302 C218,298 206,282 208,262 Z",
    ]
    svgs["svg_102_地形等高线抽象波纹_TopographicContours.svg"] = wrap_svg(
        "".join(f'<path d="{d}" stroke="{"#F59E0B" if i==3 else "#38BDF8"}" stroke-opacity="{0.42+i*0.18:.2f}" stroke-width="{2.5+i*0.6:.1f}"/>' for i, d in enumerate(contours))
        + '<circle cx="258" cy="260" r="6" fill="#F59E0B"/>'
    )

    # 103: Multi Waypoint Track
    wps = [(76, 372), (186, 220), (318, 304), (436, 134)]
    svgs["svg_103_多站点中转连接路线_MultiWaypointTrack.svg"] = wrap_svg(
        '<path d="M76,372 Q132,264 186,220 T318,304 T436,134" stroke="#38BDF8" stroke-width="6" stroke-dasharray="14 10" stroke-linecap="round"/>'
        + "".join(
            f'<circle cx="{x}" cy="{y}" r="{20 if i in (0,3) else 14}" fill="#0F172A" stroke="{"#F59E0B" if i==3 else "#38BDF8"}" stroke-width="5"/>'
            f'<circle cx="{x}" cy="{y}" r="6" fill="{"#F59E0B" if i==3 else "#F8FAFC"}"/>'
            for i, (x, y) in enumerate(wps)
        )
    )

    # 104: Geo Crosshair Ruler
    rticks = "".join(f'<line x1="{x}" y1="246" x2="{x}" y2="266" stroke="#38BDF8" stroke-width="2.5"/>' for x in range(76, 440, 30) if abs(x - 256) > 30)
    rticks += "".join(f'<line x1="246" y1="{y}" x2="266" y2="{y}" stroke="#38BDF8" stroke-width="2.5"/>' for y in range(76, 440, 30) if abs(y - 256) > 30)
    svgs["svg_104_十字经纬标靶坐标尺_GeoCrosshairRuler.svg"] = wrap_svg(
        '<line x1="48" y1="256" x2="464" y2="256" stroke="#E2E8F0" stroke-width="3"/>'
        '<line x1="256" y1="48" x2="256" y2="464" stroke="#E2E8F0" stroke-width="3"/>' + rticks +
        '<circle cx="256" cy="256" r="64" stroke="#F59E0B" stroke-width="4"/><circle cx="256" cy="256" r="10" fill="#F59E0B"/>'
    )

    # 105: Distance Scale Bar
    svgs["svg_105_里程距离双箭头标尺_DistanceScaleBar.svg"] = wrap_svg(
        '<line x1="66" y1="256" x2="446" y2="256" stroke="#F8FAFC" stroke-width="6" stroke-linecap="round"/>'
        '<polyline points="104,224 64,256 104,288" stroke="#38BDF8" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<polyline points="408,224 448,256 408,288" stroke="#38BDF8" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<line x1="160" y1="234" x2="160" y2="278" stroke="#F59E0B" stroke-width="4"/>'
        '<line x1="256" y1="224" x2="256" y2="288" stroke="#F59E0B" stroke-width="5"/>'
        '<line x1="352" y1="234" x2="352" y2="278" stroke="#F59E0B" stroke-width="4"/>'
        '<rect x="196" y="160" width="120" height="44" rx="10" fill="#0F172A" stroke="#38BDF8" stroke-width="3"/>'
    )

    # 106: Cinema Focus Reticle
    svgs["svg_106_电影摄影机对焦框标_CinemaFocusReticle.svg"] = wrap_svg(
        '<path d="M96,176 V96 H176 M336,96 H416 V176 M96,336 V416 H176 M336,416 H416 V336" stroke="#F8FAFC" stroke-width="7" stroke-linecap="square"/>'
        '<circle cx="256" cy="256" r="78" stroke="#38BDF8" stroke-width="3" stroke-dasharray="14 10"/>'
        '<line x1="216" y1="256" x2="244" y2="256" stroke="#F59E0B" stroke-width="4"/>'
        '<line x1="268" y1="256" x2="296" y2="256" stroke="#F59E0B" stroke-width="4"/>'
        '<line x1="256" y1="216" x2="256" y2="244" stroke="#F59E0B" stroke-width="4"/>'
        '<line x1="256" y1="268" x2="256" y2="296" stroke="#F59E0B" stroke-width="4"/>'
        '<circle cx="132" cy="132" r="10" fill="#EF4444"/>'
    )

    # 107: Drone Pitch Horizon HUD
    ladder = "".join(
        f'<line x1="168" y1="{y}" x2="212" y2="{y}" stroke="#22D3EE" stroke-width="3"/>'
        f'<line x1="300" y1="{y}" x2="344" y2="{y}" stroke="#22D3EE" stroke-width="3"/>'
        for y in (136, 196, 316, 376)
    )
    svgs["svg_107_无人机云台俯仰水平仪_DronePitchHorizonHUD.svg"] = wrap_svg(
        ladder + '<line x1="72" y1="256" x2="204" y2="256" stroke="#F8FAFC" stroke-width="5"/>'
        '<line x1="308" y1="256" x2="440" y2="256" stroke="#F8FAFC" stroke-width="5"/>'
        '<polyline points="222,256 244,256 256,274 268,256 290,256" stroke="#F59E0B" stroke-width="5" stroke-linejoin="round"/>'
        '<path d="M116,104 A192,192 0 0 1 396,104" stroke="#38BDF8" stroke-opacity="0.55" stroke-width="3"/>'
        '<polygon points="256,74 246,92 266,92" fill="#F59E0B"/>'
    )

    # 108: Optical Aperture Iris
    blades = []
    for i in range(6):
        x1, y1 = polar(256, 256, 72, i * 60)
        x2, y2 = polar(256, 256, 192, i * 60 + 55)
        blades.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#E2E8F0" stroke-width="5" stroke-linecap="round"/>')
    h6 = " ".join(f"{polar(256,256,72,i*60)[0]:.1f},{polar(256,256,72,i*60)[1]:.1f}" for i in range(6))
    svgs["svg_108_光学镜头光圈叶片环_OpticalApertureIris.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="196" stroke="#38BDF8" stroke-width="7"/>'
        '<circle cx="256" cy="256" r="172" stroke="#94A3B8" stroke-opacity="0.45" stroke-width="2"/>'
        + "".join(blades) + f'<polygon points="{h6}" fill="#0F172A" stroke="#F59E0B" stroke-width="4"/>'
    )

    # 109: Exposure Scale Meter
    eticks = "".join(
        f'<line x1="{56+i*25}" y1="{226 if i%4==0 else 244}" x2="{56+i*25}" y2="286" stroke="{"#F59E0B" if i==8 else "#E2E8F0"}" stroke-width="{5 if i%4==0 else 2.5}"/>'
        for i in range(17)
    )
    svgs["svg_109_专业曝光直方标尺槽_ExposureScaleMeter.svg"] = wrap_svg(
        '<rect x="36" y="196" width="440" height="120" rx="16" fill="#0F172A" fill-opacity="0.65" stroke="#475569" stroke-width="3"/>'
        + eticks + '<polygon points="256,204 244,222 268,222" fill="#F59E0B"/>'
    )

    # 110: Split Prism Focus Ring
    svgs["svg_110_中心微棱裂像对焦环_SplitPrismFocusRing.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="186" stroke="#38BDF8" stroke-opacity="0.5" stroke-width="4" stroke-dasharray="18 10"/>'
        '<circle cx="256" cy="256" r="126" stroke="#E2E8F0" stroke-width="5"/>'
        '<circle cx="256" cy="256" r="64" stroke="#F59E0B" stroke-width="4"/>'
        '<line x1="192" y1="256" x2="320" y2="256" stroke="#F8FAFC" stroke-width="3"/>'
        '<line x1="64" y1="256" x2="130" y2="256" stroke="#94A3B8" stroke-width="3"/>'
        '<line x1="382" y1="256" x2="448" y2="256" stroke="#94A3B8" stroke-width="3"/>'
    )

    # 111: Binocular Optical Mask
    svgs["svg_111_夜视望远镜双圆遮罩_BinocularOpticalMask.svg"] = wrap_svg(
        '<circle cx="176" cy="256" r="144" fill="#052E16" fill-opacity="0.22" stroke="#22C55E" stroke-width="6"/>'
        '<circle cx="336" cy="256" r="144" fill="#052E16" fill-opacity="0.22" stroke="#22C55E" stroke-width="6"/>'
        '<line x1="64" y1="256" x2="448" y2="256" stroke="#4ADE80" stroke-opacity="0.5" stroke-width="2" stroke-dasharray="8 8"/>'
        '<line x1="256" y1="146" x2="256" y2="366" stroke="#4ADE80" stroke-opacity="0.5" stroke-width="2" stroke-dasharray="8 8"/>'
    )

    # 112: Broadcast Color Bars
    cols = ["#E2E8F0", "#FACC15", "#22D3EE", "#22C55E", "#D946EF", "#EF4444", "#2563EB"]
    bars112 = "".join(f'<rect x="{36+i*62.8:.1f}" y="76" width="63" height="270" fill="{c}"/>' for i, c in enumerate(cols))
    svgs["svg_112_广播级彩条校准色块_BroadcastColorBars.svg"] = wrap_svg(
        bars112 + '<rect x="36" y="346" width="147" height="86" fill="#0F172A"/><rect x="183" y="346" width="147" height="86" fill="#F8FAFC"/>'
        '<rect x="330" y="346" width="146" height="86" fill="#334155"/><rect x="36" y="76" width="440" height="356" stroke="#F8FAFC" stroke-width="4"/>'
    )

    # 113: CCTV Corner HUD
    scans = "".join(f'<line x1="56" y1="{y}" x2="456" y2="{y}" stroke="#22C55E" stroke-opacity="0.14" stroke-width="2"/>' for y in range(72, 444, 24))
    svgs["svg_113_安防监控扫描线四角标_CCTVCornerHUD.svg"] = wrap_svg(
        scans + '<path d="M52,132 V52 H132 M380,52 H460 V132 M52,380 V460 H132 M380,460 H460 V380" stroke="#4ADE80" stroke-width="7"/>'
        '<circle cx="96" cy="96" r="14" fill="#EF4444"/><rect x="124" y="84" width="76" height="24" rx="4" fill="#4ADE80" fill-opacity="0.3" stroke="#4ADE80" stroke-width="2"/>'
        '<rect x="344" y="408" width="84" height="22" rx="4" stroke="#4ADE80" stroke-width="2"/>'
    )

    # 114: Anamorphic Frame Guides
    svgs["svg_114_电影变形宽银幕参考线_AnamorphicFrameGuides.svg"] = wrap_svg(
        '<rect x="36" y="36" width="440" height="440" stroke="#475569" stroke-width="2.5" stroke-dasharray="10 8"/>'
        '<rect x="36" y="132" width="440" height="248" stroke="#38BDF8" stroke-width="4"/>'
        '<rect x="36" y="162" width="440" height="188" stroke="#F59E0B" stroke-width="4"/>'
        '<line x1="256" y1="148" x2="256" y2="364" stroke="#F8FAFC" stroke-opacity="0.45" stroke-width="2"/>'
        '<line x1="236" y1="256" x2="276" y2="256" stroke="#F8FAFC" stroke-width="3"/>'
    )

    # 115: Stereo Level Scale HUD
    ch = []
    for x in (176, 286):
        for i in range(14):
            y = 412 - i * 24
            col = "#EF4444" if i >= 12 else ("#F59E0B" if i >= 9 else "#22C55E")
            op = "0.92" if (x == 176 and i < 11) or (x == 286 and i < 12) else "0.22"
            ch.append(f'<rect x="{x}" y="{y}" width="50" height="16" rx="3" fill="{col}" fill-opacity="{op}"/>')
    svgs["svg_115_声道双轨峰值电平标_StereoLevelScaleHUD.svg"] = wrap_svg(
        '<rect x="148" y="64" width="216" height="384" rx="18" fill="#0F172A" fill-opacity="0.7" stroke="#475569" stroke-width="3"/>'
        + "".join(ch) + '<line x1="256" y1="88" x2="256" y2="428" stroke="#64748B" stroke-width="2" stroke-dasharray="4 8"/>'
    )

    return svgs


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    svgs = build_part1()
    assert len(svgs) == 35, f"Expected 35 SVGs, got {len(svgs)}"
    for name, content in svgs.items():
        path = OUT_DIR / name
        path.write_text(content, encoding="utf-8")
        ET.parse(path)
    print(f"OK: generated and XML-verified {len(svgs)} SVGs (svg_81..svg_115)")


if __name__ == "__main__":
    main()
