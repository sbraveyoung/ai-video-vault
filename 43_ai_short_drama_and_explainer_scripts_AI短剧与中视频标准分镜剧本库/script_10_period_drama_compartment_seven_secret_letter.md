# Script 10 — Compartment No. 7 Secret Letter / 七号卧铺车厢密信

> **Genre / 题材**: Republic & Period Drama (`9:16` Vertical Sleeper-Train Espionage Short)  
> **Runtime / 总时长**: `56.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — built exclusively from empty vintage sleeper compartments, snowy night train platforms, wax-sealed letters, fountain pens, brass compasses, and `[VO_SLOT]` voiceover cues.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：开往北平的夜班特快穿过风雪山谷，七号包厢门锁着，窗帘半垂。小几上的红蜡信封盖着外交邮戳，旁边却并排躺着一支拔了帽的钢笔与一张只写了日期的空白信笺。当火车在雪夜小站短暂停靠两分钟，包厢茶盘底下的黄铜罗盘揭示了一个惊人事实：真正的密信从不写在正面，而是压印在第二张空白纸的凹凸痕里。
- **EN Logline**: On a snowbound midnight express, Sleeper Compartment No. 7 stays locked from inside. On its mahogany fold-table sit an unopened crimson wax envelope, an uncapped fountain pen, and a blank parchment sheet—until a two-minute stop at a snowy platform reveals that the true dispatch lives in the colorless blind embossing pressed beneath the blank page.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_04_都市悬疑112BPM短剧反转阶梯_UrbanSuspense112Stair_30s_9x16.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_122_古董旧书店琥珀暖影调_AntiqueBookstoreAmber.cube` | Intensity `0.78`, brass-lamp amber wood interior |
| Platform Snow LUT (Shots 05 & 09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_117_冬雪站台冷冽冰蓝调_SnowyWinterPlatformIce.cube` | Intensity `0.76`, crisp blue-steel frost contrast |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` | `overlay_blend`, opacity `0.22` |
| Burn Transition | `03_transitions_视频转场/trans_115_胶片灼烧毛边斜向擦除遮罩_FilmBurnRaggedStrip_LumaMatte_9x16.mp4` | Used between compartment warmth and snowy platform cold |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass` | Telegram-cadence typewriter captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` (`96 BPM` / `Dm`)
- **Ambience & Space**:
  - Train Rail Cadence (`-21 dB`, Shots 01–04 & 06–08): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_09_highspeed_train_cabin_30s.wav`
  - Snowy Station Silence (`-22 dB`, Shots 05 & 09): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_19_snowy_train_platform_night_30s.wav`
  - Cabin Acoustics IR (`[VO_SLOT]` intimacy): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_02_car_interior_0.40s.wav` (`10%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.5` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_09_vintage_sleeper_train_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_18_train_rail_cadence_bob.json` · Center `9:16` crop rocking gently with rhythmic rail joints | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_21_胶片场记闪光快门定格_FilmShutterSnap_9x16_3s.mp4` (`0.0–2.4s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`1.2–4.8s`, text: `北上夜车 · 七号软卧`) | `intro_hook` (`bundle_01`) + `scape_09` steel rail hum | `[VO_SLOT_01]` `00:00.8–00:04.9` (Hushed espionage tone): "凌晨一点二十分，过境夜车驶入雪谷，七号卧铺车厢的铜锁从里面反扣着。" |
| **S02** | `00:05.5–00:11.0` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_02_vintage_sleeper_train_compartment_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Vertical crop pushing down sunlit-amber reading lamp over empty berth | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass` burns line 2 | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:06.1–00:10.4`: "列车长用备用钥匙推开门，行李架空空如也，只有壁灯下留着一封完好的火漆信。" |
| **S03** | `00:11.0–00:16.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_02_crimson_wax_sealed_envelope_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Double-pulse macro focus on pristine crimson wax crest | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_01_刑侦红线线索节点网_DetectiveRedThreadWeb_9x16_4s.mp4` (`screen_blend`, `0.34`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_01_黑色侦探脉冲_NoirDetective_90bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:11.6–00:15.9`: "盘查官拆开火漆，里面却是一份毫无机密价值的普通茶叶账单。" |
| **S04** | `00:16.5–00:22.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_24_fountain_pen_blank_parchment_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro sweep over dry gold nib and untouched cream parchment | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_03_动态圆形聚光追随遮罩_CircularSpotlightFollow_9x16_4s.mp4` grazing oblique angle across blank sheet | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:17.1–00:21.4`: "所有人都盯紧了红蜡信封，却忽略了压在茶杯底下那张没写半个字的空白信纸。" |
| **S05** | `00:22.0–00:28.0` (`6.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_19_snowy_train_platform_night_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Cold icy zoom down empty snow-covered midnight whistle-stop platform | Apply `lut_117_冬雪站台冷冽冰蓝调_SnowyWinterPlatformIce.cube`; `03_transitions_视频转场/trans_115_胶片灼烧毛边斜向擦除遮罩_FilmBurnRaggedStrip_LumaMatte_9x16.mp4` @ `22.0s` | Swap bed -> `scape_19` icy wind; `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_02_金属弓弦刮擦攀升_MetallicBowScrapeSwell_2s.wav` @ `26.0s` | `[VO_SLOT_05]` `00:22.7–00:27.4`: "二十分钟前列车曾在荒雪小站加水两分钟，风雪吹过车窗，七号窗帘只晃动了一瞬。" |
| **S06** | `00:28.0–00:33.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_12_brass_compass_blank_parchment_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Vertical punch-in onto brass compass resting on faint embossed paper grooves | Restore `lut_122`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm` (`28.5–32.8s`, text: `侧光显影 · 无墨压痕`) | `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_03_黑色侦探脉冲_NoirDetective_90bpm_high_tick_hat.wav` | `[VO_SLOT_06]` `00:28.6–00:32.9`: "把壁灯压低到与桌面平齐，空白纸面上赫然浮出一整行无墨钢笔压出的深痕。" |
| **S07** | `00:33.5–00:39.5` (`6.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_19_vintage_marble_bank_hall_brass_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Vertical crop sliding past grand 1930s marble bank brass teller grilles | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_03_历史时间轴脉冲标尺_TimelineScrubberRuler_9x16_4s.mp4` (`screen_blend`, `0.38`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_11_极速悬念截断爬升_SuspenseRazorCutoffRiser_120bpm_4s.wav` (`35.5–39.5s`) | `[VO_SLOT_07]` `00:34.1–00:38.8`: "那不是告别信，而是汇丰金库七号保险箱的转移口令——真正的红蜡信封，从一开始就是诱饵。" |
| **S08** | `00:39.5–00:45.5` (`6.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_01_antique_pocket_watch_velvet_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Trauma jolt onto chiming antique pocket watch snapping shut | `03_transitions_视频转场/trans_121_柯达绯红胶片烧灼闪白_KodakCrimsonFilmBurn_9x16.mp4` @ `39.5s` | `climax_drop` (`bundle_01` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_28_金属巨门轰鸣撞击_MetallicTitanBoom_3p5s.wav` @ `39.5s` | `[VO_SLOT_08]` `00:40.2–00:45.0` (Electrifying twist): "在检查官搜遍整节车厢时，接应人早就在雪站接过那张‘废纸’，坐上了反方向的货车。" |
| **S09** | `00:45.5–00:51.5` (`6.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_19_snowy_train_platform_night_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back as snow covers every trace along the dark rails | Apply `lut_117_冬雪站台冷冽冰蓝调_SnowyWinterPlatformIce.cube` | `outro_resolve` (`drums` muted) + `scape_19` wind swell | `[VO_SLOT_09]` `00:46.1–00:50.8`: "暴风雪埋平了铁道旁的脚印，七号车厢只留下一缕尚未散尽的雪松墨香。" |
| **S10** | `00:51.5–00:56.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_04_暗金宿命反转定格边框_GoldTwistCliffhanger_9x16_4.5s.mp4` | Locked gold-noir twist bumper | Endcard text: `七号密信 · 下集 汇丰金库` | `outro_resolve` fade-out `1.2s` | `[VO_SLOT_10]` `00:52.2–00:55.1`: "天亮开行时，谁会去取走七号箱？" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Sound Contrast**: Contrast the warm low-end cabin rumble (`scape_09`) on interior shots with the crisp wind howl (`scape_19`) on S05 and S09 so the audience physically feels the compartment window opening to the blizzard.
- **Compiler Pack Binding**: Packaged in `script_pack_03_period_drama.json` (`episode_id: "script_10"`).
