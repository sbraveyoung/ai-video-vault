#!/usr/bin/env python3
"""Generate per-asset .meta.json sidecars for 06_ (110), 10_ (46), and 14_ (201) = 357 assets."""
import concurrent.futures
import os
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

from v13_meta_common import (
    ROOT,
    extract_zh_en_label,
    infer_tags,
    load_manifest_index,
    make_asset_id,
    measure_image,
    write_sidecar,
)


def _luma(rgb: np.ndarray) -> float:
    return float(0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2])


def _trilinear_sample(lut: np.ndarray, rgb_in: Tuple[float, float, float]) -> np.ndarray:
    """Sample (N, N, N, 3) cube LUT indexed as lut[b, g, r] with trilinear interpolation."""
    n = lut.shape[0]
    r, g, b = [float(np.clip(v, 0.0, 1.0)) * (n - 1) for v in rgb_in]
    r0, g0, b0 = int(np.floor(r)), int(np.floor(g)), int(np.floor(b))
    r1, g1, b1 = min(r0 + 1, n - 1), min(g0 + 1, n - 1), min(b0 + 1, n - 1)
    dr, dg, db = r - r0, g - g0, b - b0
    c000 = lut[b0, g0, r0]
    c001 = lut[b0, g0, r1]
    c010 = lut[b0, g1, r0]
    c011 = lut[b0, g1, r1]
    c100 = lut[b1, g0, r0]
    c101 = lut[b1, g0, r1]
    c110 = lut[b1, g1, r0]
    c111 = lut[b1, g1, r1]
    c00 = c000 * (1 - dr) + c001 * dr
    c01 = c010 * (1 - dr) + c011 * dr
    c10 = c100 * (1 - dr) + c101 * dr
    c11 = c110 * (1 - dr) + c111 * dr
    c0 = c00 * (1 - dg) + c01 * dg
    c1 = c10 * (1 - dg) + c11 * dg
    return c0 * (1 - db) + c1 * db


def analyze_cube_lut(path: Path) -> Dict[str, Any]:
    title = ""
    lut_size = 33
    rows: List[List[float]] = []
    with path.open("r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("TITLE"):
                m = re.search(r'"([^"]+)"', line)
                title = m.group(1) if m else line.replace("TITLE", "").strip()
            elif line.startswith("LUT_3D_SIZE"):
                lut_size = int(line.split()[1])
            elif line.startswith(("DOMAIN_MIN", "DOMAIN_MAX", "LUT_1D_SIZE")):
                continue
            else:
                parts = line.split()
                if len(parts) == 3:
                    rows.append([float(parts[0]), float(parts[1]), float(parts[2])])
    arr = np.asarray(rows, dtype=np.float32).reshape((lut_size, lut_size, lut_size, 3))
    shd = _trilinear_sample(arr, (0.15, 0.15, 0.15))
    mid = _trilinear_sample(arr, (0.50, 0.50, 0.50))
    hil = _trilinear_sample(arr, (0.85, 0.85, 0.85))
    mid_shift = [round(float(mid[i] - 0.5), 4) for i in range(3)]
    contrast_gain = round((_luma(hil) - _luma(shd)) / 0.70, 4)
    warmth_bias = round(float(mid[0] - mid[2]), 4)
    # Stronger shift / contrast deviation -> lower recommended intensity within [0.45, 0.85]
    mag = float(np.linalg.norm(mid - 0.5)) + abs(contrast_gain - 1.0) * 0.45 + abs(warmth_bias) * 0.5
    rec_int = round(float(np.clip(0.84 - mag * 0.75, 0.45, 0.85)), 2)
    return {
        "file_size_bytes": path.stat().st_size,
        "lut_title": title or path.stem,
        "lut_size": lut_size,
        "total_grid_points": int(len(rows)),
        "midtone_rgb_mapped": [round(float(x), 4) for x in mid],
        "midtone_rgb_shift": mid_shift,
        "shadow_rgb_mapped": [round(float(x), 4) for x in shd],
        "highlight_rgb_mapped": [round(float(x), 4) for x in hil],
        "contrast_gain": contrast_gain,
        "warmth_bias": warmth_bias,
        "recommended_intensity": rec_int,
    }


def process_06(manifest_idx: Dict[str, Dict[str, Any]]) -> int:
    cat_dir = ROOT / "06_luts_and_templates_调色预设与分镜脚本"
    count = 0
    # 1) 100 .cube LUTs
    lut_dir = cat_dir / "luts_电影感调色CUBE"
    for p in sorted(lut_dir.glob("*.cube")):
        rel = str(p.relative_to(ROOT))
        zh, en = extract_zh_en_label(p.name)
        tech = analyze_cube_lut(p)
        wb = tech["warmth_bias"]
        cg = tech["contrast_gain"]
        rec = tech["recommended_intensity"]
        tone_desc_zh = "暖调偏琥珀/橙金" if wb > 0.03 else ("冷调偏青蓝/冷峻" if wb < -0.03 else "中性均衡色温")
        tone_desc_en = "warm amber/golden bias" if wb > 0.03 else ("cool cyan/blue bias" if wb < -0.03 else "neutral balanced temperature")
        con_desc_zh = "增强反差" if cg > 1.08 else ("柔化反差/胶片抬黑" if cg < 0.94 else "自然反差")
        extra_m = ["暖调" if wb > 0.03 else ("冷调" if wb < -0.03 else "中性色温")]
        moods, scenes, genres = infer_tags(f"{p.name} {tech['lut_title']}", extra_mood=extra_m)
        ff = (
            f"ffmpeg -i input.mp4 -vf \"split[a][b];"
            f"[b]lut3d=file='{rel}'[g];"
            f"[a][g]blend=all_expr='A*(1-{rec})+B*{rec}'\" "
            f"-c:v libx264 -pix_fmt yuv420p -c:a copy graded_output.mp4"
        )
        payload = {
            "schema_version": "1.0",
            "asset_id": make_asset_id(rel),
            "file_name": p.name,
            "relative_path": rel,
            "category": "06_luts_and_templates",
            "subcategory": "cube_3d_lut",
            "asset_type": "lut_3d",
            "summary_zh": f"33³ 标准 3D 调色 LUT「{zh}」，实测中灰呈现{tone_desc_zh}（warmth_bias={wb:+.3f}）与{con_desc_zh}（contrast_gain={cg:.2f}），建议混合强度 {int(rec*100)}%。",
            "summary_en": f"33x33x33 3D .cube color grading LUT ({en}, title: {tech['lut_title']}) with measured {tone_desc_en} (warmth_bias={wb:+.3f}) and contrast gain {cg:.2f}; recommended intensity {rec}.",
            "ai_director_notes_zh": f"中灰(0.5)实测偏移 RGB={tech['midtone_rgb_shift']}，暗部(0.15)映射={tech['shadow_rgb_mapped']}，高光(0.85)映射={tech['highlight_rgb_mapped']}。建议先完成基础曝光与白平衡校准，再以 {rec} 强度叠加该 LUT，避免高饱和肤色或过曝天空断层。",
            "when_to_use_zh": f"适用于需要「{zh}」统一全片色彩风格的成片精调阶段，兼容 FFmpeg lut3d、达芬奇、Premiere Pro、剪映与 Final Cut Pro。",
            "avoid_when_zh": "避免直接叠加在 Log/RAW 未还原灰片（需先 Rec.709 还原）或已严重偏色的强风格化镜头上；若出现暗部死黑请将混合强度降至 0.45 以下。",
            "narrative_role": "color_grading_look",
            "mood_tags": moods,
            "scene_tags": scenes,
            "genre_fit": genres,
            "contains_people": False,
            "contains_vocals": False,
            "compositing": {
                "mode": "lut3d_grade",
                "has_alpha": False,
                "loopable": False,
                "recommended_gain_db": None,
                "ffmpeg_snippet": ff,
            },
            "measured_tech": tech,
        }
        write_sidecar(p, payload)
        count += 1

    # 2) 10 .md templates
    tpl_dir = cat_dir / "templates_爆款分镜与提示词模板"
    for p in sorted(tpl_dir.glob("*.md")):
        rel = str(p.relative_to(ROOT))
        text = p.read_text(encoding="utf-8", errors="ignore")
        lines = text.splitlines()
        headings = [re.sub(r"^#+\s*", "", l).strip() for l in lines if l.startswith("#")]
        h1 = headings[0] if headings else p.stem
        zh, en = extract_zh_en_label(p.name)
        moods, scenes, genres = infer_tags(f"{p.name} {h1} {' '.join(headings[:6])}")
        payload = {
            "schema_version": "1.0",
            "asset_id": make_asset_id(rel),
            "file_name": p.name,
            "relative_path": rel,
            "category": "06_luts_and_templates",
            "subcategory": "storyboard_template_md",
            "asset_type": "markdown_template",
            "summary_zh": f"分镜与剪辑脚本模板文档《{h1}》，含 {len(headings)} 个结构章节与 {len(lines)} 行可执行制作规范。",
            "summary_en": f"Markdown production storyboard & editing template ({zh}) with {len(headings)} structured sections across {len(lines)} lines.",
            "ai_director_notes_zh": f"核心章节涵盖：{' / '.join(headings[:6])}。AI 导演 Agent 在规划镜头节奏、情绪曲线或生成提示词前可直接读取本模板作为标准结构骨架。",
            "when_to_use_zh": f"在策划「{zh}」相关短剧、短视频或中视频的分镜表、配乐节点与镜头结构时直接引用。",
            "avoid_when_zh": "本文件为纯文本制作蓝图而非音视频媒体轨，不可直接作为视频流送入 FFmpeg 解码。",
            "narrative_role": "editorial_blueprint",
            "mood_tags": moods,
            "scene_tags": scenes,
            "genre_fit": genres,
            "contains_people": False,
            "contains_vocals": False,
            "compositing": {
                "mode": "reference_only",
                "has_alpha": False,
                "loopable": False,
                "recommended_gain_db": None,
                "ffmpeg_snippet": f"# Reference storyboard blueprint ({rel}); inspect sections via: head -n 60 '{rel}'",
            },
            "measured_tech": {
                "file_size_bytes": p.stat().st_size,
                "line_count": len(lines),
                "char_count": len(text),
                "heading_count": len(headings),
                "top_headings": headings[:8],
                "table_rows": sum(1 for l in lines if l.strip().startswith("|")),
                "code_blocks": text.count("```") // 2,
            },
        }
        write_sidecar(p, payload)
        count += 1
    return count


def _classify_10_texture(fname: str, luma: float) -> Tuple[str, str, str, str]:
    """Return (subcategory, asset_type, comp_mode, narrative_role)."""
    low = fname.lower()
    if "matte" in low or "遮罩" in fname:
        return "luma_matte", "image_matte", "luma_matte", "luma_wipe_matte"
    if any(k in low for k in ["grain", "scanline", "noise", "halftone", "raindrop"]):
        return "film_grain_and_surface_overlay", "image_texture", "overlay_blend", "texture_overlay"
    if any(k in low for k in ["bokeh", "flare", "lightleak", "scratch", "anamorphic", "caustics"]):
        return "optical_light_and_dust_overlay", "image_texture", "screen_blend", "optical_atmosphere_overlay"
    if any(k in low for k in ["paper", "kraft", "marble", "concrete"]):
        mode = "multiply_blend" if luma >= 0.48 else "overlay_blend"
        return "material_surface_texture", "image_texture", mode, "texture_overlay"
    return "material_backdrop_texture", "image_texture", ("direct_track" if luma < 0.35 else "overlay_blend"), "surface_backdrop"


def process_10(manifest_idx: Dict[str, Dict[str, Any]]) -> int:
    cat_dir = ROOT / "10_textures_and_mattes_质感底纹与遮罩"
    pngs = sorted(cat_dir.glob("*.png"))

    def _work(p: Path) -> Dict[str, Any]:
        rel = str(p.relative_to(ROOT))
        tech = measure_image(p, compute_rgba_boxes=False)
        zh, en = extract_zh_en_label(p.name)
        subcat, atype, mode, nrole = _classify_10_texture(p.name, tech["mean_luma"])
        w, h = tech["width"], tech["height"]
        if mode == "luma_matte":
            ff = (
                f"ffmpeg -i clip_top.mp4 -loop 1 -i '{rel}' -i clip_bg.mp4 "
                f"-filter_complex \"[1:v]scale={w}:{h},format=gray[m];"
                f"[0:v]scale={w}:{h},format=rgba[t];[t][m]alphamerge[fg];"
                f"[2:v]scale={w}:{h}[bg];[bg][fg]overlay=shortest=1\" -c:v libx264 -pix_fmt yuv420p out.mp4"
            )
            when_zh = f"用作亮度遮罩（白显黑隐）实现「{zh}」分屏、异形视窗或笔刷揭幕合成。"
            avoid_zh = "不可用普通 overlay 直接覆盖在主画面上（无 Alpha 通道会遮挡全屏），必须配合 alphamerge 或 NLE 亮度键/轨道遮罩。"
        elif mode == "screen_blend":
            ff = (
                f"ffmpeg -i input.mp4 -loop 1 -i '{rel}' "
                f"-filter_complex \"[1:v]scale=iw:ih[ov];[0:v][ov]blend=all_mode=screen:all_opacity=0.65:shortest=1\" "
                f"-c:v libx264 -pix_fmt yuv420p out.mp4"
            )
            when_zh = f"用滤色（Screen）模式叠加在主视频上方，营造「{zh}」光学眩光、散景或胶片微尘质感。"
            avoid_zh = "画面整体高光过曝（大面积纯白）时叠加滤色会失去层次，建议降低不透明度至 0.35–0.55。"
        elif mode == "multiply_blend":
            ff = (
                f"ffmpeg -i input.mp4 -loop 1 -i '{rel}' "
                f"-filter_complex \"[1:v]scale=iw:ih[ov];[0:v][ov]blend=all_mode=multiply:all_opacity=0.35:shortest=1\" "
                f"-c:v libx264 -pix_fmt yuv420p out.mp4"
            )
            when_zh = f"适合以正片叠底（Multiply）或柔光模式为标题卡、古风画卷或图文底层增添「{zh}」真实纸面/石材肌理。"
            avoid_zh = "极暗夜景镜头叠加正片叠底会进一步压暗细节，夜景场景建议改用 overlay 且不透明度 <= 0.25。"
        elif mode == "overlay_blend":
            ff = (
                f"ffmpeg -i input.mp4 -loop 1 -i '{rel}' "
                f"-filter_complex \"[1:v]scale=iw:ih[ov];[0:v][ov]blend=all_mode=overlay:all_opacity=0.32:shortest=1\" "
                f"-c:v libx264 -pix_fmt yuv420p out.mp4"
            )
            when_zh = f"适合以叠加（Overlay/SoftLight）模式覆盖于 AI 生成视频表面消除塑料感，注入「{zh}」物理胶片/材质颗粒。"
            avoid_zh = "不透明度高于 0.65 会过度拉高对比度并产生压缩块噪点，建议保持 0.20–0.40 并确保输出码率充足。"
        else:
            ff = (
                f"ffmpeg -loop 1 -t 6 -i '{rel}' -vf \"scale={w}:{h},format=yuv420p\" "
                f"-r 30 -c:v libx264 -pix_fmt yuv420p backdrop_6s.mp4"
            )
            when_zh = f"直接作为底层高端质感背景板铺设于标题、产品抠像或文字动画下方呈现「{zh}」。"
            avoid_zh = "若前景文字颜色与主色相近（实测主色 " + ", ".join(tech["dominant_hex_colors"][:2]) + "），务必增加文字对比描边或暗场衬底。"

        moods, scenes, genres = infer_tags(p.name, extra_mood=["质感肌理" if mode != "luma_matte" else "图形遮罩"])
        payload = {
            "schema_version": "1.0",
            "asset_id": make_asset_id(rel),
            "file_name": p.name,
            "relative_path": rel,
            "category": "10_textures_and_mattes",
            "subcategory": subcat,
            "asset_type": atype,
            "summary_zh": f"{w}x{h}（{tech['aspect_ratio']}）高清 PNG「{zh}」，推荐合成模式 {mode}，实测平均亮度 {tech['mean_luma']:.2f}，主色调 {', '.join(tech['dominant_hex_colors'][:3])}。",
            "summary_en": f"{w}x{h} ({tech['aspect_ratio']}) PNG texture/matte ({en}); recommended compositing mode: {mode}, measured mean luma {tech['mean_luma']:.2f}.",
            "ai_director_notes_zh": f"分辨率 {w}x{h}（{tech['aspect_ratio']}），无透明通道（RGB），需通过 {mode} 通道混合接入时间线；无缝或静帧循环均可直接 `-loop 1` 延展至任意时长。",
            "when_to_use_zh": when_zh,
            "avoid_when_zh": avoid_zh,
            "narrative_role": nrole,
            "mood_tags": moods,
            "scene_tags": scenes,
            "genre_fit": genres,
            "contains_people": False,
            "contains_vocals": False,
            "compositing": {
                "mode": mode,
                "has_alpha": False,
                "loopable": True,
                "recommended_gain_db": None,
                "ffmpeg_snippet": ff,
            },
            "measured_tech": tech,
        }
        write_sidecar(p, payload)
        return payload

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(_work, pngs))
    return len(pngs)


_HEX_RE = re.compile(r"#(?:[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b")
_RENDER_TAGS = {"path", "circle", "rect", "line", "polygon", "polyline", "ellipse", "text", "use"}


def _norm_hex(h: str) -> str:
    h = h.upper()
    if len(h) == 4:
        return "#" + "".join(c * 2 for c in h[1:])
    return h


def parse_svg_tech(path: Path) -> Dict[str, Any]:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    root = ET.fromstring(raw)
    vb = root.attrib.get("viewBox") or root.attrib.get("viewbox") or ""
    w_attr = root.attrib.get("width", "")
    h_attr = root.attrib.get("height", "")

    def _num(s: str, fallback: float) -> float:
        m = re.search(r"[\d.]+", s or "")
        return float(m.group(0)) if m else fallback

    vb_nums = [float(x) for x in re.findall(r"-?[\d.]+", vb)]
    vb_w = vb_nums[2] if len(vb_nums) >= 4 else 512.0
    vb_h = vb_nums[3] if len(vb_nums) >= 4 else 512.0
    w = int(round(_num(w_attr, vb_w)))
    h = int(round(_num(h_attr, vb_h)))

    elem_count = 0
    total_nodes = 0
    hex_counter: Counter = Counter()
    for el in root.iter():
        total_nodes += 1
        tag = el.tag.split("}")[-1].lower()
        if tag in _RENDER_TAGS:
            elem_count += 1
        for k in ("fill", "stroke", "stop-color", "style"):
            v = el.attrib.get(k, "")
            if v:
                for hx in _HEX_RE.findall(v):
                    hex_counter[_norm_hex(hx)] += 1
    dom_hex = [c for c, _ in hex_counter.most_common(5)]
    if not dom_hex:
        dom_hex = ["#FFFFFF"]
    return {
        "file_size_bytes": path.stat().st_size,
        "viewBox": vb or f"0 0 {w} {h}",
        "width": w,
        "height": h,
        "element_count": elem_count,
        "total_xml_nodes": total_nodes,
        "dominant_hex_colors": dom_hex,
    }


def process_14(manifest_idx: Dict[str, Dict[str, Any]]) -> int:
    cat_dir = ROOT / "14_vector_svg_and_icons_矢量装饰与图标组件"
    count = 0
    for p in sorted(cat_dir.glob("*.svg")):
        rel = str(p.relative_to(ROOT))
        tech = parse_svg_tech(p)
        zh, en = extract_zh_en_label(p.name)
        moods, scenes, genres = infer_tags(p.name, extra_mood=["矢量无损", "透明底包装"])
        ff = (
            f"rsvg-convert -w 512 -h 512 '{rel}' -o /tmp/icon.png && "
            f"ffmpeg -i input.mp4 -i /tmp/icon.png "
            f"-filter_complex \"[0:v][1:v]overlay=(W-w)/2:(H-h)/2:enable='between(t,0.5,4.5)'\" "
            f"-c:v libx264 -pix_fmt yuv420p out.mp4"
        )
        payload = {
            "schema_version": "1.0",
            "asset_id": make_asset_id(rel),
            "file_name": p.name,
            "relative_path": rel,
            "category": "14_vector_svg_and_icons",
            "subcategory": "vector_svg_ornament",
            "asset_type": "vector_svg",
            "summary_zh": f"透明底矢量 SVG 组件「{zh}」，viewBox `{tech['viewBox']}`，含 {tech['element_count']} 个矢量图元，主色 {', '.join(tech['dominant_hex_colors'][:3])}，可任意无损放大。",
            "summary_en": f"Transparent vector SVG graphic ({en}), viewBox '{tech['viewBox']}', {tech['element_count']} vector primitives, dominant colors {', '.join(tech['dominant_hex_colors'][:3])}.",
            "ai_director_notes_zh": f"原生分辨率 {tech['width']}x{tech['height']}（viewBox `{tech['viewBox']}`），支持直接内联 HTML5/Remotion/Canvas 或经 rsvg-convert 栅格化为任意分辨率透明 PNG 叠入 FFmpeg/NLE 轨道。",
            "when_to_use_zh": f"用于片头角饰、字幕框点缀、信息图标标注、章节装饰与封面排版中的「{zh}」视觉元素。",
            "avoid_when_zh": "FFmpeg 原生不支持直接解码 SVG 为带滤镜视频流，送入 FFmpeg 前需先用 rsvg-convert/cairosvg 栅格化为 RGBA PNG。",
            "narrative_role": "graphic_ornament",
            "mood_tags": moods,
            "scene_tags": scenes,
            "genre_fit": genres,
            "contains_people": False,
            "contains_vocals": False,
            "compositing": {
                "mode": "alpha_over",
                "has_alpha": True,
                "loopable": True,
                "recommended_gain_db": None,
                "ffmpeg_snippet": ff,
            },
            "measured_tech": tech,
        }
        write_sidecar(p, payload)
        count += 1

    # 1 contact sheet PNG
    cs = cat_dir / "svg_contact_sheet_preview.png"
    if cs.exists():
        rel = str(cs.relative_to(ROOT))
        tech = measure_image(cs, compute_rgba_boxes=False)
        payload = {
            "schema_version": "1.0",
            "asset_id": make_asset_id(rel),
            "file_name": cs.name,
            "relative_path": rel,
            "category": "14_vector_svg_and_icons",
            "subcategory": "svg_contact_sheet",
            "asset_type": "image_preview",
            "summary_zh": f"14 类矢量 SVG 图标组件总览联系表（{tech['width']}x{tech['height']} PNG），供选图与快速核对视觉风格。",
            "summary_en": f"Visual contact sheet preview ({tech['width']}x{tech['height']} PNG) indexing the 14_ SVG vector icon and ornament library.",
            "ai_director_notes_zh": "本图为整库预览索引总表，AI 编导应从同目录挑选具体 `svg_*.svg` 源文件进入制作，勿将整张联系表直接剪入成片。",
            "when_to_use_zh": "在挑选装饰图标风格、确认视觉色系或向审片方展示可用图标库时作为索引图。",
            "avoid_when_zh": "严禁直接作为视频画面或叠加层放入成片时间线。",
            "narrative_role": "catalog_reference",
            "mood_tags": ["索引参考", "视觉总览"],
            "scene_tags": ["选图目录", "资产预览"],
            "genre_fit": ["全题材通用"],
            "contains_people": False,
            "contains_vocals": False,
            "compositing": {
                "mode": "reference_only",
                "has_alpha": bool(tech["has_alpha"]),
                "loopable": False,
                "recommended_gain_db": None,
                "ffmpeg_snippet": f"# Contact sheet preview only ({rel}); pick individual svg_*.svg files for compositing.",
            },
            "measured_tech": tech,
        }
        write_sidecar(cs, payload)
        count += 1
    return count


def main() -> None:
    m = load_manifest_index()
    c06 = process_06(m)
    c10 = process_10(m)
    c14 = process_14(m)
    print(f"[v13_meta_design_luts_svg] DONE: 06_={c06}, 10_={c10}, 14_={c14}, subtotal={c06+c10+c14}")


if __name__ == "__main__":
    main()
