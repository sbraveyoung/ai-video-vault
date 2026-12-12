# Script 91 — Glacial Melt & Albedo Feedback / 极地冰川消融与反照率正反馈

> **Genre**: Climate, Oceanography & Earth-Science Explainer (`16:9` · `120.0s` · `11` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_04_wechat_channels_16x9.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_28_natural_science_optical_phenomena_doc.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_26_动态天平平衡振荡_BalanceScaleEquilibrium_16x9.svg` + `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_09_上升三柱图表_RisingBarChartTrio.json`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — polar ice lakes, Nordic fjords, seasonal snow timelapses, exponential feedback curves, `[VO_SLOT]` cues.

## 1. Premise & Arc / 科普纪录大纲与结构

- **ZH**：新雪能将八成五以上的太阳辐射反射回太空，而深蓝色的开阔海水却会吸收超过九成热量。十一个清冷克制的宽银幕镜头穿越冰湖松林、挪威峡湾晴日与极夜延时、盐湖反光镜面及指数增长曲线，讲清地球气候系统中最关键的自我放大机制——冰雪反照率正反馈循环。
- **EN**: Fresh snow bounces over 85% of incoming sunlight back to space, while exposed dark ocean absorbs more than 90%. Eleven crisp widescreen shots traverse alpine ice lakes, Nordic fjords, salt-flat mirrors, and exponential feedback curves to dissect Earth's most decisive self-amplifying climate engine: the ice-albedo loop.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_10_雪山冰川清冷极境_NordicGlacierClean.cube` (`0.74`); Melt Tipping S06–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_29_极地冰雪冷冽蓝银_ArcticIceCold.cube` (`0.72`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` (`0.14`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM` / `C`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_19_snowy_train_platform_night_30s.wav` (`-25 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` (`8%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_18_暮色大提琴暖垫苦甜尾声_TwilightCelloPadBittersweetCoda.wav` @ `113.2s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`11` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`22_`/`35_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:11.0` (`11.0s`) | `broll_51` Alpine azure ice lake frost | `camcurve_12_drone_orbital_glide` · `l3rd_alpha_02` Editorial white-gold (`ALBEDO · EARTH'S MIRROR`) | `intro_hook` + `foley_52` fresh snow crunch @ `0.7s` | `[VO_SLOT_01]` `00:00.8–00:10.2` (Clear reflective): "地球两极覆盖着一面面积堪比大陆的白色反光镜——可一旦镜面裂出第一条深蓝缝隙，升温便会自己加速。" |
| **S02** | `00:11.0–00:22.0` (`11.0s`) | `mbg_35` Glacier blue crystalline facets | `camcurve_07_cinematic_slow_push_in` · `46_/box_alpha_14` metric card (`FRESH SNOW ALBEDO · 0.85`) | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:11.6–00:21.2`: "物理学把地表反射太阳辐射的比例称作反照率：洁白新雪高达零点八五，像给地球披上一层天然隔热盾。" |
| **S03** | `00:22.0–00:33.0` (`11.0s`) | `18_/pair_15a` Norwegian fjord calm water | `camcurve_19_micro_breathing_interview_lock` · Contrast between white snowline and dark absorbing fjord (`0.06`) | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:22.6–00:32.2`: "相反，深邃开阔海面的反照率跌破零点零六——超过九成四的太阳能量不再离开，而是直接留在了水体里。" |
| **S04** | `00:33.0–00:44.0` (`11.0s`) | `broll_30` Nordic fjord dawn mist | `camcurve_23_smooth_kenburns_diag_tl_br` · Meltwater ponds darkening summer ice; wipe `alpha_trans_26` cyan louver | `tension_build` + `foley_33` melt droplets @ `34.5s` | `[VO_SLOT_04]` `00:33.6–00:43.2`: "夏季冰川表面一旦化出浅蓝色融池，局部吸热立刻翻倍，融水顺着冰裂隙直灌冰床底部，充当了冰川滑向大海的润滑剂。" |
| **S05** | `00:44.0–00:55.0` (`11.0s`) | `info_50` Exponential J-curve breakout | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_26`; positive feedback amplification curve | `tension_build` | `[VO_SLOT_05]` `00:44.6–00:54.2`: "冰面缩小、海水吸热增多、水温升高再反过来融化更多海冰——这就是科学家最警惕的反照率正反馈循环。" |
| **S06** | `00:55.0–01:06.0` (`11.0s`) | `broll_67` Nordic polar storm snow | `camcurve_01_docu_handheld_breathe` · `lut_29` arctic silver + `info_64` ascending arc (`3–4x ARCTIC WARMING`) | `tension_build` + `foley_60` icy wind gust @ `56.2s` | `[VO_SLOT_06]` `00:55.6–01:05.2`: "过去四十年间，北极圈的升温速率达到全球平均值的三到四倍，这种现象在气候学里被称为“北极放大效应”。" |
| **S07** | `01:06.0–01:17.0` (`11.0s`) | `38_/era_10` Snowy northern timber cabin | `camcurve_09_macro_focus_drift_float` · `lut_29` permafrost carbon frontier; `riser_02` bow scrape swell | `climax_drop` + `riser_02` bow swell @ `74.2s` | `[VO_SLOT_07]` `01:06.6–01:16.2` (Gravity crest): "更隐蔽的连锁反应藏在高纬冻土之下：当积雪提前几周消退，封存数万年的有机碳开始解冻，把第二重热源推向大气。" |
| **S08** | `01:17.0–01:28.0` (`11.0s`) | `info_52` Dual-axis cross curves | `camcurve_07_cinematic_slow_push_in` · `lut_29` albedo drop vs sea-level thermal expansion; wipe `alpha_trans_10` | `climax_drop` | `[VO_SLOT_08]` `01:17.6–01:27.2`: "从卫星红外辐射计的长期曲线看，哪怕全球平均反照率只下降百分之一，相当于每平方米额外多吸收三点四瓦能量。" |
| **S09** | `01:28.0–01:39.0` (`11.0s`) | `broll_210` Autumn valley to winter snow | `camcurve_19_micro_breathing_interview_lock` · Post-wipe `alpha_trans_10` liquid gold; mountain snowpack hydrology | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:28.6–01:38.2`: "高海拔山地冰川同样是亚洲与美洲十余亿人的天然水塔，它用冬储夏放的节拍维系着下游丰枯平衡。" |
| **S10** | `01:39.0–01:51.0` (`12.0s`) | `broll_215` Norwegian fjord day to aurora | `camcurve_08_cinematic_slow_pull_out` · `preset_12` polar night reflection on energy balance | `outro_resolve` (`drums muted`) | `[VO_SLOT_10]` `01:39.6–01:50.2`: "地球表面每一次明暗翻转，都在账本上记下无法抵赖的能量收支；守住高纬度的白，就是守住中纬度的四季如常。" |
| **S11** | `01:51.0–02:00.0` (`9.0s`) | `bumper_23` Minimal cello outro card | Science slate · `NEXT · TECTONIC SEISMIC WAVE PROPAGATION` | `outro_resolve` + `mnemonic_18` @ `113.2s` | `[VO_SLOT_11]` `01:51.7–01:58.8`: "下一集深入地壳深处，看地震纵波与横波如何在岩层中画出地球的内部解剖图。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_23_climate_oceanography_earth_science.json` (`episode_id: "script_91"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_91",
  "title_zh": "极地冰川消融与反照率正反馈",
  "title_en": "Glacial Melt & Albedo Feedback",
  "genre": "climate_oceanography_earth_science",
  "canvas": {"width": 1920, "height": 1080, "fps": 30, "aspect_ratio": "16:9"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.45, "fade_out": 0.9},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_10_雪山冰川清冷极境_NordicGlacierClean.cube", "intensity": 0.74, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_51_碧蓝冰湖松林极地寒霜_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S02", "path": "09_motion_backgrounds_动态循环背景视频/mbg_35_清冷冰川蓝白棱面循环_GlacierBlueFacets_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S03", "path": "18_matched_scene_pairs_同机位昼夜气象对照场景/pair_15a_挪威峡湾晴日倒影_16x9.png", "duration": 11.0, "ken_burns": "zoom_in", "zoom_amount": 0.08},
    {"id": "S04", "path": "08_broll_videos_动态自然空镜视频/broll_30_挪威峡湾静水白雾黎明_16x9_6s.mp4", "duration": 11.0, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_26_磨砂青蓝玻璃百叶遮幕_FrostedCyanGlassLouver_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S05", "path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_50_复利指数J曲线突破图_ExponentialJCurve_16x9_4s.mp4", "duration": 11.0, "loop": true},
    {"id": "S06", "path": "08_broll_videos_动态自然空镜视频/broll_67_挪威峡湾极地暴风急雪_16x9_6s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_29_极地冰雪冷冽蓝银_ArcticIceCold.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S07", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_10_snowy_northern_timber_cabin_9x16.png", "duration": 11.0, "ken_burns": "pan_up", "zoom_amount": 0.08, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_29_极地冰雪冷冽蓝银_ArcticIceCold.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S08", "path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_52_双轴宏观通胀利率交叉线_DualAxisMacroCross_16x9_4s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_29_极地冰雪冷冽蓝银_ArcticIceCold.cube", "intensity": 0.72, "stage": "pre_overlays"}, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_10_液态拉丝鎏金缎带_LiquidGoldRibbonSweep_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_210_红叶山谷深秋转初冬大雪延时_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S10", "path": "08_broll_videos_动态自然空镜视频/broll_215_挪威峡湾晴日转极光星空延时_16x9_6s.mp4", "duration": 12.0, "loop": true},
    {"id": "S11", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_23_横屏悲情留白大提琴定版卡_TragicMinimalCard_16x9_4.5s.mp4", "duration": 9.0, "loop": true}
  ],
  "overlays": [
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_02_极简白金双栏字幕条_EditorialWhiteGold_16x9.webm", "mode": "auto", "start": 0.9, "duration": 7.0, "opacity": 0.9},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_14_财经核心指标滑入卡片_FinancialMetricSlideCard_16x9.webm", "mode": "auto", "start": 12.0, "duration": 7.5, "opacity": 0.9},
    {"path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_64_递增百分比弧形计数仪_AlphaAscPercentArc_16x9_4s.webm", "mode": "auto", "start": 56.5, "duration": 7.5, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_harmony_pad.wav", "loop": true, "gain_db": -18.5, "fade_in": 0.45, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_bass.wav", "loop": true, "gain_db": -19.5, "fade_in": 0.45, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_19_snowy_train_platform_night_30s.wav", "loop": true, "gain_db": -25.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_52_初冬新雪嘎吱踩踏_FootstepsFreshWinterSnow.wav", "at": 0.7, "align_peak": true, "gain_db": -12.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_33_水滴回响坠入石潭_WaterDropletsEchoStonePool.wav", "at": 34.5, "align_peak": true, "gain_db": -12.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_60_寒风呼啸掠过木檐_WindHowlingGustWoodenEaves.wav", "at": 56.2, "align_peak": true, "gain_db": -12.0},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_02_金属弓弦刮擦攀升_MetallicBowScrapeSwell_2s.wav", "at": 74.2, "align_peak": true, "gain_db": -11.5},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_18_暮色大提琴暖垫苦甜尾声_TwilightCelloPadBittersweetCoda.wav", "at": 113.2, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass", "box_bg": false}
}
```
