#!/usr/bin/env python3
"""Generate SVG Pack 3 Part A (svg_141..svg_170):
- Audio / podcast wave icons (10: svg_141..svg_150)
- Cinema / film / camera badges (10: svg_151..svg_160)
- Weather & four-seasons natural emblems (10: svg_161..svg_170)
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


def build_part_a() -> dict[str, str]:
    svgs: dict[str, str] = {}

    # --- 141..150: Audio & Podcast Wave Icons ---
    # 141: Studio Condenser Mic Emblem
    grilles = "".join(f'<line x1="216" y1="{y}" x2="296" y2="{y}" stroke="#38BDF8" stroke-width="5" stroke-linecap="round"/>' for y in range(126, 226, 18))
    svgs["svg_141_专业电容麦克风播客标_StudioCondenserMic.svg"] = wrap_svg(
        '<defs><linearGradient id="g141" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#818CF8"/></linearGradient></defs>'
        '<rect x="196" y="88" width="120" height="184" rx="60" stroke="url(#g141)" stroke-width="12"/>'
        f"{grilles}"
        '<path d="M148,224 C148,296 196,336 256,336 C316,336 364,296 364,224" stroke="#E2E8F0" stroke-width="12" stroke-linecap="round"/>'
        '<line x1="256" y1="336" x2="256" y2="416" stroke="#E2E8F0" stroke-width="12" stroke-linecap="round"/>'
        '<line x1="184" y1="416" x2="328" y2="416" stroke="url(#g141)" stroke-width="12" stroke-linecap="round"/>'
    )

    # 142: Monitor Headphones Emblem
    svgs["svg_142_监听耳机播客图标_StudioHeadphonesIcon.svg"] = wrap_svg(
        '<path d="M108,278 V244 C108,162 174,98 256,98 C338,98 404,162 404,244 V278" stroke="#E2E8F0" stroke-width="14" stroke-linecap="round"/>'
        '<rect x="78" y="254" width="66" height="134" rx="28" fill="#0F172A" stroke="#38BDF8" stroke-width="10"/>'
        '<rect x="368" y="254" width="66" height="134" rx="28" fill="#0F172A" stroke="#38BDF8" stroke-width="10"/>'
        '<path d="M196,296 Q226,256 256,296 T316,296" stroke="#F59E0B" stroke-width="8" stroke-linecap="round"/>'
    )

    # 143: Symmetric Audio Waveform Bars
    heights = [46, 98, 162, 118, 224, 286, 198, 256, 174, 128, 86, 52]
    bars = "".join(
        f'<rect x="{74 + i*31}" y="{256 - h//2}" width="16" height="{h}" rx="8" fill="{"#38BDF8" if i%2==0 else "#A855F7"}"/>'
        for i, h in enumerate(heights)
    )
    svgs["svg_143_对称音频律动波形柱_SymmetricAudioWave.svg"] = wrap_svg(bars)

    # 144: Broadcast Radio Signal Tower
    arcs = "".join(
        f'<path d="M{256-r},{210-r//2} A{r},{r} 0 0 1 {256-r},{210+r//2}" stroke="#38BDF8" stroke-width="8" stroke-linecap="round" stroke-opacity="{1.0 - idx*0.22:.2f}"/>'
        f'<path d="M{256+r},{210-r//2} A{r},{r} 0 0 0 {256+r},{210+r//2}" stroke="#38BDF8" stroke-width="8" stroke-linecap="round" stroke-opacity="{1.0 - idx*0.22:.2f}"/>'
        for idx, r in enumerate([64, 108, 152])
    )
    svgs["svg_144_电台信号发射塔波纹_BroadcastTowerWaves.svg"] = wrap_svg(
        f"{arcs}<circle cx='256' cy='210' r='22' fill='#F59E0B'/>"
        '<path d="M256,232 L182,424 M256,232 L330,424 M206,364 H306 M224,316 H288" stroke="#E2E8F0" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # 145: Retro Audio Cassette Tape
    svgs["svg_145_复古磁带音频徽标_RetroCassetteIcon.svg"] = wrap_svg(
        '<rect x="64" y="132" width="384" height="248" rx="22" stroke="#E2E8F0" stroke-width="11"/>'
        '<rect x="104" y="168" width="304" height="114" rx="12" stroke="#38BDF8" stroke-width="6"/>'
        '<circle cx="182" cy="225" r="32" stroke="#F59E0B" stroke-width="8"/><circle cx="182" cy="225" r="10" fill="#F59E0B"/>'
        '<circle cx="330" cy="225" r="32" stroke="#F59E0B" stroke-width="8"/><circle cx="330" cy="225" r="10" fill="#F59E0B"/>'
        '<line x1="214" y1="225" x2="298" y2="225" stroke="#94A3B8" stroke-width="5" stroke-dasharray="10 8"/>'
        '<path d="M132,380 L156,326 H356 L380,380" stroke="#E2E8F0" stroke-width="8" stroke-linejoin="round"/>'
    )

    # 146: Vinyl Record Disc Emblem
    grooves = "".join(f'<circle cx="256" cy="256" r="{r}" stroke="#38BDF8" stroke-opacity="0.35" stroke-width="3"/>' for r in (106, 134, 162, 186))
    svgs["svg_146_黑胶唱片纹路圆标_VinylRecordEmblem.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="204" stroke="#E2E8F0" stroke-width="11"/>'
        f"{grooves}"
        '<circle cx="256" cy="256" r="68" fill="#F59E0B" fill-opacity="0.22" stroke="#F59E0B" stroke-width="8"/>'
        '<circle cx="256" cy="256" r="16" fill="#F8FAFC"/>'
    )

    # 147: Circular Radial Soundwave Ring
    spokes = []
    for i in range(48):
        ang = i * 7.5
        amp = 24 + 46 * abs(math.sin(math.radians(ang * 3.0))) + 18 * abs(math.cos(math.radians(ang * 5.0)))
        x1, y1 = polar(256, 256, 114, ang)
        x2, y2 = polar(256, 256, 114 + amp, ang)
        col = "#38BDF8" if i % 2 == 0 else "#F43F5E"
        spokes.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="6" stroke-linecap="round"/>')
    svgs["svg_147_环形放射声波频谱标_CircularRadialWave.svg"] = wrap_svg(
        "".join(spokes) + '<circle cx="256" cy="256" r="92" stroke="#E2E8F0" stroke-width="6"/>'
    )

    # 148: Audio Mixer Fader Console
    faders = "".join(
        f'<line x1="{x}" y1="104" x2="{x}" y2="408" stroke="#475569" stroke-width="10" stroke-linecap="round"/>'
        f'<line x1="{x}" y1="{pos}" x2="{x}" y2="408" stroke="#38BDF8" stroke-width="10" stroke-linecap="round"/>'
        f'<rect x="{x-24}" y="{pos-16}" width="48" height="32" rx="8" fill="#F59E0B" stroke="#F8FAFC" stroke-width="4"/>'
        for x, pos in [(136, 200), (216, 290), (296, 160), (376, 250)]
    )
    svgs["svg_148_调音台推子混音图标_AudioMixerFaders.svg"] = wrap_svg(
        '<rect x="64" y="64" width="384" height="384" rx="28" stroke="#E2E8F0" stroke-width="8"/>' + faders
    )

    # 149: Podcast On-Air Badge
    svgs["svg_149_播客直播ON_AIR徽章_PodcastOnAirBadge.svg"] = wrap_svg(
        '<rect x="56" y="162" width="400" height="188" rx="94" stroke="#F43F5E" stroke-width="11"/>'
        '<circle cx="136" cy="256" r="24" fill="#F43F5E"/>'
        '<circle cx="136" cy="256" r="40" stroke="#F43F5E" stroke-opacity="0.45" stroke-width="5"/>'
        '<text x="292" y="274" text-anchor="middle" fill="#F8FAFC" font-family="sans-serif" font-size="62" font-weight="800" letter-spacing="6">ON AIR</text>'
    )

    # 150: Analog Decibel VU Meter
    vu_ticks = "".join(
        f'<line x1="{polar(256,348,162,a)[0]:.1f}" y1="{polar(256,348,162,a)[1]:.1f}" x2="{polar(256,348,186,a)[0]:.1f}" y2="{polar(256,348,186,a)[1]:.1f}" stroke="{"#F43F5E" if a>-52 else "#38BDF8"}" stroke-width="6" stroke-linecap="round"/>'
        for a in range(-150, -29, 12)
    )
    nx, ny = polar(256, 348, 152, -66)
    svgs["svg_150_模拟指针分贝表VU标_AnalogVUMeterIcon.svg"] = wrap_svg(
        '<rect x="56" y="116" width="400" height="280" rx="26" stroke="#E2E8F0" stroke-width="10"/>'
        '<path d="M114,296 A164,164 0 0 1 398,296" stroke="#94A3B8" stroke-width="6"/>'
        f'{vu_ticks}<line x1="256" y1="348" x2="{nx:.1f}" y2="{ny:.1f}" stroke="#F59E0B" stroke-width="9" stroke-linecap="round"/>'
        '<circle cx="256" cy="348" r="18" fill="#F8FAFC"/>'
    )

    # --- 151..160: Cinema / Film / Camera Badges ---
    # 151: Cinema Clapperboard Slate
    stripes = "".join(f'<polygon points="{x},118 {x+36},118 {x+14},174 {x-22},174" fill="#F59E0B"/>' for x in range(118, 390, 74))
    svgs["svg_151_电影场记板打板标_CinemaClapperSlate.svg"] = wrap_svg(
        '<rect x="76" y="174" width="360" height="236" rx="18" stroke="#E2E8F0" stroke-width="11"/>'
        '<rect x="76" y="114" width="360" height="60" rx="10" stroke="#E2E8F0" stroke-width="10"/>'
        f"{stripes}"
        '<line x1="112" y1="256" x2="400" y2="256" stroke="#38BDF8" stroke-width="6"/>'
        '<line x1="112" y1="316" x2="292" y2="316" stroke="#94A3B8" stroke-width="6"/>'
    )

    # 152: 35mm Film Reel
    holes = "".join(f'<circle cx="{polar(256,256,104,a)[0]:.1f}" cy="{polar(256,256,104,a)[1]:.1f}" r="36" stroke="#F59E0B" stroke-width="8"/>' for a in range(0, 360, 72))
    svgs["svg_152_35mm电影胶片卷盘标_CinemaFilmReel.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="192" stroke="#E2E8F0" stroke-width="12"/>'
        f'{holes}<circle cx="256" cy="256" r="32" fill="#38BDF8"/>'
        '<path d="M256,448 H448" stroke="#38BDF8" stroke-width="10" stroke-linecap="round"/>'
    )

    # 153: Anamorphic Cinema Lens Barrel
    svgs["svg_153_变形宽银幕光学镜头标_AnamorphicLensBadge.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="194" stroke="#E2E8F0" stroke-width="11"/>'
        '<circle cx="256" cy="256" r="152" stroke="#38BDF8" stroke-width="6" stroke-dasharray="18 10"/>'
        '<ellipse cx="256" cy="256" rx="116" ry="72" stroke="#38BDF8" stroke-width="10"/>'
        '<line x1="76" y1="256" x2="436" y2="256" stroke="#38BDF8" stroke-opacity="0.7" stroke-width="4"/>'
        '<circle cx="256" cy="256" r="24" fill="#F59E0B"/>'
    )

    # 154: Vintage Cinema Projector Icon
    svgs["svg_154_复古胶片放映机图标_VintageProjectorIcon.svg"] = wrap_svg(
        '<circle cx="176" cy="166" r="64" stroke="#F59E0B" stroke-width="10"/><circle cx="176" cy="166" r="16" fill="#F59E0B"/>'
        '<circle cx="316" cy="176" r="54" stroke="#38BDF8" stroke-width="10"/><circle cx="316" cy="176" r="14" fill="#38BDF8"/>'
        '<rect x="108" y="236" width="240" height="148" rx="20" stroke="#E2E8F0" stroke-width="11"/>'
        '<polygon points="348,274 440,236 440,384 348,346" stroke="#38BDF8" stroke-width="10" stroke-linejoin="round"/>'
    )

    # 155: Negative Filmstrip Frame
    perfs = "".join(
        f'<rect x="{x}" y="148" width="22" height="18" rx="4" fill="#F59E0B"/><rect x="{x}" y="346" width="22" height="18" rx="4" fill="#F59E0B"/>'
        for x in range(88, 420, 44)
    )
    svgs["svg_155_胶片齿孔画幅框标_FilmstripFrameBadge.svg"] = wrap_svg(
        '<rect x="64" y="128" width="384" height="256" rx="16" stroke="#E2E8F0" stroke-width="10"/>'
        f"{perfs}"
        '<rect x="112" y="186" width="288" height="140" rx="8" stroke="#38BDF8" stroke-width="7"/>'
    )

    # 156: 4K UHD Gold Master Seal
    svgs["svg_156_4K超清鎏金画质徽章_4KUHDMasterSeal.svg"] = wrap_svg(
        '<defs><linearGradient id="g156" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#FDE68A"/><stop offset="50%" stop-color="#F59E0B"/><stop offset="100%" stop-color="#B45309"/></linearGradient></defs>'
        '<rect x="64" y="132" width="384" height="248" rx="34" stroke="url(#g156)" stroke-width="12"/>'
        '<text x="256" y="274" text-anchor="middle" fill="url(#g156)" font-family="sans-serif" font-size="124" font-weight="900">4K</text>'
        '<text x="256" y="340" text-anchor="middle" fill="#E2E8F0" font-family="monospace" font-size="34" font-weight="700" letter-spacing="10">UHD MASTER</text>'
    )

    # 157: 60FPS Smooth Motion Badge
    svgs["svg_157_60FPS高帧率丝滑徽标_60FPSMotionBadge.svg"] = wrap_svg(
        '<polygon points="256,56 436,158 436,354 256,456 76,354 76,158" stroke="#38BDF8" stroke-width="11"/>'
        '<text x="256" y="268" text-anchor="middle" fill="#F8FAFC" font-family="sans-serif" font-size="112" font-weight="900">60</text>'
        '<text x="256" y="338" text-anchor="middle" fill="#38BDF8" font-family="monospace" font-size="40" font-weight="800" letter-spacing="8">FPS</text>'
    )

    # 158: Cinema IMAX Curved Screen Arc
    svgs["svg_158_巨幕影院弧形银幕标_CinemaCurvedScreen.svg"] = wrap_svg(
        '<path d="M68,144 Q256,192 444,144 V348 Q256,304 68,348 Z" stroke="#38BDF8" stroke-width="11" stroke-linejoin="round"/>'
        '<path d="M108,396 Q256,360 404,396" stroke="#F59E0B" stroke-width="9" stroke-linecap="round"/>'
        '<polygon points="230,210 302,248 230,286" fill="#F8FAFC"/>'
    )

    # 159: Optical Tripod Gimbal Crest
    svgs["svg_159_摄影机三脚架稳定器标_CameraTripodCrest.svg"] = wrap_svg(
        '<rect x="132" y="108" width="212" height="128" rx="18" stroke="#E2E8F0" stroke-width="11"/>'
        '<polygon points="344,144 416,118 416,226 344,200" stroke="#38BDF8" stroke-width="10" stroke-linejoin="round"/>'
        '<circle cx="238" cy="172" r="34" stroke="#F59E0B" stroke-width="8"/>'
        '<path d="M238,236 V422 M238,256 L132,422 M238,256 L344,422" stroke="#E2E8F0" stroke-width="11" stroke-linecap="round"/>'
    )

    # 160: REC Timecode Indicator Pill
    svgs["svg_160_REC录制时间码徽章_RecTimecodeBadge.svg"] = wrap_svg(
        '<rect x="48" y="170" width="416" height="172" rx="86" stroke="#E2E8F0" stroke-width="10"/>'
        '<circle cx="128" cy="256" r="28" fill="#EF4444"/>'
        '<text x="292" y="276" text-anchor="middle" fill="#F8FAFC" font-family="monospace" font-size="68" font-weight="800" letter-spacing="4">REC 00:01</text>'
    )

    # --- 161..170: Weather & Four-Seasons Natural Emblems ---
    # 161: Geometric Radiant Sun
    rays = "".join(
        f'<line x1="{polar(256,256,126,a)[0]:.1f}" y1="{polar(256,256,126,a)[1]:.1f}" x2="{polar(256,256,192 if i%2==0 else 166,a)[0]:.1f}" y2="{polar(256,256,192 if i%2==0 else 166,a)[1]:.1f}" stroke="#F59E0B" stroke-width="{11 if i%2==0 else 7}" stroke-linecap="round"/>'
        for i, a in enumerate(range(0, 360, 22))
    )
    svgs["svg_161_几何耀眼太阳光辉标_RadiantSunEmblem.svg"] = wrap_svg(
        f'{rays}<circle cx="256" cy="256" r="88" fill="#F59E0B" fill-opacity="0.22" stroke="#FDE047" stroke-width="11"/>'
    )

    # 162: Crescent Moon & Stars Crest
    svgs["svg_162_新月星辰夜空徽章_CrescentMoonStars.svg"] = wrap_svg(
        '<path d="M312,102 A154,154 0 1 0 398,354 A122,122 0 1 1 312,102 Z" fill="#FDE68A" fill-opacity="0.24" stroke="#FDE68A" stroke-width="11" stroke-linejoin="round"/>'
        '<path d="M342,146 L352,174 L380,184 L352,194 L342,222 L332,194 L304,184 L332,174 Z" fill="#38BDF8"/>'
        '<circle cx="388" cy="248" r="10" fill="#FDE68A"/><circle cx="304" cy="116" r="8" fill="#38BDF8"/>'
    )

    # 163: Thundercloud & Lightning Bolt
    svgs["svg_163_雷云闪电风暴图标_ThundercloudBolt.svg"] = wrap_svg(
        '<path d="M138,296 H376 C418,296 446,266 446,230 C446,194 418,166 382,164 C368,112 318,78 262,78 C202,78 152,118 142,174 C102,180 72,212 72,248 C72,276 98,296 138,296 Z" stroke="#E2E8F0" stroke-width="11" stroke-linejoin="round"/>'
        '<polygon points="274,274 214,364 262,364 236,448 322,340 272,340" fill="#FACC15" stroke="#FEF08A" stroke-width="5" stroke-linejoin="round"/>'
    )

    # 164: Rain Cloud & Droplets
    drops = "".join(f'<path d="M{x},322 Q{x-16},364 {x},386 Q{x+16},364 {x},322 Z" fill="#38BDF8"/>' for x in (176, 256, 336))
    svgs["svg_164_雨云雨滴自然气候标_RainCloudDrops.svg"] = wrap_svg(
        '<path d="M138,284 H376 C418,284 446,254 446,218 C446,182 418,154 382,152 C368,100 318,68 262,68 C202,68 152,108 142,164 C102,170 72,200 72,236 C72,264 98,284 138,284 Z" stroke="#E2E8F0" stroke-width="11"/>'
        f"{drops}"
    )

    # 165: Six-Point Crystal Snowflake
    branches = []
    for a in range(0, 360, 60):
        x2, y2 = polar(256, 256, 186, a)
        branches.append(f'<line x1="256" y1="256" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#7DD3FC" stroke-width="10" stroke-linecap="round"/>')
        for r in (96, 144):
            mx, my = polar(256, 256, r, a)
            lx, ly = polar(mx, my, 36, a - 45)
            rx, ry = polar(mx, my, 36, a + 45)
            branches.append(f'<path d="M{lx:.1f},{ly:.1f} L{mx:.1f},{my:.1f} L{rx:.1f},{ry:.1f}" stroke="#E0F2FE" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
    svgs["svg_165_六角晶体雪花冬季标_CrystalSnowflake.svg"] = wrap_svg(
        "".join(branches) + '<circle cx="256" cy="256" r="22" fill="#0F172A" stroke="#38BDF8" stroke-width="8"/>'
    )

    # 166: Swirling Wind Gust Ribbons
    svgs["svg_166_流风清风卷云纹标_WindGustRibbons.svg"] = wrap_svg(
        '<path d="M76,188 H326 C366,188 386,158 378,128 C370,102 338,94 316,112" stroke="#38BDF8" stroke-width="12" stroke-linecap="round"/>'
        '<path d="M64,256 H386 C428,256 448,224 440,194 C432,168 398,162 378,180" stroke="#E2E8F0" stroke-width="12" stroke-linecap="round"/>'
        '<path d="M112,324 H316 C354,324 374,354 366,382 C358,408 326,414 306,396" stroke="#7DD3FC" stroke-width="12" stroke-linecap="round"/>'
    )

    # 167: Spring Blossom Five-Petal Crest
    petals = "".join(
        f'<path d="M256,256 C{polar(256,256,110,a-26)[0]:.1f},{polar(256,256,110,a-26)[1]:.1f} {polar(256,256,174,a-12)[0]:.1f},{polar(256,256,174,a-12)[1]:.1f} {polar(256,256,158,a)[0]:.1f},{polar(256,256,158,a)[1]:.1f} {polar(256,256,174,a+12)[0]:.1f},{polar(256,256,174,a+12)[1]:.1f} {polar(256,256,110,a+26)[0]:.1f},{polar(256,256,110,a+26)[1]:.1f} 256,256 Z" fill="#FB7185" fill-opacity="0.22" stroke="#FB7185" stroke-width="8"/>'
        for a in range(-90, 270, 72)
    )
    svgs["svg_167_春季五瓣樱花几何标_SpringBlossomEmblem.svg"] = wrap_svg(
        petals + '<circle cx="256" cy="256" r="24" fill="#FDE047"/>'
    )

    # 168: Summer Wave & Solar Crest
    svgs["svg_168_夏季海浪朝阳圆标_SummerWaveSunCrest.svg"] = wrap_svg(
        '<circle cx="256" cy="256" r="196" stroke="#38BDF8" stroke-width="10"/>'
        '<circle cx="256" cy="196" r="64" fill="#F59E0B" fill-opacity="0.3" stroke="#F59E0B" stroke-width="9"/>'
        '<path d="M88,312 Q144,268 200,312 T312,312 T424,312" stroke="#38BDF8" stroke-width="11" stroke-linecap="round"/>'
        '<path d="M112,364 Q168,324 224,364 T336,364 T404,364" stroke="#7DD3FC" stroke-width="9" stroke-linecap="round"/>'
    )

    # 169: Autumn Maple Leaf Geometry
    svgs["svg_169_秋季枫叶剪影徽标_AutumnMapleEmblem.svg"] = wrap_svg(
        '<path d="M256,74 L286,154 L344,126 L326,196 L408,196 L354,252 L396,296 L306,304 L318,354 L268,332 V434 H244 V332 L194,354 L206,304 L116,296 L158,252 L104,196 L186,196 L168,126 L226,154 Z" fill="#EA580C" fill-opacity="0.24" stroke="#FB923C" stroke-width="10" stroke-linejoin="round"/>'
        '<path d="M256,332 V146 M256,262 L176,222 M256,262 L336,222" stroke="#FDE68A" stroke-width="6" stroke-linecap="round"/>'
    )

    # 170: Winter Alpine Pine & Frost Crest
    svgs["svg_170_冬季苍松雪峰几何标_WinterPineMountain.svg"] = wrap_svg(
        '<polygon points="256,82 372,226 322,226 394,322 332,322 406,408 106,408 180,322 118,322 190,226 140,226" fill="#0F766E" fill-opacity="0.26" stroke="#2DD4BF" stroke-width="10" stroke-linejoin="round"/>'
        '<line x1="256" y1="408" x2="256" y2="452" stroke="#E2E8F0" stroke-width="12" stroke-linecap="round"/>'
        '<polygon points="256,112 292,162 256,148 220,162" fill="#E0F2FE"/>'
    )

    return svgs


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    svgs = build_part_a()
    for fname, content in svgs.items():
        ET.fromstring(content)
        (OUT_DIR / fname).write_text(content, encoding="utf-8")
    print(f"Generated & XML-verified {len(svgs)} SVGs (141..170) in {OUT_DIR}")


if __name__ == "__main__":
    main()
