#!/usr/bin/env python3
"""Generate per-asset .meta.json sidecars for 18_..24_ (294 visual & video assets)."""
import concurrent.futures
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from v13_meta_common import (
    ROOT,
    extract_midframe_colors,
    extract_zh_en_label,
    infer_tags,
    make_asset_id,
    measure_audio_sync_peak,
    measure_image,
    probe_video_ffprobe,
    write_sidecar,
)


def _vp_note(tech: Dict[str, Any]) -> str:
    vp = tech.get("transparent_viewport_bbox", [0, 0, 0, 0])
    tr = tech.get("transparent_ratio", 0.0)
    return (
        f"透明占比 {tr*100:.1f}%，实测无遮挡安全视窗 transparent_viewport_bbox={vp} "
        f"(x={vp[0]}, y={vp[1]}, w={vp[2]}, h={vp[3]})，不透明装饰区 opaque_bbox={tech.get('opaque_bbox')}。"
    )


def process_18() -> int:
    cat_dir = ROOT / "18_matched_scene_pairs_同机位昼夜气象对照场景"
    pngs = sorted(cat_dir.glob("*.png"))
    by_pair: Dict[str, Dict[str, Path]] = {}
    for p in pngs:
        m = re.match(r"^(pair_\d+)([ab])_", p.name)
        if m:
            by_pair.setdefault(m.group(1), {})[m.group(2)] = p

    def _work(p: Path) -> None:
        rel = str(p.relative_to(ROOT))
        tech = measure_image(p, compute_rgba_boxes=False)
        zh, en = extract_zh_en_label(p.name)
        m = re.match(r"^(pair_\d+)([ab])_", p.name)
        pair_key = m.group(1) if m else "pair_00"
        ab = m.group(2) if m else "a"
        other_ab = "b" if ab == "a" else "a"
        other_path = by_pair.get(pair_key, {}).get(other_ab)
        other_rel = str(other_path.relative_to(ROOT)) if other_path else ""
        pair_role = "state_a_base" if ab == "a" else "state_b_transformed"
        tech["pair_group_id"] = pair_key
        tech["pair_role"] = pair_role
        tech["paired_counterpart_path"] = other_rel
        role_zh = "A 态基准机位（初始昼/晴态）" if ab == "a" else "B 态变化机位（昼夜/气象转换态）"
        a_rel = rel if ab == "a" else other_rel
        b_rel = other_rel if ab == "a" else rel
        ff = (
            f"ffmpeg -loop 1 -t 3.5 -i '{a_rel}' -loop 1 -t 3.5 -i '{b_rel}' "
            f"-filter_complex \"[0:v][1:v]xfade=transition=fade:duration=1.2:offset=2.3,format=yuv420p\" "
            f"-r 30 -c:v libx264 {pair_key}_day_to_night.mp4"
        )
        moods, scenes, genres = infer_tags(p.name, extra_mood=["同机位对照", "延时变幻"], extra_scene=["首尾帧FL2V"])
        payload = {
            "schema_version": "1.0",
            "asset_id": make_asset_id(rel),
            "file_name": p.name,
            "relative_path": rel,
            "category": "18_matched_scene_pairs",
            "subcategory": f"matched_pair_{pair_role}",
            "asset_type": "image_plate",
            "summary_zh": f"同机位昼夜/气象对照图（{role_zh}）「{zh}」，{tech['width']}x{tech['height']}（{tech['aspect_ratio']}），配对镜像：{other_path.name if other_path else '无'}。",
            "summary_en": f"Locked-camera matched scene pair ({pair_role}: {zh}), {tech['width']}x{tech['height']} ({tech['aspect_ratio']}); paired counterpart: {other_rel}.",
            "ai_director_notes_zh": f"像素级锁定机位构图，平均亮度 {tech['mean_luma']:.2f}，主色 {', '.join(tech['dominant_hex_colors'][:3])}。强烈推荐与配对图 `{other_rel}` 作为 MiniMax H3 / LTX / Seedance 的 FL2V 首尾帧，或在时间线做同机位硬切/叠化表示时间流逝与情绪陡转。",
            "when_to_use_zh": f"作为时间流逝、昼夜交替、晴雨切换、回忆反转的同机位{'起始帧' if ab == 'a' else '终点帧'}使用。",
            "avoid_when_zh": "与配对图拼接时避免对单侧做不同比例缩放或 Ken Burns 偏移，否则会破坏像素级锁定机位错觉。",
            "narrative_role": "time_lapse_before_after_anchor",
            "mood_tags": moods,
            "scene_tags": scenes,
            "genre_fit": genres,
            "contains_people": False,
            "contains_vocals": False,
            "compositing": {
                "mode": "direct_track",
                "has_alpha": False,
                "loopable": True,
                "recommended_gain_db": None,
                "ffmpeg_snippet": ff,
            },
            "measured_tech": tech,
        }
        write_sidecar(p, payload)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(_work, pngs))
    return len(pngs)


def process_19() -> int:
    cat_dir = ROOT / "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面"
    files = sorted(p for p in cat_dir.iterdir() if p.suffix.lower() in (".png", ".mp4"))

    def _work(p: Path) -> None:
        rel = str(p.relative_to(ROOT))
        zh, en = extract_zh_en_label(p.name)
        is_vid = p.suffix.lower() == ".mp4"
        if is_vid:
            tech = probe_video_ffprobe(p)
            hexes, luma = extract_midframe_colors(p, tech["duration_sec"], is_alpha_webm=False)
            tech["dominant_hex_colors"] = hexes
            tech["mean_luma"] = luma
            w, h = tech["width"], tech["height"]
            ff = (
                f"ffmpeg -stream_loop -1 -i '{rel}' -i subject_keyed.webm "
                f"-filter_complex \"[0:v]scale={w}:{h}[bg];[bg][1:v]overlay=(W-w)/2:H-h:shortest=1\" "
                f"-c:v libx264 -pix_fmt yuv420p virtual_set_out.mp4"
            )
            subcat, atype, nrole = "virtual_set_loop_video", "video_loop", "virtual_studio_backdrop"
            sum_zh = f"{w}x{h} {tech['fps']}fps {tech['duration_sec']}s 虚拟演播厅动态循环背景「{zh}」，无缝循环，可直接承接绿幕/Alpha 抠像主体。"
            sum_en = f"{w}x{h} {tech['fps']}fps {tech['duration_sec']}s looping virtual studio backdrop ({en}) ready for keyed subject compositing."
            dir_zh = f"实测主色 {', '.join(hexes[:3])}，平均亮度 {luma:.2f}。支持 `-stream_loop -1` 无限延展，适合口播访谈、新闻科普与产品发布虚拟背景。"
            when_zh = f"将人物或3D产品透明层叠加在「{zh}」动态演播厅背景前，提升口播与测评专业度。"
            avoid_zh = "避免前景主体轮廓光色温与演播厅主光严重冲突；建议给主体边缘补轻微暗角或轮廓光匹配。"
        else:
            tech = measure_image(p, compute_rgba_boxes=False)
            w, h = tech["width"], tech["height"]
            ff = (
                f"ffmpeg -loop 1 -t 6 -i '{rel}' -i product_rgba.png "
                f"-filter_complex \"[0:v]scale={w}:{h}[bg];[bg][1:v]overlay=(W-w)/2:(H-h)/2\" "
                f"-r 30 -c:v libx264 -pix_fmt yuv420p tabletop_plate_out.mp4"
            )
            subcat, atype, nrole = "compositing_plate_still", "image_plate", "tabletop_compositing_plate"
            sum_zh = f"{w}x{h}（{tech['aspect_ratio']}）实拍级合成底板/俯拍台面「{zh}」，平均亮度 {tech['mean_luma']:.2f}，主色 {', '.join(tech['dominant_hex_colors'][:3])}。"
            sum_en = f"{w}x{h} ({tech['aspect_ratio']}) compositing plate / tabletop surface ({en}), mean luma {tech['mean_luma']:.2f}."
            dir_zh = "纯静物台面/影棚透视底板（无人像），可直接放入抠像产品图、手部展示素材或 3D 模型渲染层，叠加接触投影即可逼真融合。"
            when_zh = f"用于开箱测评、电商主图/展示视频、手作教程与桌面好物推荐的「{zh}」底层场景。"
            avoid_zh = "叠放产品时切勿省略底部接触阴影（Contact Shadow），否则会产生悬浮贴纸感。"
        moods, scenes, genres = infer_tags(p.name, extra_scene=["虚拟演播厅" if is_vid else "俯拍台面"])
        payload = {
            "schema_version": "1.0",
            "asset_id": make_asset_id(rel),
            "file_name": p.name,
            "relative_path": rel,
            "category": "19_compositing_plates_and_virtual_sets",
            "subcategory": subcat,
            "asset_type": atype,
            "summary_zh": sum_zh,
            "summary_en": sum_en,
            "ai_director_notes_zh": dir_zh,
            "when_to_use_zh": when_zh,
            "avoid_when_zh": avoid_zh,
            "narrative_role": nrole,
            "mood_tags": moods,
            "scene_tags": scenes,
            "genre_fit": genres,
            "contains_people": False,
            "contains_vocals": False,
            "compositing": {
                "mode": "direct_track",
                "has_alpha": False,
                "loopable": True,
                "recommended_gain_db": None,
                "ffmpeg_snippet": ff,
            },
            "measured_tech": tech,
        }
        write_sidecar(p, payload)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(_work, files))
    return len(files)


def process_20() -> int:
    cat_dir = ROOT / "20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库"
    files = sorted(p for p in cat_dir.iterdir() if p.suffix.lower() in (".png", ".mp4"))

    def _work(p: Path) -> None:
        rel = str(p.relative_to(ROOT))
        zh, en = extract_zh_en_label(p.name)
        if p.suffix.lower() == ".mp4":
            tech = probe_video_ffprobe(p)
            hexes, luma = extract_midframe_colors(p, tech["duration_sec"], is_alpha_webm=False)
            peak_sec, peak_dbfs = measure_audio_sync_peak(p)
            tech["dominant_hex_colors"] = hexes
            tech["mean_luma"] = luma
            tech["sync_peak_sec"] = peak_sec
            tech["audio_peak_dbfs"] = peak_dbfs
            ff = (
                f"ffmpeg -i '{rel}' -i main_program.mp4 "
                f"-filter_complex \"[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]\" "
                f"-map \"[v]\" -map \"[a]\" -c:v libx264 -pix_fmt yuv420p -c:a aac mastered_with_leader.mp4"
            )
            payload = {
                "schema_version": "1.0",
                "asset_id": make_asset_id(rel),
                "file_name": p.name,
                "relative_path": rel,
                "category": "20_color_charts_and_aspect_mattes",
                "subcategory": "sync_leader_video",
                "asset_type": "video_sync_leader",
                "summary_zh": f"{tech['width']}x{tech['height']} {tech['fps']}fps {tech['duration_sec']}s 声画同步打板片头「{zh}」，实测 1kHz 同步脉冲峰值位于 {peak_sec}s（{peak_dbfs} dBFS）。",
                "summary_en": f"{tech['width']}x{tech['height']} {tech['fps']}fps {tech['duration_sec']}s audio-video sync leader ({en}), measured audio sync peak at {peak_sec}s ({peak_dbfs} dBFS).",
                "ai_director_notes_zh": f"内含精确 1kHz 同步打板音（峰值时刻 {peak_sec}s，峰值电平 {peak_dbfs} dBFS），用于多机位/多轨合成母带验收与时间线音画延迟排查。",
                "when_to_use_zh": "放在交付审片母带前 5 秒做声画同步测试，或作为片场复古倒计时创意开场。",
                "avoid_when_zh": "公开发布到抖音/视频号正式成片前务必裁除测试打板段，避免 1kHz 提示音刺耳。",
                "narrative_role": "technical_calibration",
                "mood_tags": ["工程校准", "复古胶片", "专业母带"],
                "scene_tags": ["母带片头", "声画同步", "测试轨道"],
                "genre_fit": ["影视后期", "多轨混音", "审片母带"],
                "contains_people": False,
                "contains_vocals": False,
                "compositing": {
                    "mode": "direct_track",
                    "has_alpha": False,
                    "loopable": False,
                    "recommended_gain_db": -12.0,
                    "ffmpeg_snippet": ff,
                },
                "measured_tech": tech,
            }
        elif p.name.startswith("matte_"):
            tech = measure_image(p, compute_rgba_boxes=True)
            w, h = tech["width"], tech["height"]
            vp = tech["transparent_viewport_bbox"]
            ff = (
                f"ffmpeg -i input.mp4 -i '{rel}' "
                f"-filter_complex \"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}[bg];"
                f"[bg][1:v]overlay=0:0\" -c:v libx264 -pix_fmt yuv420p letterboxed_out.mp4"
            )
            moods, scenes, genres = infer_tags(p.name, extra_mood=["电影遮幅", "画幅包装"], extra_scene=["宽银幕压黑边"])
            payload = {
                "schema_version": "1.0",
                "asset_id": make_asset_id(rel),
                "file_name": p.name,
                "relative_path": rel,
                "category": "20_color_charts_and_aspect_mattes",
                "subcategory": "aspect_ratio_matte",
                "asset_type": "image_overlay_rgba",
                "summary_zh": f"{w}x{h} RGBA 透明中心电影画幅遮幅「{zh}」，透明视窗比例 {tech['transparent_ratio']*100:.1f}%，主画面安全视窗 {vp}。",
                "summary_en": f"{w}x{h} RGBA cinema aspect-ratio matte ({en}), transparent ratio {tech['transparent_ratio']*100:.1f}%, unobstructed viewport bbox {vp}.",
                "ai_director_notes_zh": _vp_note(tech) + " 将主体画面焦点与字幕严格约束在 `transparent_viewport_bbox` 内，直接顶轨 Alpha 覆盖即可秒出院线/胶片画幅感。",
                "when_to_use_zh": f"叠加在时间线最顶层，快速赋予成片「{zh}」电影宽银幕、胶片片门或竖屏分格画幅边界。",
                "avoid_when_zh": "请勿将重要人物双眼或核心字幕排布在透明视窗之外，以免被黑边/片门遮挡。",
                "narrative_role": "aspect_framing_matte",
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
        else:
            tech = measure_image(p, compute_rgba_boxes=False)
            w, h = tech["width"], tech["height"]
            ff = (
                f"ffmpeg -loop 1 -t 3 -i '{rel}' -vf \"lut3d=file='grade.cube'\" "
                f"-frames:v 1 lut_calibration_check.png"
            )
            payload = {
                "schema_version": "1.0",
                "asset_id": make_asset_id(rel),
                "file_name": p.name,
                "relative_path": rel,
                "category": "20_color_charts_and_aspect_mattes",
                "subcategory": "calibration_chart_still",
                "asset_type": "calibration_chart",
                "summary_zh": f"{w}x{h} 广播级色彩/灰阶/分辨率校准基准图「{zh}」，用于示波器校色、LUT 验证与缩放锐度检测。",
                "summary_en": f"{w}x{h} broadcast color/exposure/sharpness calibration chart ({en}) for LUT verification and scope checks.",
                "ai_director_notes_zh": f"标准校准参考图，实测主色 {', '.join(tech['dominant_hex_colors'][:4])}，平均亮度 {tech['mean_luma']:.2f}。可在套用 06_ LUT 或 25_ 着色器前后做 A/B 波形对比。",
                "when_to_use_zh": "用于校验 LUT 偏色、灰阶动态范围裁切、视频编码器色彩矩阵（Rec.709）或显示器还原准确度。",
                "avoid_when_zh": "仅作工程校色与片头测试卡使用，切勿误留于正式剧情正片之中。",
                "narrative_role": "technical_calibration",
                "mood_tags": ["工程校准", "色彩基准", "客观测试"],
                "scene_tags": ["示波器校准", "LUT验证", "编码测试"],
                "genre_fit": ["影视后期", "调色工程", "质检流水线"],
                "contains_people": False,
                "contains_vocals": False,
                "compositing": {
                    "mode": "direct_track",
                    "has_alpha": False,
                    "loopable": True,
                    "recommended_gain_db": None,
                    "ffmpeg_snippet": ff,
                },
                "measured_tech": tech,
            }
        write_sidecar(p, payload)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(_work, files))
    return len(files)


def process_21() -> int:
    cat_dir = ROOT / "21_cover_and_thumbnail_templates_高点击率封面模板与安全区"
    pngs = sorted(cat_dir.glob("*.png"))

    def _work(p: Path) -> None:
        rel = str(p.relative_to(ROOT))
        tech = measure_image(p, compute_rgba_boxes=True)
        zh, en = extract_zh_en_label(p.name)
        w, h = tech["width"], tech["height"]
        vp = tech["transparent_viewport_bbox"]
        is_safe = p.name.startswith("safe_")
        if is_safe:
            subcat, nrole = "safe_zone_guide_rgba", "ui_safe_zone_reference"
            sum_zh = f"{w}x{h}（{tech['aspect_ratio']}）RGBA 平台 UI 安全区/构图参考遮罩「{zh}」，安全无遮挡核心区 {vp}。"
            sum_en = f"{w}x{h} ({tech['aspect_ratio']}) RGBA platform UI safe-zone / composition guide ({en}), unobstructed safe bbox {vp}."
            dir_zh = _vp_note(tech) + " 仅在排版检查阶段叠放于顶层确认标题与主体不落入平台按钮/评论区；最终导出成片前必须隐藏或移除本参考层！"
            when_zh = f"在抖音/视频号/小红书/B站/YouTube 封面或竖屏成片排版时，临时开启「{zh}」避让平台 UI 控件。"
            avoid_zh = "严禁将安全区红框/参考线直接渲染进最终对外发布的视频或封面图中！"
            ff = (
                f"ffmpeg -i draft_frame.png -i '{rel}' -filter_complex \"overlay=0:0\" "
                f"safezone_qa_preview.png  # QA check only; remove guide layer before final export"
            )
        else:
            subcat, nrole = "cover_frame_rgba", "thumbnail_packaging_frame"
            sum_zh = f"{w}x{h}（{tech['aspect_ratio']}）RGBA 高点击率无字空白封面装饰框「{zh}」，中心留白视窗 {vp}，可直接叠底图与标题。"
            sum_en = f"{w}x{h} ({tech['aspect_ratio']}) RGBA text-free cover/thumbnail frame ({en}), central clear viewport bbox {vp}."
            dir_zh = _vp_note(tech) + " 主色 " + ", ".join(tech["dominant_hex_colors"][:3]) + "；AI 封面合成器可直接将主体画面铺在底层并将大字标题排版于 `transparent_viewport_bbox` 内。"
            when_zh = f"用于批量生成「{zh}」风格短视频封面、专栏头图与剧集海报，无需手工抠边。"
            avoid_zh = "标题字号过大超出 `transparent_viewport_bbox` 会压到边框纹饰；若画幅与底图不一致请先裁切底图匹配分辨率。"
            ff = (
                f"ffmpeg -i bg_keyframe.png -i '{rel}' "
                f"-filter_complex \"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}[bg];"
                f"[bg][1:v]overlay=0:0\" cover_composed.png"
            )
        moods, scenes, genres = infer_tags(p.name, extra_mood=["封面包装" if not is_safe else "安全区质检"])
        payload = {
            "schema_version": "1.0",
            "asset_id": make_asset_id(rel),
            "file_name": p.name,
            "relative_path": rel,
            "category": "21_cover_and_thumbnail_templates",
            "subcategory": subcat,
            "asset_type": "image_overlay_rgba",
            "summary_zh": sum_zh,
            "summary_en": sum_en,
            "ai_director_notes_zh": dir_zh,
            "when_to_use_zh": when_zh,
            "avoid_when_zh": avoid_zh,
            "narrative_role": nrole,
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

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(_work, pngs))
    return len(pngs)


def _process_overlay_video_folder(
    dir_name: str,
    cat_key: str,
    subcat_prefix: str,
    narrative_role: str,
    loopable: bool,
    extra_moods: List[str],
    extra_scenes: List[str],
    measure_audio_peak_on_mp4: bool = False,
) -> int:
    cat_dir = ROOT / dir_name
    vids = sorted(p for p in cat_dir.iterdir() if p.suffix.lower() in (".mp4", ".webm"))
    stems_map: Dict[str, Dict[str, Path]] = {}
    for v in vids:
        stems_map.setdefault(v.stem, {})[v.suffix.lower()] = v

    def _work(p: Path) -> None:
        rel = str(p.relative_to(ROOT))
        zh, en = extract_zh_en_label(p.name)
        is_webm = p.suffix.lower() == ".webm"
        tech = probe_video_ffprobe(p)
        hexes, luma = extract_midframe_colors(p, tech["duration_sec"], is_alpha_webm=is_webm)
        tech["dominant_hex_colors"] = hexes
        tech["mean_luma"] = luma
        other_ext = ".mp4" if is_webm else ".webm"
        comp = stems_map.get(p.stem, {}).get(other_ext)
        if comp:
            tech["companion_file_path"] = str(comp.relative_to(ROOT))
        peak_sec, peak_dbfs = (None, None)
        if measure_audio_peak_on_mp4 and tech["has_audio"]:
            peak_sec, peak_dbfs = measure_audio_sync_peak(p)
            tech["sync_peak_sec"] = peak_sec
            tech["audio_peak_dbfs"] = peak_dbfs

        w, h, fps, dur = tech["width"], tech["height"], tech["fps"], tech["duration_sec"]
        if is_webm:
            mode = "alpha_over"
            has_alpha = True
            atype = "video_overlay_alpha"
            subcat = f"{subcat_prefix}_alpha_webm"
            ff = (
                f"ffmpeg -i main.mp4 -c:v libvpx-vp9 -i '{rel}' "
                f"-filter_complex \"[1:v]scale={w}:{h}[ov];[0:v][ov]overlay=0:0:shortest=0\" "
                f"-c:v libx264 -pix_fmt yuv420p out_alpha_over.mp4"
            )
            mode_note = "VP9 原生透明通道（yuva420p/alpha_mode=1），FFmpeg 读取时务必在 `-i` 前指定 `-c:v libvpx-vp9` 以保留 Alpha 透明叠加。"
        else:
            mode = "screen_blend"
            has_alpha = False
            atype = "video_overlay"
            subcat = f"{subcat_prefix}_mp4"
            ff = (
                f"ffmpeg -i main.mp4 -i '{rel}' "
                f"-filter_complex \"[1:v]scale=iw:ih[ov];[0:v][ov]blend=all_mode=screen:all_opacity=0.92\" "
                f"-c:v libx264 -pix_fmt yuv420p out_screen.mp4"
            )
            mode_note = "纯黑底 H.264 MP4，推荐使用滤色（Screen）混合模式叠加" + (
                f"；同目录另有透明通道版本 `{comp.name}` 可直接 Alpha 叠加。" if comp else "。"
            )
        audio_note = (
            f" 内置同步音效，实测峰值位于 {peak_sec}s（{peak_dbfs} dBFS），建议混音增益 -6.0 dB。"
            if peak_sec is not None else ""
        )
        moods, scenes, genres = infer_tags(p.name, extra_mood=extra_moods, extra_scene=extra_scenes)
        payload = {
            "schema_version": "1.0",
            "asset_id": make_asset_id(rel),
            "file_name": p.name,
            "relative_path": rel,
            "category": cat_key,
            "subcategory": subcat,
            "asset_type": atype,
            "summary_zh": f"{w}x{h} {fps}fps {dur}s {'透明通道 WebM' if is_webm else '黑底滤色 MP4'}动效「{zh}」，合成模式 {mode}。{audio_note.strip()}",
            "summary_en": f"{w}x{h} {fps}fps {dur}s {'alpha WebM' if is_webm else 'black-backed MP4'} motion overlay ({en}), compositing mode {mode}" + (f", audio sync peak {peak_sec}s." if peak_sec is not None else "."),
            "ai_director_notes_zh": f"{mode_note}{audio_note} 中段主色 {', '.join(hexes[:3])}，平均亮度 {luma:.2f}。",
            "when_to_use_zh": f"叠加于主视频轨道上方呈现「{zh}」，提升信息视觉化层次或镜头立体感。",
            "avoid_when_zh": "在极亮纯白背景上使用黑底 MP4 滤色模式会降低对比度，亮底画面请优先改用带 Alpha 的 WebM 版本或先压暗底层。",
            "narrative_role": narrative_role,
            "mood_tags": moods,
            "scene_tags": scenes,
            "genre_fit": genres,
            "contains_people": False,
            "contains_vocals": False,
            "compositing": {
                "mode": mode,
                "has_alpha": has_alpha,
                "loopable": loopable,
                "recommended_gain_db": -6.0 if tech["has_audio"] else None,
                "ffmpeg_snippet": ff,
            },
            "measured_tech": tech,
        }
        write_sidecar(p, payload)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(_work, vids))
    return len(vids)


def process_23_pngs() -> int:
    cat_dir = ROOT / "23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层"
    pngs = sorted(cat_dir.glob("*.png"))

    def _work(p: Path) -> None:
        rel = str(p.relative_to(ROOT))
        tech = measure_image(p, compute_rgba_boxes=True)
        zh, en = extract_zh_en_label(p.name)
        w, h = tech["width"], tech["height"]
        vp = tech["transparent_viewport_bbox"]
        ff = (
            f"ffmpeg -i main.mp4 -loop 1 -i '{rel}' "
            f"-filter_complex \"[1:v]scale={w}:{h}[fg];[0:v][fg]overlay=0:0:shortest=1\" "
            f"-c:v libx264 -pix_fmt yuv420p depth_parallax_out.mp4"
        )
        moods, scenes, genres = infer_tags(p.name, extra_mood=["景深层次", "前景虚化"], extra_scene=["镜头光学遮挡"])
        payload = {
            "schema_version": "1.0",
            "asset_id": make_asset_id(rel),
            "file_name": p.name,
            "relative_path": rel,
            "category": "23_foreground_bokeh_and_lens_overlays",
            "subcategory": "foreground_bokeh_rgba",
            "asset_type": "image_overlay_rgba",
            "summary_zh": f"{w}x{h}（{tech['aspect_ratio']}）RGBA 透明前景虚化/光学遮挡层「{zh}」，透明视窗比例 {tech['transparent_ratio']*100:.1f}%，主体无遮挡窗口 {vp}。",
            "summary_en": f"{w}x{h} ({tech['aspect_ratio']}) RGBA foreground bokeh/optical lens overlay ({en}), transparent ratio {tech['transparent_ratio']*100:.1f}%, clear viewport {vp}.",
            "ai_director_notes_zh": _vp_note(tech) + " 叠加于主镜头上方并施加比背景快 1.3–1.8x 的轻微水平漂移，即可低成本构建电影级前后景视差（Parallax）。",
            "when_to_use_zh": f"叠加在空镜或实拍人物镜头最前景，赋予画面「{zh}」电影大光圈纵深感或 POV 主观视角。",
            "avoid_when_zh": "避免前景枝叶/百叶窗实心边缘遮挡主体人脸关键部位，请核对 `transparent_viewport_bbox` 后再定位主体。",
            "narrative_role": "foreground_depth_parallax",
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

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(_work, pngs))
    return len(pngs)


def main() -> None:
    c18 = process_18()
    c19 = process_19()
    c20 = process_20()
    c21 = process_21()
    c22 = _process_overlay_video_folder(
        "22_infographic_and_data_videos_数据图表与科普动效视频",
        "22_infographic_and_data_videos",
        "infographic_video",
        "data_visualization_overlay",
        False,
        ["数据可视化", "信息清晰"],
        ["科普图表", "财经解说"],
        measure_audio_peak_on_mp4=False,
    )
    c23p = process_23_pngs()
    c23v = _process_overlay_video_folder(
        "23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层",
        "23_foreground_bokeh_and_lens_overlays",
        "foreground_bokeh_video",
        "foreground_depth_parallax",
        True,
        ["动态散景", "景深层次"],
        ["前景虚化动态层"],
        measure_audio_peak_on_mp4=False,
    )
    c24 = _process_overlay_video_folder(
        "24_callout_and_kinetic_cards_动态信息卡与标注贴片",
        "24_callout_and_kinetic_cards",
        "callout_card_video",
        "kinetic_callout_annotation",
        False,
        ["弹窗标注", "强节奏提示"],
        ["步骤引导", "要点高亮"],
        measure_audio_peak_on_mp4=True,
    )
    total = c18 + c19 + c20 + c21 + c22 + c23p + c23v + c24
    print(
        f"[v13_meta_18_24_visuals] DONE: 18_={c18}, 19_={c19}, 20_={c20}, "
        f"21_={c21}, 22_={c22}, 23_={c23p+c23v}, 24_={c24}, subtotal={total}"
    )


if __name__ == "__main__":
    main()
