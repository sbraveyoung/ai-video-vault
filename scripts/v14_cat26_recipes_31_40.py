#!/usr/bin/env python3
"""Build widescreen 16:9 AI edit recipes recipe_31..40.edit.json inside
26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes/.

Leverages categories 18_, 19_, 20_, 22_, 23_, 24_, 28_, 29_, 30_, and 31_.
Resolves every path dynamically from disk and enforces zero-people / zero-vocals.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from v14_cat26_recipes_21_30 import (  # noqa: E402
    C02_AMB, C02_DRUM, C02_SFX, C02_STING, C03, C06, C08, C09, C12,
    C18, C19, C20, C22, C23, C24, C28, C29, C30, C31,
    RECIPES_DIR, rig_slots, rp, slot_ov,
)


def make_w(rid: str, zh: str, en: str, genre: str, dz: str, de: str, lut: str | None = None, lut_i: float = 0.55) -> dict[str, Any]:
    doc: dict[str, Any] = {
        "schema_version": "1.0",
        "recipe_id": rid,
        "title_zh": zh,
        "title_en": en,
        "genre": genre,
        "description_zh": dz,
        "description_en": de,
        "canvas": {"width": 1920, "height": 1080, "fps": 30, "aspect_ratio": "16:9"},
        "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.3, "fade_out": 0.5},
    }
    if lut:
        doc["global_lut"] = {"path": lut, "intensity": lut_i}
    return doc


def build_recipes() -> dict[str, dict[str, Any]]:
    recs: dict[str, dict[str, Any]] = {}

    # recipe_31 (Rendered -> ai_cut_09): Finance Studio Dual-Split + Candlestick/Ring + Dual Endcard
    s31 = rig_slots("rig_13_")
    r31 = make_w(
        "recipe_31_finance_studio_dual_split_data",
        "横屏财经演播厅双窗对比与全息图表（16:9）",
        "Widescreen Finance Studio Dual-Split & Data Infographics (16:9)",
        "finance_explainer_16x9",
        "30_财经极简白金章节卡开场+19_金融玻璃演播厅+29_左右双栏霓虹对比框实装双路素材+22_K线动画与90%环形仪表+24_财经蓝白字幕带与青光标注+30_B站/微信双推荐窗片尾+28_财经人声槽混音+31_全息激光转场。",
        "Finance minimal chapter opener (30_), glass finance & newsroom studios (19_), 2-column neon split rig (29_) with dual feeds, candlestick & 90% ring gauge (22_), finance ticker & cyan pointer (24_), dual endcard (30_), 60s voice-pocket bed (28_), and holo-laser AV transition (31_).",
        rp(C06, "lut_35_", ".cube"), 0.45,
    )
    r31["shots"] = [
        {"id": "open", "path": rp(C30, "bumper_22_", ".mp4"), "duration": 3.0,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_13_", ".mp4"), "micro_xfade": 0.12, "use_audio": True, "audio_gain_db": -8.0}},
        {"id": "fin", "path": rp(C19, "vset_07_", ".mp4"), "duration": 4.2,
         "transition_out": {"type": "xfade", "xfade_effect": "smoothleft", "duration": 0.5}},
        {"id": "dual", "path": rp(C19, "vset_01_", ".mp4"), "duration": 4.4,
         "transition_out": {"type": "screen_overlay", "path": rp(C03, "trans_24_", ".mp4"), "micro_xfade": 0.12}},
        {"id": "end", "path": rp(C30, "bumper_19_", ".mp4"), "duration": 3.6},
    ]
    r31["overlays"] = [
        {"path": rp(C22, "info_07_", ".mp4"), "mode": "screen_blend", "start": 3.0, "end": 6.9, "opacity": 0.92},
        {"path": rp(C24, "card_22_", ".mp4"), "mode": "screen_blend", "start": 3.2, "end": 6.9, "opacity": 0.90},
        slot_ov(rp(C09, "mbg_20_", ".mp4"), s31[0], 7.1, 11.0),
        slot_ov(rp(C08, "broll_106_", ".mp4"), s31[1], 7.1, 11.0),
        {"path": rp(C29, "rig_13_", ".webm"), "mode": "alpha_over", "start": 7.1, "end": 11.0, "opacity": 0.96, "loop": True},
        {"path": rp(C22, "info_11_", ".webm"), "mode": "alpha_over", "start": 7.4, "end": 10.9, "opacity": 0.95},
        {"path": rp(C24, "card_16_", ".webm"), "mode": "alpha_over", "start": 3.4, "end": 6.8, "opacity": 0.92},
    ]
    r31["audio"] = {
        "bgm": {"path": rp(C28, "mix_07_", ".wav"), "trim_start": 4.0, "gain_db": -4.0,
                "duck_windows": [{"start": 3.2, "end": 6.6, "duck_db": -3.5}, {"start": 7.4, "end": 10.6, "duck_db": -3.5}]},
        "sfx": [{"path": rp(C02_STING, "sting_16_", ".wav"), "at": 0.4, "align_peak": True, "gain_db": -9.0},
                {"path": rp(C02_SFX, "sfx_05_", ".wav"), "at": "cut:2", "align_peak": True, "gain_db": -10.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    r31["subtitles"] = {
        "path": rp(C12, "preset_11_", ".ass"),
        "lines": [{"start": 0.5, "end": 2.7, "style": "Main", "text": "季度观察 · 宏观周期研判"},
                  {"start": 7.3, "end": 10.6, "style": "Main", "text": "双维对比 · 全球流动性指标"}],
    }
    recs["recipe_31.edit.json"] = r31

    # recipe_32 (Rendered -> ai_cut_10): Anamorphic Fjord Aurora & Alpine Sunset Day-to-Night + Cinema Matte
    r32 = make_w(
        "recipe_32_anamorphic_fjord_aurora_timelapse",
        "横屏同机位峡湾极光与雪山晚霞电影遮幅（16:9）",
        "Widescreen Anamorphic Day-to-Aurora & Alpine Sunset Timelapse (16:9)",
        "documentary_cinema_16x9",
        "30_史诗黑金宽银幕开场+18_挪威峡湾晴日到极光星空与川西雪山日照金山同机位演变，叠加20_2.39香槟金线宽银幕遮幅、23_冷杉松针与电影拉焦光学层、28_自然纪录人声槽与31_变形镜头蓝光转场。",
        "Epic gold chapter opener (30_), matched fjord day-to-aurora & snow-mountain sunset pairs (18_), 2.39 champagne-gold cinema matte (20_), pine needles & rack-focus optics (23_), nature doc voice-pocket mix (28_), and anamorphic flare AV transition (31_).",
        rp(C06, "lut_10_", ".cube"), 0.52,
    )
    r32["shots"] = [
        {"id": "open", "path": rp(C30, "bumper_14_", ".mp4"), "duration": 3.0,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_11_", ".mp4"), "micro_xfade": 0.12, "use_audio": True, "audio_gain_db": -8.0}},
        {"id": "f_day", "path": rp(C18, "pair_15a_", ".png"), "duration": 3.4, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 1.1}},
        {"id": "f_aur", "path": rp(C18, "pair_15b_", ".png"), "duration": 3.8, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "screen_overlay", "path": rp(C03, "trans_12_", ".mp4"), "micro_xfade": 0.12}},
        {"id": "m_day", "path": rp(C18, "pair_13a_", ".png"), "duration": 3.0, "ken_burns": "pan_right", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 1.0}},
        {"id": "m_sun", "path": rp(C18, "pair_13b_", ".png"), "duration": 3.8, "ken_burns": "pan_right", "zoom_amount": 0.08},
    ]
    r32["overlays"] = [
        {"path": rp(C23, "fg_06_", ".png"), "mode": "alpha_over", "start": 2.9, "end": 9.0, "opacity": 0.58},
        {"path": rp(C23, "fg_anim_09_", ".webm"), "mode": "alpha_over", "start": 9.0, "end": 14.6, "opacity": 0.72, "loop": True},
        {"path": rp(C20, "matte_02_", ".png"), "mode": "alpha_over", "start": 0.0, "end": 14.8, "opacity": 0.96},
    ]
    r32["audio"] = {
        "bgm": {"path": rp(C28, "mix_09_", ".wav"), "trim_start": 2.0, "gain_db": -4.0},
        "ambience": {"path": rp(C02_AMB, "amb_06_", ".wav"), "gain_db": -25.0, "loop": True},
        "sfx": [{"path": rp(C02_STING, "sting_13_", ".wav"), "at": 0.5, "align_peak": True, "gain_db": -10.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    r32["subtitles"] = {
        "path": rp(C12, "preset_05_", ".ass"),
        "lines": [{"start": 3.4, "end": 8.2, "style": "Main", "text": "北纬六十九度 · 峡湾极光降临"},
                  {"start": 9.6, "end": 14.0, "style": "Main", "text": "暮色燃峰 · 冰川日照金山"}],
    }
    recs["recipe_32.edit.json"] = r32

    # recipe_33 (Rendered -> ai_cut_11): Future Lab Alert Shift + Cyber HUD Split + Radar + Endcard
    s33 = rig_slots("rig_22_")
    r33 = make_w(
        "recipe_33_future_lab_alert_cyber_hud",
        "横屏未来实验室警戒切换与HUD双窗分析（16:9）",
        "Widescreen Future Lab Alert Shift & Cyber HUD Split Analysis (16:9)",
        "scifi_tech_16x9",
        "18_纯白未来实验室白昼瞬间切换赛博警戒暗夜+29_赛博HUD双窗分析框同屏对照+22_五维雷达与经纬扫描+23_监控扫描线HUD+24_突发快讯横幅+30_赛博过场与双推荐片尾+28_科技人声槽混音+31_赛博频谱转场。",
        "Future lab day-to-alert-night pair (18_), cyber HUD dual-window split (29_) comparing normal vs alert states, 5-axis radar & global scan (22_), CCTV scanline HUD (23_), breaking news banner (24_), cyber panel & dual endcard (30_), tech voice-pocket mix (28_), and AV transition (31_).",
        rp(C06, "lut_90_", ".cube"), 0.52,
    )
    r33["shots"] = [
        {"id": "lab_day", "path": rp(C18, "pair_14a_", ".png"), "duration": 3.4, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_16_", ".mp4"), "micro_xfade": 0.10, "use_audio": True, "audio_gain_db": -8.0}},
        {"id": "lab_alert", "path": rp(C18, "pair_14b_", ".png"), "duration": 3.8, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "screen_overlay", "path": rp(C03, "trans_02_", ".mp4"), "micro_xfade": 0.10}},
        {"id": "hud_split", "path": rp(C09, "mbg_03_", ".mp4"), "duration": 4.2,
         "transition_out": {"type": "xfade", "xfade_effect": "fade", "duration": 0.4}},
        {"id": "end", "path": rp(C30, "bumper_21_", ".mp4"), "duration": 3.4},
    ]
    r33["overlays"] = [
        {"path": rp(C30, "bumper_18_", ".webm"), "mode": "alpha_over", "start": 0.0, "end": 3.1, "opacity": 0.90},
        {"path": rp(C23, "fg_anim_06_", ".webm"), "mode": "alpha_over", "start": 3.3, "end": 7.1, "opacity": 0.80, "loop": True},
        {"path": rp(C24, "card_21_", ".webm"), "mode": "alpha_over", "start": 3.5, "end": 7.0, "opacity": 0.95},
        slot_ov(rp(C18, "pair_14a_", ".png"), s33[0], 7.1, 11.0),
        slot_ov(rp(C18, "pair_14b_", ".png"), s33[1], 7.1, 11.0),
        {"path": rp(C29, "rig_22_", ".webm"), "mode": "alpha_over", "start": 7.1, "end": 11.0, "opacity": 0.96, "loop": True},
        {"path": rp(C22, "info_14_", ".webm"), "mode": "alpha_over", "start": 7.3, "end": 10.9, "opacity": 0.90},
    ]
    r33["audio"] = {
        "bgm": {"path": rp(C28, "mix_08_", ".wav"), "trim_start": 6.0, "gain_db": -4.0},
        "rhythm": {"path": rp(C02_DRUM, "drum_19_", ".wav"), "gain_db": -16.5, "loop": True},
        "sfx": [{"path": rp(C02_SFX, "sfx_114_", ".wav"), "at": "cut:1", "align_peak": True, "gain_db": -10.0},
                {"path": rp(C02_SFX, "sfx_107_", ".wav"), "at": "cut:2", "align_peak": True, "gain_db": -9.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    r33["subtitles"] = {
        "path": rp(C12, "preset_04_", ".ass"),
        "box_bg": True,
        "lines": [{"start": 3.6, "end": 6.8, "style": "Main", "text": "警报触发 · 实验舱进入暗夜模式"},
                  {"start": 7.4, "end": 10.7, "style": "Main", "text": "双窗遥测对比 · 五维异常扫描"}],
    }
    recs["recipe_33.edit.json"] = r33

    # recipe_34 (Rendered -> ai_cut_12): Jiangnan Rain & Tea Room Day/Night + Ancient Scroll Dual Split
    s34 = rig_slots("rig_23_")
    r34 = make_w(
        "recipe_34_jiangnan_tearoom_scroll_split",
        "横屏江南烟雨茶室昼夜与新中式画卷分屏（16:9）",
        "Widescreen Jiangnan Rain & Wabi-Sabi Tea Room Scroll Split (16:9)",
        "guofeng_documentary_16x9",
        "18_江南水巷白昼石桥至夜雨暖灯与侘寂茶室白昼至烛影对照，融入19_新中式雕花格栅虚拟厅、29_古风画卷双开窗、23_回纹木格窗与玻璃雨滴、30_宣纸朱印与黑金片尾及31_仙侠玉光转场。",
        "Matched Jiangnan water-alley & tea-room day/night pairs (18_), Chinese lattice virtual studio (19_), ancient scroll dual-window rig (29_), carved lattice & raindrop glass overlays (23_), ink-seal & gold endcard (30_), palace voice-pocket bed (28_), and jade cloud AV transition (31_).",
        rp(C06, "lut_02_", ".cube"), 0.55,
    )
    r34["shots"] = [
        {"id": "jn_d", "path": rp(C18, "pair_09a_", ".png"), "duration": 3.4, "ken_burns": "pan_right", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 1.0}},
        {"id": "jn_n", "path": rp(C18, "pair_09b_", ".png"), "duration": 3.8, "ken_burns": "pan_right", "zoom_amount": 0.08,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_17_", ".mp4"), "micro_xfade": 0.12, "use_audio": True, "audio_gain_db": -8.0}},
        {"id": "scroll", "path": rp(C19, "vset_06_", ".mp4"), "duration": 4.6,
         "transition_out": {"type": "luma_matte", "path": rp(C03, "trans_03_", ".mp4"), "duration": 1.1}},
        {"id": "out", "path": rp(C30, "bumper_20_", ".mp4"), "duration": 3.8},
    ]
    r34["overlays"] = [
        {"path": rp(C30, "bumper_17_", ".webm"), "mode": "alpha_over", "start": 0.0, "end": 3.2, "opacity": 0.92},
        {"path": rp(C23, "fg_anim_05_", ".webm"), "mode": "alpha_over", "start": 2.8, "end": 6.6, "opacity": 0.72, "loop": True},
        slot_ov(rp(C18, "pair_11a_", ".png"), s34[0], 6.4, 10.4),
        slot_ov(rp(C18, "pair_11b_", ".png"), s34[1], 6.4, 10.4),
        {"path": rp(C29, "rig_23_", ".mp4"), "mode": "screen_blend", "start": 6.4, "end": 10.4, "opacity": 0.95, "loop": True},
        {"path": rp(C23, "fg_16_", ".png"), "mode": "alpha_over", "start": 6.4, "end": 10.4, "opacity": 0.45},
    ]
    r34["audio"] = {
        "bgm": {"path": rp(C28, "mix_04_", ".wav"), "trim_start": 4.0, "gain_db": -4.0},
        "ambience": {"path": rp(C02_AMB, "amb_02_", ".wav"), "gain_db": -24.0, "loop": True},
        "sfx": [{"path": rp(C02_STING, "sting_39_", ".wav"), "at": 0.6, "align_peak": True, "gain_db": -10.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    r34["subtitles"] = {
        "path": rp(C12, "preset_12_", ".ass"),
        "lines": [{"start": 0.6, "end": 3.0, "style": "Main", "text": "江南烟雨 · 石桥入夜"},
                  {"start": 6.7, "end": 10.1, "style": "Main", "text": "茶室一窗 · 昼阳夜烛两重天"}],
    }
    recs["recipe_34.edit.json"] = r34

    # recipe_35: Dual Phone Bezel Comparison + Tech Desk + DualBarVS + 5-Star Rating
    s35 = rig_slots("rig_20_")
    r35 = make_w(
        "recipe_35_dual_phone_bezel_vs_review",
        "横屏双手机对比评测与桌面俯拍台面（16:9）",
        "Widescreen Dual-Phone Bezel Comparison & Tech Desk Review (16:9)",
        "tech_comparison_16x9",
        "19_暗哑极客科技桌垫与蓝金全息演播厅+29_双手机机身框嵌入两路9:16竖屏实拍+22_红蓝VS对比槽+24_五星鎏金评分条+28_科技人声槽+31_甩镜光流转场。",
        "Dark tech desk mat & holo science studio (19_), dual-phone bezel rig (29_) embedding two 9:16 vertical clips, red/blue VS compare bars (22_), 5-star rating reveal (24_), tech voice-pocket mix (28_), and whip-pan AV transition (31_).",
        rp(C06, "lut_90_", ".cube"), 0.45,
    )
    r35["shots"] = [
        {"id": "desk", "path": rp(C19, "plate_03_", ".png"), "duration": 4.4, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_14_", ".mp4"), "micro_xfade": 0.10, "use_audio": True}},
        {"id": "holo", "path": rp(C19, "vset_04_", ".mp4"), "duration": 5.2,
         "transition_out": {"type": "xfade", "xfade_effect": "smoothleft", "duration": 0.5}},
        {"id": "fin", "path": rp(C08, "broll_107_", ".mp4"), "duration": 4.4},
    ]
    r35["overlays"] = [
        slot_ov(rp(C08, "broll_01_", ".mp4"), s35[0], 0.3, 4.3),
        slot_ov(rp(C08, "broll_123_", ".mp4"), s35[1], 0.3, 4.3),
        {"path": rp(C29, "rig_20_", ".mp4"), "mode": "screen_blend", "start": 0.3, "end": 4.3, "opacity": 0.96, "loop": True},
        {"path": rp(C22, "info_23_", ".webm"), "mode": "alpha_over", "start": 4.5, "end": 8.9, "opacity": 0.95},
        {"path": rp(C24, "card_24_", ".webm"), "mode": "alpha_over", "start": 9.2, "end": 13.0, "opacity": 0.95},
    ]
    r35["audio"] = {
        "bgm": {"path": rp(C28, "mix_08_", ".wav"), "trim_start": 2.0, "gain_db": -4.0},
        "sfx": [{"path": rp(C02_SFX, "sfx_06_", ".wav"), "at": 9.5, "align_peak": True, "gain_db": -9.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_35.edit.json"] = r35

    # recipe_36: Vintage 16mm Film Gate + Autumn-to-Winter Valley + Sync Leader Opener
    r36 = make_w(
        "recipe_36_vintage_16mm_seasons_syncleader",
        "横屏复古16mm胶片片门与秋冬山谷对照（16:9）",
        "Widescreen Vintage 16mm Film Gate & Autumn-to-Winter Valley (16:9)",
        "vintage_cinema_16x9",
        "20_声画打板倒计时片头+18_秋日红叶至初冬大雪同机位山谷演变+20_16mm复古圆角片门遮幅+23_琥珀灯火与反转片边框+30_悲情留白定版+28_复古港风人声槽+31_胶片琥珀转场。",
        "Sync-leader countdown opener (20_), matched autumn-to-winter valley pair (18_), 16mm film gate matte (20_), vintage slide mount & amber bokeh (23_), minimal tragic endcard (30_), retro voice-pocket mix (28_), and light-leak AV transition (31_).",
        rp(C06, "lut_09_", ".cube"), 0.68,
    )
    r36["shots"] = [
        {"id": "sync", "path": rp(C20, "cal_07_", ".mp4"), "duration": 2.4,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_12_", ".mp4"), "micro_xfade": 0.12, "use_audio": True}},
        {"id": "aut", "path": rp(C18, "pair_10a_", ".png"), "duration": 4.2, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 1.1}},
        {"id": "win", "path": rp(C18, "pair_10b_", ".png"), "duration": 4.6, "ken_burns": "zoom_in", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "fade", "duration": 0.6}},
        {"id": "end", "path": rp(C30, "bumper_23_", ".mp4"), "duration": 3.5},
    ]
    r36["overlays"] = [
        {"path": rp(C23, "fg_12_", ".png"), "mode": "alpha_over", "start": 2.3, "end": 10.2, "opacity": 0.55},
        {"path": rp(C20, "matte_11_", ".png"), "mode": "alpha_over", "start": 2.3, "end": 10.2, "opacity": 0.94},
    ]
    r36["audio"] = {
        "bgm": {"path": rp(C28, "mix_14_", ".wav"), "trim_start": 4.0, "gain_db": -4.0},
        "ambience": {"path": rp(C02_AMB, "amb_16_", ".wav"), "gain_db": -25.0, "loop": True},
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_36.edit.json"] = r36

    # recipe_37: 2x2 Quad CCTV Mystery + Drone Telemetry POV + Crimson Cliffhanger
    s37 = rig_slots("rig_15_")
    r37 = make_w(
        "recipe_37_quad_cctv_drone_mystery",
        "横屏四宫格监控探案与无人机遥测POV（16:9）",
        "Widescreen 2x2 Quad CCTV & Drone Telemetry Investigation (16:9)",
        "mystery_investigation_16x9",
        "29_2x2四屏监控多视角框实装四路场景+23_无人机遥测动态HUD与电影机取景框+30_猩红定格冲击悬念边框+28_悬疑探案人声槽+02_心跳鼓点+31_双侧能量对撞转场。",
        "2x2 quad CCTV grid (29_) with 4 live feeds, animated drone telemetry HUD & cinema viewfinder (23_), crimson cliffhanger border (30_), mystery voice-pocket mix (28_), heartbeat drums, and dual-curtain AV transition (31_).",
        rp(C06, "lut_95_", ".cube"), 0.45,
    )
    r37["shots"] = [
        {"id": "d1", "path": rp(C08, "broll_107_", ".mp4"), "duration": 4.2,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_18_", ".mp4"), "micro_xfade": 0.12, "use_audio": True}},
        {"id": "q", "path": rp(C08, "broll_106_", ".mp4"), "duration": 5.0,
         "transition_out": {"type": "screen_overlay", "path": rp(C03, "trans_11_", ".mp4"), "micro_xfade": 0.12}},
        {"id": "cl", "path": rp(C18, "pair_12b_", ".png"), "duration": 4.4, "ken_burns": "zoom_in", "zoom_amount": 0.10},
    ]
    r37["overlays"] = [
        {"path": rp(C23, "fg_anim_07_", ".webm"), "mode": "alpha_over", "start": 0.0, "end": 4.1, "opacity": 0.85, "loop": True},
        slot_ov(rp(C18, "pair_12a_", ".png"), s37[0], 4.2, 9.0),
        slot_ov(rp(C18, "pair_12b_", ".png"), s37[1], 4.2, 9.0),
        slot_ov(rp(C08, "broll_106_", ".mp4"), s37[2], 4.2, 9.0),
        slot_ov(rp(C08, "broll_107_", ".mp4"), s37[3], 4.2, 9.0),
        {"path": rp(C29, "rig_15_", ".webm"), "mode": "alpha_over", "start": 4.2, "end": 9.0, "opacity": 0.96, "loop": True},
        {"path": rp(C30, "bumper_15_", ".webm"), "mode": "alpha_over", "start": 9.1, "end": 13.3, "opacity": 0.96},
    ]
    r37["audio"] = {
        "bgm": {"path": rp(C28, "mix_12_", ".wav"), "trim_start": 4.0, "gain_db": -4.0},
        "rhythm": {"path": rp(C02_DRUM, "drum_29_", ".wav"), "gain_db": -16.0, "loop": True},
        "sfx": [{"path": rp(C02_SFX, "sfx_113_", ".wav"), "at": "cut:2", "align_peak": True, "gain_db": -9.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_37.edit.json"] = r37

    # recipe_38: Epic Trailer Triple Pulse + Supernova + Anamorphic 2.35 + Finale Outro
    r38 = make_w(
        "recipe_38_epic_trailer_supernova_finale",
        "横屏史诗大片三连重击预告与星际超新星（16:9）",
        "Widescreen Epic Trailer Triple-Pulse & Supernova Finale (16:9)",
        "epic_trailer_16x9",
        "30_预告黑场三连重击边框+20_2.35变形宽银幕遮幅+22_星空拓扑网与5秒数字倒计时+30_终章宿命落幕卡+28_史诗预告人声槽+02_预告重击鼓+31_史诗星芒与超新星双转场。",
        "Trailer triple-pulse frame & season finale outro (30_), anamorphic 2.35 matte (20_), node network & 5s countdown (22_), epic trailer voice-pocket bed (28_) + hybrid hits drums + gold starburst & supernova AV transitions (31_).",
        rp(C06, "lut_01_", ".cube"), 0.62,
    )
    r38["shots"] = [
        {"id": "s1", "path": rp(C08, "broll_119_", ".mp4"), "duration": 3.8,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_15_", ".mp4"), "micro_xfade": 0.12, "use_audio": True}},
        {"id": "s2", "path": rp(C08, "broll_117_", ".mp4"), "duration": 3.8,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_20_", ".mp4"), "micro_xfade": 0.12, "use_audio": True}},
        {"id": "s3", "path": rp(C09, "mbg_06_", ".mp4"), "duration": 3.4,
         "transition_out": {"type": "xfade", "xfade_effect": "fade", "duration": 0.5}},
        {"id": "out", "path": rp(C30, "bumper_24_", ".mp4"), "duration": 3.8},
    ]
    r38["overlays"] = [
        {"path": rp(C30, "bumper_16_", ".mp4"), "mode": "screen_blend", "start": 0.0, "end": 3.7, "opacity": 0.92},
        {"path": rp(C22, "info_19_", ".mp4"), "mode": "screen_blend", "start": 3.8, "end": 7.5, "opacity": 0.80},
        {"path": rp(C22, "info_26_", ".mp4"), "mode": "screen_blend", "start": 7.5, "end": 10.8, "opacity": 0.85},
        {"path": rp(C20, "matte_04_", ".png"), "mode": "alpha_over", "start": 0.0, "end": 10.8, "opacity": 0.95},
    ]
    r38["audio"] = {
        "bgm": {"path": rp(C28, "mix_16_", ".wav"), "trim_start": 6.0, "gain_db": -4.0},
        "rhythm": {"path": rp(C02_DRUM, "drum_27_", ".wav"), "gain_db": -15.5, "loop": True},
        "sfx": [{"path": rp(C02_SFX, "sfx_111_", ".wav"), "at": 0.5, "align_peak": True, "gain_db": -9.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_38.edit.json"] = r38

    # recipe_39: Guilin Mist-to-Storm Pair + Wood Studio PIP + Horizontal Timeline
    s39 = rig_slots("rig_17_")
    r39 = make_w(
        "recipe_39_guilin_mist_studio_pip_timeline",
        "横屏桂林山水晴雨对照与纪录片演播访谈（16:9）",
        "Widescreen Guilin Mist-to-Storm & Studio PIP Timeline (16:9)",
        "culture_documentary_16x9",
        "18_桂林山水晨雾晴岚至泼墨暴雨烟云+19_原木声学演播厅与竹席茶台+29_右下角流光画中画实装山水实景+22_横向里程碑发光时间轴+23_翠竹枝叶前景+30_暗夜磨砂章节卡。",
        "Guilin mist-to-storm pair (18_), wood-slat studio & bamboo tea mat (19_), bottom-right PIP rig (29_) with live landscape insert, horizontal timeline (22_), bamboo bokeh frame (23_), dark glass chapter overlay (30_), and nature voice-pocket bed (28_).",
        rp(C06, "lut_98_", ".cube"), 0.50,
    )
    r39["shots"] = [
        {"id": "st", "path": rp(C19, "vset_02_", ".mp4"), "duration": 4.4,
         "transition_out": {"type": "luma_matte", "path": rp(C03, "trans_07_", ".mp4"), "duration": 1.1}},
        {"id": "g1", "path": rp(C18, "pair_16a_", ".png"), "duration": 4.8, "ken_burns": "pan_left", "zoom_amount": 0.08,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 1.1}},
        {"id": "g2", "path": rp(C18, "pair_16b_", ".png"), "duration": 5.2, "ken_burns": "pan_left", "zoom_amount": 0.08},
    ]
    r39["overlays"] = [
        {"path": rp(C30, "bumper_13_", ".webm"), "mode": "alpha_over", "start": 0.0, "end": 3.4, "opacity": 0.90},
        slot_ov(rp(C18, "pair_16a_", ".png"), s39[1], 0.4, 4.0),
        {"path": rp(C29, "rig_17_", ".webm"), "mode": "alpha_over", "start": 0.4, "end": 4.0, "opacity": 0.96, "loop": True},
        {"path": rp(C22, "info_16_", ".webm"), "mode": "alpha_over", "start": 4.0, "end": 8.6, "opacity": 0.92},
        {"path": rp(C23, "fg_02_", ".png"), "mode": "alpha_over", "start": 4.0, "end": 12.2, "opacity": 0.60},
    ]
    r39["audio"] = {
        "bgm": {"path": rp(C28, "mix_09_", ".wav"), "trim_start": 10.0, "gain_db": -4.0},
        "ambience": {"path": rp(C02_AMB, "amb_07_", ".wav"), "gain_db": -25.0, "loop": True},
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_39.edit.json"] = r39

    # recipe_40: Hero+2Side Podcast Studio + Golden Editorial + Equalizer + Gold Endcard
    s40 = rig_slots("rig_24_")
    r40 = make_w(
        "recipe_40_podcast_multicam_editorial_suite",
        "横屏一主两副多视角播客与时尚杂志画框（16:9）",
        "Widescreen Hero+2Side Multi-Angle Studio & Editorial Suite (16:9)",
        "podcast_editorial_16x9",
        "19_清水混凝土播客墙、香槟金弧棚与暖金书房三套演播厅，搭载29_一主两副多视角框实装三路画面、22_32段频谱与环形甜甜圈图、24_章节03与订阅铃铛贴片、30_黑金双推荐片尾及31_霓虹散景转场。",
        "Concrete podcast, champagne cyc & warm-gold studios (19_), Hero+2Side 3-slot rig (29_) with live multi-feeds, 32-band equalizer & donut chart (22_), Part03 & bell badges (24_), dual gold endcard (30_), luxury bed (28_), and neon bokeh AV transition (31_).",
        rp(C06, "lut_99_", ".cube"), 0.50,
    )
    r40["shots"] = [
        {"id": "pod", "path": rp(C19, "vset_03_", ".mp4"), "duration": 4.2,
         "transition_out": {"type": "screen_overlay", "path": rp(C31, "av_trans_19_", ".mp4"), "micro_xfade": 0.12, "use_audio": True}},
        {"id": "multi", "path": rp(C19, "vset_05_", ".mp4"), "duration": 4.6,
         "transition_out": {"type": "xfade", "xfade_effect": "dissolve", "duration": 0.5}},
        {"id": "book", "path": rp(C19, "vset_10_", ".mp4"), "duration": 3.4,
         "transition_out": {"type": "xfade", "xfade_effect": "fade", "duration": 0.4}},
        {"id": "end", "path": rp(C30, "bumper_20_", ".mp4"), "duration": 3.6},
    ]
    r40["overlays"] = [
        {"path": rp(C24, "card_13_", ".webm"), "mode": "alpha_over", "start": 0.3, "end": 3.8, "opacity": 0.95},
        {"path": rp(C22, "info_30_", ".mp4"), "mode": "screen_blend", "start": 0.5, "end": 4.0, "opacity": 0.78},
        slot_ov(rp(C19, "vset_05_", ".mp4"), s40[0], 4.2, 8.4),
        slot_ov(rp(C08, "broll_11_", ".mp4"), s40[1], 4.2, 8.4),
        slot_ov(rp(C08, "broll_128_", ".mp4"), s40[2], 4.2, 8.4),
        {"path": rp(C29, "rig_24_", ".mp4"), "mode": "screen_blend", "start": 4.2, "end": 8.4, "opacity": 0.95, "loop": True},
        {"path": rp(C22, "info_28_", ".mp4"), "mode": "screen_blend", "start": 8.5, "end": 11.7, "opacity": 0.88},
        {"path": rp(C24, "card_27_", ".mp4"), "mode": "screen_blend", "start": 11.8, "end": 14.6, "opacity": 0.90},
    ]
    r40["audio"] = {
        "bgm": {"path": rp(C28, "mix_10_", ".wav"), "trim_start": 12.0, "gain_db": -4.0},
        "sfx": [{"path": rp(C02_SFX, "sfx_06_", ".wav"), "at": 12.0, "align_peak": True, "gain_db": -9.0}],
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0},
    }
    recs["recipe_40.edit.json"] = r40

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
