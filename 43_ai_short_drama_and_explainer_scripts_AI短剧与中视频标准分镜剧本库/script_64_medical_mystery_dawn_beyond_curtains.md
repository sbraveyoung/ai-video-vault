# Script 64 — Dawn Beyond the Curtains / 病房白纱之外的破晓

> **Genre**: Medical & Hospital Night-Shift Mystery (`9:16` · `52.0s` · `10` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_03_wechat_channels_9x16.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_08_healing_slow_letter_monologue.md`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — sunlit hospital wards, sheer curtains, celadon tea, brick courtyards, `[VO_SLOT]` cues.

## 1. Premise & Arc / 梗概与结构

- **ZH**：连守三个通宵的急诊夜班终于迎来破晓，可每到凌晨四点，康复病房窗边的床头灯总会莫名闪亮三下。起初以为电路老化或有人误闯，直到晨雾散去，在窗台温热青瓷茶与三十年前老院砖庭院明信片背后，发现那是退休老主治医师雨夜巡窗留下的匿名手写备忘——悬疑反转收束为温柔致敬。
- **EN**: For three consecutive night shifts, a recovery ward's bedside lamp blinks three times at 04:00 AM. Suspecting faulty wiring or an intruder, ten vertical shots shift from cold sterile teal to sunrise linen, uncovering a retired surgeon's warm celadon cup and hand-annotated recovery chart beside a 1980s courtyard postcard.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_30_三拍暖烛治愈慢旅拍_Waltz34CandleHealing_45s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_03_医院情感催泪成套配乐包_HospitalEmotionalKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary S01–S05 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_101_医院无菌冷青剧场调_HospitalSterileTeal.cube` (`0.68`); Dawn S06–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_105_日光温馨公寓奶油调_SunlitCozyApartmentCream.cube` (`0.72`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` (`overlay_blend`, `0.16`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_23_治愈系柔光弹入_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM` / `C`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_01_vip_hospital_room_30s.wav` (`-25 dB`), `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_06_sunlit_apartment_30s.wav`, IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav` (`6%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_18_暮色大提琴暖垫苦甜尾声_TwilightCelloPadBittersweetCoda.wav` @ `47.8s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`10` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`35_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `broll_166` Quiet 04:00 AM corridor | `camcurve_07_cinematic_slow_push_in` · `l3rd_alpha_09` (`WARD 302 · 04:00 AM`) | `intro_hook` + `foley_66` clock chime @ `0.5s` | `[VO_SLOT_01]` `00:00.7–00:04.5` (Reflective suspense): "连续三个通宵夜班，每逢凌晨四点整，三零二康复病房的夜灯都会闪亮三下。" |
| **S02** | `00:05.0–00:10.0` (`5.0s`) | `set_01` Empty VIP hospital room | `camcurve_01_docu_handheld_breathe` · `fg_45` sheer white curtain drape | `dialogue_voice_pocket` + `foley_53` footsteps @ `6.1s` | `[VO_SLOT_02]` `00:05.5–00:09.5`: "后勤查了整整两遍线路，电压丝毫不差，可门缝底下的冷风总在四点零二分吹过。" |
| **S03** | `00:10.0–00:15.5` (`5.5s`) | `broll_189` Steaming celadon teacup | `camcurve_09_macro_focus_drift_float` · `46_/box_27` note card; wipe `alpha_trans_39` | `dialogue_voice_pocket` + `foley_22` teacup saucer @ `11.4s` | `[VO_SLOT_03]` `00:10.5–00:15.0`: "今晚提前十分钟推门进去，没人影，窗台却多了一盏刚沏好的温热青瓷淡茶。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `27_/insert_24` Fountain pen & chart | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_39` warm sand card stack | `tension_build` + `foley_02` letter unfold @ `16.6s` | `[VO_SLOT_04]` `00:16.2–00:20.4`: "茶杯压着一张手写体温折线备忘，字迹工整标出清晨换药时容易忽略的血压拐点。" |
| **S05** | `00:21.0–00:26.5` (`5.5s`) | `38_/era_03` 1980s brick courtyard | `camcurve_23_smooth_kenburns_diag_tl_br` · `34_/film_13` Super8 dust nostalgia | `tension_build` + `riser_05` harp lift @ `24.5s` | `[VO_SLOT_05]` `00:21.5–00:26.0`: "背面夹着一张泛黄的老院砖庭院明信片——落款是三十年前带出第一代急诊班的老主任。" |
| **S06** | `00:26.5–00:32.0` (`5.5s`) | `broll_165` Sunlit VIP ward dawn | `camcurve_07_cinematic_slow_push_in` · `lut_105` + `box_alpha_01` (`04:00 · ALL CLEAR`) | `climax_drop` + `foley_47` window slide @ `27.3s` | `[VO_SLOT_06]` `00:27.1–00:31.4` (Warm realization): "原来退休后他住进对面康复楼，每逢暴雨大夜，总会轻按三次廊灯告诉值班员：别怕，有人守着。" |
| **S07** | `00:32.0–00:37.0` (`5.0s`) | `set_06` Sunlit modern linen window | `camcurve_09_macro_focus_drift_float` · `fg_anim_15` golden hex bokeh drift | `climax_drop` | `[VO_SLOT_07]` `00:32.5–00:36.5`: "那些最难熬的黎明前两小时，其实从来不是一个人在白炽灯下硬撑。" |
| **S08** | `00:37.0–00:42.5` (`5.5s`) | `broll_58` Pink sunrise cloud sea | `camcurve_12_drone_orbital_glide` · `l3rd_alpha_19` (`DAWN SHIFT · 06:00`) | `dialogue_voice_pocket` | `[VO_SLOT_08]` `00:37.5–00:41.9`: "拉起白纱窗帘，第一束粉橘晨光正掠过住院部天台，监护仪曲线平稳得像海面。" |
| **S09** | `00:42.5–00:47.5` (`5.0s`) | `broll_34` Morning leaf dewdrop sun | `camcurve_08_cinematic_slow_pull_out` · `preset_23` gentle emotional resolve | `outro_resolve` (`piano solo`) | `[VO_SLOT_09]` `00:43.0–00:47.0`: "所有深夜的虚惊一场，最终都会在天亮那一刻，变成生命重新启程的信号。" |
| **S10** | `00:47.5–00:52.0` (`4.5s`) | `bumper_12` Healing glow outro | Soft sunrise endcard · `EVERY NIGHT SHIFT ENDS IN LIGHT` | `outro_resolve` + `mnemonic_18` @ `47.8s` | `[VO_SLOT_10]` `00:48.2–00:51.2`: "致敬每一盏守到天亮的医院夜灯。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_16_medical_night_shift_mystery.json` (`episode_id: "script_64"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_64",
  "title_zh": "病房白纱之外的破晓",
  "title_en": "Dawn Beyond the Curtains",
  "genre": "medical_night_shift_mystery",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.35, "fade_out": 0.8},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_101_医院无菌冷青剧场调_HospitalSterileTeal.cube", "intensity": 0.68, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_166_深夜医院冷光走廊空镜_9x16_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S02", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_01_vip_hospital_room_9x16.png", "duration": 5.0, "ken_burns": "zoom_in", "zoom_amount": 0.08},
    {"id": "S03", "path": "08_broll_videos_动态自然空镜视频/broll_189_雨窗青瓷热茶袅袅特写_9x16_6s.mp4", "duration": 5.5, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_39_极简暖沙圆角卡片堆叠_WarmSandCardStack_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_24_fountain_pen_blank_parchment_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.1},
    {"id": "S05", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_03_1980s_sunlit_brick_courtyard_9x16.png", "duration": 5.5, "ken_burns": "pan_right", "zoom_amount": 0.08},
    {"id": "S06", "path": "08_broll_videos_动态自然空镜视频/broll_165_VIP高端病房清晨空镜_9x16_6s.mp4", "duration": 5.5, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_105_日光温馨公寓奶油调_SunlitCozyApartmentCream.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S07", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_06_sunlit_modern_apartment_9x16.png", "duration": 5.0, "ken_burns": "zoom_in", "zoom_amount": 0.08, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_105_日光温馨公寓奶油调_SunlitCozyApartmentCream.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S08", "path": "08_broll_videos_动态自然空镜视频/broll_58_清晨粉色朝霞云海微风_9x16_6s.mp4", "duration": 5.5, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_105_日光温馨公寓奶油调_SunlitCozyApartmentCream.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_34_清晨翠叶露珠丁达尔光_9x16_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S10", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_12_柔和光晕治愈收尾底卡_HealingGlowOutro_9x16_4.5s.mp4", "duration": 4.5, "loop": true}
  ],
  "overlays": [
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_09_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_9x16.webm", "mode": "auto", "start": 0.8, "duration": 3.6, "opacity": 0.9},
    {"path": "23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_45_柔白轻纱垂幔边缘前景_SheerWhiteCurtainDrape_9x16.png", "mode": "auto", "start": 5.0, "duration": 5.0, "opacity": 0.75},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_01_毛玻璃金句弹入卡片_GlassmorphicQuotePop_9x16.webm", "mode": "auto", "start": 27.2, "duration": 4.2, "opacity": 0.9},
    {"path": "23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_15_暖金六角变形散景漂移_GoldenHexAnamorphicBokeh_9x16_4s.webm", "mode": "auto", "start": 32.2, "duration": 4.6, "opacity": 0.8}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_harmony_pad.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_drums.wav", "loop": true, "gain_db": -17.5, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_01_vip_hospital_room_30s.wav", "loop": true, "gain_db": -25.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_66_落地摆钟深沉单响报时_GrandfatherClockDeepChime.wav", "at": 0.5, "align_peak": true, "gain_db": -12.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_22_青花瓷茶杯轻落杯碟_PorcelainTeacupOnSaucer.wav", "at": 11.4, "align_peak": true, "gain_db": -12.0},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav", "at": 24.5, "align_peak": true, "gain_db": -11.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_18_暮色大提琴暖垫苦甜尾声_TwilightCelloPadBittersweetCoda.wav", "at": 47.8, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_23_治愈系柔光弹入_9x16.ass", "box_bg": false}
}
```
