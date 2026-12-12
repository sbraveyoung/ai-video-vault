# Script 02 — Midnight Interrogation Tape / 午夜审讯磁带

> **Genre / 题材**: Modern Urban Suspense & Mystery (`9:16` Vertical Short Drama)  
> **Runtime / 总时长**: `56.0s` (`11` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely empty interrogation architecture, analog tape & rotary-phone clue inserts, dual VU waveform HUDs, and external `[VO_SLOT]` voiceover tracks.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：证据室深处封存着一盘标注为“空白噪声”的午夜审讯录音带。当磁带在空荡的混凝土审讯室内重新运转，双声道电平表却在原本被标记为静音的 `03:14` 处突然跳红。镜头沿着铁桌上的黄铜转盘电话、滴泪红烛与反转的沙漏步步逼近：那三秒静音并非设备故障，而是有人在录制结束前故意抹掉了一句足以推翻整份笔录的证词。
- **EN Logline**: An archived midnight interrogation reel logged as "dead air" plays back inside an empty concrete room—except the stereo VU meters spike red at `03:14`. Through tungsten shadows, analog macro clues, and rhythmic silence gaps, the missing three seconds rewrite the entire case file.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_103_暗黑审讯室钨丝灯影调_NoirInterrogationTungsten.cube` | Intensity `0.82`, warm overhead tungsten vs cold concrete walls |
| Archive Replay LUT (Shots 05–07) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_19_黑白高反差纪实_MonochromeNoir.cube` | Intensity `0.70`, simulates tape archive playback |
| Analog Tape Overlay | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_15_复古VHS水平追踪扫描飘移_VHSTrackingShimmer_9x16_4s.mp4` | `screen_blend`, opacity `0.26` on Shots 05–08 |
| Sprocket Gate | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_01_35mm齿孔胶片片门画框_35mmSprocketGate_9x16.png` | `alpha_over`, Shots 01 & 10 archival framing |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_07_悬疑惊悚红黑冲击标题_9x16.ass` | Emphasize redacted timestamps in crimson |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json` (`100 BPM` / `F#m` / `30.0s` loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_lead_melody.wav`
- **Roomtone & Acoustic Space**:
  - Concrete Interrogation Bed (`-23 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_04_noir_interrogation_room_30s.wav`
  - Courthouse Echo Contrast (`-26 dB`, Shots 09–10): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_28_courthouse_marble_hallway_30s.wav`
  - External `[VO_SLOT]` Tape Convolver: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav` (`18%` wet + bandpass `300 Hz – 3.4 kHz` for "tape playback" voice lines).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_04_noir_interrogation_room_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_10_cctv_micro_jitter_lock.json` · Overhead CCTV security perspective on empty metal table | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_21_胶片场记闪光快门定格_FilmShutterSnap_9x16_3s.mp4` (`0.0–2.4s`) + `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_alpha_09_脉冲红点声波频谱环_LivePulseSpectrum_9x16.webm` (`1.5–4.5s`) | `intro_hook` (`bundle_09`) + `scape_04` fluorescent hum | `[VO_SLOT_01]` `00:00.7–00:04.2` (Dry forensic narrator): "物证柜编号零九的审讯磁带，档案里写着全长三分钟空白。" |
| **S02** | `00:04.5–00:09.5` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_23_vintage_35mm_film_reel_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Center `9:16` crop pushing into spinning metallic reel flange | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_05_双声道VU音频电平轨_DualStereoVuMeter_9x16.webm` (`alpha_over`, bottom strip) | Switch -> `dialogue_voice_pocket`; `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_10_黑胶加速旋起膨胀_VinylSpinUpSwell_2s.wav` @ `4.5s` | `[VO_SLOT_02]` `00:05.2–00:09.1`: "可当我们把增益推到加二十四分贝，底噪深处出现了第二个人的呼吸频率。" |
| **S03** | `00:09.5–00:14.5` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_06_brass_rotary_phone_noir_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro sweep across rotary dial holes under harsh desk beam | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_13_黑色纪录片石板竖标_NoirDocSlateStrip_9x16.webm` (`10.0–13.8s`, text: `TAPE TRACK B · 00:03:14`) | Hold `dialogue_voice_pocket`; `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_03_黑色侦探脉冲_NoirDetective_90bpm_high_tick_hat.wav` @ `-15 dB` | `[VO_SLOT_03]` `00:10.0–00:14.0`: "背景里没有警笛，只有老式拨号盘回弹的五声清脆咔哒。" |
| **S04** | `00:14.5–00:19.5` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_14_crystal_hourglass_sand_macro_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Tight vertical push on falling sand grains | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_23_精密毫秒计时器表盘扫针_PrecisionChronometerDial_9x16_4s.mp4` (`screen_blend`, `0.50` opacity) | `tension_build` (`drums 0dB`, `bass 0dB`); `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_09_机械发条加速爬升_ClockworkAccelerationRiser_2s.wav` @ `17.5s` | `[VO_SLOT_04]` `00:15.1–00:19.0`: "比对笔录时间，这五下拨号发生在停电前的整整三秒钟。" |
| **S05** | `00:19.5–00:25.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_87_悬疑雾夜暗黑地下车库_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Flickering fluorescent underground garage flashback plate | Apply `lut_19_黑白高反差纪实_MonochromeNoir.cube` + `film_15_复古VHS水平追踪扫描飘移_VHSTrackingShimmer_9x16_4s.mp4` | Hold `tension_build`; cue `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_04_赛博数字故障蓄能_CyberDigitalGlitchBuildup_2s.wav` @ `23.0s` | `[VO_SLOT_05]` `00:20.1–00:24.4` (Bandpass tape-filtered): "监控显示地下车库那天全线断电，但磁带却录下了电梯到达的提示音。" |
| **S06** | `00:25.0–00:30.0` (`5.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_29_modern_elevator_lobby_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_22_horror_twitch_glitch_jolt.json` · Glitch micro-jolt on dark elevator doors | `03_transitions_视频转场/trans_111_赛博扫描块故障擦除遮罩_CyberScanBlockGlitch_LumaMatte_9x16.mp4` @ `25.0s` | `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_06_惊悚不协和音膨胀_HorrorDissonanceSwell_2s.wav` @ `28.0s` | `[VO_SLOT_06]` `00:25.7–00:29.5`: "说明审讯当晚，大楼的备用电源只为其中一台货梯单独接通了五分钟。" |
| **S07** | `00:30.0–00:35.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_10_locked_antique_iron_chest_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Heavy vertigo dolly push onto sealed iron archive box | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_01_刑侦红线线索节点网_DetectiveRedThreadWeb_9x16_4s.mp4` (`screen_blend`, `0.55`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_11_悬疑心跳追逐_SuspenseHeartbeat_118bpm_mid_taiko_snare.wav` @ `-14 dB` | `[VO_SLOT_07]` `00:30.6–00:34.9`: "而拥有备用配电室密码的人，正是当时在审讯室外负责封存证物箱的签字人。" |
| **S08** | `00:35.5–00:40.5` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_13_dripping_red_wax_candle_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Punch-in onto crimson wax drip extinguishing on cold metal | Restore `lut_103`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm` (`36.0–39.8s`, text: `AUDIO GAP RECOVERED`) | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_11_极速悬念截断爬升_SuspenseRazorCutoffRiser_120bpm_4s.wav` (`36.5–40.5s`, hard silence at `40.5s`) | `[VO_SLOT_08]` `00:36.2–00:39.8`: "被消磁的那三秒，我们用反向相位算法还原了出来——" |
| **S09** | `00:40.5–00:46.5` (`6.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_04_noir_interrogation_room_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Trauma shake on empty chair & tungsten lamp swing | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_15_悬疑故障闪烁红白_9x16.ass` centered high-contrast transcript flash | `climax_drop` (`bundle_09` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav` @ `40.5s` | `[VO_SLOT_09]` `00:41.2–00:46.0` (Chilling reveal): "磁带里根本没有审讯官的提问，只有一把钥匙轻轻滑过铁桌的声音。" |
| **S10** | `00:46.5–00:51.5` (`5.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_28_courthouse_marble_hallway_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Vertical `9:16` crop receding down monumental empty marble corridor | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_01_35mm齿孔胶片片门画框_35mmSprocketGate_9x16.png` (`alpha_over`) | Transition to `outro_resolve` (`drums` muted) + `scape_28` distant hall echo | `[VO_SLOT_10]` `00:47.1–00:50.8`: "从头到尾，审讯室里只有一卷提前录好的替代磁带。" |
| **S11** | `00:51.5–00:56.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_11_法庭冷峻悬念转场定版卡_CourtroomTensionCard_9x16_3.5s.mp4` | Locked graphic frame (`1.0s` tail hold) | Endcard prompt: `NEXT FILE · WHO PRESSED RECORD?` | `outro_resolve` fade-out `1.2s`; final single low sub-tick | `[VO_SLOT_11]` `00:52.1–00:54.8`: "那么问题来了——谁把真磁带换走了？" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Audio Ducking Rule**: Maintain `dialogue_voice_pocket` (`-96 dB` lead, `-4 dB` harmony pad) across `[VO_SLOT_02..03]` and `[VO_SLOT_06]`; let `climax_drop` hit cleanly at `40.5s` after `riser_11` razor cutoff.
- **Compiler Pack Binding**: Packaged in `script_pack_01_urban_suspense.json` (`episode_id: "script_02"`).
