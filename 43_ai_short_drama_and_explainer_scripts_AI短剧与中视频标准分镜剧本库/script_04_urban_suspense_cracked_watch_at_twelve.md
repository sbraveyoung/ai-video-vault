# Script 04 — The Cracked Watch at Twelve / 停在零点的碎裂腕表

> **Genre / 题材**: Modern Urban Suspense & Mystery (`9:16` Vertical Rainy-Noir Short)  
> **Runtime / 总时长**: `50.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — exclusively rain-streaked car mirrors, neon puddles, empty rainy bedrooms, cracked watch macro clues, and `[VO_SLOT]` voiceover windows.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：暴雨冲刷后的午夜街角，一块表镜碎裂、指针死死停在 `12:00` 的机械腕表落在积水边缘。所有人都认为意外发生在零点整——直到镜头从后视镜雨滴、霓虹水洼切回空荡的雨夜卧室，翻出那只同样走慢了十七分钟的怀表与未熄的雨窗霓虹。原来时间从不是证人，而是最精密的伪装。
- **EN Logline**: Beside a midnight neon puddle lies a mechanical wristwatch shattered at exactly `12:00`. Everyone builds the alibi around midnight—until raindrop mirrors, an empty rain-lit bedroom, and a velvet-cradled pocket watch running seventeen minutes slow reveal that the broken dial was staged before the storm even began.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_01_都市悬疑成套配乐包_UrbanSuspenseKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_106_雨夜午夜青琥珀霓虹调_RainyMidnightCyanAmber.cube` | Intensity `0.80`, wet specular cyan & amber contrast |
| Close-Up Noir LUT (Shots 04 & 08) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube` | Intensity `0.72` |
| Rainy Film Texture | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_09_高感电影彩色乳剂噪点颗粒_HighISOChromaGrain_9x16_4s.mp4` | `overlay_blend`, opacity `0.22`, loop |
| Shutter Transition | `03_transitions_视频转场/trans_105_径向钟表光圈扫掠遮罩_RadialClockIris_LumaMatte_9x16.mp4` | Motif transition syncing watch dial to time jump |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_15_悬疑故障闪烁红白_9x16.ass` | Glitch highlight on `00:00` vs `23:43` |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` (`96 BPM` / `Dm`)
- **Ambience & Space**:
  - Rainy Bedroom Bed (`-22 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_07_rainy_night_bedroom_30s.wav`
  - Vehicle Mirror Interior (`-24 dB`, Shots 02–03): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_02_car_interior_0.40s.wav` (applied to `[VO_SLOT_02..03]` for claustrophobic cabin intimacy).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_25_broken_wristwatch_midnight_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Extreme macro pulse on cracked crystal at `12:00` | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_23_精密毫秒计时器表盘扫针_PrecisionChronometerDial_9x16_4s.mp4` (`screen_blend`, `0.50`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_13_黑色纪录片石板竖标_NoirDocSlateStrip_9x16.webm` (`0.8–4.2s`, text: `TIME OF IMPACT · 00:00:00?`) | `intro_hook` (`bundle_01`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_09_机械发条加速爬升_ClockworkAccelerationRiser_2s.wav` @ `3.0s` | `[VO_SLOT_01]` `00:00.6–00:04.5` (Measured, haunting): "所有人都相信，撞击发生在指针碎裂的那一秒——午夜零点整。" |
| **S02** | `00:05.0–00:10.0` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_05_raindrop_car_mirror_bokeh_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_16_vehicle_cabin_road_rumble.json` · Subtle cabin vibration on rain-beaded side mirror | `03_transitions_视频转场/trans_105_径向钟表光圈扫掠遮罩_RadialClockIris_LumaMatte_9x16.mp4` @ `5.0s` | Switch -> `dialogue_voice_pocket` + `scape_07` rain hiss | `[VO_SLOT_02]` `00:05.6–00:09.5`: "可那场暴雨，其实是在零点零四分才真正砸到这条老街的沥青路上。" |
| **S03** | `00:10.0–00:15.0` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_19_neon_rain_puddle_ripples_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Vertical crop hovering over inverted neon ripples | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_03_历史时间轴脉冲标尺_TimelineScrubberRuler_9x16_4s.mp4` (`screen_blend`, `0.40` top-edge scrub) | Hold `dialogue_voice_pocket`; `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_12_悬疑心跳追逐_SuspenseHeartbeat_118bpm_high_tick_hat.wav` @ `-15 dB` | `[VO_SLOT_03]` `00:10.5–00:14.5`: "表盘裂缝里却找不到一滴雨水——玻璃碎裂时，地面还是干的。" |
| **S04** | `00:15.0–00:20.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_86_午夜暴雨霓虹无人街角_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Uneasy tilted hold across deserted neon crosswalk | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_alpha_15_战术圆环进度锁定框_TacticalRingHUD_9x16.webm` (`alpha_over`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:15.5–00:19.4`: "也就是说，这块表根本不是在街头被撞碎的，而是被人提前砸停在零点，再放到雨里。" |
| **S05** | `00:20.0–00:25.5` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_07_rainy_night_bedroom_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Slow push toward rain-streaked apartment window overlooking same neon street | `03_transitions_视频转场/trans_109_同心水波涟漪扩散遮罩_ConcentricWaterRipple_LumaMatte_9x16.mp4` @ `20.0s` | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_01_反向镲片微光抽吸_ReverseCymbalShimmerSuckback_2s.wav` @ `23.5s` | `[VO_SLOT_05]` `00:20.6–00:25.0`: "沿着街角灯光抬头看六楼——那扇整夜未拉窗帘的卧室，还留着第二块表。" |
| **S06** | `00:25.5–00:31.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_01_antique_pocket_watch_velvet_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Vertigo macro zoom onto open antique pocket watch on velvet | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_03_动态圆形聚光追随遮罩_CircularSpotlightFollow_9x16_4s.mp4` spotlighting hands at `23:43` | `dialogue_voice_pocket` (sudden drop for eerie intimacy) | `[VO_SLOT_06]` `00:26.1–00:30.4`: "绒布上的老怀表还在走，可它比标准时间整整慢了十七分钟。" |
| **S07** | `00:31.0–00:36.0` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_11_crimson_rose_petals_wet_stone_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_04_whip_pan_left_snap.json` · Quick snap to crushed wet petals outside rear alley door | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm` (`31.4–35.4s`, text: `REAL WINDOW · 23:43`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_13_暗夜心跳高压攀升_DarkHeartbeatTensionCutoff_120bpm_4s.wav` (`32.0–36.0s`) | `[VO_SLOT_07]` `00:31.6–00:35.3`: "十七分钟，刚好足够一个人穿过后巷，赶在零点钟声前制造完不在场证明。" |
| **S08** | `00:36.0–00:41.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_25_broken_wristwatch_midnight_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Impact shake returning to cracked dial; subtle invert flash | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_15_悬疑故障闪烁红白_9x16.ass` + `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` | `climax_drop` (`bundle_01` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav` @ `36.0s` | `[VO_SLOT_08]` `00:36.7–00:41.0` (Decisive punch): "他算准了手表停摆的时刻，却忘了玻璃内侧没有雨痕。" |
| **S09** | `00:41.5–00:46.0` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_08_暗夜暴雨霓虹细雨淅沥_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Slow pull into pouring midnight rain | `03_transitions_视频转场/trans_105_径向钟表光圈扫掠遮罩_RadialClockIris_LumaMatte_9x16.mp4` closing iris at `45.2s` | `outro_resolve` (`drums` muted; lingering rain + Dm pad) | `[VO_SLOT_09]` `00:42.1–00:45.6`: "真正的午夜，其实早在十七分钟前就已经结束了。" |
| **S10** | `00:46.0–00:50.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_03_猩红悬念定格脉冲边框_CrimsonCliffhangerPulse_9x16_4s.mp4` | Locked crimson pulse bumper | Endcard text: `CASE 04 · CHECK THE SECOND DIAL` | `outro_resolve` tail + single clock-stop silence cut | `[VO_SLOT_10]` `00:46.6–00:49.3`: "如果你听见了钟声，记得看看表镜里有没有雨。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Visual Motif Lock**: Reuse `trans_105_径向钟表光圈扫掠遮罩_RadialClockIris_LumaMatte_9x16.mp4` at both `05.0s` (entering deduction) and `45.2s` (closing thesis) to create a clean clockwork visual palindrome.
- **Compiler Pack Binding**: Packaged in `script_pack_01_urban_suspense.json` (`episode_id: "script_04"`).
