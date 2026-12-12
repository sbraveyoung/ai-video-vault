#!/usr/bin/env python3
"""Generate 20 Machine-Readable Beat-Sync Cut-Grid JSON Templates
(beatgrid_01..20.json) + 20 co-located .meta.json sidecars in:
31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/

Links REAL verified disk paths in 02_audio (drum_01..50, sfx_*, sting_*),
03_transitions (trans_*.mp4 with exact visual_cut_peak_sec), 28_genre_sound_kits
(mix_*.wav), and 31_ (av_trans_01..20.mp4) with zero-math precomputed cut tables.
"""
from __future__ import annotations

import glob
import json
import math
from pathlib import Path
from typing import Any

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
CAT31_NAME = "31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件"
CAT31 = ROOT / CAT31_NAME


def _load_meta_pool(pattern: str) -> list[dict[str, Any]]:
    items = []
    for mp in sorted(glob.glob(str(ROOT / pattern))):
        d = json.loads(Path(mp).read_text(encoding="utf-8"))
        if d.get("contains_people") or d.get("contains_vocals"):
            continue
        rel = d.get("relative_path")
        if rel and (ROOT / rel).is_file():
            items.append(d)
    return items


def _find_by_prefix(pool: list[dict[str, Any]], prefix: str) -> dict[str, Any]:
    for d in pool:
        if d["file_name"].startswith(prefix):
            return d
    raise KeyError(f"Asset prefix not found: {prefix}")


# (idx, zh, slug, bpm, target_dur, aspect, platform, curve, drum_pfx, av_idx, trans_pfxs, sfx_pfxs, mix_pfx, moods, scenes, genres)
GRID_SPECS: list[tuple[Any, ...]] = [
    (1, "抖音128BPM爆款黄金钩子快剪", "Douyin128HookDrop", 128, 15, "9:16", "douyin_9x16", "hook_drop_rapid",
     "drum_09_", 1, ["trans_43_", "trans_86_", "trans_90_"], ["sfx_01_", "sfx_02_", "sfx_120_", "sfx_125_"], "mix_10_",
     ["爆款节奏", "高能卡点", "明快爽感"], ["抖音开场", "卡点混剪", "节奏反转"], ["douyin_short", "short_drama_9x16"]),
    (2, "赛博暗夜140BPM陷阱鼓极限卡点", "CyberTrap140Sprint", 140, 15, "9:16", "douyin_9x16", "hyper_montage_sprint",
     "drum_01_", 2, ["trans_56_", "trans_75_", "trans_83_"], ["sfx_07_", "sfx_108_", "sfx_120_", "sfx_122_"], "mix_06_",
     ["赛博潮流", "极速高燃", "冷峻紧凑"], ["赛博雨夜", "故障卡点", "科技酷炫"], ["douyin_short", "scifi_cyberpunk"]),
    (3, "高奢黑金122BPM商业带货节奏", "Luxury122PromoSnap", 122, 15, "9:16", "douyin_9x16", "ecommerce_hero_snap",
     "drum_40_", 3, ["trans_45_", "trans_65_", "trans_90_"], ["sfx_08_", "sfx_02_", "sfx_124_", "sfx_06_"], "mix_10_",
     ["奢华精致", "时尚律动", "商业高级"], ["高端电商", "新品种草", "品牌片头"], ["ecommerce_promo", "luxury_tvc"]),
    (4, "都市悬疑112BPM短剧反转阶梯", "UrbanSuspense112Stair", 112, 30, "9:16", "douyin_9x16", "suspense_staircase",
     "drum_24_", 4, ["trans_46_", "trans_69_", "trans_88_"], ["sfx_03_", "sfx_04_", "sfx_110_", "sfx_123_"], "mix_01_",
     ["悬疑紧绷", "阶梯递进", "强反转感"], ["都市短剧", "悬念集尾", "剧情剪辑"], ["short_drama_9x16", "douyin_short"]),
    (5, "高燃动作132BPM重击脉冲混剪", "Action132PulseCut", 132, 15, "9:16", "douyin_9x16", "hook_drop_rapid",
     "drum_15_", 5, ["trans_61_", "trans_58_", "trans_100_"], ["sfx_119_", "sfx_121_", "sfx_125_", "sfx_116_"], "mix_16_",
     ["震撼力量", "电音推进", "燃向热血"], ["动作高燃", "变身转场", "燃向混剪"], ["action_trailer", "douyin_short"]),
    (6, "霹雳惊雷145BPM三连音爆燃剪", "Triplet145Lightning", 145, 15, "9:16", "douyin_9x16", "hyper_montage_sprint",
     "drum_03_", 6, ["trans_52_", "trans_85_", "trans_100_"], ["sfx_120_", "sfx_122_", "sfx_04_", "sfx_108_"], "mix_16_",
     ["极致高能", "三连音卡点", "雷霆冲击"], ["短剧高潮", "反转爆点", "高能混剪"], ["douyin_short", "short_drama_9x16"]),
    (7, "抖音124BPM四拍潮流种草节奏", "Pop124FourOnFloor", 124, 30, "9:16", "douyin_9x16", "ecommerce_hero_snap",
     "drum_11_", 7, ["trans_67_", "trans_80_", "trans_94_"], ["sfx_05_", "sfx_06_", "sfx_02_", "sfx_08_"], "mix_11_",
     ["轻快明朗", "潮流爆款", "弹性节拍"], ["好物分享", "潮流Vlog", "快剪种草"], ["douyin_short", "ecommerce_promo"]),
    (8, "国风武侠136BPM急促战鼓连斩", "Wuxia136BattleCut", 136, 30, "9:16", "douyin_9x16", "trailer_three_act",
     "drum_07_", 8, ["trans_41_", "trans_58_", "trans_74_"], ["sfx_105_", "sfx_121_", "sfx_127_", "sfx_01_"], "mix_05_",
     ["古风燃向", "战鼓凌厉", "武侠史诗"], ["古风武侠", "仙侠斗法", "国潮卡点"], ["guofeng_xianxia", "short_drama_9x16"]),
    (9, "星际科幻128BPM故障微粒跃迁", "SciFi128WarpGrid", 128, 30, "9:16", "douyin_9x16", "hook_drop_rapid",
     "drum_17_", 9, ["trans_43_", "trans_86_", "trans_96_"], ["sfx_117_", "sfx_107_", "sfx_108_", "sfx_07_"], "mix_08_",
     ["科幻跃迁", "精密电子", "未来疾速"], ["数码测评", "AI视觉", "科幻短片"], ["scifi_cyberpunk", "tech_review_9x16"]),
    (10, "治愈慢生活96BPM昼夜柔光旅拍", "Healing96SlowLife", 96, 60, "9:16", "douyin_9x16", "lofi_healing_sway",
     "drum_23_", 10, ["trans_63_", "trans_92_", "trans_94_"], ["sfx_11_", "sfx_109_", "sfx_128_", "sfx_05_"], "mix_15_",
     ["松弛治愈", "温暖柔缓", "自然呼吸"], ["昼夜延时", "治愈Vlog", "自然空镜"], ["cinematic_vlog", "emotional_drama"]),
    (11, "横屏120BPM宽银幕电影节奏", "Cinema120Widescreen", 120, 30, "16:9", "wechat_bilibili_16x9", "trailer_three_act",
     "drum_06_", 11, ["trans_01_", "trans_04_", "trans_27_"], ["sfx_01_", "sfx_111_", "sfx_124_", "sfx_126_"], "mix_16_",
     ["史诗大气", "电影节奏", "宽银幕张力"], ["品牌宣传片", "电影预告", "横屏中视频"], ["cinema_trailer", "wechat_mid_16x9"]),
    (12, "人文纪录80BPM胶片留白慢剪", "DocLofi80FilmPacing", 80, 60, "16:9", "wechat_bilibili_16x9", "lofi_healing_sway",
     "drum_20_", 12, ["trans_01_", "trans_25_", "trans_33_"], ["sfx_11_", "sfx_100_", "sfx_109_", "sfx_08_"], "mix_09_",
     ["人文克制", "复古胶片", "叙事沉静"], ["人文纪录片", "建筑巡礼", "深度叙事"], ["documentary_culture", "wechat_mid_16x9"]),
    (13, "科技发布126BPM全息科普节拍", "TechKeynote126Grid", 126, 30, "16:9", "wechat_bilibili_16x9", "explainer_chapter_pulse",
     "drum_13_", 13, ["trans_02_", "trans_24_", "trans_27_"], ["sfx_107_", "sfx_07_", "sfx_05_", "sfx_125_"], "mix_08_",
     ["干练前沿", "数据精准", "科技感"], ["科技发布会", "硬件评测", "科普专栏"], ["tech_review_16x9", "knowledge_explainer"]),
    (14, "商业快剪135BPM甩镜硬核卡点", "Commercial135Whip", 135, 15, "16:9", "wechat_bilibili_16x9", "hook_drop_rapid",
     "drum_02_", 14, ["trans_08_", "trans_04_", "trans_27_"], ["sfx_125_", "sfx_122_", "sfx_120_", "sfx_02_"], "mix_10_",
     ["干脆利落", "高能商业", "节奏紧凑"], ["产品TVC", "快节奏B站", "开场片头"], ["bilibili_16x9", "ecommerce_promo"]),
    (15, "史诗大片132BPM三幕高潮预告", "Epic132ThreeActTrailer", 132, 60, "16:9", "wechat_bilibili_16x9", "trailer_three_act",
     "drum_15_", 15, ["trans_09_", "trans_13_", "trans_22_"], ["sfx_111_", "sfx_112_", "sfx_115_", "sfx_119_"], "mix_16_",
     ["宏大史诗", "三幕递进", "震撼定音"], ["年度预告", "史诗混剪", "盛典开场"], ["cinema_trailer", "youtube_landscape"]),
    (16, "赛博电竞142BPM碎拍故障矩阵", "Cyber142Breakbeat", 142, 15, "16:9", "wechat_bilibili_16x9", "hyper_montage_sprint",
     "drum_19_", 16, ["trans_02_", "trans_15_", "trans_32_"], ["sfx_07_", "sfx_108_", "sfx_114_", "sfx_121_"], "mix_06_",
     ["赛博硬核", "碎拍疾速", "电子高压"], ["电竞高光", "AI矩阵", "赛博科幻"], ["gaming_montage", "scifi_cyberpunk"]),
    (17, "东方古风92BPM水墨章节韵律", "Guofeng92InkCadence", 92, 60, "16:9", "wechat_bilibili_16x9", "explainer_chapter_pulse",
     "drum_22_", 17, ["trans_03_", "trans_07_", "trans_26_"], ["sfx_104_", "sfx_109_", "sfx_128_", "sfx_103_"], "mix_04_",
     ["东方意境", "沉稳典雅", "水墨留白"], ["古风纪录片", "文化专栏", "非遗影像"], ["guofeng_xianxia", "documentary_culture"]),
    (18, "财经科普105BPM精密数据时钟", "Finance105ClockGrid", 105, 60, "16:9", "wechat_bilibili_16x9", "explainer_chapter_pulse",
     "drum_25_", 18, ["trans_04_", "trans_06_", "trans_23_"], ["sfx_09_", "sfx_05_", "sfx_06_", "sfx_02_"], "mix_07_",
     ["理性克制", "精密节奏", "信息清晰"], ["财经解说", "知识中视频", "图表拆解"], ["knowledge_explainer", "wechat_mid_16x9"]),
    (19, "悬疑探案85BPM心跳低压节奏", "Suspense85Heartbeat", 85, 30, "16:9", "wechat_bilibili_16x9", "suspense_staircase",
     "drum_29_", 19, ["trans_11_", "trans_12_", "trans_31_"], ["sfx_10_", "sfx_113_", "sfx_118_", "sfx_123_"], "mix_12_",
     ["低压悬疑", "心跳逼近", "暗黑电影"], ["悬疑解析", "探案剧评", "暗夜叙事"], ["emotional_drama", "wechat_mid_16x9"]),
    (20, "超高速160BPM星际终局爆燃", "Hyper160Supernova", 160, 15, "16:9", "wechat_bilibili_16x9", "hyper_montage_sprint",
     "drum_50_", 20, ["trans_17_", "trans_09_", "trans_27_"], ["sfx_117_", "sfx_119_", "sfx_120_", "sfx_116_"], "mix_13_",
     ["极限160BPM", "星际超燃", "终极高潮"], ["预告片终章", "极速混剪", "宇宙科幻"], ["cinema_trailer", "scifi_cyberpunk"]),
]


def _build_beat_pattern(curve: str, bpm: int, target_dur: int) -> list[tuple[float, str, str]]:
    """Return list of (step_beats, energy_label, camera_motion_hint) covering target_dur."""
    sec_per_beat = 60.0 / bpm
    total_beats = target_dur / sec_per_beat
    if curve == "hook_drop_rapid":
        cycle = [(4.0, "hook", "zoom_in"), (4.0, "build", "pan_right"), (2.0, "drop", "punch_cut"),
                 (2.0, "rapid_burst", "whip_pan"), (1.0, "rapid_burst", "punch_cut"), (1.0, "rapid_burst", "zoom_in"),
                 (2.0, "climax", "zoom_out"), (4.0, "breather", "static_hero")]
    elif curve == "hyper_montage_sprint":
        cycle = [(2.0, "hook", "punch_cut"), (2.0, "build", "whip_pan"), (2.0, "drop", "zoom_in"),
                 (1.0, "rapid_burst", "punch_cut"), (1.0, "rapid_burst", "punch_cut"), (2.0, "rapid_burst", "whip_pan"),
                 (2.0, "climax", "zoom_out"), (4.0, "outro", "zoom_in")]
    elif curve == "ecommerce_hero_snap":
        cycle = [(2.0, "hook", "zoom_in"), (4.0, "feature", "pan_left"), (2.0, "drop", "punch_cut"),
                 (2.0, "detail_flash", "zoom_in"), (2.0, "detail_flash", "pan_right"), (4.0, "cta_hold", "static_hero")]
    elif curve == "suspense_staircase":
        cycle = [(8.0, "establish", "zoom_in"), (4.0, "build", "pan_left"), (4.0, "tension", "zoom_in"),
                 (2.0, "escalation", "punch_cut"), (2.0, "climax_slam", "zoom_out"), (4.0, "breather", "static_hero")]
    elif curve == "explainer_chapter_pulse":
        cycle = [(8.0, "chapter_open", "static_hero"), (8.0, "data_explain", "zoom_in"),
                 (4.0, "callout_pop", "pan_right"), (8.0, "deep_dive", "zoom_out"), (4.0, "summary_cut", "static_hero")]
    elif curve == "trailer_three_act":
        cycle = [(8.0, "act1_establish", "zoom_in"), (4.0, "act2_rise", "pan_right"), (4.0, "act2_build", "zoom_in"),
                 (2.0, "act3_drop", "punch_cut"), (2.0, "act3_surge", "whip_pan"), (1.0, "rapid_burst", "punch_cut"),
                 (1.0, "rapid_burst", "punch_cut"), (2.0, "climax_slam", "zoom_out"), (4.0, "stinger_hold", "static_hero")]
    else:  # lofi_healing_sway
        cycle = [(8.0, "establish", "zoom_in"), (8.0, "breather", "pan_right"),
                 (8.0, "transition_pair", "zoom_out"), (8.0, "reflection", "pan_left")]

    out: list[tuple[float, str, str]] = []
    acc = 0.0
    i = 0
    while acc < total_beats - 0.5:
        sb, energy, cam = cycle[i % len(cycle)]
        if acc + sb > total_beats + 0.25:
            sb = max(1.0, round(total_beats - acc, 2))
        out.append((sb, energy, cam))
        acc += sb
        i += 1
    return out


def main() -> int:
    CAT31.mkdir(parents=True, exist_ok=True)
    drums = _load_meta_pool("02_audio_音频素材/rhythm_drums_卡点鼓组与节拍循环/*.meta.json")
    sfx_pool = _load_meta_pool("02_audio_音频素材/sfx_高频音效/*.meta.json")
    trans_pool = _load_meta_pool("03_transitions_视频转场/*.meta.json")
    mix_pool = _load_meta_pool("28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_*.wav.meta.json")
    av_pool = _load_meta_pool(f"{CAT31_NAME}/av_trans_*.mp4.meta.json")

    built = []
    for sp in GRID_SPECS:
        (idx, zh, slug, bpm, target_dur, aspect, platform, curve,
         drum_pfx, av_idx, trans_pfxs, sfx_pfxs, mix_pfx, moods, scenes, genres) = sp

        drum_m = _find_by_prefix(drums, drum_pfx)
        av_m = _find_by_prefix(av_pool, f"av_trans_{av_idx:02d}_")
        mix_m = _find_by_prefix(mix_pool, mix_pfx)
        trans_ms = [_find_by_prefix(trans_pool, p) for p in trans_pfxs]
        sfx_ms = [_find_by_prefix(sfx_pool, p) for p in sfx_pfxs]

        sec_per_beat = 60.0 / bpm
        sec_per_bar = sec_per_beat * 4.0
        pattern = _build_beat_pattern(curve, bpm, target_dur)

        cuts: list[dict[str, Any]] = []
        t_cur = 0.0
        beat_cur = 0.0
        for ci, (sb, energy, cam) in enumerate(pattern):
            shot_dur = round(sb * sec_per_beat, 4)
            t_cut = round(t_cur, 4)
            bar_num = int(beat_cur // 4.0) + 1
            beat_in_bar = round((beat_cur % 4.0) + 1.0, 2)

            # Use presynced AV transition kit on hero drop/climax/chapter-switch cuts, and 03_ transitions on standard cuts
            use_av = (ci > 0) and (energy in ("drop", "climax", "climax_slam", "act3_drop", "transition_pair", "chapter_open"))
            tr_m = av_m if use_av else trans_ms[ci % len(trans_ms)]
            tr_mt = tr_m["measured_tech"]
            tr_comp = tr_m["compositing"]
            vpeak = float(tr_mt.get("visual_cut_peak_sec") or 0.5)
            ov_start = round(max(0.0, t_cut - vpeak), 4)

            sf_m = sfx_ms[ci % len(sfx_ms)]
            sf_mt = sf_m["measured_tech"]
            sf_comp = sf_m["compositing"]
            apeak = float(sf_mt.get("sync_peak_sec") or 0.0)
            sfx_start = round(max(0.0, t_cut - apeak), 4)

            entry: dict[str, Any] = {
                "cut_index": ci,
                "bar": bar_num,
                "beat_in_bar": beat_in_bar,
                "cumulative_beat": round(beat_cur, 2),
                "time_sec": t_cut,
                "frame_30fps": int(round(t_cut * 30.0)),
                "frame_60fps": int(round(t_cut * 60.0)),
                "shot_duration_sec": shot_dur,
                "shot_duration_beats": sb,
                "shot_energy": energy,
                "camera_motion_hint": cam,
                "transition_asset": None if ci == 0 else {
                    "path": tr_m["relative_path"],
                    "mode": tr_comp.get("mode", "screen_blend"),
                    "is_presynced_av_kit": use_av,
                    "visual_cut_peak_sec": vpeak,
                    "overlay_start_sec": ov_start,
                    "overlay_start_frame_30fps": int(round(ov_start * 30.0)),
                    "overlay_start_frame_60fps": int(round(ov_start * 60.0)),
                    "duration_sec": float(tr_mt.get("duration_sec") or 1.2),
                },
                "sfx_asset": None if (ci == 0 or use_av) else {
                    "path": sf_m["relative_path"],
                    "sync_peak_sec": apeak,
                    "trigger_start_sec": sfx_start,
                    "gain_db": float(sf_comp.get("recommended_gain_db") or -10.0),
                },
            }
            cuts.append(entry)
            t_cur += shot_dur
            beat_cur += sb

        actual_dur = round(t_cur, 3)
        tag = "9x16" if aspect == "9:16" else "16x9"
        fname = f"beatgrid_{idx:02d}_{zh}_{slug}_{target_dur}s_{tag}.json"
        out_json = CAT31 / fname
        rel = f"{CAT31_NAME}/{fname}"

        grid_doc = {
            "schema_version": "1.0",
            "grid_id": f"beatgrid_{idx:02d}_{slug.lower()}",
            "title_zh": f"{zh}（{bpm} BPM · {target_dur}s · {aspect}）",
            "title_en": f"{slug} Beat-Sync Cut Grid ({bpm} BPM, {target_dur}s, {aspect})",
            "platform_profile": platform,
            "aspect_ratio": aspect,
            "canvas": {"width": 1080, "height": 1920} if aspect == "9:16" else {"width": 1920, "height": 1080},
            "bpm": bpm,
            "time_signature": "4/4",
            "sec_per_beat": round(sec_per_beat, 6),
            "sec_per_bar": round(sec_per_bar, 6),
            "target_duration_sec": target_dur,
            "actual_grid_duration_sec": actual_dur,
            "pacing_curve": curve,
            "contains_people": False,
            "contains_vocals": False,
            "audio_backbone": {
                "drum_loop": {
                    "path": drum_m["relative_path"],
                    "bpm": drum_m["measured_tech"].get("bpm", bpm),
                    "duration_sec": drum_m["measured_tech"].get("duration_sec"),
                    "sync_peak_sec": drum_m["measured_tech"].get("sync_peak_sec"),
                    "loop": True,
                    "recommended_gain_db": -14.0,
                },
                "voice_pocket_submix_60s": {
                    "path": mix_m["relative_path"],
                    "bpm": mix_m["measured_tech"].get("bpm"),
                    "measured_lufs": mix_m["measured_tech"].get("measured_lufs", -20.0),
                    "recommended_gain_db": -2.0,
                },
            },
            "hero_presynced_av_transition": {
                "path": av_m["relative_path"],
                "visual_cut_peak_sec": av_m["measured_tech"]["visual_cut_peak_sec"],
                "sync_peak_sec": av_m["measured_tech"]["sync_peak_sec"],
                "av_sync_offset_ms": av_m["measured_tech"]["av_sync_offset_ms"],
                "mode": "screen_blend",
            },
            "cuts": cuts,
        }
        out_json.write_text(json.dumps(grid_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        av_mt = av_m["measured_tech"]
        vpk = av_mt["visual_cut_peak_sec"]
        apk = av_mt["sync_peak_sec"]
        off_ms = av_mt["av_sync_offset_ms"]
        snip = (
            f"/opt/homebrew/bin/ffmpeg -stream_loop -1 -i \"{drum_m['relative_path']}\" "
            f"-i \"{mix_m['relative_path']}\" -t {actual_dur:.3f} "
            f"-filter_complex \"[0:a]volume=-14dB[d];[1:a]volume=-2dB[m];"
            f"[d][m]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]\" "
            f"-map \"[a]\" -c:a aac -ar 48000 -ac 2 out_beatgrid_{idx:02d}_bed.m4a"
        )
        meta = {
            "schema_version": "1.0",
            "asset_id": f"cat31_beatgrid_{idx:02d}_{slug.lower()}_{target_dur}s_{tag}",
            "file_name": fname,
            "relative_path": rel,
            "category": CAT31_NAME,
            "subcategory": "beat_sync_cut_grid_json",
            "asset_type": "beat_sync_pacing_template",
            "summary_zh": (
                f"AI 零数学精准卡点切镜网格「{zh}」（{bpm} BPM，{target_dur}s {aspect}，{len(cuts)} 镜 {curve} 节奏曲线）："
                f"已预计算 30fps/60fps 精确切点帧、02_ 鼓组（{drum_m['file_name']}）、03_ 转场峰值前移起点、"
                f"02_ SFX 瞬态触发点及 31_ 帧级音画同步转场（误差 {off_ms:+.1f} ms）。"
            ),
            "summary_en": (
                f"Machine-readable zero-math beat-sync cut-grid '{slug}' ({bpm} BPM, {target_dur}s {aspect}, "
                f"{len(cuts)} cuts, '{curve}' curve) linking verified 02_ drum loop, peak-aligned 03_ transitions, "
                f"02_ SFX transients, 28_ voice-pocket bed, and 31_ sub-frame AV transition ({off_ms:+.1f} ms)."
            ),
            "ai_director_notes_zh": (
                f"读取 cuts[] 即可按 shot_duration_sec 裁切任意用户镜头，直接用 overlay_start_sec 与 trigger_start_sec "
                f"落盘转场与音效，全程无需人工换算 BPM 帧率与峰值偏移。"
            ),
            "when_to_use_zh": f"为 {aspect} {platform} 视频按 {bpm} BPM（约 {target_dur}s）自动执行节拍卡点剪辑时直接加载本模板。",
            "avoid_when_zh": f"请勿直接用本 {aspect} 模板中的转场路径套用于相反画幅；替换鼓组时需保持 BPM 与 {bpm} 一致。",
            "narrative_role": "beat_sync_cut_grid",
            "mood_tags": moods,
            "scene_tags": scenes,
            "genre_fit": genres,
            "contains_people": False,
            "contains_vocals": False,
            "compositing": {
                "mode": "beat_grid_recipe_json",
                "has_alpha": False,
                "loopable": False,
                "recommended_gain_db": -14.0,
                "ffmpeg_snippet": snip,
            },
            "measured_tech": {
                "file_size_bytes": out_json.stat().st_size,
                "grid_id": grid_doc["grid_id"],
                "aspect_ratio": aspect,
                "bpm": bpm,
                "target_duration_sec": target_dur,
                "duration_sec": actual_dur,
                "pacing_curve": curve,
                "cut_count": len(cuts),
                "visual_cut_peak_sec": vpk,
                "sync_peak_sec": apk,
                "av_sync_offset_ms": off_ms,
                "linked_drum_path": drum_m["relative_path"],
                "linked_voice_pocket_mix_path": mix_m["relative_path"],
                "linked_av_trans_path": av_m["relative_path"],
                "all_paths_verified_on_disk": True,
            },
        }
        Path(f"{out_json}.meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        built.append((fname, bpm, target_dur, aspect, len(cuts), off_ms))

    for row in built:
        print(row)
    print(f"DONE {len(built)}/20 beatgrid JSONs + sidecars")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
