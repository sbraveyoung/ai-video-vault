#!/usr/bin/env python3
"""V12g: Generate 10 universal kinetic subtitle stylesheet suites (preset_09..18)
in 12_subtitle_styles_and_presets_字幕样式与剪辑预设/.
Each suite creates .ass (v4.00+) + .srt + .json with generic [字幕占位文本] tokens.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SUB_DIR = ROOT / "12_subtitle_styles_and_presets_字幕样式与剪辑预设"


def _hex_to_ass(hex_rgba: str) -> str:
    h = hex_rgba.lstrip("#")
    if len(h) == 6:
        r, g, b, a = h[0:2], h[2:4], h[4:6], "00"
    else:
        r, g, b, a = h[0:2], h[2:4], h[4:6], h[6:8]
    return f"&H{a.upper()}{b.upper()}{g.upper()}{r.upper()}"


PRESETS: list[dict] = [
    {
        "id": "preset_09", "slug": "preset_09_极简磨砂白条_9x16",
        "title": "极简磨砂白条字幕（9:16 竖屏）", "w": 1080, "h": 1920,
        "font": "PingFang SC", "fallbacks": ["Source Han Sans CN Medium", "Hiragino Sans GB", "Microsoft YaHei"],
        "fs": 58, "sub_fs": 46, "bold": -1, "spacing": 3, "angle": 0,
        "primary": "#1A1E24", "secondary": "#3A4656", "outline": "#F2F5FA", "back": "#F2F5FA26",
        "border_style": 3, "outline_px": 14, "shadow_px": 0, "align": 2, "margin_v": 420,
        "kinetic": r"{\fad(140,120)\move(540,1520,540,1500,0,180)}",
        "bilingual": False,
        "lines": [
            ("0:00:00.20", "0:00:02.80", "[字幕占位文本：极简磨砂白条开场主句]"),
            ("0:00:03.00", "0:00:06.20", "[字幕占位文本：高级感都市空镜解说文本]"),
            ("0:00:06.40", "0:00:09.60", "[字幕占位文本：干净留白结尾总结金句]"),
        ],
        "usage": "适配极简生活方式、设计美学、高端日用与都市轻剧情 9:16 竖屏，半透明磨砂白底条+深炭黑字提升高级质感。",
    },
    {
        "id": "preset_10", "slug": "preset_10_国风朱砂竖排印章_9x16",
        "title": "国风朱砂竖排印章字幕（9:16 竖屏）", "w": 1080, "h": 1920,
        "font": "Songti SC", "fallbacks": ["STSong", "Source Han Serif CN", "SimSun"],
        "fs": 64, "sub_fs": 50, "bold": -1, "spacing": 6, "angle": 0,
        "primary": "#F6EFE2", "secondary": "#D9A84E", "outline": "#8C1D18", "back": "#240A0888",
        "border_style": 1, "outline_px": 4, "shadow_px": 3, "align": 6, "margin_v": 160,
        "kinetic": r"{\fad(220,200)\blur1.2\fscx96\fscy96\t(0,220,\fscx100\fscy100)}",
        "bilingual": False,
        "lines": [
            ("0:00:00.30", "0:00:03.20", r"[字幕占位文本]\N{\c&H002632C8&}[朱砂印章题记]"),
            ("0:00:03.40", "0:00:06.80", r"[字幕占位文本]\N[古风诗意竖排节选]"),
            ("0:00:07.00", "0:00:10.40", r"[字幕占位文本]\N{\c&H004EA8D9&}[卷终落款印记]"),
        ],
        "usage": "适配古装宫廷、仙侠境域、茶道国学 9:16 竖屏，右对齐朱砂描边+宣纸象牙白字，天然契合水墨留白构图。",
    },
    {
        "id": "preset_11", "slug": "preset_11_财经蓝金高亮_16x9",
        "title": "财经蓝金高亮字幕（16:9 横屏）", "w": 1920, "h": 1080,
        "font": "PingFang SC", "fallbacks": ["Source Han Sans CN Bold", "Helvetica Neue", "Microsoft YaHei Bold"],
        "fs": 54, "sub_fs": 44, "bold": -1, "spacing": 2, "angle": 0,
        "primary": "#F5D06B", "secondary": "#FFFFFF", "outline": "#0B1B36", "back": "#08142B30",
        "border_style": 3, "outline_px": 12, "shadow_px": 2, "align": 2, "margin_v": 64,
        "kinetic": r"{\fad(100,100)\fscx96\fscy96\t(0,120,\fscx100\fscy100)}",
        "bilingual": False,
        "lines": [
            ("0:00:00.20", "0:00:03.20", "[字幕占位文本：核心宏观指标同比跃升 18.4%]"),
            ("0:00:03.40", "0:00:06.80", "[字幕占位文本：深度拆解行业估值与周期拐点]"),
            ("0:00:07.00", "0:00:10.50", "[字幕占位文本：本节核心结论与数据复盘]"),
        ],
        "usage": "适配视频号/B站 16:9 财经科普、宏观测评与商业分析，深海金融蓝底盒配琥珀金字体，高信息密度清晰易读。",
    },
    {
        "id": "preset_12", "slug": "preset_12_纪录片极简细体双语_16x9",
        "title": "纪录片极简细体双语字幕（16:9 横屏）", "w": 1920, "h": 1080,
        "font": "PingFang SC Light", "fallbacks": ["PingFang SC", "Source Han Sans CN Light", "Helvetica Neue Light"],
        "fs": 44, "sub_fs": 28, "bold": 0, "spacing": 5, "angle": 0,
        "primary": "#F4F7FA", "secondary": "#B9C5D4", "outline": "#0D1117", "back": "#00000090",
        "border_style": 1, "outline_px": 2, "shadow_px": 2, "align": 2, "margin_v": 48,
        "kinetic": r"{\fad(260,240)}",
        "bilingual": True,
        "lines": [
            ("0:00:00.30", "0:00:04.00", r"[字幕占位文本：自然地貌纪实中文叙事]\N{\fs26\fnHelvetica Neue\fsp2\c&H00D4C5B9&}[Subtitle Placeholder: Natural History Narrative Line]"),
            ("0:00:04.20", "0:00:08.20", r"[字幕占位文本：冰川与星河跨季演变观察]\N{\fs26\fnHelvetica Neue\fsp2\c&H00D4C5B9&}[Subtitle Placeholder: Seasonal Landscape Time-Lapse Note]"),
            ("0:00:08.40", "0:00:12.40", r"[字幕占位文本：人文纪录片尾声留白独白]\N{\fs26\fnHelvetica Neue\fsp2\c&H00D4C5B9&}[Subtitle Placeholder: Documentary Epilogue Reflection]"),
        ],
        "usage": "适配自然历史纪录片、建筑人文长片与国际电影节 16:9 展映，大字距细体中文叠搭精巧英文副轨，克制耐看。",
    },
    {
        "id": "preset_13", "slug": "preset_13_电商红金促销角标_9x16",
        "title": "电商红金促销角标字幕（9:16 竖屏）", "w": 1080, "h": 1920,
        "font": "PingFang SC", "fallbacks": ["STHeiti", "Source Han Sans CN Heavy", "Microsoft YaHei Bold"],
        "fs": 72, "sub_fs": 56, "bold": -1, "spacing": 2, "angle": 0,
        "primary": "#FFE27A", "secondary": "#FFFFFF", "outline": "#B8141E", "back": "#8E0D1520",
        "border_style": 3, "outline_px": 14, "shadow_px": 4, "align": 2, "margin_v": 430,
        "kinetic": r"{\fad(70,70)\fscx86\fscy86\t(0,100,\fscx108\fscy108)\t(100,180,\fscx100\fscy100)}",
        "bilingual": False,
        "lines": [
            ("0:00:00.15", "0:00:02.40", "[字幕占位文本：新品首发限时特惠标签]"),
            ("0:00:02.50", "0:00:05.40", "[字幕占位文本：核心材质工艺卖点直击]"),
            ("0:00:05.60", "0:00:08.80", "[字幕占位文本：点击下方获取完整规格参数]"),
        ],
        "usage": "适配抖音/视频号高转化电商带货与节庆大促 9:16 竖屏，绯红底标配烫金粗字与强弹跳节奏，吸睛不遮挡产品主体。",
    },
    {
        "id": "preset_14", "slug": "preset_14_浪漫旅拍柔光手写风_16x9",
        "title": "浪漫旅拍柔光手写风字幕（16:9 横屏）", "w": 1920, "h": 1080,
        "font": "Kaiti SC", "fallbacks": ["STKaiti", "LXGW WenKai", "FangSong"],
        "fs": 54, "sub_fs": 40, "bold": 0, "spacing": 6, "angle": 0,
        "primary": "#FFF6E8", "secondary": "#F7D3A8", "outline": "#6E4A35", "back": "#38221480",
        "border_style": 1, "outline_px": 2, "shadow_px": 3, "align": 2, "margin_v": 58,
        "kinetic": r"{\fad(320,280)\blur1.6}",
        "bilingual": False,
        "lines": [
            ("0:00:00.40", "0:00:03.80", "[字幕占位文本：日落微风掠过海岸线的傍晚]"),
            ("0:00:04.00", "0:00:07.80", "[字幕占位文本：把沿途光影与慢时光写进旅途笔记]"),
            ("0:00:08.00", "0:00:11.60", "[字幕占位文本：下一站风景静待启程]"),
        ],
        "usage": "适配海岛旅拍、咖啡馆 Vlog、四季风光散文 16:9 横屏，楷书柔光微羽化边缘与暖奶油色调融于落日氛围。",
    },
    {
        "id": "preset_15", "slug": "preset_15_悬疑故障闪烁红白_9x16",
        "title": "悬疑故障闪烁红白字幕（9:16 竖屏）", "w": 1080, "h": 1920,
        "font": "PingFang SC", "fallbacks": ["STHeiti", "Source Han Sans CN Bold", "Arial Black"],
        "fs": 70, "sub_fs": 56, "bold": -1, "spacing": 4, "angle": 0,
        "primary": "#FFFFFF", "secondary": "#FF2A3C", "outline": "#D91628", "back": "#08080C70",
        "border_style": 1, "outline_px": 4, "shadow_px": 5, "align": 2, "margin_v": 420,
        "kinetic": r"{\fad(50,60)\alpha&H00&\t(60,90,\alpha&H80&)\t(90,120,\alpha&H00&)\t(150,180,\c&H003C2AFF&)\t(180,220,\c&H00FFFFFF&)}",
        "bilingual": False,
        "lines": [
            ("0:00:00.15", "0:00:02.60", "[字幕占位文本：凌晨三点异常线索浮现]"),
            ("0:00:02.75", "0:00:05.80", "[字幕占位文本：关键时间线出现致命矛盾]"),
            ("0:00:06.00", "0:00:09.20", "[字幕占位文本：真相隐藏在最后三秒反转]"),
        ],
        "usage": "适配医疗悬疑、密室推理、暗黑反转 9:16 竖屏，毫秒级红白闪切与故障频闪动效精准放大紧迫张力。",
    },
    {
        "id": "preset_16", "slug": "preset_16_科技全息青色扫描_9x16",
        "title": "科技全息青色扫描字幕（9:16 竖屏）", "w": 1080, "h": 1920,
        "font": "PingFang SC", "fallbacks": ["SF Pro Display", "Source Han Sans CN Medium", "Consolas"],
        "fs": 60, "sub_fs": 46, "bold": -1, "spacing": 4, "angle": 0,
        "primary": "#58F2FF", "secondary": "#D8FBFF", "outline": "#0A3A4A", "back": "#04162040",
        "border_style": 3, "outline_px": 10, "shadow_px": 2, "align": 2, "margin_v": 415,
        "kinetic": r"{\fad(120,100)\blur0.8\fsp10\t(0,200,\fsp4)}",
        "bilingual": False,
        "lines": [
            ("0:00:00.20", "0:00:02.80", "[字幕占位文本：核心硬件架构全息扫描启动]"),
            ("0:00:03.00", "0:00:06.00", "[字幕占位文本：微米级光学模组实测功耗曲线]"),
            ("0:00:06.20", "0:00:09.40", "[字幕占位文本：下一代算力终端评测结论]"),
        ],
        "usage": "适配科技数码开箱、赛博科幻、AI 产品演示 9:16 竖屏，全息霓虹青与字距收缩扫描动效打造 HUD 科技界面感。",
    },
    {
        "id": "preset_17", "slug": "preset_17_影评黑底金框章节卡_16x9",
        "title": "影评黑底金框章节卡字幕（16:9 横屏）", "w": 1920, "h": 1080,
        "font": "Songti SC", "fallbacks": ["Source Han Serif CN SemiBold", "STSong", "Georgia"],
        "fs": 62, "sub_fs": 38, "bold": -1, "spacing": 8, "angle": 0,
        "primary": "#E7C476", "secondary": "#F4EFE6", "outline": "#12100E", "back": "#0D0C0A18",
        "border_style": 3, "outline_px": 18, "shadow_px": 4, "align": 5, "margin_v": 60,
        "kinetic": r"{\fad(240,220)\fsp14\t(0,320,\fsp8)}",
        "bilingual": False,
        "lines": [
            ("0:00:00.30", "0:00:03.50", "[字幕占位文本：第一章 · 影调与空间构图解析]"),
            ("0:00:03.80", "0:00:07.20", "[字幕占位文本：第二章 · 蒙太奇节奏与声音隐喻]"),
            ("0:00:07.50", "0:00:11.00", "[字幕占位文本：终章 · 三幕结构与情绪闭环]"),
        ],
        "usage": "适配深度影评、拉片解说、导演专题 16:9 居中章节转场卡，黑金衬线字体配缓慢收束字距呈现影院级仪式感。",
    },
    {
        "id": "preset_18", "slug": "preset_18_综艺弹跳圆角描边_9x16",
        "title": "综艺弹跳圆角描边字幕（9:16 竖屏）", "w": 1080, "h": 1920,
        "font": "PingFang SC", "fallbacks": ["Hiragino Sans GB W6", "Source Han Sans CN Heavy", "Microsoft YaHei Bold"],
        "fs": 74, "sub_fs": 58, "bold": -1, "spacing": 2, "angle": 0,
        "primary": "#FFEA5C", "secondary": "#FF75B5", "outline": "#2B194D", "back": "#1A0D3080",
        "border_style": 1, "outline_px": 8, "shadow_px": 5, "align": 2, "margin_v": 410,
        "kinetic": r"{\fad(60,60)\fscx80\fscy120\t(0,90,\fscx112\fscy90)\t(90,170,\fscx97\fscy104)\t(170,240,\fscx100\fscy100)}",
        "bilingual": False,
        "lines": [
            ("0:00:00.15", "0:00:02.40", "[字幕占位文本：高频笑点弹跳花字开场]"),
            ("0:00:02.55", "0:00:05.40", "[字幕占位文本：节奏感吐槽轻喜剧接梗句]"),
            ("0:00:05.60", "0:00:08.60", "[字幕占位文本：欢脱反转彩蛋结尾提示]"),
        ],
        "usage": "适配轻松喜剧、综艺花字、快节奏开箱评测 9:16 竖屏，柠檬黄主字+深靛紫厚描边+Q弹挤压拉伸关键帧动效。",
    },
]


def _ass_to_srt_time(t: str) -> str:
    h, m, s = t.split(":")
    sec, cs = s.split(".")
    return f"{int(h):02d}:{int(m):02d}:{int(sec):02d},{int(cs)*10:03d}"


def main() -> None:
    SUB_DIR.mkdir(parents=True, exist_ok=True)
    for p in PRESETS:
        slug = p["slug"]
        prim_a = _hex_to_ass(p["primary"])
        sec_a = _hex_to_ass(p["secondary"])
        out_a = _hex_to_ass(p["outline"])
        back_a = _hex_to_ass(p["back"])

        ass_lines = [
            "[Script Info]",
            f"; Universal Kinetic Subtitle Preset: {p['title']}",
            "ScriptType: v4.00+",
            f"PlayResX: {p['w']}",
            f"PlayResY: {p['h']}",
            "ScaledBorderAndShadow: yes",
            "WrapStyle: 1",
            "YCbCr Matrix: TV.709",
            "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            f"Style: Main,{p['font']},{p['fs']},{prim_a},{sec_a},{out_a},{back_a},{p['bold']},0,0,0,100,100,{p['spacing']},{p['angle']},{p['border_style']},{p['outline_px']},{p['shadow_px']},{p['align']},64,64,{p['margin_v']},1",
            f"Style: Sub,{p['font']},{p['sub_fs']},{sec_a},{prim_a},{out_a},{back_a},0,0,0,0,100,100,{max(1, p['spacing']-1)},{p['angle']},{p['border_style']},{max(2, p['outline_px']-2)},{p['shadow_px']},{p['align']},64,64,{p['margin_v']},1",
            "",
            "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        ]
        srt_blocks = []
        for idx, (st, ed, txt) in enumerate(p["lines"], 1):
            style = "Main" if idx != 2 or p["bilingual"] else "Sub"
            ass_lines.append(f"Dialogue: 0,{st},{ed},{style},,0,0,0,,{p['kinetic']}{txt}")
            clean_srt = txt.replace("\\N", "\n")
            import re
            clean_srt = re.sub(r"\{[^}]*\}", "", clean_srt)
            srt_blocks.append(f"{idx}\n{_ass_to_srt_time(st)} --> {_ass_to_srt_time(ed)}\n{clean_srt}\n")

        (SUB_DIR / f"{slug}.ass").write_text("\n".join(ass_lines) + "\n", encoding="utf-8")
        (SUB_DIR / f"{slug}.srt").write_text("\n".join(srt_blocks), encoding="utf-8")
        token_obj = {
            "preset_id": p["id"],
            "title": p["title"],
            "resolution": {"width": p["w"], "height": p["h"]},
            "typography": {
                "font_primary": p["font"],
                "font_fallbacks": p["fallbacks"],
                "font_size_px": p["fs"],
                "bold": bool(p["bold"]),
                "letter_spacing_px": p["spacing"],
            },
            "colors": {
                "primary_hex": p["primary"],
                "secondary_hex": p["secondary"],
                "outline_hex": p["outline"],
                "shadow_hex": p["back"],
            },
            "layout": {
                "border_style": "opaque_box" if p["border_style"] == 3 else "stroke_and_shadow",
                "outline_px": p["outline_px"],
                "shadow_px": p["shadow_px"],
                "ass_alignment": p["align"],
                "margin_bottom_px": p["margin_v"],
            },
            "kinetic_ass_override": p["kinetic"],
            "companion_files": {"ass": f"{slug}.ass", "srt": f"{slug}.srt"},
            "usage_zh": p["usage"],
        }
        (SUB_DIR / f"{slug}.json").write_text(json.dumps(token_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"  OK {slug} (.ass/.srt/.json)")


if __name__ == "__main__":
    main()
