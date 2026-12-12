# Script 77 — Twenty-Four Hours of Misty Mountains / 云雾群山二十四小时

> **Genre**: Seasonal Weather & Time-Lapse Visual Poem (`9:16` · `54.0s` · `10` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_03_wechat_channels_9x16.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_24_slow_cinema_visual_essay_breathing_guide.md`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — diurnal mountain timelapses, matched day/night pairs, bamboo mist, `[VO_SLOT]` cues.

## 1. Premise & Arc / 视觉诗大纲与结构

- **ZH**：不讲大道理，只用五十四秒记录群山从卯时粉霞、日照金山、午后翠竹岚雾、悬崖石塔云梯到午夜星河的完整一昼夜。借同机位昼夜延时与水墨挥毫转场，把东方山水的呼吸感凝成一支可循环凝视的竖屏视觉散文诗。
- **EN**: Fifty-four meditative vertical seconds following a single mountain range through twenty-four hours of light—from rose-tinted dawn seas and sunlit golden summits through bamboo fog and cliffside stone pagodas into same-angle starlight.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_10_治愈慢生活96BPM昼夜柔光旅拍_Healing96SlowLife_60s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_98_烟雨翠竹新中式水墨影调_MistyBambooInk.cube` (`0.68`); Sunset S06–S07 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_05_自然风光落日流金_GoldenHourSunset.cube` (`0.70`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` (`0.14`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_32_治愈系手写感柔光淡入_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_06_cozy_acoustic_healing.json` (`90 BPM` / `G`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav` (`-25 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_07_bamboo_tea_pavilion_1.10s.wav` (`7%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_28_空山笛韵纯泛音收束_SereneMountainFluteTimbreOvertoneResolve.wav` @ `49.8s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`10` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe | Score (`40_`) & Foley | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.5` (`5.5s`) | `broll_58` Pink dawn cloud sea | `camcurve_12_drone_orbital_glide` · `l3rd_alpha_07` (`05:30 · FIRST LIGHT`) | `intro_hook` + `foley_58` distant bell @ `0.5s` | `[VO_SLOT_01]` `00:00.8–00:04.9` (Whispered poetic): "凌晨五点半，群山还没醒透，粉白色的云海已悄悄漫过所有山谷。" |
| **S02** | `00:05.5–00:11.0` (`5.5s`) | `broll_01` Sunlit golden snow peak | `camcurve_07_cinematic_slow_push_in` · Warm gold rim waking alpine ridge | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:06.1–00:10.4`: "第一束金光斜斜切开峰顶雪线，整座雪山像一盏被缓慢点亮的琉璃灯。" |
| **S03** | `00:11.0–00:16.5` (`5.5s`) | `broll_59` Emerald terraced mist | `camcurve_23_smooth_kenburns_diag_tl_br` · Floating valleys; wipe `alpha_trans_07` sumi brush | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:11.6–00:15.9`: "九点过后，阳光晒暖梯田水汽，白雾顺着翠绿等高线慢慢舒展成画卷。" |
| **S04** | `00:16.5–00:22.0` (`5.5s`) | `broll_15` Bamboo stone steps fog | `camcurve_01_docu_handheld_breathe` · Post-wipe `alpha_trans_07` + `fg_anim_13` bamboo sway | `tension_build` + `foley_55` bamboo rustle @ `17.4s` | `[VO_SLOT_04]` `00:17.2–00:21.4`: "正午山腰反而微凉，青石台阶隐进竹影深处，风过叶梢沙沙作响。" |
| **S05** | `00:22.0–00:27.5` (`5.5s`) | `38_/era_24` Cliffside stone pagoda | `camcurve_20_dramatic_reveal_tilt_up` · Ancient cliff pagoda emerging from mountain mist | `tension_build` | `[VO_SLOT_05]` `00:22.6–00:26.9`: "云雾攀上断崖古塔石阶，一瞬间分不清是云在流动，还是山在缓缓漂移。" |
| **S06** | `00:27.5–00:33.0` (`5.5s`) | `broll_21` Misty Guilin karst peaks | `camcurve_07_cinematic_slow_push_in` · `lut_05` warm afternoon golden mist + `box_alpha_19` | `tension_build` + `foley_33` water echo @ `28.5s` | `[VO_SLOT_06]` `00:28.1–00:32.4`: "申时细雨掠过喀斯特孤峰，水墨般的峰林倒映在江面，连时间都慢了半拍。" |
| **S07** | `00:33.0–00:38.5` (`5.5s`) | `broll_79` Cliff pine warm dusk | `camcurve_09_macro_focus_drift_float` · `lut_05` sunset amber glow over ridge pines | `climax_drop` (`lush warm acoustic strings`) | `[VO_SLOT_07]` `00:33.6–00:37.9` (Luminous): "黄昏把整片叠嶂染成琥珀，古松剪影立在云端，接住白昼最后一寸余温。" |
| **S08** | `00:38.5–00:44.0` (`5.5s`) | `broll_129` Same-cam day to starlight | `camcurve_19_micro_breathing_interview_lock` · Matched timelapse crossing twilight into stars | `climax_drop` | `[VO_SLOT_08]` `00:39.1–00:43.4`: "暮色合拢的一刹那，云海褪回深蓝，银河悄无声息在雪峰正上方铺开。" |
| **S09** | `00:44.0–00:49.5` (`5.5s`) | `18_/pair_01b` Snow peak moonlit sky | `camcurve_08_cinematic_slow_pull_out` · `preset_32` peaceful nocturnal breathing line | `outro_resolve` (`drums muted`) | `[VO_SLOT_09]` `00:44.6–00:48.9`: "二十四小时流转不息，山始终站在原地，替匆忙的人留住四季晨昏。" |
| **S10** | `00:49.5–00:54.0` (`4.5s`) | `bumper_12` Healing glow outro | Serene endcard · `24 HOURS OF MISTY MOUNTAINS` | `outro_resolve` + `mnemonic_28` @ `49.8s` | `[VO_SLOT_10]` `00:50.2–00:53.2`: "存下这片山雾，累的时候拿出来吹吹风。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_20_seasonal_weather_visual_poems.json` (`episode_id: "script_77"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_77",
  "title_zh": "云雾群山二十四小时",
  "title_en": "Twenty-Four Hours of Misty Mountains",
  "genre": "seasonal_weather_visual_poems",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.4, "fade_out": 0.9},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_98_烟雨翠竹新中式水墨影调_MistyBambooInk.cube", "intensity": 0.68, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_58_清晨粉色朝霞云海微风_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S02", "path": "08_broll_videos_动态自然空镜视频/broll_01_日照金山云海流光空镜_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S03", "path": "08_broll_videos_动态自然空镜视频/broll_59_翡翠梯田晨雾鸟瞰流云_9x16_6s.mp4", "duration": 5.5, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_07_水墨豪放斜扫笔触_SumiInkBrushCurtain_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "08_broll_videos_动态自然空镜视频/broll_15_翡翠竹海石阶流动白雾_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S05", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_24_cliffside_stone_pagoda_steps_clouds_9x16.png", "duration": 5.5, "ken_burns": "pan_up", "zoom_amount": 0.1},
    {"id": "S06", "path": "08_broll_videos_动态自然空镜视频/broll_21_桂林漓江烟雨峰林白雾_9x16_6s.mp4", "duration": 5.5, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_05_自然风光落日流金_GoldenHourSunset.cube", "intensity": 0.65, "stage": "pre_overlays"}},
    {"id": "S07", "path": "08_broll_videos_动态自然空镜视频/broll_79_悬崖古松残阳叠嶂暖金_9x16_6s.mp4", "duration": 5.5, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_05_自然风光落日流金_GoldenHourSunset.cube", "intensity": 0.7, "stage": "pre_overlays"}},
    {"id": "S08", "path": "08_broll_videos_动态自然空镜视频/broll_129_同机位延时日照金山转星河月夜_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S09", "path": "18_matched_scene_pairs_同机位昼夜气象对照场景/pair_01b_同机位雪山月夜星河_9x16.png", "duration": 5.5, "ken_burns": "zoom_out", "zoom_amount": 0.08},
    {"id": "S10", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_12_柔和光晕治愈收尾底卡_HealingGlowOutro_9x16_4.5s.mp4", "duration": 4.5, "loop": true}
  ],
  "overlays": [
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm", "mode": "auto", "start": 0.8, "duration": 3.8, "opacity": 0.9},
    {"path": "23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_13_柔焦竹叶微风摆动前景_SwayingBambooLeavesAlpha_9x16_4s.webm", "mode": "auto", "start": 16.8, "duration": 4.8, "opacity": 0.82},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_19_古风水墨卷轴字幕展开_AncientInkScrollUnfurl_9x16.webm", "mode": "auto", "start": 28.0, "duration": 4.2, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_harmony_pad.wav", "loop": true, "gain_db": -18.5, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_drums.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav", "loop": true, "gain_db": -25.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_58_古寺铜钟深沉悠鸣_TempleBronzeBellToll.wav", "at": 0.5, "align_peak": true, "gain_db": -12.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_55_竹帘清脆拨开沙沙_BambooCurtainRustlePart.wav", "at": 17.4, "align_peak": true, "gain_db": -12.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_28_空山笛韵纯泛音收束_SereneMountainFluteTimbreOvertoneResolve.wav", "at": 49.8, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_32_治愈系手写感柔光淡入_9x16.ass", "box_bg": false}
}
```
