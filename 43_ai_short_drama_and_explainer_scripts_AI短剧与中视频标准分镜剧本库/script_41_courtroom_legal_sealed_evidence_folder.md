# Script 41 — The Sealed Evidence Folder / 封存的证据卷宗

> **Genre / 题材**: Courtroom & Corporate Legal Thriller (`9:16` Vertical Short Drama)  
> **Runtime / 总时长**: `56.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% empty courthouse architecture, macro legal-prop inserts, archival caption frames, and timed `[VO_SLOT]` voiceover windows (zero faces, trademarks, or code-drawn figures).

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：并购禁令听证会开庭前两小时，空荡的法院大理石长廊物证桌边缘，多出一份未登记编号的牛皮纸卷宗。封口火漆完好，但内部补充协议的钢笔墨迹尚微润，配锁铜链上的新鲜锉痕更推翻了书记员签收记录。十个冷静递增的空镜与道具微距，在落槌前拼出幕后篡改证据链的致命漏洞。
- **EN Logline**: Two hours before an emergency merger-injunction hearing, an unlogged manila dossier sits along the empty marble courthouse corridor. Intact crimson wax hides a half-dry fountain-pen addendum and freshly scratched brass chain—exposing a midnight tampering scheme purely through architectural stillness and macro clues.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_25_四十五秒短剧悬念绝杀_ShortDramaCliffhanger_45s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_02_法庭庭审悬疑成套配乐包_CourtroomTensionKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_102_法庭红木庄重暖调_CourtroomMahoganyWarm.cube` | Intensity `0.74`, `pre_overlays`, deep courtroom mahogany shadow roll-off |
| Reversal LUT (Shots 07–10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_76_冷峻刑侦法医临床低饱和调_ColdForensicClinical.cube` | Intensity `0.70`, drains courtroom warmth when tampering surfaces |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` | `overlay_blend`, opacity `0.22`, loop |
| Halation Accent | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` | `screen_blend`, opacity `0.26` on S05 & S08 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass` | Lower-middle safe zone `Y=1470` |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` (`96 BPM` / `Dm`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_lead_melody.wav`
- **Ambience & Roomtone (`-24 dB`)**:
  - S01–S04: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_28_courthouse_marble_hallway_30s.wav`
  - S05–S10: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_03_grand_courtroom_30s.wav`
- **Voice IR & Closing Sonic Logo**:
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_09_courthouse_hall_1.80s.wav` (`7%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_11_暗黑电影铜管转钢琴落幕_DarkCinematicBraaamToPianoResolve.wav` @ `51.8s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_28_courthouse_marble_hallway_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Center `9:16` push down empty marble hall | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_09_红色警戒战术雷达锁定_RedAlertRadarLock_9x16_3s.mp4` (`screen_blend`, `0.0–2.6s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_13_黑色纪录片石板竖标_NoirDocSlateStrip_9x16.webm` (`1.0–4.6s`, `DOCKET #041 · 06:00 AM`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_49_大理石地面清脆五步_FootstepsPolishedMarble5.wav` @ `0.4s` | `[VO_SLOT_01]` `00:00.7–00:04.5` (Crisp legal thriller hook): "距离并购禁令听证会开庭只剩两小时，物证桌上却多出一份没有编号的档案。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_175_庄严空镜大法庭庭审大厅_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Center crop empty benches under amber dome light | Hard cut; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass` burns lines | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_16_真皮公文包黄铜扣合_LeatherBriefcaseBrassClasps.wav` @ `6.2s` | `[VO_SLOT_02]` `00:05.5–00:10.0`: "昨夜十点清场时，原被告双方的全部原始证据都已经入库加封。" |
| **S03** | `00:10.5–00:16.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_186_绯红火漆密信封特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro hover over glossy unbroken red wax emblem | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_07_卷宗物证框印章定格动效_CaseFileStampFrame_9x16.webm` (`11.2–15.2s`, text: `EXHIBIT X · UNLOGGED`) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav` @ `13.4s` | `[VO_SLOT_03]` `00:11.0–00:15.4`: "可这份牛皮卷宗的火漆印完好无损，正面盖的竟然是三年前已停用的旧印模。" |
| **S04** | `00:16.0–00:22.0` (`6.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_24_fountain_pen_blank_parchment_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Slow creeping zoom onto fountain pen nib & addendum | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_03_拉丝钢金库机械快门_BrushedSteelVaultShutter_9x16.webm` (`visual_cut_peak_sec` @ `16.0s`) | `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_05_钢笔尖纸面刮擦书写_FountainPenNibScratch.wav` @ `17.5s` | `[VO_SLOT_04]` `00:16.7–00:21.4`: "拆开后，补充协议落款写着三年前的日期，钢笔蓝黑墨水却在强光下微微反潮。" |
| **S05** | `00:22.0–00:28.0` (`6.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_28_antique_brass_padlock_chain_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Heartbeat punch on brass shackle tool marks | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_01_动态目标框引线标注_TargetBracketCallout_9x16.webm` (`22.6–27.2s`, callout: `FRESH FILE SCRATCH`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_01_黑色侦探脉冲_NoirDetective_90bpm_low_subkick.wav` | `[VO_SLOT_05]` `00:22.5–00:27.4`: "更反常的是，证物箱铜锁环内侧留下一道新鲜的金属划痕。" |
| **S06** | `00:28.0–00:33.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_167_冷峻暗黑审讯室悬疑空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Canted overhead tungsten shaft over empty evidence table | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_03_双气泡极简对话连弹框_UnbrandedDualChatPop_9x16.webm` (`28.6–32.6s`, anonymous log mismatch) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav` @ `29.5s` | `[VO_SLOT_06]` `00:28.5–00:32.9`: "昨晚值班记录显示无人刷卡进入档案室，可备用机械锁孔有油泥脱落。" |
| **S07** | `00:33.5–00:39.5` (`6.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_25_broken_wristwatch_midnight_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Switch to `lut_76`; smash into cracked watch crystal at `00:00` | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm` (`34.0–38.5s`, `TIME GAP · 00:00–00:14`) | `0.2s` drop silence -> `climax_drop` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_28_金属巨门轰鸣撞击_MetallicTitanBoom_3p5s.wav` @ `33.5s` | `[VO_SLOT_07]` `00:34.1–00:38.9` (Sharp realization): "证物袋夹层里掉出这枚碎表，停跳时间正好卡在监控断电的午夜零点。" |
| **S08** | `00:39.5–00:45.5` (`6.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_03_grand_courtroom_empty_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Impact shake on empty judge bench & gavel block | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_35_极速动感黑曜石竖条扫屏_MotionBlurObsidianBars_9x16.webm` (`visual_cut_peak_sec` @ `39.5s`) | Hold `climax_drop` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_06_法庭木槌双击落锤_CourtroomGavelDoubleSlam.wav` @ `40.1s` | `[VO_SLOT_08]` `00:40.2–00:44.9`: "只要法官在庭上拆开这份假卷宗，原告辛苦收集的审计证据就会瞬间失效。" |
| **S09** | `00:45.5–00:51.5` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_86_午夜暴雨霓虹无人街角_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back into rain-streaked glass outside courthouse | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_12_反转寂静真空急刹_PlotTwistVacuumCutoff_120bpm_4s.wav` @ `47.5s` | Hold `climax_drop` -> vacuum brake @ `51.4s` | `[VO_SLOT_09]` `00:46.1–00:50.9`: "但偷换卷宗的人忘了一件事——原件背面的钢印编号，早就拍进了我手机里。" |
| **S10** | `00:51.5–00:56.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_11_法庭冷峻悬念转场定版卡_CourtroomTensionCard_9x16_3.5s.mp4` | Locked courtroom tension bumper (`+1.0s` tail hold) | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_07_悬疑惊悚红黑冲击标题_9x16.ass`: `NEXT EPISODE · EXHIBIT B` | `outro_resolve` + `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_11_暗黑电影铜管转钢琴落幕_DarkCinematicBraaamToPianoResolve.wav` @ `51.8s` | `[VO_SLOT_10]` `00:52.2–00:55.1` (Measured): "九点整开庭，该换谁坐上证人席了。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Opaque Alpha Wipe Alignment**: S04 (`alpha_trans_03`) and S08 (`alpha_trans_35`) use VP9 `yuva420p` true-alpha transitions (`-c:v libvpx-vp9`) centered on `visual_cut_peak_sec` so every hard cut lands under 100% opaque coverage.
- **Compiler Pack Binding**: Packaged in `script_pack_11_courtroom_legal_thriller.json` (`episode_id: "script_41"`).
