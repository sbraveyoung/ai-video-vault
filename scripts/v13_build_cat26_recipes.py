#!/usr/bin/env python3
"""Generate 20 curated, 100% disk-verified declarative AI edit recipes
(`recipe_01`..`recipe_20.edit.json`) inside 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes/.

Uses AssetRetriever directly against ai_catalog_index.jsonl to guarantee every single
referenced asset exists on disk, respects aspect ratio, and has ZERO people & ZERO vocals.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
CAT26 = ROOT / "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"
RECIPES_DIR = CAT26 / "recipes"
sys.path.insert(0, str(CAT26))

from ai_asset_retriever import AssetRetriever  # noqa: E402

RET = AssetRetriever(repo_root=ROOT)


def pick(
    *,
    category: str | None = None,
    role: str | None = None,
    aspect: str | None = None,
    compositing_mode: str | None = None,
    has_alpha: bool | None = None,
    bpm: str | float | None = None,
    query: str | None = None,
    ext: str | None = None,
    substr: str | None = None,
    exclude: set[str] | None = None,
    rank: int = 0,
) -> str:
    res = RET.search(
        category=category,
        role=role,
        aspect=aspect,
        compositing_mode=compositing_mode,
        has_alpha=has_alpha,
        bpm=bpm,
        query=query,
        no_people=True,
        no_vocals=True,
        top_k=60,
    )["results"]
    cands = []
    for r in res:
        p = r["relative_path"]
        if ext and not p.lower().endswith(ext.lower()):
            continue
        if substr and substr.lower() not in p.lower():
            continue
        if exclude and p in exclude:
            continue
        if not (ROOT / p).is_file():
            continue
        cands.append(p)
    if not cands:
        # Broaden without query if strict query returned 0
        res2 = RET.search(
            category=category,
            role=role,
            aspect=aspect,
            compositing_mode=compositing_mode,
            has_alpha=has_alpha,
            no_people=True,
            no_vocals=True,
            top_k=60,
        )["results"]
        for r in res2:
            p = r["relative_path"]
            if ext and not p.lower().endswith(ext.lower()):
                continue
            if substr and substr.lower() not in p.lower():
                continue
            if exclude and p in exclude:
                continue
            if (ROOT / p).is_file():
                cands.append(p)
    if not cands:
        raise RuntimeError(f"No asset matched: cat={category} role={role} ar={aspect} q={query} ext={ext} sub={substr}")
    return cands[min(rank, len(cands) - 1)]


def pick_distinct(n: int, **kwargs: Any) -> list[str]:
    used: set[str] = set()
    out: list[str] = []
    for _ in range(n):
        p = pick(exclude=used, **kwargs)
        used.add(p)
        out.append(p)
    return out


def make_recipe(
    idx: int,
    slug: str,
    title_zh: str,
    title_en: str,
    aspect: str,
    genre: str,
    desc_zh: str,
    desc_en: str,
    shots: list[dict[str, Any]],
    overlays: list[dict[str, Any]],
    audio: dict[str, Any],
    global_lut: dict[str, Any] | None = None,
    subtitles: dict[str, Any] | None = None,
    video_master: dict[str, Any] | None = None,
) -> dict[str, Any]:
    w, h = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    doc: dict[str, Any] = {
        "schema_version": "1.0",
        "recipe_id": f"recipe_{idx:02d}_{slug}",
        "title_zh": title_zh,
        "title_en": title_en,
        "genre": genre,
        "description_zh": desc_zh,
        "description_en": desc_en,
        "canvas": {"width": w, "height": h, "fps": 30, "aspect_ratio": aspect},
        "video_master": video_master or {"crf": 18, "preset": "medium", "fade_in": 0.35, "fade_out": 0.6},
    }
    if global_lut:
        doc["global_lut"] = global_lut
    doc["shots"] = shots
    doc["overlays"] = overlays
    doc["audio"] = audio
    if subtitles:
        doc["subtitles"] = subtitles
    return doc


def build_vertical_recipes() -> list[tuple[int, dict[str, Any]]]:
    out: list[tuple[int, dict[str, Any]]] = []

    # 01: Short-drama opener (rendered to ai_cut_01.mp4!)
    s01 = pick_distinct(2, category="08", aspect="9:16", query="雨夜 都市 霓虹")
    st01 = pick(category="01", aspect="9:16", role="establishing_shot", query="雨夜 霓虹 车窗")
    tr01 = pick(category="03", compositing_mode="screen_blend", query="漏光 闪白 LightLeak")
    tr01b = pick(category="03", compositing_mode="screen_blend", query="闪光 故障 Glitch", exclude={tr01})
    out.append((1, make_recipe(
        1, "short_drama_opener",
        "都市悬疑短剧黄金开场（9:16 竖屏）", "Urban Suspense Short-Drama Golden Opener (9:16)",
        "9:16", "short_drama_9x16",
        "3镜黄金节奏（动态雨夜霓虹空镜+Ken Burns微距推镜+高楼氛围镜），叠加胶片漏光闪白峰值对齐转场、青橙短剧LUT、雨夜散景前景与4轨自动闪避混音。",
        "Three-shot vertical short-drama opener with peak-aligned light-leak flash transitions, teal-and-orange LUT, raindrop optical foreground, ASS kinetic opener captions, and 4-track ducked score.",
        shots=[
            {"id": "s1", "path": s01[0], "duration": 4.8, "transition_out": {"type": "screen_overlay", "path": tr01, "micro_xfade": 0.12}},
            {"id": "s2", "path": st01, "duration": 4.4, "ken_burns": "zoom_in", "zoom_amount": 0.12, "transition_out": {"type": "screen_overlay", "path": tr01b, "micro_xfade": 0.12}},
            {"id": "s3", "path": s01[1], "duration": 5.0},
        ],
        overlays=[
            {"path": pick(category="23", aspect="9:16", has_alpha=True, query="雨 霓虹 玻璃"), "mode": "alpha_over", "start": 0.0, "end": 14.0, "opacity": 0.65},
            {"path": pick(category="04", aspect="9:16", compositing_mode="screen_blend", query="光斑 粒子 电影"), "mode": "screen_blend", "start": 0.5, "end": 9.5, "opacity": 0.45, "loop": True},
        ],
        global_lut={"path": pick(category="06", ext=".cube", query="都市 青橙 Teal"), "intensity": 0.72},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="都市 悬疑 张力"), "trim_start": 4.0, "gain_db": -16.0, "duck_windows": [{"start": 1.0, "end": 4.2, "duck_db": -5.5}, {"start": 6.0, "end": 9.5, "duck_db": -5.5}]},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="细雨 雷雨"), "gain_db": -25.0, "loop": True},
            "sfx": [
                {"path": pick(category="02", role="foley_sfx", ext=".wav", query="重低音 冲击 Boom"), "at": "cut:1", "align_peak": True, "gain_db": -9.0},
                {"path": pick(category="02", role="cliffhanger_stinger", ext=".wav", query="悬念 重击"), "at": "cut:2", "align_peak": True, "gain_db": -9.0},
            ],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        },
        subtitles={
            "path": pick(category="12", ext=".ass", query="抖音 9x16 爆款"),
            "lines": [
                {"start": 0.9, "end": 4.1, "style": "Main", "text": "午夜十二点 · 雨落霓虹城"},
                {"start": 5.8, "end": 9.4, "style": "Sub", "text": "真相藏在最后一道光影背后"},
            ],
        },
    )))

    # 02: Suspense cliffhanger (rendered to ai_cut_02.mp4!)
    s02 = pick_distinct(3, category="08", aspect="9:16", query="暗夜 暴雨 雷暴 悬疑")
    lm02 = pick(category="03", compositing_mode="luma_matte", query="擦除 遮罩 Wipe")
    out.append((2, make_recipe(
        2, "suspense_cliffhanger",
        "悬疑集尾高能卡点（9:16 竖屏）", "Suspense Cliffhanger Impact Cut (9:16)",
        "9:16", "short_drama_9x16",
        "3镜递进紧张节奏，融合真实Luma Matte黑白擦除转场、高速节拍鼓组、VP9透明通道特效层与集尾悬念重击定格。",
        "Escalating three-shot vertical cliffhanger featuring a real Luma Matte wipe, dark rhythm percussion, VP9 alpha VFX layer, and peak-aligned sub-boom finale.",
        shots=[
            {"id": "s1", "path": s02[0], "duration": 4.8, "transition_out": {"type": "luma_matte", "path": lm02, "duration": 0.9}},
            {"id": "s2", "path": s02[1], "duration": 4.6, "transition_out": {"type": "xfade", "xfade_effect": "fadeblack", "duration": 0.45}},
            {"id": "s3", "path": s02[2], "duration": 4.8},
        ],
        overlays=[
            {"path": pick(category="04", aspect="9:16", has_alpha=True, ext=".webm", query="星芒 电流 光环"), "mode": "alpha_over", "start": 4.0, "end": 9.0, "opacity": 0.85},
            {"path": pick(category="24", aspect="9:16", has_alpha=True, ext=".webm", query="步骤 标注 锚点"), "mode": "alpha_over", "start": 8.5, "end": 12.2, "opacity": 0.95},
        ],
        global_lut={"path": pick(category="06", ext=".cube", query="悬疑 冷暗 惊悚"), "intensity": 0.78},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="悬疑 探案 滴答"), "trim_start": 8.0, "gain_db": -17.0},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="雷雨 闷雷"), "gain_db": -24.0, "loop": True},
            "rhythm": {"path": pick(category="02", role="beat_drum_loop", ext=".wav", query="暗黑 808 卡点"), "gain_db": -15.0, "loop": True},
            "sfx": [
                {"path": pick(category="02", role="foley_sfx", ext=".wav", query="转场 呼啸 Whoosh"), "at": "cut:1", "align_peak": True, "gain_db": -9.0},
                {"path": pick(category="02", role="cliffhanger_stinger", ext=".wav", query="悬念 深渊 重击"), "at": "cut:2", "align_peak": True, "gain_db": -7.5},
            ],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 10.0},
        },
        subtitles={
            "path": pick(category="12", ext=".ass", query="赛博 9x16 发光"),
            "lines": [
                {"start": 1.0, "end": 3.8, "style": "Main", "text": "高能预警 · 反转倒计时"},
                {"start": 9.0, "end": 12.3, "style": "Main", "text": "未完待续 · 下集揭晓"},
            ],
        },
    )))

    # 03: Xianxia montage
    s03 = pick_distinct(3, category="08", aspect="9:16", query="仙山 云海 瀑布 古风")
    out.append((3, make_recipe(
        3, "xianxia_montage",
        "东方仙侠云海古风混剪（9:16 竖屏）", "Xianxia Cloud-Realm Vertical Montage (9:16)",
        "9:16", "xianxia_ancient_9x16",
        "以日照金山云海、仙山青烟水墨与飞瀑碧潭构筑三段国风意境，叠古风樱花/金箔透明层与笛筝长配乐。",
        "Ethereal vertical xianxia montage combining misty peaks, ink-wash clouds, sakura alpha particles, and guzheng-flute score.",
        shots=[
            {"id": "s1", "path": s03[0], "duration": 4.8, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.6}},
            {"id": "s2", "path": s03[1], "duration": 4.8, "transition_out": {"type": "xfade", "xfade_effect": "smoothleft", "duration": 0.6}},
            {"id": "s3", "path": s03[2], "duration": 5.0},
        ],
        overlays=[
            {"path": pick(category="04", aspect="9:16", has_alpha=True, ext=".webm", query="樱花 花瓣"), "mode": "alpha_over", "start": 0.0, "end": 13.4, "opacity": 0.85, "loop": True},
            {"path": pick(category="23", aspect="9:16", has_alpha=True, query="竹叶 虚化"), "mode": "alpha_over", "start": 0.0, "end": 13.4, "opacity": 0.55},
        ],
        global_lut={"path": pick(category="06", ext=".cube", query="古风 仙侠 青绿"), "intensity": 0.70},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="古风 笛筝 唯美"), "trim_start": 2.0, "gain_db": -16.0},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="山林 溪流 瀑布"), "gain_db": -26.0, "loop": True},
            "sfx": [{"path": pick(category="02", role="foley_sfx", ext=".wav", query="古风 风铃 拂尘 呼啸"), "at": "cut:1", "align_peak": True}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        },
        subtitles={"path": pick(category="12", ext=".ass", query="古风 仙侠 9x16"), "lines": [{"start": 1.0, "end": 4.5, "style": "Main", "text": "云深不知处 · 沧海一粟间"}]},
    )))

    # 04: Luxury e-commerce showcase
    mbg04 = pick_distinct(2, category="09", aspect="9:16", query="黑金 奢华 鎏金")
    b04 = pick(category="08", aspect="9:16", query="光影 钻石 金色")
    out.append((4, make_recipe(
        4, "luxury_ecommerce_showcase",
        "高奢轻奢商业静物橱窗（9:16 竖屏）", "Luxury E-Commerce Showcase (9:16)",
        "9:16", "luxury_commercial_9x16",
        "黑金流光舞台循环背景衔接鎏金波浪质感，叠加星芒与鎏金标注卡，打造无人物高定电商视觉。",
        "Black-and-gold luxury commercial showcase pairing liquid-gold motion backgrounds, diamond sparkle alpha layer, and fashion runway score.",
        shots=[
            {"id": "s1", "path": mbg04[0], "duration": 4.6, "transition_out": {"type": "xfade", "xfade_effect": "wipeleft", "duration": 0.5}},
            {"id": "s2", "path": b04, "duration": 4.8, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.5}},
            {"id": "s3", "path": mbg04[1], "duration": 4.6},
        ],
        overlays=[
            {"path": pick(category="04", aspect="9:16", has_alpha=True, ext=".webm", query="金箔 钻石 星芒"), "mode": "alpha_over", "start": 0.5, "end": 12.5, "opacity": 0.80, "loop": True},
            {"path": pick(category="24", aspect="9:16", has_alpha=True, ext=".webm", query="鎏金 标注"), "mode": "alpha_over", "start": 4.5, "end": 8.5, "opacity": 0.95},
        ],
        global_lut={"path": pick(category="06", ext=".cube", query="黑金 奢华 暖金"), "intensity": 0.65},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="高奢 时尚 商业"), "trim_start": 4.0, "gain_db": -16.0},
            "sfx": [{"path": pick(category="02", role="foley_sfx", ext=".wav", query="清脆 闪光 水晶"), "at": "cut:1", "align_peak": True}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 10.0},
        },
    )))

    # 05: Day-to-night time-lapse using 18_matched_scene_pairs!
    p05a = pick(category="18", aspect="9:16", substr="pair_01a")
    p05b = pick(category="18", aspect="9:16", substr="pair_01b")
    p05c = pick(category="18", aspect="9:16", substr="pair_02a")
    p05d = pick(category="18", aspect="9:16", substr="pair_02b")
    out.append((5, make_recipe(
        5, "day_to_night_timelapse",
        "同机位昼夜气象延时转场（9:16 竖屏）", "Matched-Angle Day-to-Night Time-Lapse (9:16)",
        "9:16", "timelapse_visual_9x16",
        "调用18_同机位昼夜对照场景pair_01/pair_02，配合Ken Burns同步微推镜与长dissolve无缝完成晴昼到星空/夜幕演变。",
        "Matched camera-angle day-to-night transformations from category 18 using synchronized Ken Burns motion and silky long dissolves.",
        shots=[
            {"id": "day1", "path": p05a, "duration": 4.0, "ken_burns": "zoom_in", "zoom_amount": 0.08, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 1.2}},
            {"id": "night1", "path": p05b, "duration": 4.2, "ken_burns": "zoom_in", "zoom_amount": 0.08, "transition_out": {"type": "xfade", "xfade_effect": "wipeup", "duration": 0.6}},
            {"id": "day2", "path": p05c, "duration": 4.0, "ken_burns": "zoom_out", "zoom_amount": 0.08, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 1.2}},
            {"id": "night2", "path": p05d, "duration": 4.0, "ken_burns": "zoom_out", "zoom_amount": 0.08},
        ],
        overlays=[{"path": pick(category="04", aspect="9:16", compositing_mode="screen_blend", query="星光 光尘 极光"), "mode": "screen_blend", "start": 3.0, "end": 13.0, "opacity": 0.40, "loop": True}],
        global_lut={"path": pick(category="06", ext=".cube", query="日落 黄金 电影"), "intensity": 0.55},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="治愈 纪录片 吉他"), "trim_start": 0.0, "gain_db": -17.0},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="高山 寒风 微风"), "gain_db": -25.0, "loop": True},
            "sfx": [{"path": pick(category="02", role="foley_sfx", ext=".wav", query="呼啸 转场"), "at": "cut:2", "align_peak": True}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        },
    )))

    # 06: Fast-cut BPM beat montage (128 BPM -> 1.875s per 4 beats!)
    s06 = pick_distinct(6, category="08", aspect="9:16", query="都市 极光 沙丘 赛博 闪电")
    tr06 = pick(category="03", compositing_mode="screen_blend", query="故障 闪白 缩放")
    out.append((6, make_recipe(
        6, "bpm_fast_cut_montage",
        "128BPM高燃快剪踩点混剪（9:16 竖屏）", "128 BPM Fast-Cut Beat Montage (9:16)",
        "9:16", "douyin_short",
        "严格按128BPM每小节1.875秒节拍切镜，6镜高速节奏配陷阱鼓组与高燃史诗配乐，关键拍点叠加闪白转场与低音重击。",
        "Beat-locked 128 BPM montage (1.875s per bar) driving 6 high-contrast vertical B-rolls with trap percussion and peak-aligned bass hits.",
        shots=[
            {"id": f"b{i+1}", "path": p, "duration": 2.0 if i == 5 else 1.875,
             **({"transition_out": {"type": "screen_overlay", "path": tr06, "micro_xfade": 0.08}} if i in (1, 3) else {})}
            for i, p in enumerate(s06)
        ],
        overlays=[{"path": pick(category="04", aspect="9:16", compositing_mode="screen_blend", query="故障 冲击 线条"), "mode": "screen_blend", "start": 0.0, "end": 11.5, "opacity": 0.45, "loop": True}],
        global_lut={"path": pick(category="06", ext=".cube", query="高对比 霓虹 电影"), "intensity": 0.70},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", bpm="128", query="高燃 史诗 128bpm"), "trim_start": 8.0, "gain_db": -17.0},
            "rhythm": {"path": pick(category="02", role="beat_drum_loop", ext=".wav", bpm="128-140", query="陷阱 快剪"), "gain_db": -14.0, "loop": True},
            "sfx": [
                {"path": pick(category="02", role="foley_sfx", ext=".wav", query="重低音 卡点 Boom"), "at": "cut:2", "align_peak": True, "gain_db": -8.5},
                {"path": pick(category="02", role="foley_sfx", ext=".wav", query="重低音 卡点 Boom"), "at": "cut:4", "align_peak": True, "gain_db": -8.5},
            ],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 9.0},
        },
    )))

    # 07: Noir mystery
    s07 = pick_distinct(3, category="08", aspect="9:16", query="暗夜 午夜 雾 街道 悬疑")
    out.append((7, make_recipe(
        7, "noir_mystery",
        "暗黑黑色电影悬案氛围（9:16 竖屏）", "Noir Mystery Vertical Atmosphere (9:16)",
        "9:16", "mystery_noir_9x16",
        "低明度暗夜街角与雨雾光影，搭配黑白/冷蓝黑色电影LUT、雨夜爵士或悬疑配乐与胶片噪点叠加。",
        "Low-key vertical film noir atmosphere combining rain-soaked midnight alleys, monochrome/cold LUT grading, and moody jazz-noir scoring.",
        shots=[
            {"id": "s1", "path": s07[0], "duration": 4.6, "transition_out": {"type": "xfade", "xfade_effect": "fadeblack", "duration": 0.5}},
            {"id": "s2", "path": s07[1], "duration": 4.6, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.5}},
            {"id": "s3", "path": s07[2], "duration": 4.8},
        ],
        overlays=[{"path": pick(category="10", aspect="9:16", query="胶片 颗粒 噪点"), "mode": "overlay_blend", "start": 0.0, "end": 13.0, "opacity": 0.25, "loop": True}],
        global_lut={"path": pick(category="06", ext=".cube", query="黑白 黑色电影 银盐"), "intensity": 0.75},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="雨夜 爵士 酒廊"), "trim_start": 0.0, "gain_db": -17.0},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="细雨 淅沥"), "gain_db": -25.0, "loop": True},
            "sfx": [{"path": pick(category="02", role="cliffhanger_stinger", ext=".wav", query="悬疑 低沉"), "at": "cut:1", "align_peak": True}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        },
    )))

    # 08: Ancient palace
    s08 = pick_distinct(2, category="08", aspect="9:16", query="古风 宫廷 樱花 古道 烟雨")
    st08 = pick(category="01", aspect="9:16", role="establishing_shot", query="古风 樱花 红墙 山水")
    out.append((8, make_recipe(
        8, "ancient_palace",
        "古装红墙宫廷大气意境（9:16 竖屏）", "Ancient Palace Grandeur Vertical Cut (9:16)",
        "9:16", "historical_palace_9x16",
        "古道飞花与宫廷壮丽空镜穿插缓慢推镜，叠加水墨晕染遮罩与宫廷宏伟交响配乐。",
        "Grand historical palace vertical sequence pairing ancient architectural backdrops, slow Ken Burns dolly, golden ink accents, and palace score.",
        shots=[
            {"id": "s1", "path": s08[0], "duration": 4.8, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.7}},
            {"id": "s2", "path": st08, "duration": 4.6, "ken_burns": "pan_up", "zoom_amount": 0.10, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.7}},
            {"id": "s3", "path": s08[1], "duration": 4.8},
        ],
        overlays=[{"path": pick(category="04", aspect="9:16", has_alpha=True, ext=".webm", query="银杏 樱花 金箔"), "mode": "alpha_over", "start": 0.0, "end": 12.8, "opacity": 0.75, "loop": True}],
        global_lut={"path": pick(category="06", ext=".cube", query="故宫 宫廷 红墙 古装"), "intensity": 0.72},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="历史 宫廷 宏伟"), "trim_start": 4.0, "gain_db": -16.0},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="秋风 落叶 竹林"), "gain_db": -26.0, "loop": True},
            "sfx": [{"path": pick(category="02", role="foley_sfx", ext=".wav", query="战鼓 钟声 冲击"), "at": "cut:1", "align_peak": True}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        },
    )))

    # 09: Cyber rain
    s09 = pick_distinct(3, category="08", aspect="9:16", query="赛博 霓虹 轻轨 暗巷")
    tr09 = pick(category="03", compositing_mode="screen_blend", query="故障 Glitch 赛博")
    out.append((9, make_recipe(
        9, "cyber_rain",
        "赛博暴雨未来都市霓虹（9:16 竖屏）", "Cyberpunk Rain Metropolis (9:16)",
        "9:16", "cyberpunk_scifi_9x16",
        "赛博雨夜高架轻轨与霓虹矩阵光柱三镜串联，叠加故障电子转场、合成波配乐与暴雨底噪。",
        "Cyberpunk rain-drenched metropolis montage with glitch flash transitions, neon LUT grade, dark synthwave score, and storm ambience.",
        shots=[
            {"id": "s1", "path": s09[0], "duration": 4.5, "transition_out": {"type": "screen_overlay", "path": tr09, "micro_xfade": 0.1}},
            {"id": "s2", "path": s09[1], "duration": 4.5, "transition_out": {"type": "screen_overlay", "path": tr09, "micro_xfade": 0.1}},
            {"id": "s3", "path": s09[2], "duration": 4.8},
        ],
        overlays=[{"path": pick(category="04", aspect="9:16", compositing_mode="screen_blend", query="赛博 霓虹 光柱 故障"), "mode": "screen_blend", "start": 0.0, "end": 13.5, "opacity": 0.50, "loop": True}],
        global_lut={"path": pick(category="06", ext=".cube", query="赛博 霓虹 青紫 Cyberpunk"), "intensity": 0.75},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="赛博 合成波 Synthwave"), "trim_start": 4.0, "gain_db": -16.5},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="雷雨 暴雨"), "gain_db": -25.0, "loop": True},
            "sfx": [{"path": pick(category="02", role="foley_sfx", ext=".wav", query="故障 电流 Glitch"), "at": "cut:1", "align_peak": True}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 10.0},
        },
    )))

    # 10: Healing slow-life
    s10 = pick_distinct(3, category="08", aspect="9:16", query="森林 晨光 海岸 瀑布 樱花")
    out.append((10, make_recipe(
        10, "healing_slow_life",
        "自然慢生活疗愈空镜（9:16 竖屏）", "Healing Slow-Life Nature Vignette (9:16)",
        "9:16", "healing_lifestyle_9x16",
        "晨光森林、蔚蓝海岸与溪谷慢镜柔和溶解，配清新木吉他民谣与山林鸟鸣自然白噪音。",
        "Gentle slow-life vertical vignette dissolving across sunlit forests, coastal waves, and mossy streams with acoustic folk score and birdsong.",
        shots=[
            {"id": "s1", "path": s10[0], "duration": 5.0, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.9}},
            {"id": "s2", "path": s10[1], "duration": 5.0, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.9}},
            {"id": "s3", "path": s10[2], "duration": 5.0},
        ],
        overlays=[{"path": pick(category="23", aspect="9:16", has_alpha=True, query="柔焦 光斑 花 叶"), "mode": "alpha_over", "start": 0.0, "end": 13.2, "opacity": 0.50}],
        global_lut={"path": pick(category="06", ext=".cube", query="清新 日系 胶片 治愈"), "intensity": 0.55},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="春日 旅拍 民谣 治愈"), "trim_start": 0.0, "gain_db": -17.0},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="山林 鸟鸣 微风"), "gain_db": -24.0, "loop": True},
            "sfx": [],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 12.0},
        },
    )))
    return out


def build_widescreen_recipes() -> list[tuple[int, dict[str, Any]]]:
    out: list[tuple[int, dict[str, Any]]] = []

    # 11: Knowledge infographic explainer (rendered to ai_cut_03.mp4!)
    bg11a = pick(category="19", aspect="16:9", query="科技 演播 桌面 极简")
    bg11b = pick(category="09", aspect="16:9", query="网格 科技 黑曜石 流光")
    bg11c = pick(category="08", aspect="16:9", query="数据 地球 全息 科技")
    out.append((11, make_recipe(
        11, "knowledge_infographic_explainer",
        "视频号深度知识科普数据解析（16:9 横屏）", "Knowledge Infographic Explainer (16:9)",
        "16:9", "wechat_mid_16x9",
        "横屏知识专栏模板：演播台面+科技动态底纹+全息数据空镜，叠加22_透明柱状/折线动效图表、24_章节指引WebM贴片、12_视频号字幕卡片及自动闪避解说配乐。",
        "Widescreen explainer combining studio/motion backdrops, alpha-channel animated bar & breakout charts (cat 22), kinetic WebM chapter callout (cat 24), ASS cards, and ducked explainer pulse score.",
        shots=[
            {"id": "s1", "path": bg11a, "duration": 4.8, "ken_burns": "zoom_in", "zoom_amount": 0.06, "transition_out": {"type": "xfade", "xfade_effect": "smoothleft", "duration": 0.5}},
            {"id": "s2", "path": bg11b, "duration": 5.2, "transition_out": {"type": "xfade", "xfade_effect": "wipeleft", "duration": 0.5}},
            {"id": "s3", "path": bg11c, "duration": 5.0},
        ],
        overlays=[
            {"path": pick(category="24", aspect="16:9", has_alpha=True, ext=".webm", query="章节 PART01"), "mode": "alpha_over", "start": 0.4, "end": 4.2, "opacity": 0.95},
            {"path": pick(category="22", aspect="16:9", has_alpha=True, ext=".webm", query="递增柱状图"), "mode": "alpha_over", "start": 4.6, "end": 9.4, "opacity": 0.95},
            {"path": pick(category="22", aspect="16:9", has_alpha=True, ext=".webm", query="折线图 牛市"), "mode": "alpha_over", "start": 9.5, "end": 13.8, "opacity": 0.95},
            {"path": pick(category="04", aspect="16:9", has_alpha=True, ext=".webm", query="进度条"), "mode": "alpha_over", "start": 0.0, "end": 14.0, "opacity": 0.85, "loop": True},
        ],
        global_lut={"path": pick(category="06", ext=".cube", query="科技 冷静 商务"), "intensity": 0.45},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="财经 知识 解说"), "trim_start": 0.0, "gain_db": -17.0, "duck_windows": [{"start": 1.0, "end": 4.0, "duck_db": -5.0}, {"start": 5.0, "end": 9.0, "duck_db": -5.0}]},
            "sfx": [
                {"path": pick(category="02", role="foley_sfx", ext=".wav", query="科技 提示 UI 弹窗"), "at": 0.6, "align_peak": True, "gain_db": -10.0},
                {"path": pick(category="02", role="foley_sfx", ext=".wav", query="呼啸 转场"), "at": "cut:1", "align_peak": True, "gain_db": -10.0},
                {"path": pick(category="02", role="foley_sfx", ext=".wav", query="清脆 确认 提示"), "at": "cut:2", "align_peak": True, "gain_db": -10.0},
            ],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        },
        subtitles={
            "path": pick(category="12", ext=".ass", query="视频号 极简 16x9"),
            "box_bg": True,
            "lines": [
                {"start": 0.8, "end": 4.0, "style": "Main", "text": "PART 01 · 数据背后的增长规律"},
                {"start": 5.0, "end": 9.0, "style": "Main", "text": "多维指标连续五季稳步抬升"},
                {"start": 9.8, "end": 13.5, "style": "Main", "text": "结构性突破开启新周期"},
            ],
        },
    )))

    # 12: Documentary nature (rendered to ai_cut_04.mp4!)
    s12 = pick_distinct(2, category="08", aspect="16:9", query="江南 秋日 红叶 山谷 盐湖")
    st12 = pick(category="01", aspect="16:9", role="establishing_shot", query="雪山 森林 海岸 极光")
    out.append((12, make_recipe(
        12, "documentary_nature",
        "电影级自然风光人文纪录片（16:9 宽银幕）", "Cinematic Nature Documentary (16:9)",
        "16:9", "documentary_16x9",
        "16:9横屏自然风光空镜配缓慢Ken Burns大景别推进，叠加2.35/2.0电影遮幅、柔和镜头光斑与木吉他钢琴纪录片长配乐。",
        "Widescreen nature documentary featuring sweeping 16:9 B-rolls, Ken Burns mountain vista, cinema aspect matte, warm documentary LUT, and acoustic score with forest ambience.",
        shots=[
            {"id": "s1", "path": s12[0], "duration": 5.5, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 1.0}},
            {"id": "s2", "path": st12, "duration": 5.2, "ken_burns": "pan_right", "zoom_amount": 0.09, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 1.0}},
            {"id": "s3", "path": s12[1], "duration": 5.6},
        ],
        overlays=[
            {"path": pick(category="23", aspect="16:9", compositing_mode="screen_blend", query="拉焦 散景 电影"), "mode": "screen_blend", "start": 0.0, "end": 14.3, "opacity": 0.35, "loop": True},
            {"path": pick(category="20", aspect="16:9", has_alpha=True, query="200 235 185 遮幅"), "mode": "alpha_over", "start": 0.0, "end": 14.3, "opacity": 1.0},
        ],
        global_lut={"path": pick(category="06", ext=".cube", query="纪录片 自然 柯达 暖调"), "intensity": 0.60},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="治愈 木吉他 钢琴 纪录片"), "trim_start": 0.0, "gain_db": -16.5},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="山涧 溪流 鸟鸣"), "gain_db": -24.5, "loop": True},
            "sfx": [{"path": pick(category="02", role="foley_sfx", ext=".wav", query="微风 柔和 呼啸"), "at": "cut:1", "align_peak": True, "gain_db": -14.0}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 12.0},
        },
        subtitles={
            "path": pick(category="12", ext=".ass", query="电影 宽银幕 16x9"),
            "lines": [
                {"start": 1.2, "end": 5.0, "style": "Main", "text": "山川湖海 · 四季光影纪实"},
                {"start": 8.5, "end": 13.0, "style": "Main", "text": "NATURE IN MOTION · 4K ARCHIVE"},
            ],
        },
    )))

    # 13: Tech keynote
    s13 = pick_distinct(2, category="08", aspect="16:9", query="数据 全息 地球 科技")
    mbg13 = pick(category="09", aspect="16:9", query="赛博 网格 隧道 科技")
    tr13 = pick(category="03", compositing_mode="screen_blend", query="科技 扫描 闪白 光线")
    out.append((13, make_recipe(
        13, "tech_keynote",
        "现代科技发布会主视觉开场（16:9 横屏）", "Modern Tech Keynote Opener (16:9)",
        "16:9", "tech_keynote_16x9",
        "赛博网格隧道引出全息地球与数据中枢，叠全息雷达WebM透明HUD与现代科技发布会节拍配乐。",
        "Sleek tech keynote opener bridging cyber grid tunnel, holographic earth, alpha radar HUD, and 124 BPM keynote anthem.",
        shots=[
            {"id": "s1", "path": mbg13, "duration": 4.6, "transition_out": {"type": "screen_overlay", "path": tr13, "micro_xfade": 0.12}},
            {"id": "s2", "path": s13[0], "duration": 4.8, "transition_out": {"type": "xfade", "xfade_effect": "zoomin", "duration": 0.45}},
            {"id": "s3", "path": s13[1], "duration": 5.0},
        ],
        overlays=[
            {"path": pick(category="04", aspect="16:9", has_alpha=True, ext=".webm", query="全息 雷达 扫描"), "mode": "alpha_over", "start": 0.5, "end": 13.5, "opacity": 0.80, "loop": True},
            {"path": pick(category="24", aspect="16:9", has_alpha=True, ext=".webm", query="青光 折线 标注"), "mode": "alpha_over", "start": 4.8, "end": 9.0, "opacity": 0.95},
        ],
        global_lut={"path": pick(category="06", ext=".cube", query="科技 蓝青 冷调"), "intensity": 0.65},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="现代 科技 发布会"), "trim_start": 4.0, "gain_db": -16.0},
            "sfx": [{"path": pick(category="02", role="cliffhanger_stinger", ext=".wav", query="科技 Logo 品牌"), "at": "cut:2", "align_peak": True, "gain_db": -9.0}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 10.0},
        },
    )))

    # 14: Virtual studio intro using 19_compositing_plates_and_virtual_sets!
    v14 = pick_distinct(2, category="19", aspect="16:9", query="演播厅 展厅 虚拟 舞台")
    p14 = pick(category="19", aspect="16:9", ext=".png", query="桌面 演播 台面")
    out.append((14, make_recipe(
        14, "virtual_studio_intro",
        "虚拟演播厅深度栏目片头（16:9 横屏）", "Virtual Studio Broadcast Intro (16:9)",
        "16:9", "broadcast_studio_16x9",
        "组合19_虚拟演播厅动态机位与俯拍台面，叠加电影取景HUD与新闻/栏目横幅WebM，一键输出专业中视频片头。",
        "Broadcast-ready virtual studio intro combining category 19 virtual sets, tabletop plate, breaking strip WebM, and polished keynote/explainer audio.",
        shots=[
            {"id": "s1", "path": v14[0], "duration": 4.8, "transition_out": {"type": "xfade", "xfade_effect": "smoothleft", "duration": 0.55}},
            {"id": "s2", "path": p14, "duration": 4.4, "ken_burns": "zoom_in", "zoom_amount": 0.08, "transition_out": {"type": "xfade", "xfade_effect": "smoothright", "duration": 0.55}},
            {"id": "s3", "path": v14[1], "duration": 4.8},
        ],
        overlays=[
            {"path": pick(category="24", aspect="16:9", has_alpha=True, ext=".webm", query="横幅 突发 快讯"), "mode": "alpha_over", "start": 1.0, "end": 5.0, "opacity": 0.95},
            {"path": pick(category="23", aspect="16:9", has_alpha=True, query="电影机 取景器 HUD"), "mode": "alpha_over", "start": 0.0, "end": 12.8, "opacity": 0.55},
        ],
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="极简 工业 设计 展台"), "trim_start": 0.0, "gain_db": -16.5},
            "sfx": [{"path": pick(category="02", role="cliffhanger_stinger", ext=".wav", query="片头 标识 Logo"), "at": 0.8, "align_peak": True}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        },
    )))

    # 15: Cinema trailer
    s15 = pick_distinct(4, category="08", aspect="16:9", query="盐湖 深海 太空 暴风 火焰 大桥")
    tr15 = pick(category="03", compositing_mode="screen_blend", query="火焰 漏光 烧灼")
    out.append((15, make_recipe(
        15, "cinema_trailer",
        "电影级宽银幕史诗预告片（16:9 横屏）", "Epic Cinema Trailer Cut (16:9)",
        "16:9", "cinema_trailer_16x9",
        "四镜渐快预告片剪辑结构，配院线遮幅、胶片烧灼闪白转场、大提琴/史诗管弦与震撼低音冲击。",
        "Four-shot theatrical trailer ramp with aspect matte, film-burn flash cuts, epic orchestral/percussion score, and sub-bass braaams.",
        shots=[
            {"id": "s1", "path": s15[0], "duration": 4.2, "transition_out": {"type": "xfade", "xfade_effect": "fadeblack", "duration": 0.45}},
            {"id": "s2", "path": s15[1], "duration": 3.8, "transition_out": {"type": "screen_overlay", "path": tr15, "micro_xfade": 0.1}},
            {"id": "s3", "path": s15[2], "duration": 3.4, "transition_out": {"type": "xfade", "xfade_effect": "fadeblack", "duration": 0.35}},
            {"id": "s4", "path": s15[3], "duration": 3.8},
        ],
        overlays=[{"path": pick(category="20", aspect="16:9", has_alpha=True, query="235 宽银幕 电影遮幅"), "mode": "alpha_over", "start": 0.0, "end": 14.3, "opacity": 1.0}],
        global_lut={"path": pick(category="06", ext=".cube", query="大片 好莱坞 青橙 史诗"), "intensity": 0.78},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="史诗 反转 高燃"), "trim_start": 16.0, "gain_db": -16.0},
            "sfx": [
                {"path": pick(category="02", role="foley_sfx", ext=".wav", query="重低音 Boom 冲击"), "at": "cut:1", "align_peak": True, "gain_db": -8.0},
                {"path": pick(category="02", role="cliffhanger_stinger", ext=".wav", query="悬念 重击"), "at": "cut:3", "align_peak": True, "gain_db": -7.5},
            ],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 10.0},
        },
    )))

    # 16: Architecture showcase
    s16 = pick_distinct(2, category="08", aspect="16:9", query="大桥 石桥 建筑 木屋 都市")
    st16 = pick(category="01", aspect="16:9", role="establishing_shot", query="建筑 桥 宫殿 城市 现代")
    out.append((16, make_recipe(
        16, "architecture_showcase",
        "极简现代建筑空间美学巡礼（16:9 横屏）", "Architectural Space Showcase (16:9)",
        "16:9", "architecture_design_16x9",
        "以克制平稳的横摇与溶解展现空间几何与光影线条，搭配极简工业设计展台配乐与1.85院线画幅遮罩。",
        "Poised architectural showcase pairing slow glides, geometric shadow depth, 1.85 theatrical matte, and minimalist design scoring.",
        shots=[
            {"id": "s1", "path": s16[0], "duration": 4.8, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.7}},
            {"id": "s2", "path": st16, "duration": 4.6, "ken_burns": "pan_left", "zoom_amount": 0.08, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.7}},
            {"id": "s3", "path": s16[1], "duration": 4.8},
        ],
        overlays=[{"path": pick(category="20", aspect="16:9", has_alpha=True, query="185 院线 遮幅"), "mode": "alpha_over", "start": 0.0, "end": 12.8, "opacity": 1.0}],
        global_lut={"path": pick(category="06", ext=".cube", query="建筑 极简 冷灰 电影"), "intensity": 0.58},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="极简 工业 设计"), "trim_start": 4.0, "gain_db": -16.5},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="微风 空灵"), "gain_db": -27.0, "loop": True},
            "sfx": [],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        },
    )))

    # 17: Before/after LUT demo using built-in split_wipe & split_compare!
    s17 = pick_distinct(3, category="08", aspect="16:9", query="江南 红叶 盐湖 森林")
    luts17 = pick_distinct(3, category="06", ext=".cube", query="电影 柯达 青橙 胶片")
    out.append((17, make_recipe(
        17, "before_after_lut_demo",
        "调色LUT前后动态划屏对比演示（16:9 横屏）", "Before/After 3D LUT Wipe Comparison Demo (16:9)",
        "16:9", "color_grading_demo_16x9",
        "利用引擎内置split_wipe动态划像与50/50 split_compare分屏能力，同屏展示3款33³ .cube LUT原片与调色后对比。",
        "Showcases the renderer's native animated LUT split_wipe and 50/50 split_compare across three 33-point .cube film looks.",
        shots=[
            {"id": "s1", "path": s17[0], "duration": 4.8, "lut": {"path": luts17[0], "intensity": 0.85, "split_wipe": True}, "transition_out": {"type": "xfade", "xfade_effect": "fade", "duration": 0.4}},
            {"id": "s2", "path": s17[1], "duration": 4.8, "lut": {"path": luts17[1], "intensity": 0.85, "split_compare": True}, "transition_out": {"type": "xfade", "xfade_effect": "fade", "duration": 0.4}},
            {"id": "s3", "path": s17[2], "duration": 4.8, "lut": {"path": luts17[2], "intensity": 0.85, "split_wipe": True}},
        ],
        overlays=[{"path": pick(category="24", aspect="16:9", has_alpha=True, ext=".webm", query="聚光 标注 指引"), "mode": "alpha_over", "start": 0.5, "end": 4.2, "opacity": 0.90}],
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="科技 极简 展示"), "trim_start": 0.0, "gain_db": -16.5},
            "sfx": [{"path": pick(category="02", role="foley_sfx", ext=".wav", query="清脆 切换"), "at": "cut:1", "align_peak": True}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        },
        subtitles={
            "path": pick(category="12", ext=".ass", query="视频号 极简 16x9"),
            "lines": [
                {"start": 0.5, "end": 4.4, "style": "Main", "text": "LUT 01 · 动态实时调色前后对比"},
                {"start": 5.0, "end": 9.0, "style": "Main", "text": "LUT 02 · 左原片 / 右33³电影调色"},
            ],
        },
    )))

    # 18: Finance briefing
    mbg18 = pick_distinct(2, category="09", aspect="16:9", query="黑曜石 流体 科技 蓝")
    s18 = pick(category="08", aspect="16:9", query="数据 地球 都市 桥")
    out.append((18, make_recipe(
        18, "finance_briefing",
        "宏观财经K线与数据简报专栏（16:9 横屏）", "Macro Finance Briefing & Charts (16:9)",
        "16:9", "finance_briefing_16x9",
        "沉稳黑金与深蓝动态背景叠加K线波动、分组柱状与突发快讯横幅，配财经脉动长配乐，适合日更商业解读。",
        "Executive finance briefing layering candlestick & grouped bar charts over obsidian-gold motion backdrops with financial explainer pulse music.",
        shots=[
            {"id": "s1", "path": mbg18[0], "duration": 4.8, "transition_out": {"type": "xfade", "xfade_effect": "wipeleft", "duration": 0.45}},
            {"id": "s2", "path": s18, "duration": 4.8, "transition_out": {"type": "xfade", "xfade_effect": "wipeleft", "duration": 0.45}},
            {"id": "s3", "path": mbg18[1], "duration": 4.8},
        ],
        overlays=[
            {"path": pick(category="22", aspect="16:9", compositing_mode="screen_blend", query="K线 波动"), "mode": "screen_blend", "start": 0.5, "end": 5.0, "opacity": 0.90},
            {"path": pick(category="22", aspect="16:9", compositing_mode="screen_blend", query="分组柱状图"), "mode": "screen_blend", "start": 5.2, "end": 9.8, "opacity": 0.90},
            {"path": pick(category="24", aspect="16:9", has_alpha=True, ext=".webm", query="突发 快讯 横幅"), "mode": "alpha_over", "start": 9.8, "end": 13.4, "opacity": 0.95},
        ],
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="财经 知识 解说"), "trim_start": 6.0, "gain_db": -16.5},
            "sfx": [{"path": pick(category="02", role="foley_sfx", ext=".wav", query="弹窗 提示 科技"), "at": "cut:1", "align_peak": True}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        },
    )))

    # 19: Vintage cinema
    s19 = pick_distinct(3, category="08", aspect="16:9", query="江南 秋日 木屋 雪夜 大桥")
    tr19 = pick(category="03", compositing_mode="screen_blend", query="胶片 漏光 复古")
    out.append((19, make_recipe(
        19, "vintage_cinema",
        "复古胶片怀旧影院质感短片（16:9 横屏）", "Vintage 35mm Film Cinema Vignette (16:9)",
        "16:9", "vintage_film_16x9",
        "结合学院派4:3或欧洲1.66遮幅、胶片漏光闪白转场、颗粒底纹与温暖怀旧胶片调色，重现经典银幕温度。",
        "Warm nostalgic 35mm vignette pairing classic aspect matte, film grain overlay, light-leak burn cuts, Kodak-inspired LUT, and heartfelt nostalgia score.",
        shots=[
            {"id": "s1", "path": s19[0], "duration": 4.8, "transition_out": {"type": "screen_overlay", "path": tr19, "micro_xfade": 0.14}},
            {"id": "s2", "path": s19[1], "duration": 4.8, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.7}},
            {"id": "s3", "path": s19[2], "duration": 4.8},
        ],
        overlays=[
            {"path": pick(category="10", aspect="16:9", query="胶片 颗粒 划痕 噪点"), "mode": "overlay_blend", "start": 0.0, "end": 13.5, "opacity": 0.28, "loop": True},
            {"path": pick(category="20", aspect="16:9", has_alpha=True, query="166 4比3 复古 遮幅"), "mode": "alpha_over", "start": 0.0, "end": 13.5, "opacity": 1.0},
        ],
        global_lut={"path": pick(category="06", ext=".cube", query="复古 怀旧 胶片 暖黄"), "intensity": 0.75},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="温暖 家庭 怀旧 记忆"), "trim_start": 0.0, "gain_db": -16.5},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="壁炉 篝火 秋风"), "gain_db": -26.0, "loop": True},
            "sfx": [],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 12.0},
        },
    )))

    # 20: Cosmic sci-fi
    mbg20 = pick(category="09", aspect="16:9", query="深空 星云 光速 星海")
    s20 = pick_distinct(2, category="08", aspect="16:9", query="太空 地球 极光 星空 深海")
    tr20 = pick(category="03", compositing_mode="screen_blend", query="炫光 闪光 光晕 星空")
    out.append((20, make_recipe(
        20, "cosmic_scifi",
        "星际深空科幻纪元巡航（16:9 横屏）", "Cosmic Sci-Fi Deep-Space Odyssey (16:9)",
        "16:9", "scifi_cosmic_16x9",
        "光速星海穿梭引出太空地球全息扫描，叠全息光学层、星际奇观管弦配乐与深空低频共鸣，营造宏大宇宙叙事。",
        "Deep-space cosmic voyage transitioning from star-warp nebula into holographic Earth orbit with anamorphic glow and cosmic wonder score.",
        shots=[
            {"id": "s1", "path": mbg20, "duration": 4.8, "transition_out": {"type": "screen_overlay", "path": tr20, "micro_xfade": 0.14}},
            {"id": "s2", "path": s20[0], "duration": 5.0, "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.8}},
            {"id": "s3", "path": s20[1], "duration": 5.0},
        ],
        overlays=[
            {"path": pick(category="04", aspect="16:9", compositing_mode="screen_blend", query="星空 粒子 光束 全息"), "mode": "screen_blend", "start": 0.0, "end": 13.8, "opacity": 0.45, "loop": True},
            {"path": pick(category="20", aspect="16:9", has_alpha=True, query="235 200 遮幅"), "mode": "alpha_over", "start": 0.0, "end": 13.8, "opacity": 1.0},
        ],
        global_lut={"path": pick(category="06", ext=".cube", query="科幻 深蓝 太空 赛博"), "intensity": 0.65},
        audio={
            "bgm": {"path": pick(category="02", role="score_60s", ext=".wav", query="星际 宇宙 科幻 奇观"), "trim_start": 2.0, "gain_db": -16.0},
            "ambience": {"path": pick(category="02", role="ambience_bed", ext=".wav", query="深海 冰川 低沉 共鸣"), "gain_db": -26.0, "loop": True},
            "sfx": [{"path": pick(category="02", role="cliffhanger_stinger", ext=".wav", query="科幻 史诗 空间"), "at": "cut:1", "align_peak": True}],
            "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
        },
    )))
    return out


def main() -> int:
    RECIPES_DIR.mkdir(parents=True, exist_ok=True)
    all_recipes = build_vertical_recipes() + build_widescreen_recipes()
    assert len(all_recipes) == 20
    summary = []
    for idx, doc in all_recipes:
        out_file = RECIPES_DIR / f"recipe_{idx:02d}.edit.json"
        with out_file.open("w", encoding="utf-8") as fh:
            json.dump(doc, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        summary.append(
            {
                "file": out_file.name,
                "recipe_id": doc["recipe_id"],
                "aspect": doc["canvas"]["aspect_ratio"],
                "shots": len(doc["shots"]),
                "overlays": len(doc["overlays"]),
                "sfx": len((doc.get("audio") or {}).get("sfx") or []),
            }
        )
    print(json.dumps({"generated": len(summary), "recipes": summary}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
