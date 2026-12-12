# Script 42 — Gavel at Midnight / 午夜落槌时刻

> **Genre / 题材**: Courtroom & Corporate Legal Thriller (`9:16` Vertical Short Drama)  
> **Runtime / 总时长**: `54.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely empty courtroom halls, rotary telephone & bank-vault inserts, newspaper highlight callouts, and `[VO_SLOT]` voiceover tracks.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：深夜十一点五十八分，一场罕见的紧急破产保全夜审进入最后两分钟倒计时。只要零点法槌落下，三十亿境外担保资产将被立刻清算。就在裁判席前寂静如铁的一刻，走廊老式黄铜专线骤然响起，来自金库清点室的一份剪报级审计摘录，在零点前七秒改写整场裁定。
- **EN Logline**: At 23:58, an emergency bankruptcy-stay night session enters its final two minutes before a three-billion collateral liquidation locks in. As silence grips the mahogany bench, a brass corridor phone rings from the clearing vault—delivering a highlighted audit clause seven seconds before the midnight gavel falls.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_24_渐快节拍调制高潮_Accelerando90to140Climax_30s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_02_法庭庭审悬疑成套配乐包_CourtroomTensionKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_103_暗黑审讯室钨丝灯影调_NoirInterrogationTungsten.cube` | Intensity `0.76`, `pre_overlays`, moody midnight tungsten contrast |
| Verdict LUT (Shots 08–10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube` | Intensity `0.72`, crisp metallic shock at midnight cutoff |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_07_16mm粗犷黑白纪实银盐颗粒_16mmGrittyMono_9x16_4s.mp4` | `overlay_blend`, opacity `0.18`, loop |
| Gate Accent | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_11_院线239圆角放映机遮幅_Cinema239RoundedMask_9x16.png` | `alpha_over`, subtle dramatic vignette on S08–S09 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_22_纪实罪案涂黑高亮_9x16.ass` | Redaction-highlight legal emphasis |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json` (`100 BPM` / `F#m`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_lead_melody.wav`
- **Ambience & Roomtone (`-25 dB`)**:
  - S01–S05: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_03_grand_courtroom_30s.wav`
  - S06–S10: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_18_bank_vault_steel_door_30s.wav`
- **Voice IR & Closing Sonic Logo**:
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_09_courthouse_hall_1.80s.wav` (`6%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_14_倒计时滴答转超低重击_TickingClockToSubImpactSignature.wav` @ `49.8s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_175_庄严空镜大法庭庭审大厅_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Center push toward dark mahogany judge bench | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_alpha_03_五秒黄金留存倒计时条_RetentionTimer5s_9x16.webm` (`0.0–4.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_13_黑色纪录片石板竖标_NoirDocSlateStrip_9x16.webm` (`0.8–4.4s`, `23:58 · EMERGENCY STAY`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_66_落地摆钟深沉单响报时_GrandfatherClockDeepChime.wav` @ `0.2s` | `[VO_SLOT_01]` `00:00.7–00:04.5` (Urgent, hushed): "距离午夜零点清算生效，法庭大厅只剩下最后一百二十秒。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_185_天鹅绒古董怀表特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Ticking pocket watch sweeping toward twelve | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_23_精密毫秒计时器表盘扫针_PrecisionChronometerDial_9x16_4s.mp4` (`screen_blend`, `0.42` opacity) | Switch -> `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_09_机械发条加速爬升_ClockworkAccelerationRiser_2s.wav` @ `8.2s` | `[VO_SLOT_02]` `00:05.5–00:09.9`: "只要木槌敲下，三十亿跨境质押标的就会自动划转给恶意收购方。" |
| **S03** | `00:10.5–00:16.0` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_28_courthouse_marble_hallway_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_10_cctv_micro_jitter_lock.json` · Still surveillance gaze down wet marble tiles | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_alpha_02_监控CCTV角标呼吸红点_SurveillanceCCTVFrame_9x16.webm` (`10.8–15.6s`) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_53_水泥长廊空旷回响步_FootstepsConcreteCorridorEcho.wav` @ `11.5s` | `[VO_SLOT_03]` `00:11.0–00:15.4`: "所有人都以为反证材料困在港口海关，今晚根本赶不到法庭。" |
| **S04** | `00:16.0–00:21.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_194_黑色电影黄铜拨盘电话特写_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Sudden punch-in on brass rotary telephone bell | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_11_黑曜石板岩几何瓷砖瀑布_ObsidianSlateTileCascade_9x16.webm` (`visual_cut_peak_sec` @ `16.0s`) | `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_65_复古双铃金属电话铃声_RetroTwinBellTelephoneRing.wav` @ `16.4s` | `[VO_SLOT_04]` `00:16.8–00:21.0`: "二十三点五十九分，值班室的内线黄铜电话突然炸响。" |
| **S05** | `00:21.5–00:27.5` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_181_重型精钢银行金库大门空镜_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Vertigo stretch onto brushed steel vault locking wheel | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_11_财经深蓝鎏金行情板_FinanceNavyGoldPlate_9x16.webm` (`22.2–26.8s`, `CLEARING VAULT #09 · LIVE`) | Hold `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_10_金库钢轮旋钮卡扣_VaultSteelWheelSpinLatch.wav` @ `22.6s` | `[VO_SLOT_05]` `00:22.1–00:26.9`: "打来电话的不是海关，而是托管银行地下金库的夜班审计主管。" |
| **S06** | `00:27.5–00:33.5` (`6.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_19_vintage_marble_bank_hall_brass_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Diagonal pan across brass teller grille & ledger counter | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_05_剪报荧光笔划亮摘录框_NewspaperHighlighterSweep_9x16.webm` (`28.0–32.0s`, clause highlight sweep) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_10_悬疑心跳追逐_SuspenseHeartbeat_118bpm_low_subkick.wav` | `[VO_SLOT_06]` `00:28.1–00:32.9`: "他们在例行核验抵押清单时，发现对方提交的担保函竟缺少双签附页。" |
| **S07** | `00:33.5–00:39.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_10_locked_antique_iron_chest_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Tight crop on sealed iron deposit box inside vault | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_21_机械金库密码轮解密环_VaultDecryptionWheel_9x16_4s.mp4` (`screen_blend`, `0.50`) | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_13_暗夜心跳高压攀升_DarkHeartbeatTensionCutoff_120bpm_4s.wav` @ `35.0s` | `[VO_SLOT_07]` `00:34.1–00:38.4`: "真正合法的担保函原件，从头到尾都没离开过九号铁箱。" |
| **S08** | `00:39.0–00:44.5` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_03_grand_courtroom_empty_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Switch to `lut_116`; jolt synced to double gavel slam | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_03_拉丝钢金库机械快门_BrushedSteelVaultShutter_9x16.webm` (`visual_cut_peak_sec` @ `39.0s`) | `climax_drop` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_06_法庭木槌双击落锤_CourtroomGavelDoubleSlam.wav` @ `39.4s` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav` | `[VO_SLOT_08]` `00:39.8–00:44.0` (Decisive): "零点前七秒，核验传真抵达审判台，紧急清算令当庭驳回！" |
| **S09** | `00:44.5–00:49.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_87_悬疑雾夜暗黑地下车库_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Cold fog drifting through empty courthouse garage | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm` (`45.2–48.8s`, `MOTION DENIED · 00:00:00`) | Hold `climax_drop` -> clean cutoff @ `49.3s` | `[VO_SLOT_09]` `00:45.1–00:48.9`: "而收购方的律师团此刻才意识到——谁悄悄接通了那条热线。" |
| **S10** | `00:49.5–00:54.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_03_猩红悬念定格脉冲边框_CrimsonCliffhangerPulse_9x16_4s.mp4` | Locked cliffhanger pulse card (`+0.5s` hold) | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_22_纪实罪案涂黑高亮_9x16.ass`: `EPISODE 02 · WHO CALLED AT 23:59?` | `outro_resolve` + `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_14_倒计时滴答转超低重击_TickingClockToSubImpactSignature.wav` @ `49.8s` | `[VO_SLOT_10]` `00:50.2–00:53.2` (Whisper): "午夜刚过，真正的反诉才刚刚开始。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Clock-Driven Tension**: Combine `hud_23` chronometer sweep (S02), `foley_65` rotary bell (S04), `foley_06` double gavel impact (S08), and `mnemonic_14` ticking-to-sub-drop signature (S10) for unmistakable courtroom pacing.
- **Compiler Pack Binding**: Packaged in `script_pack_11_courtroom_legal_thriller.json` (`episode_id: "script_42"`).
