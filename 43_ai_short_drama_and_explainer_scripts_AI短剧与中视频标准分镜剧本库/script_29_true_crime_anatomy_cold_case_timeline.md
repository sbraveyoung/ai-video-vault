# Script 29 — Anatomy of a Cold-Case Timeline / 悬案时间线解剖档案

> **Genre / 题材**: True-Crime & Investigative Case Study (`16:9` Widescreen Investigative Documentary)  
> **Runtime / 总时长**: `120.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — original fictionalized investigative methodology film using empty courthouses, hotel lobbies, red-thread evidence webs, rotary phones, timeline scrubbers, and `[VO_SLOT]` investigative narration.

---

## 1. Premise & Structural Arc / 调查档案大纲与结构

- **ZH 档案简述**：一桩尘封十五年的“失踪账本案”为何会在重启复核的第四天突然告破？本片以纪录片刑侦方法论为蓝本，解剖侦查团队如何把看似毫无破绽的九份口供拆进精确到分钟的时间轴标尺：通过交叉比对酒店总机拨号延迟、雨夜跨桥通行时间与法院档案库锁闭日志，揪出那段被刻意藏在“三分钟时差”里的关键盲区。
- **EN Case Study Thesis**: Why did a fifteen-year cold ledger disappearance crack open on day four of review? Walking through forensic timeline reconstruction purely via architectural spaces, red-thread HUD graphs, and precision chronometers, this 120-second investigative case study exposes how a seemingly airtight alibi fractures inside an overlooked three-minute gap.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与纪实质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube` | Intensity `0.76`, slate investigative steel & taut shadow roll-off |
| Courtroom Contrast LUT (Shots 02 & 10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_102_法庭红木庄重暖调_CourtroomMahoganyWarm.cube` | Intensity `0.70`, authoritative oak & marble courtroom depth |
| 35mm Noir Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_06_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_16x9_4s.mp4` | `overlay_blend`, opacity `0.20`, loop |
| Red-Thread Evidence HUD | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_02_刑侦红线线索节点网_DetectiveRedThreadWeb_16x9_4s.mp4` | `screen_blend`, opacity `0.48` on Shots 03, 07 & 09 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_17_影评黑底金框章节卡_16x9.ass` | Clean documentary dossier styling |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json` (`100 BPM` / `F#m` / `30.0s` loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_lead_melody.wav`
- **Ambience & Space**:
  - Courthouse Marble Corridor (`-25 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_28_courthouse_marble_hallway_30s.wav`
  - Grand Hotel Lobby (`-24 dB`, Shot 05): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_25_grand_hotel_lobby_30s.wav`
  - Courthouse IR for `[VO_SLOT]` archival readings: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_09_courthouse_hall_1.80s.wav` (`8%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.0` (`9.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_28_courthouse_marble_hallway_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Long symmetrical push down empty marble courthouse corridor | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_10_红色警戒战术雷达锁定_RedAlertRadarLock_16x9_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_14_黑色纪录片石板竖标_NoirDocSlateStrip_16x9.webm` (`2.2–8.5s`, text: `COLD CASE FILE #041 · 15-YEAR REVIEW`) | `intro_hook` (`bundle_09`) + `scape_28` austere corridor silence | `[VO_SLOT_01]` `00:00.9–00:08.3` (Calm, analytical investigative voice): "一桩搁置十五年的悬案重启复查时，突破口往往不是新出现的目击者，而是重新把旧卷宗里的每一个时间点，放回同一把物理标尺下。" |
| **S02** | `00:09.0–00:19.0` (`10.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_03_grand_courtroom_empty_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Still imposing wooden courtroom gallery | Apply `lut_102_法庭红木庄重暖调_CourtroomMahoganyWarm.cube`; `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_13_横屏暗夜磨砂玻璃章节卡_DarkGlassChapter_16x9_4s.mp4` (`9.0–12.5s`, text: `01 · 完美闭环的九份证词`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:09.8–00:18.2`: "当年听证会上，九位相关人员的时间表互相咬合得天衣无缝：所有人都声称在晚上十点整前离开了公证处，直到次日清晨才发现铁箱失窃。" |
| **S03** | `00:19.0–00:29.0` (`10.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_03_清水混凝土播客墙暖光扫掠_ConcretePodcastSweep_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop textured concrete evidence wall hosting red-thread node web | Restore `lut_03`; `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_02_刑侦红线线索节点网_DetectiveRedThreadWeb_16x9_4s.mp4` (`screen_blend`, `0.50`) + `hud_04_历史时间轴脉冲标尺_TimelineScrubberRuler_16x9_4s.mp4` | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_01_黑色侦探脉冲_NoirDetective_90bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:19.8–00:28.2`: "复核小组做的第一件事，不是先怀疑谁在撒谎，而是把‘人说的时间’与‘机器记录的时间’分开建轨——只留下不可篡改的客观锚点。" |
| **S04** | `00:29.0–00:39.0` (`10.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_06_brass_rotary_phone_noir_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro focus drift across vintage brass switchboard phone | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_24_精密毫秒计时器表盘扫针_PrecisionChronometerDial_16x9_4s.mp4` (`screen_blend`, `0.45`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_03_黑色侦探脉冲_NoirDetective_90bpm_high_tick_hat.wav` | `[VO_SLOT_04]` `00:29.8–00:38.2`: "第一个硬锚点来自一通九点五十四分接通的酒店内线电话：总机机械计费纸带清楚印着通话持续了整整两分四十秒。" |
| **S05** | `00:39.0–00:49.0` (`10.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_25_grand_hotel_lobby_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Slow pressure push across quiet grand hotel lobby clock & pillars | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_06_突发新闻绯红强调条_BreakingCrimsonRibbon_16x9.webm` (`39.5–48.0s`, text: `ANCHOR #1 · 21:54:00 HOTEL SWITCHBOARD`) | `tension_build` (`drums 0dB`, `bass 0dB`) + swap bed -> `scape_25` | `[VO_SLOT_05]` `00:39.8–00:48.2`: "这就锁死了九点五十六分四十秒的位置——通话者当时不可能出现在六公里外的跨海大桥西侧。" |
| **S06** | `00:49.0–00:59.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_19_深夜跨海大桥霓虹车轨_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_16_vehicle_cabin_road_rumble.json` · Loop rain-soaked night highway crossing measuring real minimum drive time | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_04_脉冲GPS地图路径标点_PulsingGpsRoutePin_16x9.webm` + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_14_双画面对比十字分屏框_DualComparisonBrackets_16x9.webm` | Hold `tension_build` | `[VO_SLOT_06]` `00:49.8–00:58.2`: "第二个硬锚点是十点零三分的跨海大桥自动收费杆记录。按雨夜最高车速测算，从酒店大堂到桥头至少需要九分钟零二十秒。" |
| **S07** | `00:59.0–01:09.0` (`10.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_19_neon_rain_puddle_ripples_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Uneasy tilted macro over dark rain puddle reflecting street signal | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_02_刑侦红线线索节点网_DetectiveRedThreadWeb_16x9_4s.mp4` (`screen_blend`, highlighting red `-3m 00s` gap) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_02_金属弓弦刮擦攀升_MetallicBowScrapeSwell_2s.wav` @ `67.0s` | `[VO_SLOT_07]` `00:59.8–01:08.2`: "六分二十秒跑完九分钟的路程，在物理上绝无可能。十五年前没人发现，只因为两份记录分别存在不同部门，时钟差了整整三分钟。" |
| **S08** | `01:09.0–01:19.0` (`10.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_10_locked_antique_iron_chest_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Tight punch-in onto heavy iron archive chest latch | `03_transitions_视频转场/trans_116_胶片灼烧毛边斜向擦除遮罩_FilmBurnRaggedStrip_LumaMatte_16x9.mp4` @ `69.0s` | `dialogue_voice_pocket` (taut quiet before final deduction) | `[VO_SLOT_08]` `01:09.8–01:18.2`: "一旦把两套系统的校时误差修正归零，真相瞬间倒转：打完电话的并非证人本人，而是提前被录好的语音转接装置。" |
| **S09** | `01:19.0–01:30.0` (`11.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_28_antique_brass_padlock_chain_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Heartbeat pulse on unforced brass archive padlock | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_02_动态目标框引线标注_TargetBracketCallout_16x9.webm` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav` (`86.0–90.0s`) | `tension_build` climax ramp -> sharp silence @ `90.0s` | `[VO_SLOT_09]` `01:19.8–01:29.2`: "这解释了为什么档案箱外锁毫发无损——因为真正拿走账本的人，早在九点四十分就已经用备用钥匙完成了交接，并从容穿过雨夜大桥。" |
| **S10** | `01:30.0–01:41.0` (`11.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_03_grand_courtroom_empty_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Authoritative return to courtroom with reconstructed timeline locked | Restore `lut_102`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_06_突发新闻绯红强调条_BreakingCrimsonRibbon_16x9.webm` (`90.5–99.5s`, text: `TIMELINE RECONSTRUCTED · GAP CLOSED`) | `climax_drop` (`bundle_09` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav` @ `90.0s` | `[VO_SLOT_10]` `01:30.8–01:40.2` (Decisive documentary reveal): "谎言可以伪造口供、可以复制钥匙，却唯独无法同时篡改城市里每一台独立运转的物理时钟。" |
| **S11** | `01:41.0–01:52.0` (`11.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_28_courthouse_marble_hallway_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Slow pull-out receding down sunlit marble gallery | Restore `lut_03`; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_17_影评黑底金框章节卡_16x9.ass` closing summary | `outro_resolve` (`drums` muted; haunting F#m bass & strings) | `[VO_SLOT_11]` `01:41.8–01:51.0`: "十五年后，那三分钟的误差成了推倒整座不在场高墙的第一块多米诺骨牌。" |
| **S12** | `01:52.0–02:00.0` (`8.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_15_横屏猩红定格冲击悬念边框_CrimsonCliffhanger_16x9_4s.mp4` | Crimson investigative case-file outro (`+4.0s` dual-card tail hold) | Next file: `档案 042 · 失踪的博物院铜钥` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_12]` `01:52.8–01:58.8`: "下一期档案，我们走进空无一人的大理石博物院，追踪一把凭空消失的馆藏铜钥。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Forensic Cohesion**: Use `hud_04_历史时间轴脉冲标尺_TimelineScrubberRuler_16x9_4s.mp4` (`screen_blend`, subtle `0.35` opacity) consistently whenever comparing timestamps (`S03`, `S06`, `S07`) so the viewer tracks the 3-minute clock skew effortlessly.
- **Compiler Pack Binding**: Packaged in `script_pack_08_true_crime_investigation.json` (`episode_id: "script_29"`).
