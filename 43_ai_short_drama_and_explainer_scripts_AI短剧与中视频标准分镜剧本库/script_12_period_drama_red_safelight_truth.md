# Script 12 — Red Safelight Truth / 暗房红灯下的真相

> **Genre / 题材**: Republic & Period Drama (`9:16` Vertical Darkroom Photojournalism Thriller)  
> **Runtime / 总时长**: `55.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — built exclusively from empty red-safelight darkrooms, 35mm film reels, antique bank halls, opera theaters, dripping red wax, and `[VO_SLOT]` voiceover timing markers.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：报馆地下室的暗房里，红钨丝安全灯把显影盘照成一片血色静水。一卷标着“废片作废”的 `35mm` 银盐底片刚浸入药液三十秒，黑白颗粒深处便浮出一座老银行金库外墙的清晰倒影——报纸头版刊登的典礼照片被裁掉了左角，而在那被切掉的三厘米阴影里，藏着整场失火案真正的点火时刻。
- **EN Logline**: Beneath a crimson safelight, a discarded 35mm negative strip hits the developer tray. As silver-halide grain emerges across the wet print, a cropped three-centimeter edge of a 1930s marble bank hall reappears—proving the front-page celebration photo was trimmed to conceal the exact minute the archive fire began.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_04_都市悬疑112BPM短剧反转阶梯_UrbanSuspense112Stair_30s_9x16.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_129_微距悬疑烛光暗暖调_MacroMysteryCandlelight.cube` | Intensity `0.82`, deep safelight crimson blacks |
| Negative Reveal LUT (Shots 04–07) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_19_黑白高反差纪实_MonochromeNoir.cube` | Intensity `0.86`, crisp silver-gelatin darkroom contrast |
| Silver-Halide Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_07_16mm粗犷黑白纪实银盐颗粒_16mmGrittyMono_9x16_4s.mp4` | `overlay_blend`, opacity `0.26`, loop |
| Crimson Halation | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` | `screen_blend`, opacity `0.36` on darkroom cuts |
| Sprocket Frame | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_01_35mm齿孔胶片片门画框_35mmSprocketGate_9x16.png` | `alpha_over` on negative inspection Shots 03–08 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_22_纪实罪案涂黑高亮_9x16.ass` | Redacted press-proof highlight bars |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` (`96 BPM` / `Dm`)
- **Ambience & Space**:
  - Sealed Underground Darkroom (`-24 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav` (subtle chemical-tray hum & quiet vent)
  - External `[VO_SLOT]` Tight Room Convolver: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_01_tight_closet_0.35s.wav` (`12%` wet for claustrophobic darkroom proximity).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_23_vintage_red_safelight_darkroom_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Slow crimson push across hanging wet film strips & developer trays | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_21_胶片场记闪光快门定格_FilmShutterSnap_9x16_3s.mp4` (`0.0–2.4s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm` (`1.2–4.6s`, text: `暗房密档 · 第36张底片`) | `intro_hook` (`bundle_01`) + `scape_12` darkroom ventilation | `[VO_SLOT_01]` `00:00.7–00:04.5` (Intense investigative voice): "一卷三十六张的胶卷，报社总编只印了前三十五张，把最后一张直接丢进了废液桶。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_23_vintage_35mm_film_reel_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Vertical crop floating over coiled silver 35mm film perforations | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` (`0.36`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:05.6–00:09.9`: "红灯底下，把被剪掉的那截底片放回显影盘，只需四十秒，银盐便开始吐露真话。" |
| **S03** | `00:10.5–00:16.0` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_15_vintage_marble_bank_hall_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Monochrome high-contrast crop into grand marble bank hall | Apply `lut_19_黑白高反差纪实_MonochromeNoir.cube` + `gate_01_35mm齿孔胶片片门画框_35mmSprocketGate_9x16.png` | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_01_黑色侦探脉冲_NoirDetective_90bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:11.1–00:15.4`: "头版新闻说银行档案库失火于午夜十一点，当时所有高层都在大剧院出席晚宴。" |
| **S04** | `00:16.0–00:21.5` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_14_gilded_vintage_opera_theater_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Center `9:16` tilted pan across gilded opera balconies in monochrome | `03_transitions_视频转场/trans_121_柯达绯红胶片烧灼闪白_KodakCrimsonFilmBurn_9x16.mp4` @ `16.0s` | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:16.6–00:20.9`: "大剧院的礼堂照片天衣无缝，可那张被切掉的底片左缘，却把落地玻璃反光拍得一清二楚。" |
| **S05** | `00:21.5–00:27.5` (`6.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_23_vintage_red_safelight_darkroom_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Tight safelight crimson pulse over enlarging easel | Restore `lut_129`; `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_01_动态目标框引线标注_TargetBracketCallout_9x16.webm` locking onto upper-left margin | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_02_金属弓弦刮擦攀升_MetallicBowScrapeSwell_2s.wav` @ `25.5s` | `[VO_SLOT_05]` `00:22.1–00:26.9`: "放大八倍后，玻璃倒影里的钟楼大表指着九点四十分——而银行顶窗已经冒出了第一缕浓烟。" |
| **S06** | `00:27.5–00:33.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_20_glowing_fireplace_embers_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Sudden red-hot ember punch-in symbolizing ledger destruction | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_01_对角利刃分屏滑入_DiagonalRazorSplitSlide_9x16_4s.mp4` (`27.5–31.0s`) | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav` @ `27.5s`; drop to `dialogue_voice_pocket` | `[VO_SLOT_06]` `00:28.2–00:32.5`: "失火根本不是午夜的意外，早在晚宴开场前一个半小时，旧账册就已经化成了灰烬。" |
| **S07** | `00:33.0–00:39.0` (`6.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_13_dripping_red_wax_candle_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Vertigo lock onto crimson wax burning down to the holder | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_22_纪实罪案涂黑高亮_9x16.ass` strikes out official time `23:00` -> reveals `21:40` | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_13_暗夜心跳高压攀升_DarkHeartbeatTensionCutoff_120bpm_4s.wav` (`35.0–39.0s`) | `[VO_SLOT_07]` `00:33.6–00:38.2`: "而亲自下令裁掉底片左角、并在停印单上签字的，正是那家银行最大的抵押担保人。" |
| **S08** | `00:39.0–00:45.0` (`6.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_19_vintage_marble_bank_hall_brass_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · High-contrast flash into silent marble hall | `03_transitions_视频转场/trans_121_柯达绯红胶片烧灼闪白_KodakCrimsonFilmBurn_9x16.mp4` @ `39.0s` + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm` (`39.5–44.0s`, text: `头版号外 · 胶片已送印`) | `climax_drop` (`bundle_01` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav` @ `39.0s` | `[VO_SLOT_08]` `00:39.7–00:44.5` (Commanding press-room climax): "他们烧掉了五百本账簿，却漏算了暗房里这最后三厘米的银盐颗粒。" |
| **S09** | `00:45.0–00:50.5` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_23_vintage_red_safelight_darkroom_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Slow pull-out as red safelight flickers steady over drying prints | Drop `gate_01` at `50.0s`; warm crimson vignette | `outro_resolve` (`drums` muted; lingering nocturnal Dm pad) | `[VO_SLOT_09]` `00:45.6–00:49.9`: "清晨五点，加印的早报将把被裁掉的那一角，贴满全城每一座电车站。" |
| **S10** | `00:50.5–00:55.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_03_猩红悬念定格脉冲边框_CrimsonCliffhangerPulse_9x16_4s.mp4` | Locked crimson darkroom cliffhanger frame (`+0.5s` fade) | Endcard caption: `暗房真相 · 明日早报见` | `outro_resolve` fade-out `1.2s` | `[VO_SLOT_10]` `00:51.2–00:54.1`: "真相不怕黑，只怕没人敢开红灯。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Color Contrast**: Keep S01–S02 & S05 & S09 bathed in crimson tungsten (`lut_129` + `film_11`) while S03–S04 run stark silver-gelatin black-and-white (`lut_19`) so viewers instantly distinguish "present darkroom" vs "printed photo evidence".
- **Compiler Pack Binding**: Packaged in `script_pack_03_period_drama.json` (`episode_id: "script_12"`).
