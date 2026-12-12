# Script 08 — Midnight Lanterns at the Jiangnan Bridge / 江南石桥子夜灯

> **Genre / 题材**: Historical Palace & Wuxia Mystery (`9:16` Vertical Jiangnan Atmospheric Mystery)  
> **Runtime / 总时长**: `58.0s` (`11` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely misty stone arch bridges, riverside tea docks, paper boats on dark canals, incense smoke, and external `[VO_SLOT]` voice cues.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：烟雨江南的青石拱桥，每逢子夜三更便会亮起七盏临水孤灯，唯独中拱石阶下空着第八盏灯钩。运河乌篷茶栈的油灯彻夜未熄，一只折得工整的素纸船顺暗流漂过桥洞，船底压着半枚泛黄的茶引铜牌。顺着七明一暗的灯阵排布，尘封二十年的漕运沉银案终于浮出水面。
- **EN Logline**: At the stroke of midnight, seven lanterns flicker along a misty Jiangnan stone arch bridge while the eighth iron hook beneath the center span stays dark. From the riverside tea dock, a folded paper boat drifts through the canal carrying a brass canal-pass token—deciphering a twenty-year salt-and-silver shipment cipher hidden in lantern light.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_04_古风宫廷权谋成套配乐包_AncientPalaceKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_12_江南水墨青灰低饱和_InkWashDesat.cube` | Intensity `0.76`, misty indigo canal shadows + glowing warm lantern amber |
| Warm Interior LUT (Shots 05 & 09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_02_古风仙侠温润胶片_GuofengWarmJade.cube` | Intensity `0.70` |
| Film Halation | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_17_湿版火棉胶银盐边缘微光_WetPlateCollodionShimmer_9x16_4s.mp4` | `screen_blend`, opacity `0.24` (organic damp-night glow) |
| Grain Pass | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` | `overlay_blend`, opacity `0.20` |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_10_国风朱砂竖排印章_9x16.ass` | Vertical poetic margin notes + bottom `preset_02` narrative lines |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json` (`80 BPM` / `Am`)
- **Ambience & Space**:
  - Rainy Canal & Courtyard (`-22 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_16_red_silk_rainy_courtyard_30s.wav`
  - Tea Pavilion Dock (`-24 dB`, Shots 04–06): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav`
  - Reverb IR for external `[VO_SLOT]` bridge-echo moments: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_07_bamboo_tea_pavilion_1.10s.wav` (`12%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.5` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_03_misty_jiangnan_arch_bridge_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Slow glide toward mist-veiled stone arch bridge | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_11_泼墨金箔惊雷画卷展开_InkGoldScrollUnfurl_9x16_3s.mp4` (`0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm` (`1.6–5.0s`, text: `子夜烟雨 · 永宁桥`) | `intro_hook` (`bundle_02`) + `scape_16` gentle canal rain | `[VO_SLOT_01]` `00:00.8–00:04.9` (Hushed, lyrical): "水乡老人常叮嘱，子夜路过永宁石桥，切莫去数桥洞下挂着几盏灯。" |
| **S02** | `00:05.5–00:11.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_78_江南烟雨灯笼青石古巷_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_17_ship_deck_ocean_sway.json` · Gentle boat-point-of-view sway along wet lantern alley | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass` burns line 2 | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:06.1–00:10.4`: "八个铁钩永远只点亮七盏，空出哪一盏，夜里的乌篷船便往哪条暗汊靠岸。" |
| **S03** | `00:11.0–00:16.5` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_07_lantern_riverside_tea_dock_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Quiet lantern glow reflecting across wooden tea dock | `03_transitions_视频转场/trans_109_同心水波涟漪扩散遮罩_ConcentricWaterRipple_LumaMatte_9x16.mp4` @ `11.0s` | Hold `dialogue_voice_pocket` + `scape_13` subtle timber water-lap | `[VO_SLOT_03]` `00:11.6–00:15.9`: "二十年前沉在运河底的十万两漕银，案卷里只留下一句——‘七星缺位，渡口自明’。" |
| **S04** | `00:16.5–00:22.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_30_folded_paper_boat_dark_water_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Vertical `9:16` crop tracking pale paper boat across midnight ink water | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_29_同心涟漪光环扩散遮罩_ConcentricRippleRingMask_9x16_4s.mp4` (`16.5–20.5s`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:17.1–00:21.4`: "今夜三更，茶栈阶下忽然漂来一只未湿船底的素纸船，顺着回流精准停在空钩下方。" |
| **S05** | `00:22.0–00:27.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_09_steaming_celadon_teacup_rain_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Warm celadon cup beside damp bamboo railing | Switch briefly to `lut_02_古风仙侠温润胶片_GuofengWarmJade.cube` | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `25.5s` | `[VO_SLOT_05]` `00:22.6–00:26.9`: "展开船折，内页没有半个字，只有七个针眼刺出的北斗阵位。" |
| **S06** | `00:27.5–00:33.0` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_06_misty_jiangnan_stone_arch_bridge_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Vertigo lock onto bridge arch reflection forming a complete circle | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_01_刑侦红线线索节点网_DetectiveRedThreadWeb_9x16_4s.mp4` (`screen_blend`, `0.32`, mapping 7 lantern positions) | `dialogue_voice_pocket` + subtle low drone | `[VO_SLOT_06]` `00:28.1–00:32.4`: "把针眼倒映在桥洞水面，第八个缺口对准的根本不是河岸，而是水下那口废弃的石闸。" |
| **S07** | `00:33.0–00:38.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_121_古风香炉青烟禅意竹刹_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Swirling incense smoke inside quiet dockside shrine | `03_transitions_视频转场/trans_101_水墨晕染蔓延遮罩_InkBleedBloom_LumaMatte_9x16.mp4` @ `33.0s` | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_01_黑色侦探脉冲_NoirDetective_90bpm_low_subkick.wav` | `[VO_SLOT_07]` `00:33.6–00:37.9`: "当年守桥的老茶博士每晚少挂一盏灯，整整二十年，只为提醒后来人潮退三尺见真章。" |
| **S08** | `00:38.5–00:43.5` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_16_golden_antique_skeleton_key_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Rapid punch-in onto ancient brass sluice key revealed inside paper fold | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm` (`39.0–43.0s`, text: `第八灯位 · 水下石闸钥`) | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_12_反转寂静真空急刹_PlotTwistVacuumCutoff_120bpm_4s.wav` (`39.5–43.5s`) | `[VO_SLOT_08]` `00:39.1–00:42.8`: "沉银从未沉入江心，它就锁在整座江南城最喧闹的石桥底下。" |
| **S09** | `00:43.5–00:49.0` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_20_lantern_lit_riverside_tea_dock_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Warm lantern glow flares over silent dark river | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_10_国风朱砂竖排印章_9x16.ass` vertical revelation line | `climax_drop` (`bundle_02` all 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav` @ `43.5s` | `[VO_SLOT_09]` `00:44.2–00:48.5` (Resonant epiphany): "就在今夜落潮之时，那枚空了二十年的铁钩，终于等来了第八盏灯。" |
| **S10** | `00:49.0–00:53.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_98_古风竹海流沙笔韵禅烟_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Dissolving misty brush-ink bamboo vista | Soft `0.6s` dissolve into ink-seal bumper | `outro_resolve` (`drums` muted; warm strings dissolve) | `[VO_SLOT_10]` `00:49.6–00:53.0`: "雨停之前，石闸的铁链缓缓绷紧。" |
| **S11** | `00:53.5–00:58.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_05_古风朱印水墨转章卡_InkSealChapterWipe_9x16_4.5s.mp4` | Locked vermilion-ink chapter bumper | Endcard text: `运河迷案 · 下回开闸` | `outro_resolve` fade-out `1.2s` | `[VO_SLOT_11]` `00:54.3–00:57.1`: "下一集，潜入桥洞。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Continuity Tip**: Match the `16:9` `insert_30_folded_paper_boat_dark_water_16x9.png` center crop in S04 to the dark canal luminance of `era_broll_07` so the ripple wipe (`matte_29`) feels like a single wet-night camera movement.
- **Compiler Pack Binding**: Packaged in `script_pack_02_palace_wuxia.json` (`episode_id: "script_08"`).
