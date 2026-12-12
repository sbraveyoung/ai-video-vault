# Script 05 — The Jade Seal's Missing Wax / 玉玺残蜡之谜

> **Genre / 题材**: Historical Palace & Wuxia Mystery (`9:16` Vertical Palace Intrigue Short)  
> **Runtime / 总时长**: `56.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely empty imperial halls, vermilion candle flames, jade seal macro inserts, and `[VO_SLOT]` voiceover windows. Zero real historical celebrity portrayals or code-drawn characters.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：大雪封宫的寅时三刻，藏诏阁紫檀案上的传国玉玺原封不动地卧在印匣中，朱砂印泥也平整如镜。可当微距镜头逼近玉玺底角，一粒半寸长的暗红残蜡正卡在篆文刻痕里——宫中只用蜂蜡封军报，唯有北境急递才掺松脂火漆。无人踏雪入殿，是谁在更鼓停歇的两刻钟里偷盖了调兵虎符？
- **EN Logline**: At the third watch on a snow-locked palace night, the imperial jade seal rests undisturbed inside its glowing box with spotless cinnabar paste—until macro light catches a sliver of pine-resin crimson wax lodged inside a carved corner stroke. No footsteps crossed the courtyard snow; someone stamped a garrison decree from inside the archive itself.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_04_古风宫廷权谋成套配乐包_AncientPalaceKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_115_朱红丝绸宫廷夜宴调_CrimsonSilkPalaceNight.cube` | Intensity `0.80`, lacquered vermilion & warm candlelight shadows |
| Macro Clue LUT (Shots 04–07) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_129_微距悬疑烛光暗暖调_MacroMysteryCandlelight.cube` | Intensity `0.74` |
| Analog Film Layer | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` | `overlay_blend`, opacity `0.20` |
| Halation Accent | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` | `screen_blend`, opacity `0.28` on candle & seal reveals |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_10_国风朱砂竖排印章_9x16.ass` | Paired with `preset_20_古风金墨卷轴_9x16.ass` for key plot twists |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json` (`80 BPM` / `Am` / `30.0s` loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_lead_melody.wav`
- **Ambience & Space**:
  - Rainy Silk Courtyard (`-24 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_16_red_silk_rainy_courtyard_30s.wav`
  - Apothecary Archive Air (`-25 dB`, Shots 06–08): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_30_traditional_apothecary_hall_30s.wav`
  - Palace Courtyard Reverb IR: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_15_ancient_palace_courtyard_2.90s.wav` (`12%` wet on `[VO_SLOT]` proclamations).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_14_古风朱红宫墙漫天飞雪_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Snowflakes drifting past towering silent vermilion walls | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_11_泼墨金箔惊雷画卷展开_InkGoldScrollUnfurl_9x16_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm` (`1.4–4.6s`, text: `子夜三更 · 藏诏阁`) | `intro_hook` (`bundle_02`) + `scape_16` distant night hush | `[VO_SLOT_01]` `00:00.8–00:04.5` (Measured classical narrator): "一场鹅毛大雪封死了九重宫门，整夜没有半枚脚印落入御书房院。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_11_tang_vermilion_throne_hall_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Center `9:16` crop sweeping upward along crimson pillars | `03_transitions_视频转场/trans_101_水墨晕染蔓延遮罩_InkBleedBloom_LumaMatte_9x16.mp4` @ `5.0s` | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:05.6–00:09.9`: "可天亮后八百里加急却传回密报——北境边军昨夜竟收到了盖着御宝的撤防密诏。" |
| **S03** | `00:10.5–00:16.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_55_古风藏书阁烛光老胶片_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Flickering candlelight gliding across silent archive shelves | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_10_国风朱砂竖排印章_9x16.ass` vertical right-side stamp cue | Hold `dialogue_voice_pocket`; `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_02_金属弓弦刮擦攀升_MetallicBowScrapeSwell_2s.wav` @ `14.0s` | `[VO_SLOT_03]` `00:11.1–00:15.4`: "值守的司印官发誓印匣铜锁寸步未离视线，里面朱砂印泥更是平整如新。" |
| **S04** | `00:16.0–00:22.0` (`6.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_04_glowing_jade_treasure_box_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Slow hover over luminous open jade casket | Switch to `lut_129_微距悬疑烛光暗暖调_MacroMysteryCandlelight.cube` + `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_03_动态圆形聚光追随遮罩_CircularSpotlightFollow_9x16_4s.mp4` | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:16.6–00:21.3`: "直到验印老匠把玉匣侧倾三十度，借着油灯逆光，在玉钮阴刻纹里看见了一抹异色。" |
| **S05** | `00:22.0–00:28.0` (`6.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_31_jade_imperial_seal_cinnabar_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Sudden punch-in onto carved jade base and cinnabar glow | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` (`screen_blend`, `0.32`) | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_30_古战场巨鼓天地重击_ColossalWarDrumDrop_4s.wav` peak @ `22.0s` | `[VO_SLOT_05]` `00:22.7–00:27.4`: "那不是朱砂，而是一粒融化后又凝住的松脂红蜡——恰巧卡在‘受命’二字的折角里。" |
| **S06** | `00:28.0–00:33.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_13_dripping_red_wax_candle_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Macro pulse on crimson wax bead dripping down dark candle | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm` (`28.5–32.5s`, text: `松脂火漆 · 唯药局密库独供`) | `dialogue_voice_pocket` + `scape_30` quiet timber creak | `[VO_SLOT_06]` `00:28.6–00:32.9`: "宫中封诏从来只用澄黄蜂蜡，掺进松脂防潮的暗红火漆，全城只有太医院药库备存。" |
| **S07** | `00:33.5–00:39.0` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_30_traditional_apothecary_hall_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Canted slow push across towering medicine cabinet drawers | `03_transitions_视频转场/trans_101_水墨晕染蔓延遮罩_InkBleedBloom_LumaMatte_9x16.mp4` @ `33.5s` | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_22_古风武侠战鼓_WuxiaWarDrums_132bpm_low_subkick.wav` @ `-15 dB` | `[VO_SLOT_07]` `00:34.1–00:38.5`: "而每逢大雪封殿，唯一被允许连夜入藏诏阁送炭熏潮的，正是东厢药局的暗道提篮。" |
| **S08** | `00:39.0–00:44.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_07_ancient_bronze_oil_lamp_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Sharp impact push as bronze wick flares in shadow | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_20_古风金墨卷轴_9x16.ass` gold reveal banner | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_16_古风战鼓滚奏急刹_WuxiaWarDrumRollCutoff_120bpm_4s.wav` (`40.5–44.5s`, razor cutoff at `44.5s`) | `[VO_SLOT_08]` `00:39.6–00:43.8`: "偷印的人根本没有偷走玉玺——他只是用热蜡拓下阴模，再把真玺原样放回印泥之上。" |
| **S09** | `00:44.5–00:51.5` (`7.0s`) | `08_broll_videos_动态自然空镜视频/broll_99_宫墙雪夜温暖烛火散景_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back as palace lanterns shimmer through falling snow | Restore `lut_115` for grand tragic scale | `climax_drop` (`bundle_02` all 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav` @ `44.5s` | `[VO_SLOT_09]` `00:45.2–00:50.8` (Commanding, chilling): "半寸残蜡，保住了三万边军的性命——也把那只藏在帷幕后的手，钉死在了药局名册第三页。" |
| **S10** | `00:51.5–00:56.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_05_古风朱印水墨转章卡_InkSealChapterWipe_9x16_4.5s.mp4` | Ink-and-vermilion seal chapter wipe hold | Endcard title: `第二回 · 药局暗道` | `outro_resolve` (`drums` muted; lingering guzheng + strings decay) | `[VO_SLOT_10]` `00:52.3–00:55.1`: "下一回，开柜验方。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Framing Note**: `era_broll_11_tang_vermilion_throne_hall_16x9_6s.mp4` is `16:9`; crop center `1080×1920` pillar axis during S02 tilt-up.
- **Compiler Pack Binding**: Packaged in `script_pack_02_palace_wuxia.json` (`episode_id: "script_05"`).
