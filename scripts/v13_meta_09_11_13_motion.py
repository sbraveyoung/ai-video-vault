#!/usr/bin/env python3
"""Generate per-asset AI-editing sidecar metadata (.meta.json) for:
- 09_motion_backgrounds_动态循环背景视频/ (36 MP4 files)
- 11_motion_graphics_动态包装与片头组件/ (36 MP4 + 16 Alpha WebM = 52 files)
- 13_3d_turntables_3D模型动态旋转视频/ (36 MP4 + 12 Alpha WebM = 48 files)
Total: 136 sidecar metadata files.
"""
from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from v13_meta_03_04_vfx import (
    FFMPEG,
    ROOT,
    analyze_video_frame,
    classify_semantics,
    measure_audio_peak,
    probe_video,
    split_tokens,
    temp_zh,
    write_meta,
)

D05 = ROOT / "05_3d_models_3D模型"
D09 = ROOT / "09_motion_backgrounds_动态循环背景视频"
D11 = ROOT / "11_motion_graphics_动态包装与片头组件"
D13 = ROOT / "13_3d_turntables_3D模型动态旋转视频"

TURN_TO_MODEL: dict[str, tuple[str, str]] = {
    "turn_01": ("model_33", "orbit"), "turn_02": ("model_23", "orbit"),
    "turn_03": ("model_25", "orbit"), "turn_04": ("model_24", "orbit"),
    "turn_05": ("model_30", "orbit"), "turn_06": ("model_41", "orbit"),
    "turn_07": ("model_27", "orbit"), "turn_08": ("model_37", "orbit"),
    "turn_09": ("model_43", "orbit"), "turn_10": ("model_26", "orbit"),
    "turn_11": ("model_28", "orbit"), "turn_12": ("model_32", "orbit"),
    "turn_13": ("model_34", "orbit"), "turn_14": ("model_35", "orbit"),
    "turn_15": ("model_36", "orbit"), "turn_16": ("model_38", "orbit"),
    "turn_17": ("model_39", "orbit"), "turn_18": ("model_40", "orbit"),
    "turn_19": ("model_42", "orbit"), "turn_20": ("model_44", "orbit"),
    "turn_21": ("model_45", "orbit"), "turn_22": ("model_47", "orbit"),
    "turn_23": ("model_48", "orbit"), "turn_24": ("model_52", "orbit"),
    "turn_25": ("model_57", "orbit"), "turn_26": ("model_58", "dolly_orbit"),
    "turn_27": ("model_59", "orbit"), "turn_28": ("model_60", "tunnel_fly"),
    "turn_29": ("model_61", "orbit"), "turn_30": ("model_62", "dolly_orbit"),
    "turn_31": ("model_63", "orbit"), "turn_32": ("model_64", "orbit"),
    "turn_33": ("model_65", "orbit"), "turn_34": ("model_66", "orbit"),
    "turn_35": ("model_67", "orbit"), "turn_36": ("model_68", "dolly_orbit"),
}

MG_LOOP_KEYWORDS = ("频谱", "声波", "HUD", "遥测", "齿孔", "光环", "边框", "取景器")


def build_model_index() -> dict[str, dict[str, str]]:
    idx: dict[str, dict[str, str]] = {}
    for p in sorted(D05.iterdir()):
        if not p.is_file():
            continue
        m = re.match(r"^(model_\d+)_", p.name)
        if not m:
            continue
        k = m.group(1)
        if p.name.endswith(".glb"):
            idx.setdefault(k, {})["glb"] = p.relative_to(ROOT).as_posix()
        elif p.name.endswith("_preview.png"):
            idx.setdefault(k, {})["preview_png"] = p.relative_to(ROOT).as_posix()
    return idx


def process_09_mbg(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    prefix, zh, en = split_tokens(path.stem)
    tech = probe_video(path)
    tech.update(analyze_video_frame(path, tech["duration_sec"] * 0.5, False, ignore_dark_bg=False))
    moods, scenes, genres, style_zh = classify_semantics(path.name, tech["aspect_ratio"])
    ar, dur = tech["aspect_ratio"], tech["duration_sec"]
    colors = "、".join(tech["dominant_hex_colors"][:3])
    is_bright = tech["mean_luma"] >= 145.0
    text_tip = "背景亮度较高，前景字幕建议选深色字体或叠加 35% 暗色蒙版确保可读性" if is_bright else "暗调/中暗调底板衬字清晰，可直接叠放白/金色标题、数据图表与抠像主体"
    snippet = (
        f'{FFMPEG} -stream_loop -1 -i "{rel}" -i fg_title.png '
        f'-filter_complex "[0:v]trim=duration=18,setpts=PTS-STARTPTS[bg];[bg][1:v]overlay=(W-w)/2:(H-h)/2[v]" '
        f'-map "[v]" -t 18 -c:v libx264 -pix_fmt yuv420p out_bg_loop.mp4'
    )
    payload = {
        "schema_version": "1.0",
        "asset_id": f"{prefix}_mp4",
        "file_name": path.name,
        "relative_path": rel,
        "category": "09_motion_backgrounds_动态循环背景视频",
        "subcategory": "seamless_loop_background",
        "asset_type": "video_motion_background",
        "summary_zh": f"{ar} {tech['fps']:.0f}fps {dur}s 无缝循环动态背景「{zh}」（{style_zh}），纯画面零人像无字，主色调 {colors}（平均亮度 {tech['mean_luma']}，{temp_zh(tech['color_temp_feel'])}）。",
        "summary_en": f"{ar} {tech['fps']:.0f}fps {dur}s seamless looping motion background '{en}' (dominant colors {', '.join(tech['dominant_hex_colors'][:3])}, luma {tech['mean_luma']}, {tech['color_temp_feel']}).",
        "ai_director_notes_zh": f"置于视频最底层（V1 轨），通过 -stream_loop -1 无缝循环延展至任意时长；{text_tip}。",
        "when_to_use_zh": f"适合 {ar} 标题片头垫底、章节过渡卡、金句字幕板、数据科普图表背景、产品/3D 旋转道具展演舞台。",
        "avoid_when_zh": f"勿使用滤色模式叠加（本素材为全画幅不透明底板，应直放底轨）；{ar} 竖/横比例切勿直接拉伸至相反画幅。",
        "narrative_role": "looping_background_plate",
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
            "ffmpeg_snippet": snippet,
        },
        "measured_tech": tech,
    }
    write_meta(path, payload)
    return rel


def process_11_mg(path: Path, companions: dict[str, dict[str, str]]) -> str:
    rel = path.relative_to(ROOT).as_posix()
    prefix, zh, en = split_tokens(path.stem)
    is_webm = path.suffix.lower() == ".webm"
    tech = probe_video(path)
    tech.update(analyze_video_frame(path, tech["duration_sec"] * 0.5, is_webm, ignore_dark_bg=not is_webm))
    if tech["has_audio"]:
        tech.update(measure_audio_peak(path))
    pair = companions.get(prefix, {})
    if is_webm and "mp4" in pair:
        tech["companion_mp4_path"] = pair["mp4"]
    elif (not is_webm) and "webm" in pair:
        tech["companion_webm_path"] = pair["webm"]
    moods, scenes, genres, style_zh = classify_semantics(path.name, tech["aspect_ratio"])
    ar, dur = tech["aspect_ratio"], tech["duration_sec"]
    loopable = any(k in path.name for k in MG_LOOP_KEYWORDS)
    colors = "、".join(tech["dominant_hex_colors"][:3])
    if is_webm:
        mode, has_alpha, subcat, atype = "alpha_over", True, "motion_graphic_alpha_webm", "video_motion_graphic_alpha"
        snippet = (
            f'{FFMPEG} -i base.mp4 -c:v libvpx-vp9 -i "{rel}" '
            f'-filter_complex "[0:v][1:v]overlay=0:0:shortest=1:format=auto[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_mg.mp4'
        )
        mode_zh = f"VP9 透明通道版（实测中帧透明占比 {round(tech.get('midframe_transparent_ratio', 0.0)*100, 1)}%），免抠直接叠字/叠画面"
    else:
        mode, has_alpha, subcat, atype = "screen_blend", False, "motion_graphic_screen_mp4", "video_motion_graphic"
        snippet = (
            f'{FFMPEG} -i base.mp4 -i "{rel}" '
            f'-filter_complex "[0:v][1:v]blend=all_mode=screen:shortest=1[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_mg.mp4'
        )
        mode_zh = f"黑底滤色叠加版（Screen 去黑底）" + (f"，如需不透明暗色底框/精确遮挡优先改用透明伴侣 {pair['webm']}" if "webm" in pair else "")
    payload = {
        "schema_version": "1.0",
        "asset_id": f"{prefix}_{'webm' if is_webm else 'mp4'}",
        "file_name": path.name,
        "relative_path": rel,
        "category": "11_motion_graphics_动态包装与片头组件",
        "subcategory": subcat,
        "asset_type": atype,
        "summary_zh": f"{ar} {tech['fps']:.0f}fps {dur}s 空白可填字动态包装组件「{zh}」（{style_zh}），{mode_zh}；主色 {colors}（平均亮度 {tech['mean_luma']}，{temp_zh(tech['color_temp_feel'])}）。",
        "summary_en": f"{ar} {tech['fps']:.0f}fps {dur}s motion graphic '{en}' (mode={mode}, loopable={loopable}, colors {', '.join(tech['dominant_hex_colors'][:3])}).",
        "ai_director_notes_zh": f"组件预留干净空白视觉槽位，可结合 FFmpeg drawtext 或 ASS 字幕层动态写入标题/章节名/数据；{'解码 VP9 透明层须在 -i 前显式指定 -c:v libvpx-vp9。' if is_webm else '若组件含半透明磨砂/遮幅结构，建议优先搭配同款 .webm 透明版保留实心暗底。'}",
        "when_to_use_zh": f"适合 {ar} 影片开场倒计时、人物/话题空白字幕条、章节划分、进度指示、音频可视化或收尾定版。",
        "avoid_when_zh": f"避免把 {ar} 包装直接拉变形用于相反画幅；空白字幕条/底卡请确保字号不超出安全区边界。",
        "narrative_role": "hud_or_frame_loop" if loopable else "editorial_packaging_cue",
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": mode,
            "has_alpha": has_alpha,
            "loopable": loopable,
            "recommended_gain_db": -10.0 if tech["has_audio"] else None,
            "ffmpeg_snippet": snippet,
        },
        "measured_tech": tech,
    }
    write_meta(path, payload)
    return rel


def process_13_turn(
    path: Path, companions: dict[str, dict[str, str]], model_index: dict[str, dict[str, str]]
) -> str:
    rel = path.relative_to(ROOT).as_posix()
    prefix, zh, _ = split_tokens(path.stem)
    is_webm = path.suffix.lower() == ".webm"
    tech = probe_video(path)
    tech.update(analyze_video_frame(path, tech["duration_sec"] * 0.5, is_webm, ignore_dark_bg=not is_webm))
    pair = companions.get(prefix, {})
    if is_webm and "mp4" in pair:
        tech["companion_mp4_path"] = pair["mp4"]
    elif (not is_webm) and "webm" in pair:
        tech["companion_webm_path"] = pair["webm"]

    src_model_id, cam_mode = TURN_TO_MODEL.get(prefix, ("", "orbit"))
    tech["camera_motion"] = cam_mode
    src_info = model_index.get(src_model_id, {})
    if "glb" in src_info:
        tech["source_model_glb_path"] = src_info["glb"]
        en_m = re.search(r"_([A-Za-z][A-Za-z0-9]+)\.glb$", src_info["glb"])
        en_name = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", en_m.group(1)) if en_m else prefix
    else:
        en_name = prefix
    if "preview_png" in src_info:
        tech["source_model_preview_png"] = src_info["preview_png"]

    moods, scenes, genres, style_zh = classify_semantics(path.name + " " + en_name, "1:1")
    dur = tech["duration_sec"]
    colors = "、".join(tech["dominant_hex_colors"][:3])
    cam_zh = {"orbit": "360°无缝水平环绕旋转", "dolly_orbit": "推进环绕建筑漫游", "tunnel_fly": "隧道纵深穿梭循环"}.get(cam_mode, "360°旋转")
    if is_webm:
        mode, has_alpha, subcat, atype = "alpha_over", True, "turntable_3d_alpha_webm", "video_3d_turntable_alpha"
        snippet = (
            f'{FFMPEG} -i base.mp4 -stream_loop -1 -c:v libvpx-vp9 -i "{rel}" '
            f'-filter_complex "[1:v]scale=540:540[obj];[0:v][obj]overlay=(W-w)/2:(H-h)/2:shortest=1:format=auto[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_3d_overlay.mp4'
        )
        mode_zh = f"VP9 透明通道直叠版（实测中帧透明占比 {round(tech.get('midframe_transparent_ratio', 0.0)*100, 1)}%），可免抠悬浮叠于任意横竖屏画面"
    else:
        mode, has_alpha, subcat, atype = "screen_blend", False, "turntable_3d_screen_mp4", "video_3d_turntable"
        snippet = (
            f'{FFMPEG} -i base.mp4 -stream_loop -1 -i "{rel}" '
            f'-filter_complex "[1:v]scale=540:540,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black[obj];[0:v][obj]blend=all_mode=screen:shortest=1[v]" '
            f'-map "[v]" -c:v libx264 -pix_fmt yuv420p out_3d_overlay.mp4'
        )
        mode_zh = f"纯黑底色版（支持滤色叠加或直接居中展示）" + (f"；如需完全不透明实体质感叠加优先使用透明伴侣 {pair['webm']}" if "webm" in pair else "")

    payload = {
        "schema_version": "1.0",
        "asset_id": f"{prefix}_{'webm' if is_webm else 'mp4'}",
        "file_name": path.name,
        "relative_path": rel,
        "category": "13_3d_turntables_3D模型动态旋转视频",
        "subcategory": subcat,
        "asset_type": atype,
        "summary_zh": f"1:1 ({tech['width']}×{tech['height']}) {tech['fps']:.0f}fps {dur}s 三维模型{cam_zh}视频「{zh}」（{style_zh}），{mode_zh}；主色 {colors}，关联三维源文件 {src_info.get('glb', '无')}。",
        "summary_en": f"1:1 {tech['width']}x{tech['height']} {dur}s seamless {cam_mode} 3D turntable '{en_name}' (mode={mode}, colors {', '.join(tech['dominant_hex_colors'][:3])}, source GLB: {src_info.get('glb', 'n/a')}).",
        "ai_director_notes_zh": f"无需启动三维渲染软件即可通过 -stream_loop -1 循环拖入 9:16 或 16:9 时间线充当悬浮 3D 道具/视觉锚点；{'FFmpeg 叠加透明 WebM 须在 -i 前加 -c:v libvpx-vp9。' if is_webm else '暗背景画面可直接滤色叠放，亮背景画面建议以画中画框展示或换用透明 WebM 版。'}",
        "when_to_use_zh": f"适合「{style_zh}」知识科普道具特写、剧情关键信物展示、电商展台视觉中心或赛博/古风片头元素。",
        "avoid_when_zh": "1:1 方形素材切勿直接拉伸铺满 16:9 或 9:16 全屏（应按等比缩放居中或置于黄金分割偏侧作为悬浮道具）。",
        "narrative_role": "3d_prop_turntable_loop",
        "mood_tags": moods,
        "scene_tags": scenes,
        "genre_fit": genres,
        "contains_people": False,
        "contains_vocals": False,
        "compositing": {
            "mode": mode,
            "has_alpha": has_alpha,
            "loopable": True,
            "recommended_gain_db": None,
            "ffmpeg_snippet": snippet,
        },
        "measured_tech": tech,
    }
    write_meta(path, payload)
    return rel


def main() -> None:
    files09 = sorted(p for p in D09.iterdir() if p.is_file() and p.suffix.lower() == ".mp4")
    files11 = sorted(p for p in D11.iterdir() if p.is_file() and p.suffix.lower() in (".mp4", ".webm"))
    files13 = sorted(p for p in D13.iterdir() if p.is_file() and p.suffix.lower() in (".mp4", ".webm"))

    comp11: dict[str, dict[str, str]] = {}
    for p in files11:
        m = re.match(r"^(mg_\d+)_", p.name)
        if m:
            comp11.setdefault(m.group(1), {})[p.suffix.lower().lstrip(".")] = p.relative_to(ROOT).as_posix()

    comp13: dict[str, dict[str, str]] = {}
    for p in files13:
        m = re.match(r"^(turn_\d+)_", p.name)
        if m:
            comp13.setdefault(m.group(1), {})[p.suffix.lower().lstrip(".")] = p.relative_to(ROOT).as_posix()

    model_index = build_model_index()
    with ThreadPoolExecutor(max_workers=8) as ex:
        r09 = list(ex.map(process_09_mbg, files09))
        r11 = list(ex.map(lambda p: process_11_mg(p, comp11), files11))
        r13 = list(ex.map(lambda p: process_13_turn(p, comp13, model_index), files13))
    print(f"[v13_meta_09_11_13_motion] Generated {len(r09)} for 09_, {len(r11)} for 11_, {len(r13)} for 13_ (total {len(r09)+len(r11)+len(r13)}).")


if __name__ == "__main__":
    main()
