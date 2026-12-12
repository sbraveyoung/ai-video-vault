#!/usr/bin/env python3
"""Generate co-located <filename>.meta.json sidecars for all 180 assets in 01_images_图片素材/."""

from __future__ import annotations

import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from meta_schema_common import (
    FFMPEG,
    ROOT,
    analyze_rgb_stats,
    analyze_rgba_layout,
    aspect_ratio_str,
    color_desc_zh,
    extract_semantics,
    load_manifest_index,
    make_slug,
    write_meta_json,
)

CAT_DIR = "01_images_图片素材"
GUIDE_UI_IDS = {"ui_01", "ui_27", "ui_77"}


def _clean_zh_subject(filename: str) -> str:
    stem = Path(filename).stem
    parts = stem.split("_")
    # Drop leading prefix+num (e.g. nat_01, ui_05, scene_01, char_01) and trailing dims (9x16, 1080x1920)
    core = parts[2:] if len(parts) >= 3 and parts[1].isdigit() else parts
    kept = [p for p in core if not re.fullmatch(r"\d+x\d+", p, re.I)]
    return "·".join(kept) if kept else stem


def _genre_fit_visual(ar: str, subcat: str, name: str) -> list[str]:
    if ar == "9:16":
        base = ["short_drama_9x16", "douyin_short", "kuaishou_short", "xiaohongshu_9x16"]
    elif ar == "16:9":
        base = ["wechat_mid_16x9", "bilibili_16x9", "youtube_16x9", "documentary_16x9"]
    elif ar == "1:1":
        base = ["short_drama_9x16", "douyin_short", "wechat_mid_16x9", "ecommerce_square"]
    else:
        base = ["short_drama_9x16", "douyin_short", "wechat_mid_16x9"]
    if any(k in name for k in ("古风", "仙侠", "国风", "水墨", "宫墙", "敦煌", "玉佩")):
        base.append("costume_xianxia")
    if any(k in name for k in ("赛博", "科技", "全息", "数据", "太空")):
        base.append("tech_scifi")
    if any(k in name for k in ("带货", "电商", "价格", "展台", "直播")):
        base.append("ecommerce_promo")
    return list(dict.fromkeys(base))[:6]


def _build_overlay_meta(
    p: Path, rel: str, subcat: str, m_item: dict[str, Any],
    w: int, h: int, ar: str, mode: str, rgb_stats: dict[str, Any], rgba_layout: dict[str, Any],
) -> dict[str, Any]:
    zh_subj = _clean_zh_subject(p.name)
    sem = extract_semantics(p.name, m_item.get("usage", ""))
    prefix_num = "_".join(p.stem.split("_")[:2]).lower()
    is_guide = prefix_num in GUIDE_UI_IDS
    full_frame = (w, h) in {(1080, 1920), (1920, 1080)}
    vx, vy, vw, vh = rgba_layout["transparent_viewport_bbox"]
    tr_pct = round(rgba_layout["transparent_ratio"] * 100, 1)

    en_core = ", ".join(sem["en_terms"][:3]) if sem["en_terms"] else "transparent UI overlay graphic"
    summary_en = (
        f"Transparent RGBA PNG overlay ({w}x{h}, {ar}, {tr_pct}% transparent) featuring {en_core}; "
        f"primary transparent viewport [{vx},{vy},{vw},{vh}], dominant tones {'/'.join(rgb_stats['dominant_hex_colors'][:3])}."
    )
    summary_zh = (
        f"原生 RGBA 透明通道 UI 叠加层「{zh_subj}」（{w}x{h} / {ar}），透明区域占比 {tr_pct}%，"
        f"实测有效实体位于 {rgba_layout['opaque_bbox']}，最大纯净透明视窗为 [{vx},{vy},{vw},{vh}]，"
        f"图形呈{color_desc_zh(rgb_stats)}。"
    )

    if is_guide:
        director = (
            f"排版校准专用透明参考层：将此层以 35%-50% 透明度叠于预览画布顶层，检查字幕、角标与主体是否落在安全构图区 "
            f"[{vx},{vy},{vw},{vh}] 内；仅用于剪辑质检阶段。"
        )
        when_use = "剪辑前期字幕安全区校对、抖音/视频号界面遮挡预检、黄金构图或三分法构图校验。"
        avoid = "严禁在最终成片导出时保留本图层（必须关闭或移除参考线），且 9:16 与 16:9 网格不可混用跨画幅校验。"
        ff_snip = (
            f"{FFMPEG} -i input.mp4 -i '{rel}' "
            f"-filter_complex \"[1:v]format=rgba,colorchannelmixer=aa=0.45[g];[0:v][g]overlay=0:0:shortest=1\" -c:a copy qa_preview.mp4"
        )
    elif full_frame:
        director = (
            f"全画幅透明叠加包装（{w}x{h}），按 1:1 像素对齐直接 overlay=0:0 置于主画面上层；"
            f"人物主体与核心字幕请优先排布在实测最大透明视窗 [{vx},{vy},{vw},{vh}] 内部以避免与边框/暗角冲突。"
        )
        when_use = f"适用于 {ar} 画幅的{zh_subj}场景包装、画幅氛围修饰、分屏结构化展示或底部字幕防撞压暗。"
        avoid = (
            f"切勿将 {ar} 全画幅边框直接非等比拉伸到反向画幅（{'16:9' if ar == '9:16' else '9:16'}），以免边缘变形或遮挡主体；"
            f"避免与同位置重型文字/贴纸二次叠压。"
        )
        ff_snip = (
            f"{FFMPEG} -i input.mp4 -i '{rel}' "
            f"-filter_complex \"[0:v][1:v]overlay=0:0:shortest=1\" -c:v libx264 -pix_fmt yuv420p -c:a copy out.mp4"
        )
    else:
        pos_expr = "x=(W-w)/2:y=H-h-140" if any(k in p.name for k in ("字幕", "三连", "进度", "底板", "底条", "评分")) else "x=48:y=160"
        director = (
            f"局部透明组件（{w}x{h}），建议按目标画幅等比缩放后通过 overlay={pos_expr} 叠加，"
            f"并配合 0.25s 淡入淡出（fade=in/out:alpha=1）及气泡/提示音效同步入场。"
        )
        when_use = f"适合{zh_subj}的信息强化、核心卖点/金句提示、角标身份标注或片尾互动引导节点。"
        avoid = "避免遮挡画面人物面部或平台原生 UI 按钮区（抖音右侧交互栏与底部文案区），切勿无淡入直接硬切突兀闪现。"
        ff_snip = (
            f"{FFMPEG} -i input.mp4 -loop 1 -t 4 -i '{rel}' "
            f"-filter_complex \"[1:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st=3.75:d=0.25:alpha=1[ov];"
            f"[0:v][ov]overlay={pos_expr}:enable='between(t,1,5)'\" -c:v libx264 -pix_fmt yuv420p -c:a copy out.mp4"
        )

    moods = (sem["mood_tags"] + ["清晰包装", "透明叠加", "信息增强"])[:5]
    scenes = (sem["scene_tags"] + ["UI贴片", f"{ar}包装", "后期合成"])[:5]
    measured = {
        "file_size_bytes": p.stat().st_size,
        "width": w,
        "height": h,
        "aspect_ratio": ar,
        "color_mode": mode,
        **rgb_stats,
        **rgba_layout,
        "is_reference_guide": is_guide,
    }
    return {
        "schema_version": "1.0",
        "asset_id": make_slug("01", p.name),
        "file_name": p.name,
        "relative_path": rel,
        "category": CAT_DIR,
        "subcategory": subcat,
        "asset_type": "image_overlay_rgba",
        "summary_zh": summary_zh,
        "summary_en": summary_en,
        "ai_director_notes_zh": director,
        "when_to_use_zh": when_use,
        "avoid_when_zh": avoid,
        "narrative_role": "overlay_ui",
        "mood_tags": list(dict.fromkeys(moods))[:5],
        "scene_tags": list(dict.fromkeys(scenes))[:5],
        "genre_fit": _genre_fit_visual(ar, subcat, p.name),
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": "alpha_over",
            "has_alpha": True,
            "loopable": False,
            "recommended_gain_db": None,
            "ffmpeg_snippet": ff_snip,
        },
        "measured_tech": measured,
    }


def _build_backdrop_meta(
    p: Path, rel: str, subcat: str, m_item: dict[str, Any],
    w: int, h: int, ar: str, mode: str, rgb_stats: dict[str, Any],
) -> dict[str, Any]:
    zh_subj = _clean_zh_subject(p.name)
    usage = m_item.get("usage", "")
    sem = extract_semantics(p.name, usage)
    is_char_prop = subcat.startswith("characters_props")
    is_human = p.name.startswith("char_")
    is_prop = p.name.startswith("prop_")

    en_core = ", ".join(sem["en_terms"][:4]) if sem["en_terms"] else "cinematic atmospheric scene"
    luma = rgb_stats["mean_luma"]
    text_tip = "暗调基底高对比度，非常适合直接叠加亮白或暖金字幕" if luma < 95 else (
        "画面偏亮，叠加白色字幕前请配合暗场渐变遮罩（如 ui_14/ui_21）保证可读性" if luma > 155 else
        "明暗层次均衡，可灵活承载常规描边或毛玻璃底板字幕"
    )

    if is_human:
        summary_zh = f"V1 角色定妆参考图「{zh_subj}」（{w}x{h} / {ar}），呈现冷峻都市男性半身人像与光影轮廓，实测{color_desc_zh(rgb_stats)}。"
        summary_en = f"Vertical {w}x{h} ({ar}) character anchor portrait of a sharp urban male lead ({en_core}); {rgb_stats['color_temp_feel']} palette, mean luma {luma}."
        director = f"用作 AI 图生视频（I2V）或 IP-Adapter 角色一致性定妆锚点，也可作为短剧片头 1.0→1.12x 慢推镜头并叠加青橙 LUT；{text_tip}。"
        when_use = "都市霸总/悬疑短剧主角出场定格、AI 视频模型人物一致性参考输入、角色海报级开场推镜。"
        avoid = "含明确真人写实人物形象，严禁混入『纯自然空镜/无人物』类镜头表；请勿横向拉伸至 16:9 导致人物比例畸变。"
        comp_mode = "reference_or_tool"
    elif is_prop:
        summary_zh = f"古风关键剧情道具微距参考图「{zh_subj}」（{w}x{h} / {ar}），居中构图展示传世玉佩细节质感，实测{color_desc_zh(rgb_stats)}。"
        summary_en = f"Square {w}x{h} ({ar}) macro prop reference of an heirloom antique jade pendant ({en_core}); {rgb_stats['color_temp_feel']} palette, mean luma {luma}."
        director = "用作古风/仙侠短剧核心信物道具特写、闪回记忆锚点或 AI 图生视频局部微动镜头；适配 9:16/16:9 时建议居中裁切或配暗色留白底衬。"
        when_use = "剧情线索特写、身份揭示闪回画面、ComfyUI/图生视频道具一致性参考图。"
        avoid = "1:1 方形构图切勿直接强行非等比拉伸填满 9:16 或 16:9 画面，否则玉佩圆形/雕刻比例会严重变形。"
        comp_mode = "reference_or_tool"
    else:
        kind_zh = "AI 剧情场景参考底图" if subcat.startswith("scenes_") else "高清无人物自然与氛围空镜底图"
        usage_sent = (usage.rstrip("。") + "。") if usage else ""
        summary_zh = f"{kind_zh}「{zh_subj}」（{w}x{h} / {ar}），实测{color_desc_zh(rgb_stats)}。{usage_sent}"
        summary_en = (
            f"Clean no-people {w}x{h} ({ar}) establishing backdrop depicting {en_core}; "
            f"{rgb_stats['color_temp_feel']} color balance, mean luma {luma}, dominant colors {'/'.join(rgb_stats['dominant_hex_colors'][:3])}."
        )
        director = (
            f"定场空镜/I2V 首帧底图：建议以 1.0→1.10x 缓推 Ken Burns 动效生成 4–6s 动态镜头，搭配同类环境底噪与轻度 LUT 统一影调；{text_tip}。"
        )
        when_use = usage or f"适合作为 {ar} 画幅的情绪建立空镜、转场呼吸镜头、金句图文底图或 AI 图生视频首帧。"
        opp = "16:9 横屏" if ar == "9:16" else ("9:16 竖屏" if ar == "16:9" else "异形画幅")
        avoid = f"严禁直接拉伸适配{opp}（需改选对应比例素材或等比中心裁切）；切勿在静止不加微动的情况下长时停留超过 3 秒以免显得呆板。"
        comp_mode = "direct_track"

    w_hi, h_hi = int(round(w * 1.15)), int(round(h * 1.15))
    ff_snip = (
        f"{FFMPEG} -loop 1 -t 5 -i '{rel}' "
        f"-vf \"scale={w_hi}:{h_hi},zoompan=z='min(zoom+0.0008,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=150:s={w}x{h}:fps=30,format=yuv420p\" "
        f"-c:v libx264 -crf 18 out_clip.mp4"
    )
    moods = (sem["mood_tags"] + ([f"{rgb_stats['color_temp_feel']}_tone"] if False else []) + ["电影氛围", "高质构图", "情绪铺垫"])[:5]
    scenes = (sem["scene_tags"] + ["定场空镜", f"{ar}底图", "I2V首帧"])[:5]
    measured = {
        "file_size_bytes": p.stat().st_size,
        "width": w,
        "height": h,
        "aspect_ratio": ar,
        "color_mode": mode,
        **rgb_stats,
    }
    return {
        "schema_version": "1.0",
        "asset_id": make_slug("01", p.name),
        "file_name": p.name,
        "relative_path": rel,
        "category": CAT_DIR,
        "subcategory": subcat,
        "asset_type": "image_backdrop",
        "summary_zh": summary_zh,
        "summary_en": summary_en,
        "ai_director_notes_zh": director,
        "when_to_use_zh": when_use,
        "avoid_when_zh": avoid,
        "narrative_role": "establishing_shot",
        "mood_tags": list(dict.fromkeys(moods))[:5],
        "scene_tags": list(dict.fromkeys(scenes))[:5],
        "genre_fit": _genre_fit_visual(ar, subcat, p.name),
        "contains_people": is_human,
        "contains_vocals": False,
        "compositing": {
            "mode": comp_mode,
            "has_alpha": False,
            "loopable": False,
            "recommended_gain_db": None,
            "ffmpeg_snippet": ff_snip,
        },
        "measured_tech": measured,
    }


def process_one(p: Path, manifest: dict[str, dict[str, Any]]) -> str:
    rel = p.relative_to(ROOT).as_posix()
    subcat = p.parent.name
    m_item = manifest.get(rel, {})
    with Image.open(p) as im:
        w, h = im.size
        mode = im.mode
        ar = aspect_ratio_str(w, h)
        # Fast downsample for RGB stats
        thumb = im.copy()
        thumb.thumbnail((180, 180))
        if mode == "RGBA":
            arr = np.asarray(thumb, dtype=np.uint8)
            rgb_stats = analyze_rgb_stats(arr[:, :, :3], arr[:, :, 3])
            rgba_layout = analyze_rgba_layout(im)
        else:
            arr = np.asarray(thumb.convert("RGB"), dtype=np.uint8)
            rgb_stats = analyze_rgb_stats(arr)
            rgba_layout = None

    if subcat.startswith("overlays_"):
        if rgba_layout is None:
            with Image.open(p) as im2:
                rgba_layout = analyze_rgba_layout(im2)
        payload = _build_overlay_meta(p, rel, subcat, m_item, w, h, ar, mode, rgb_stats, rgba_layout)
    else:
        payload = _build_backdrop_meta(p, rel, subcat, m_item, w, h, ar, mode, rgb_stats)

    write_meta_json(p, payload)
    return rel


def main() -> None:
    t0 = time.time()
    manifest = load_manifest_index()
    base = ROOT / CAT_DIR
    files = sorted([
        x for x in base.rglob("*")
        if x.is_file() and x.name != ".DS_Store" and not x.name.endswith(".meta.json")
    ])
    with ThreadPoolExecutor(max_workers=8) as ex:
        done = list(ex.map(lambda p: process_one(p, manifest), files))
    print(f"[OK] 01_images: generated {len(done)} sidecar .meta.json files in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
