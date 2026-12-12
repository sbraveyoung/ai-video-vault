#!/usr/bin/env python3
"""Build vertical 9:16 AI edit recipes recipe_21..30.edit.json inside
26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes/.

Leverages categories 18_, 19_, 20_, 22_, 23_, 24_, 28_, 29_, 30_, and 31_.
Resolves every path dynamically from disk and enforces zero-people / zero-vocals.
"""
from __future__ import annotations

import glob
import json
from pathlib import Path
from typing import Any

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
RECIPES_DIR = ROOT / "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库" / "recipes"

C02_DRUM = "02_audio_音频素材/rhythm_drums_卡点鼓组与节拍循环"
C02_AMB = "02_audio_音频素材/ambience_自然环境底噪"
C02_SFX = "02_audio_音频素材/sfx_高频音效"
C02_STING = "02_audio_音频素材/stingers_and_logos_片头片尾音效标识"
C03 = "03_transitions_视频转场"
C06 = "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE"
C08 = "08_broll_videos_动态自然空镜视频"
C09 = "09_motion_backgrounds_动态循环背景视频"
C12 = "12_subtitle_styles_and_presets_字幕样式与剪辑预设"
C18 = "18_matched_scene_pairs_同机位昼夜气象对照场景"
C19 = "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面"
C20 = "20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库"
C22 = "22_infographic_and_data_videos_数据图表与科普动效视频"
C23 = "23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层"
C24 = "24_callout_and_kinetic_cards_动态信息卡与标注贴片"
C28 = "28_genre_sound_kits_and_mixes_分题材成套配乐混音包"
C29 = "29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板"
C30 = "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡"
C31 = "31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件"


def rp(folder: str, prefix: str, ext: str = "") -> str:
    base = ROOT / folder
    matches = sorted(
        f for f in base.iterdir()
        if f.is_file() and not f.name.endswith(".meta.json")
        and f.name.startswith(prefix) and (not ext or f.name.endswith(ext))
    )
    if not matches:
        raise FileNotFoundError(f"No asset in {folder} matching {prefix}*{ext}")
    chosen = matches[0]
    mp = Path(f"{chosen}.meta.json")
    if mp.is_file():
        md = json.loads(mp.read_text(encoding="utf-8"))
        if md.get("contains_people") or md.get("contains_vocals"):
            raise ValueError(f"Disallowed people/vocals asset: {chosen}")
    return chosen.relative_to(ROOT).as_posix()


def rig_slots(rig_prefix: str) -> list[dict[str, Any]]:
    rel = rp(C29, rig_prefix, ".mp4")
    md = json.loads((ROOT / f"{rel}.meta.json").read_text(encoding="utf-8"))
    return list(md["measured_tech"]["slot_bboxes_px"])


def slot_ov(path: str, slot: dict[str, Any], start: float, end: float, loop: bool = True) -> dict[str, Any]:
    return {
        "path": path, "mode": "direct_track", "start": start, "end": end,
        "x": int(slot["x"]), "y": int(slot["y"]),
        "width": int(slot["w"]), "height": int(slot["h"]),
        "scale_mode": "cover", "opacity": 1.0, "loop": loop,
    }


def make_base(rid: str, zh: str, en: str, genre: str, dz: str, de: str, lut: str | None = None, lut_i: float = 0.65) -> dict[str, Any]:
    doc: dict[str, Any] = {
        "schema_version": "1.0",
        "recipe_id": rid,
        "title_zh": zh,
        "title_en": en,
        "genre": genre,
        "description_zh": dz,
        "description_en": de,
        "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
        "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.3, "fade_out": 0.5},
    }
    if lut:
        doc["global_lut"] = {"path": lut, "intensity": lut_i}
    return doc


def build_recipes() -> dict[str, dict[str, Any]]:
    recs: dict[str, dict[str, Any]] = {}

    # recipe_21 (Rendered -> ai_cut_05): Cyber Day/Night Dual-Screen Split + Bumper + Voice-Pocket + AV Trans
    s21 = rig_slots("rig_01_")
    r21 = make_base(
        "recipe_21_cyber_daynight_multiscreen",
        "竖屏双屏对比赛博昼夜变幻（9:16）",
        "Vertical Dual-Screen Cyber Day-to-Night PIP (9:16)",
        "cyberpunk_multiscreen_9x16",
        "30_赛博故障开场卡+18_同机位黄昏至赛博雨夜变幻+29_上下双屏霓虹分屏实装双路素材+23_透明雨滴前景+30_下集预告片尾+28_赛博人声槽60s混音+31_帧级同步赛博转场。",
        "Cyber glitch opener (30_), matched dusk-to-neon city pair (18_), live 2-panel neon split rig (29_) with dual pixel-exact slot feeds, glass rain streaks (23_), Douyin next-ep endcard (30_), 60s voice-pocket bed (28_), and sub-frame AV transition (31_).",
        rp(C06, "lut_96_", ".cube"), 0.55,
    )
    r21["shots"] = [
        {"id": "open", "path": rp(C30, "bumper_07_", ".mp4"), "duration": 2.8,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_02_", ".mp4"), "micro_xfade": 0.10, "use_audio": True, "audio_gain_db": -8.0}},
        {"id": "dusk", "path": rp(C18, "pair_07a_", ".png"), "duration": 3.4, "ken_burns": "zoom_in", "zoom_amount": 0.09,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.9}},
        {"id": "neon", "path": rp(C18, "pair_07b_", ".png"), "duration": 4.4, "ken_burns": "zoom_in", "zoom_amount": 0.09,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_01_", ".mp4"), "micro_xfade": 0.10, "use_audio": True, "audio_gain_db": -8.0}},
        {"id": "outro", "path": rp(C30, "bumper_09_", ".mp4"), "duration": 3.4},
    ]
    r21["overlays"] = [
        slot_ov(rp(C18, "pair_07a_", ".png"), s21[0], 6.4, 9.9),
        slot_ov(rp(C08, "broll_123_", ".mp4"), s21[1], 6.4, 9.9),
        {"path": rp(C29, "rig_01_", ".webm"), "mode": "alpha_over", "start": 6.4, "end": 9.9, "opacity": 0.96, "loop": True},
        {"path": rp(C23, "fg_anim_04_", ".webm"), "mode": "alpha_over", "start": 2.8, "end": 10.0, "opacity": 0.72, "loop": True},
    ]
    r21["audio"] = {
        "bgm": {"path": rp(C28, "mix_06_", ".wav"), "trim_start": 4.0, "gain_db": -4.0,
                "duck_windows": [{"start": 0.6, "end": 2.6, "duck_db": -4.0}, {"start": 6.5, "end": 9.6, "duck_db": -4.0}]},
        "sfx": [{"path": rp(C02_STING, "sting_35_", ".wav"), "at": 0.4, "align_peak": True, "gain_db": -9.0},
                {"path": rp(C02_SFX, "sfx_07_", ".wav"), "at": "cut:2", "align_peak": True, "gain_db": -10.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    r21["subtitles"] = {
        "path": rp(C12, "preset_03_", ".ass"),
        "lines": [{"start": 0.4, "end": 2.5, "style": "Main", "text": "霓虹都市 · 昼夜镜像"},
                  {"start": 6.6, "end": 9.6, "style": "Main", "text": "同机位双屏对比 · 赛博降临"}],
    }
    recs["recipe_21.edit.json"] = r21

    # recipe_22 (Rendered -> ai_cut_06): Xianxia Day/Night Ink Chapter + Bamboo Bokeh + Voice-Pocket
    r22 = make_base(
        "recipe_22_xianxia_daynight_chapter",
        "竖屏仙侠云海昼夜转章与水墨印章（9:16）",
        "Vertical Xianxia Day-to-Night Ink Chapter Story (9:16)",
        "guofeng_xianxia_9x16",
        "30_古风朱印水墨转章开场+18_仙侠云海白昼至幽蓝星穹同机位演变+23_摇曳竹枝虚化与木雕窗棂+20_竖屏柔边暗角遮幅+30_仙侠玉光定版+28_仙侠人声槽混音+31_炽焰旋涡同步转场。",
        "Ink-seal chapter bumper (30_), matched Xianxia day-to-starlit cloud-peak pair (18_), swaying bamboo bokeh & lattice overlays (23_), soft vignette matte (20_), Xianxia cloud outro (30_), voice-pocket score (28_), and AV transition (31_).",
        rp(C06, "lut_89_", ".cube"), 0.58,
    )
    r22["shots"] = [
        {"id": "chap", "path": rp(C30, "bumper_05_", ".mp4"), "duration": 3.2,
         "transition_out": {"type": "luma_matte", "path": rp(C03, "trans_41_", ".mp4"), "duration": 1.1}},
        {"id": "day", "path": rp(C18, "pair_08a_", ".png"), "duration": 4.2, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 1.1}},
        {"id": "night", "path": rp(C18, "pair_08b_", ".png"), "duration": 4.5, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_08_", ".mp4"), "micro_xfade": 0.12, "use_audio": True, "audio_gain_db": -8.5}},
        {"id": "end", "path": rp(C30, "bumper_06_", ".mp4"), "duration": 3.5},
    ]
    r22["overlays"] = [
        {"path": rp(C23, "fg_anim_01_", ".webm"), "mode": "alpha_over", "start": 2.4, "end": 6.4, "opacity": 0.78, "loop": True},
        {"path": rp(C23, "fg_15_", ".png"), "mode": "alpha_over", "start": 6.2, "end": 10.6, "opacity": 0.55},
        {"path": rp(C20, "matte_24_", ".png"), "mode": "alpha_over", "start": 0.0, "end": 14.3, "opacity": 0.85},
    ]
    r22["audio"] = {
        "bgm": {"path": rp(C28, "mix_05_", ".wav"), "trim_start": 2.0, "gain_db": -4.0,
                "duck_windows": [{"start": 3.0, "end": 6.0, "duck_db": -3.5}, {"start": 7.0, "end": 10.0, "duck_db": -3.5}]},
        "ambience": {"path": rp(C02_AMB, "amb_09_", ".wav"), "gain_db": -24.0, "loop": True},
        "sfx": [{"path": rp(C02_STING, "sting_36_", ".wav"), "at": 0.5, "align_peak": True, "gain_db": -10.0},
                {"path": rp(C02_SFX, "sfx_104_", ".wav"), "at": "cut:1", "align_peak": True, "gain_db": -9.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    r22["subtitles"] = {
        "path": rp(C12, "preset_02_", ".ass"),
        "lines": [{"start": 0.6, "end": 2.8, "style": "Main", "text": "卷一 · 仙山云海"},
                  {"start": 6.8, "end": 10.2, "style": "Main", "text": "暮色倾城 · 星河入梦"}],
    }
    recs["recipe_22.edit.json"] = r22

    # recipe_23 (Rendered -> ai_cut_07): Luxury Virtual Studio + Infographics + Kinetic Callouts + Gold Endcard
    r23 = make_base(
        "recipe_23_luxury_studio_data_promo",
        "竖屏演播厅高奢电商数据种草（9:16）",
        "Vertical Virtual Studio Luxury E-Commerce & Data Callout (9:16)",
        "luxury_ecommerce_9x16",
        "19_黑曜石金光虚拟舞台+暗绿绒面与香槟钛金俯拍台面，叠加22_鎏金阶梯柱状图与满格能量环、24_鎏金标注锚点与三连互动贴片、30_暗金关注片尾与28_高奢人声槽配乐。",
        "Obsidian gold stage & flatlay plates (19_) layered with alpha gold step-bar & 100% ring gauge (22_), gold callout pin & heart/star/bookmark micro-badges (24_), gold follow outro (30_), luxury voice-pocket bed (28_), and AV transition (31_).",
        rp(C06, "lut_99_", ".cube"), 0.55,
    )
    r23["shots"] = [
        {"id": "stage", "path": rp(C19, "vset_14_", ".mp4"), "duration": 3.8,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_03_", ".mp4"), "micro_xfade": 0.12, "use_audio": True, "audio_gain_db": -8.0}},
        {"id": "velvet", "path": rp(C19, "plate_17_", ".png"), "duration": 3.8, "ken_burns": "zoom_in", "zoom_amount": 0.10,
         "transition_out": {"type": "screen_overlay", "path": rp(C03, "trans_45_", ".mp4"), "micro_xfade": 0.12}},
        {"id": "titan", "path": rp(C19, "plate_20_", ".png"), "duration": 3.8, "ken_burns": "pan_right", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "fade", "duration": 0.45}},
        {"id": "outro", "path": rp(C30, "bumper_10_", ".mp4"), "duration": 3.4},
    ]
    r23["overlays"] = [
        {"path": rp(C24, "card_17_", ".webm"), "mode": "alpha_over", "start": 0.4, "end": 3.6, "opacity": 0.96},
        {"path": rp(C22, "info_02_", ".webm"), "mode": "alpha_over", "start": 3.8, "end": 7.4, "opacity": 0.95},
        {"path": rp(C22, "info_12_", ".webm"), "mode": "alpha_over", "start": 7.4, "end": 10.8, "opacity": 0.95},
        {"path": rp(C24, "card_26_", ".webm"), "mode": "alpha_over", "start": 10.8, "end": 14.0, "opacity": 0.95},
    ]
    r23["audio"] = {
        "bgm": {"path": rp(C28, "mix_10_", ".wav"), "trim_start": 6.0, "gain_db": -4.0,
                "duck_windows": [{"start": 0.5, "end": 3.4, "duck_db": -3.5}, {"start": 4.2, "end": 7.2, "duck_db": -3.5}]},
        "rhythm": {"path": rp(C02_DRUM, "drum_40_", ".wav"), "gain_db": -16.0, "loop": True},
        "sfx": [{"path": rp(C02_SFX, "sfx_08_", ".wav"), "at": "cut:2", "align_peak": True, "gain_db": -9.0},
                {"path": rp(C02_SFX, "sfx_06_", ".wav"), "at": 11.2, "align_peak": True, "gain_db": -10.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    r23["subtitles"] = {
        "path": rp(C12, "preset_13_", ".ass"),
        "lines": [{"start": 0.5, "end": 3.4, "style": "Main", "text": "高定陈列 · 质感实测"},
                  {"start": 4.0, "end": 7.2, "style": "Main", "text": "口碑跃升 · 满格指标"}],
    }
    recs["recipe_23.edit.json"] = r23

    # recipe_24 (Rendered -> ai_cut_08): Courtroom Suspense 2x2 Quad CCTV + Cliffhanger Pulse
    s24 = rig_slots("rig_07_")
    r24 = make_base(
        "recipe_24_courtroom_quad_cctv_cliffhanger",
        "竖屏法庭悬疑监控多视角与集尾脉冲（9:16）",
        "Vertical Courtroom Suspense 2x2 CCTV & Cliffhanger Pulse (9:16)",
        "courtroom_suspense_9x16",
        "30_法庭冷峻悬念开场+29_2x2四宫格监控矩阵实装4路暗夜空镜+23_监控鱼眼与门缝POV前景+24_高能提示条+30_猩红悬念定格脉冲边框+28_法庭人声槽混音+02_庭审钟摆鼓点+31_闪电同步转场。",
        "Courtroom tension opener (30_), 2x2 quad CCTV grid (29_) populated with 4 distinct scene feeds, CCTV & doorway-crack POV overlays (23_), alert strip (24_), crimson cliffhanger pulse (30_), courtroom voice-pocket mix (28_) + clock drums + lightning AV transition (31_).",
        rp(C06, "lut_95_", ".cube"), 0.45,
    )
    r24["shots"] = [
        {"id": "court", "path": rp(C30, "bumper_11_", ".mp4"), "duration": 3.2,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_06_", ".mp4"), "micro_xfade": 0.10, "use_audio": True, "audio_gain_db": -8.0}},
        {"id": "quad_bg", "path": rp(C08, "broll_08_", ".mp4"), "duration": 4.2,
         "transition_out": {"type": "screen_overlay", "path": rp(C03, "trans_56_", ".mp4"), "micro_xfade": 0.10}},
        {"id": "pov", "path": rp(C08, "broll_126_", ".mp4"), "duration": 3.4,
         "transition_out": {"type": "screen_overlay", "path": rp(C03, "trans_100_", ".mp4"), "micro_xfade": 0.10}},
        {"id": "cliff", "path": rp(C08, "broll_100_", ".mp4"), "duration": 3.6},
    ]
    r24["overlays"] = [
        slot_ov(rp(C08, "broll_08_", ".mp4"), s24[0], 3.1, 7.2),
        slot_ov(rp(C08, "broll_100_", ".mp4"), s24[1], 3.1, 7.2),
        slot_ov(rp(C08, "broll_123_", ".mp4"), s24[2], 3.1, 7.2),
        slot_ov(rp(C08, "broll_126_", ".mp4"), s24[3], 3.1, 7.2),
        {"path": rp(C29, "rig_07_", ".webm"), "mode": "alpha_over", "start": 3.1, "end": 7.2, "opacity": 0.96, "loop": True},
        {"path": rp(C23, "fg_20_", ".png"), "mode": "alpha_over", "start": 7.2, "end": 10.5, "opacity": 0.72},
        {"path": rp(C24, "card_23_", ".mp4"), "mode": "screen_blend", "start": 7.4, "end": 10.5, "opacity": 0.90},
        {"path": rp(C30, "bumper_03_", ".webm"), "mode": "alpha_over", "start": 10.5, "end": 14.1, "opacity": 0.96},
    ]
    r24["audio"] = {
        "bgm": {"path": rp(C28, "mix_02_", ".wav"), "trim_start": 4.0, "gain_db": -4.5},
        "rhythm": {"path": rp(C02_DRUM, "drum_32_", ".wav"), "gain_db": -16.5, "loop": True},
        "sfx": [{"path": rp(C02_SFX, "sfx_110_", ".wav"), "at": "cut:2", "align_peak": True, "gain_db": -9.0},
                {"path": rp(C02_STING, "sting_23_", ".wav"), "at": "cut:3", "align_peak": True, "gain_db": -8.5}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    r24["subtitles"] = {
        "path": rp(C12, "preset_07_", ".ass"),
        "lines": [{"start": 3.4, "end": 6.9, "style": "Main", "text": "四路监控 · 同步锁定"},
                  {"start": 10.8, "end": 13.8, "style": "Main", "text": "证据链出现最后缺口"}],
    }
    recs["recipe_24.edit.json"] = r24

    # recipe_25: Coast Storm + Sakura Dusk Day/Night Pairs + Vert 2.35 Cinema Window
    r25 = make_base(
        "recipe_25_storm_sakura_daynight_cinema",
        "竖屏风暴海岸与樱花暮雨昼夜对照（9:16）",
        "Vertical Coast Storm & Sakura Dusk Matched Pairs (9:16)",
        "emotional_timelapse_9x16",
        "18_海岸晴空至雷暴惊涛与樱花古道至暮光雨巷双组对照，叠加20_竖屏2.35电影视窗遮幅、23_樱花与雨窗前景、30_治愈收尾与28_情感人声槽混音。",
        "Dual matched scene pairs (18_ coast storm + sakura dusk), vertical 2.35 cinema matte (20_), sakura/raindrop foregrounds (23_), healing outro (30_), emotional voice-pocket mix (28_), and aurora AV transition (31_).",
        rp(C06, "lut_21_", ".cube"), 0.55,
    )
    r25["shots"] = [
        {"id": "c_day", "path": rp(C18, "pair_03a_", ".png"), "duration": 3.2, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.9}},
        {"id": "c_storm", "path": rp(C18, "pair_03b_", ".png"), "duration": 3.4, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_10_", ".mp4"), "micro_xfade": 0.12, "use_audio": True}},
        {"id": "s_day", "path": rp(C18, "pair_04a_", ".png"), "duration": 3.2, "ken_burns": "zoom_out", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.9}},
        {"id": "s_dusk", "path": rp(C18, "pair_04b_", ".png"), "duration": 3.4, "ken_burns": "zoom_out", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "fade", "duration": 0.5}},
        {"id": "end", "path": rp(C30, "bumper_12_", ".mp4"), "duration": 3.2},
    ]
    r25["overlays"] = [
        {"path": rp(C23, "fg_03_", ".png"), "mode": "alpha_over", "start": 5.5, "end": 8.8, "opacity": 0.68},
        {"path": rp(C23, "fg_09_", ".png"), "mode": "alpha_over", "start": 8.6, "end": 11.4, "opacity": 0.65},
        {"path": rp(C20, "matte_17_", ".png"), "mode": "alpha_over", "start": 0.0, "end": 11.5, "opacity": 0.92},
    ]
    r25["audio"] = {
        "bgm": {"path": rp(C28, "mix_03_", ".wav"), "trim_start": 4.0, "gain_db": -4.0},
        "ambience": {"path": rp(C02_AMB, "amb_05_", ".wav"), "gain_db": -25.0, "loop": True},
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_25.edit.json"] = r25

    # recipe_26: Summer vs Winter Bamboo Scroll Dual-Window Split
    s26 = rig_slots("rig_09_")
    r26 = make_base(
        "recipe_26_bamboo_seasons_scroll_split",
        "竖屏竹海夏冬交替与古风双窗画卷（9:16）",
        "Vertical Summer-to-Winter Bamboo Ancient Scroll Dual Split (9:16)",
        "guofeng_seasons_9x16",
        "18_竹海盛夏晴雾与凛冬覆雪对照，中段接入29_古风卷轴双画窗同屏呈现夏冬双季，配23_竹叶/冬松虚化前景、30_水墨朱印叠层与28_古风人声槽配乐。",
        "Summer-to-winter bamboo pair (18_), ancient scroll dual-window split (29_) displaying both seasons simultaneously, bamboo & frost pine bokeh (23_), ink seal overlay (30_), and palace voice-pocket bed (28_).",
        rp(C06, "lut_98_", ".cube"), 0.55,
    )
    r26["shots"] = [
        {"id": "sum", "path": rp(C18, "pair_05a_", ".png"), "duration": 4.4, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "luma_matte", "path": rp(C03, "trans_74_", ".mp4"), "duration": 1.1}},
        {"id": "win", "path": rp(C18, "pair_05b_", ".png"), "duration": 5.2, "ken_burns": "zoom_out", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.8}},
        {"id": "dual", "path": rp(C09, "mbg_11_", ".mp4"), "duration": 4.8},
    ]
    r26["overlays"] = [
        {"path": rp(C23, "fg_01_", ".png"), "mode": "alpha_over", "start": 0.0, "end": 4.2, "opacity": 0.72},
        {"path": rp(C23, "fg_05_", ".png"), "mode": "alpha_over", "start": 4.0, "end": 8.5, "opacity": 0.72},
        slot_ov(rp(C18, "pair_05a_", ".png"), s26[0], 8.2, 12.6),
        slot_ov(rp(C18, "pair_05b_", ".png"), s26[1], 8.2, 12.6),
        {"path": rp(C29, "rig_09_", ".webm"), "mode": "alpha_over", "start": 8.2, "end": 12.6, "opacity": 0.96, "loop": True},
        {"path": rp(C30, "bumper_05_", ".webm"), "mode": "alpha_over", "start": 0.0, "end": 3.5, "opacity": 0.90},
    ]
    r26["audio"] = {
        "bgm": {"path": rp(C28, "mix_04_", ".wav"), "trim_start": 0.0, "gain_db": -4.0},
        "ambience": {"path": rp(C02_AMB, "amb_09_", ".wav"), "gain_db": -25.0, "loop": True},
        "sfx": [{"path": rp(C02_SFX, "sfx_104_", ".wav"), "at": "cut:1", "align_peak": True, "gain_db": -9.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_26.edit.json"] = r26

    # recipe_27: Vertical Tech PIP + Dual Radar + Step Badges
    s27 = rig_slots("rig_05_")
    r27 = make_base(
        "recipe_27_tech_pip_radar_review",
        "竖屏科技画中画与雷达数据速评（9:16）",
        "Vertical Tech Studio PIP & Radar Benchmark Review (9:16)",
        "tech_review_9x16",
        "19_深空蓝霓虹直播间与赛博虚拟舱，结合29_右上角流光画中画实装次路空镜、22_3秒倒计时与五维对比雷达、24_步骤01/03弹窗与31_极速光刃转场。",
        "Neon stream wall & cyber pod virtual sets (19_), top-right glow PIP rig (29_) with secondary live feed, 3s countdown & 5-axis radar (22_), step badges 01/03 (24_), tech keynote bed (28_), and laser blade AV transition (31_).",
        rp(C06, "lut_90_", ".cube"), 0.50,
    )
    r27["shots"] = [
        {"id": "s1", "path": rp(C19, "vset_11_", ".mp4"), "duration": 4.6,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_01_", ".mp4"), "micro_xfade": 0.10, "use_audio": True}},
        {"id": "s2", "path": rp(C19, "vset_16_", ".mp4"), "duration": 4.8,
         "transition_out": {"type": "screen_overlay", "path": rp(C03, "trans_86_", ".mp4"), "micro_xfade": 0.10}},
        {"id": "s3", "path": rp(C08, "broll_100_", ".mp4"), "duration": 4.6},
    ]
    r27["overlays"] = [
        {"path": rp(C22, "info_25_", ".webm"), "mode": "alpha_over", "start": 0.2, "end": 3.8, "opacity": 0.95},
        {"path": rp(C24, "card_01_", ".webm"), "mode": "alpha_over", "start": 1.2, "end": 4.2, "opacity": 0.95},
        slot_ov(rp(C08, "broll_123_", ".mp4"), s27[1], 4.6, 9.2),
        {"path": rp(C29, "rig_05_", ".webm"), "mode": "alpha_over", "start": 4.6, "end": 9.2, "opacity": 0.96, "loop": True},
        {"path": rp(C22, "info_15_", ".mp4"), "mode": "screen_blend", "start": 9.3, "end": 13.8, "opacity": 0.90},
        {"path": rp(C24, "card_03_", ".webm"), "mode": "alpha_over", "start": 9.6, "end": 12.6, "opacity": 0.95},
    ]
    r27["audio"] = {
        "bgm": {"path": rp(C28, "mix_08_", ".wav"), "trim_start": 4.0, "gain_db": -4.0},
        "rhythm": {"path": rp(C02_DRUM, "drum_17_", ".wav"), "gain_db": -16.0, "loop": True},
        "sfx": [{"path": rp(C02_SFX, "sfx_107_", ".wav"), "at": "cut:2", "align_peak": True, "gain_db": -9.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_27.edit.json"] = r27

    # recipe_28: Sunflower Sunset Pair + Film Triptych + Super8 Gate
    s28 = rig_slots("rig_12_")
    r28 = make_base(
        "recipe_28_sunflower_film_triptych_super8",
        "竖屏三格胶片电影故事与向日葵余晖（9:16）",
        "Vertical Film Triptych & Sunflower Golden Sunset Super8 (9:16)",
        "vintage_vlog_9x16",
        "18_向日葵晴空至黄金落日对照+29_胶片三联画框实装三路风景+20_Super8复古片门遮幅+23_暖金烛光散景+28_咖啡馆Vlog人声槽+31_胶片过曝同步转场。",
        "Sunflower noon-to-sunset pair (18_), 3-frame vertical film triptych rig (29_), Super8 vintage gate matte (20_), warm candle bokeh (23_), cafe vlog voice-pocket mix (28_), and film-burn AV transition (31_).",
        rp(C06, "lut_09_", ".cube"), 0.65,
    )
    r28["shots"] = [
        {"id": "noon", "path": rp(C18, "pair_06a_", ".png"), "duration": 4.2, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_04_", ".mp4"), "micro_xfade": 0.12, "use_audio": True}},
        {"id": "sunset", "path": rp(C18, "pair_06b_", ".png"), "duration": 4.4, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.7}},
        {"id": "trip", "path": rp(C09, "mbg_15_", ".mp4"), "duration": 4.8},
    ]
    r28["overlays"] = [
        {"path": rp(C23, "fg_11_", ".png"), "mode": "alpha_over", "start": 0.0, "end": 8.4, "opacity": 0.55},
        {"path": rp(C20, "matte_23_", ".png"), "mode": "alpha_over", "start": 0.0, "end": 8.4, "opacity": 0.90},
        slot_ov(rp(C18, "pair_06a_", ".png"), s28[0], 8.2, 12.8),
        slot_ov(rp(C18, "pair_06b_", ".png"), s28[1], 8.2, 12.8),
        slot_ov(rp(C08, "broll_01_", ".mp4"), s28[2], 8.2, 12.8),
        {"path": rp(C29, "rig_12_", ".mp4"), "mode": "screen_blend", "start": 8.2, "end": 12.8, "opacity": 0.95, "loop": True},
    ]
    r28["audio"] = {
        "bgm": {"path": rp(C28, "mix_15_", ".wav"), "trim_start": 4.0, "gain_db": -4.0},
        "ambience": {"path": rp(C02_AMB, "amb_14_", ".wav"), "gain_db": -25.0, "loop": True},
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_28.edit.json"] = r28

    # recipe_29: High-Energy 140BPM Comic 3-Panel + Circular Spectrum + Gold Twist
    s29 = rig_slots("rig_03_")
    r29 = make_base(
        "recipe_29_fast_comic_strip_beat_montage",
        "竖屏极速140BPM多屏节拍混剪（9:16）",
        "Vertical 140BPM 3-Panel Comic Strip Beat Montage (9:16)",
        "douyin_fast_montage_9x16",
        "30_AI矩阵脉冲片头+29_三格漫画分镜展开框+22_环形镜像频谱+24_双目标对比标注+30_暗金反转定格边框+02_140BPM陷阱鼓+31_冲击波/星际曲速双同步转场。",
        "AI matrix opener (30_), 3-panel comic strip rig (29_) with 3 action clips, circular audio spectrum (22_), dual callout (24_), gold twist cliffhanger frame (30_), 140BPM trap drums + shockwave/warp AV transitions (31_).",
        rp(C06, "lut_01_", ".cube"), 0.58,
    )
    r29["shots"] = [
        {"id": "id", "path": rp(C30, "bumper_08_", ".mp4"), "duration": 2.8,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_05_", ".mp4"), "micro_xfade": 0.10, "use_audio": True}},
        {"id": "c1", "path": rp(C08, "broll_06_", ".mp4"), "duration": 3.2,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_09_", ".mp4"), "micro_xfade": 0.10, "use_audio": True}},
        {"id": "comic", "path": rp(C09, "mbg_01_", ".mp4"), "duration": 4.2,
         "transition_out": {"type": "screen_overlay", "path": rp(C03, "trans_61_", ".mp4"), "micro_xfade": 0.10}},
        {"id": "end", "path": rp(C08, "broll_124_", ".mp4"), "duration": 3.4},
    ]
    r29["overlays"] = [
        {"path": rp(C22, "info_31_", ".mp4"), "mode": "screen_blend", "start": 2.8, "end": 6.0, "opacity": 0.85},
        slot_ov(rp(C08, "broll_01_", ".mp4"), s29[0], 5.9, 9.9),
        slot_ov(rp(C08, "broll_03_", ".mp4"), s29[1], 5.9, 9.9),
        slot_ov(rp(C08, "broll_122_", ".mp4"), s29[2], 5.9, 9.9),
        {"path": rp(C29, "rig_03_", ".webm"), "mode": "alpha_over", "start": 5.9, "end": 9.9, "opacity": 0.96, "loop": True},
        {"path": rp(C24, "card_20_", ".mp4"), "mode": "screen_blend", "start": 6.2, "end": 9.8, "opacity": 0.88},
        {"path": rp(C30, "bumper_04_", ".webm"), "mode": "alpha_over", "start": 10.0, "end": 13.3, "opacity": 0.96},
    ]
    r29["audio"] = {
        "bgm": {"path": rp(C28, "mix_11_", ".wav"), "trim_start": 2.0, "gain_db": -5.0},
        "rhythm": {"path": rp(C02_DRUM, "drum_01_", ".wav"), "gain_db": -14.0, "loop": True},
        "sfx": [{"path": rp(C02_SFX, "sfx_120_", ".wav"), "at": "cut:3", "align_peak": True, "gain_db": -8.5}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_29.edit.json"] = r29

    # recipe_30: Minimalist Gallery & Cream Arch Slow-Life Aesthetic
    r30 = make_base(
        "recipe_30_minimal_gallery_aesthetic_lifestyle",
        "竖屏极简艺术画廊与奶油弧墙慢生活（9:16）",
        "Vertical Minimalist Gallery & Cream Arch Slow-Life (9:16)",
        "healing_lifestyle_9x16",
        "19_奶油弧墙晨光、艺术画廊射灯与北欧水磨石台面，搭配20_竖屏16:9画框遮幅、23_午后百叶窗斜影、24_四星半评分贴片、30_柔光治愈尾卡与31_棱镜彩虹转场。",
        "Cream plaster arch, gallery spotlight dust & Nordic terrazzo plates (19_), vert 16:9 cinema window matte (20_), Venetian blind afternoon slats (23_), star-rating callout (24_), healing outro (30_), and prism rainbow AV transition (31_).",
        rp(C06, "lut_15_", ".cube"), 0.50,
    )
    r30["shots"] = [
        {"id": "arch", "path": rp(C19, "vset_13_", ".mp4"), "duration": 3.8,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_07_", ".mp4"), "micro_xfade": 0.12, "use_audio": True}},
        {"id": "gal", "path": rp(C19, "vset_15_", ".mp4"), "duration": 3.8,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.7}},
        {"id": "flat", "path": rp(C19, "plate_21_", ".png"), "duration": 3.6, "ken_burns": "pan_left", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "fade", "duration": 0.5}},
        {"id": "out", "path": rp(C30, "bumper_12_", ".mp4"), "duration": 3.2},
    ]
    r30["overlays"] = [
        {"path": rp(C23, "fg_14_", ".png"), "mode": "alpha_over", "start": 0.0, "end": 7.4, "opacity": 0.55},
        {"path": rp(C20, "matte_18_", ".png"), "mode": "alpha_over", "start": 3.8, "end": 10.5, "opacity": 0.90},
        {"path": rp(C24, "card_25_", ".mp4"), "mode": "screen_blend", "start": 7.0, "end": 10.4, "opacity": 0.90},
    ]
    r30["audio"] = {
        "bgm": {"path": rp(C28, "mix_09_", ".wav"), "trim_start": 4.0, "gain_db": -4.0},
        "ambience": {"path": rp(C02_AMB, "amb_18_", ".wav"), "gain_db": -25.0, "loop": True},
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_30.edit.json"] = r30

    return recs


def main() -> int:
    RECIPES_DIR.mkdir(parents=True, exist_ok=True)
    recs = build_recipes()
    for fname, doc in recs.items():
        out = RECIPES_DIR / fname
        out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"WROTE {fname} | shots={len(doc['shots'])} overlays={len(doc.get('overlays') or [])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
