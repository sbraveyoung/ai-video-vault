# Script 43 — Boardroom Clause 14 / 董事会第十四条款

> **Genre / 题材**: Courtroom & Corporate Legal Thriller (`9:16` Vertical Short Drama)  
> **Runtime / 总时长**: `58.0s` (`11` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely high-rise skyline boardroom plates, chess/decanter/vault macro inserts, financial data cards, and `[VO_SLOT]` cues.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：暴雨夜的顶层董事会议室人去桌空，香槟与残局西洋棋还留在长桌两端。半小时前，一场看似稳操胜券的控股权罢免投票刚刚通过。然而章程附件第十四条藏着一条沉睡十年的“控制权变更毒丸条款”——当签字生效的瞬间，地下金库液压锁自动启动，表决权瞬间逆转。
- **EN Logline**: High above a storm-lit skyline, an executive boardroom sits empty beside a shattered crystal glass and an unfinished chess endgame. Minutes after a hostile ouster vote passes, a dormant footnote inside Charter Clause 14 triggers an automatic vault-lock poison pill—flipping control before the elevators reach lobby level.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_04_都市悬疑112BPM短剧反转阶梯_UrbanSuspense112Stair_30s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_01_都市悬疑成套配乐包_UrbanSuspenseKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_104_摩天总裁蓝金商战调_SkyscraperCEOBlueGold.cube` | Intensity `0.78`, `pre_overlays`, crisp skyscraper steel-blue & warm brass gold |
| Poison-Pill Twist LUT (Shots 08–11) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_35_高级灰黑金商务_ExecutiveGreyBlackGold.cube` | Intensity `0.72`, high-contrast corporate steel finish |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` | `overlay_blend`, opacity `0.18`, loop |
| Optical Flare | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_01_变形镜头青蓝光斑横扫_AnamorphicCyanStreak_9x16.mp4` | `screen_blend`, opacity `0.34` on S07–S08 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_30_爆款短剧情绪炸裂弹字_9x16.ass` | Sharp high-retention drama callouts |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json` (`112 BPM` / `Gm`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_lead_melody.wav`
- **Ambience & Roomtone (`-24 dB`)**:
  - S01–S06: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav`
  - S07–S11: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_29_modern_elevator_lobby_30s.wav`
- **Voice IR & Closing Sonic Logo**:
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_10_steel_bank_vault_2.10s.wav` (`6%` wet on S09)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_17_戏剧金库重门闭合余震_DramaticVaultSlamResonantResolve.wav` @ `53.6s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_85_摩天顶层总裁落地窗夜景_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Towering skyline night window slow glide | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_03_黑金机械虹膜金库解锁_GoldenVaultIris_9x16_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_11_财经深蓝鎏金行情板_FinanceNavyGoldPlate_9x16.webm` (`1.2–4.6s`, `FLOOR 68 · PROXY VOTE`) | `intro_hook` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_03_超低频滑音爬升_SubPitchGlideRiser_2s.wav` @ `2.6s` | `[VO_SLOT_01]` `00:00.7–00:04.4` (Cool boardroom authority): "六十八层董事会议室刚结束表决，他们以为三比二已经稳操胜券。" |
| **S02** | `00:05.0–00:10.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_176_高空天际线总裁董事会议室_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Vertical crop sliding down polished oak conference table | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_13_财经核心指标滑入卡片_FinancialMetricSlideCard_9x16.webm` (`5.6–9.6s`, `VOTING SHARE 51.2%`) | Switch -> `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_36_厚重木宴椅刮地_HeavyWoodenChairScrape.wav` @ `5.8s` | `[VO_SLOT_02]` `00:05.5–00:09.5`: "百分之五十一点二的表决权刚刚签字落定，创始人被正式移出执行席。" |
| **S03** | `00:10.0–00:15.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_195_木质西洋棋残局对弈特写_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Center macro drift across wooden king & knight endgame | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_17_鎏金双段信息标注锚点_CalloutPinGold_9x16_4s.webm` (`10.6–14.6s`) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_20_木质棋子脆落棋盘_WoodenChessPieceFirmTap.wav` @ `11.4s` | `[VO_SLOT_03]` `00:10.6–00:15.0`: "庆功酒还没倒满，律师却盯着会议桌角那盘没下完的残局愣住了。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_29_crystal_amber_decanter_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Warm amber crystal light refraction | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_35_极速动感黑曜石竖条扫屏_MotionBlurObsidianBars_9x16.webm` (`visual_cut_peak_sec` @ `15.5s`) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_26_醒酒器倾倒琥珀酒液_AmberLiquidPourDecanter.wav` @ `16.8s` | `[VO_SLOT_04]` `00:16.1–00:20.4`: "因为发起收购的财团，漏读了十年前公司章程附件里的一行小字。" |
| **S05** | `00:21.0–00:26.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_193_大理石碎裂红酒杯特写_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Sharp shatter cut on dark marble tabletop | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_07_卷宗物证框印章定格动效_CaseFileStampFrame_9x16.webm` (`21.6–25.6s`, `CLAUSE 14 · TRIGGERED`) | `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_23_水晶红酒杯戏剧碎裂_CrystalWineglassShatter.wav` @ `21.3s` | `[VO_SLOT_05]` `00:21.7–00:26.0`: "第十四条款写得明明白白：只要无故罢免核心研发代表，优先认股权立刻激活。" |
| **S06** | `00:26.5–00:32.0` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_05_executive_boardroom_skyline_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Subtle canted perspective across glass conference room | `22_infographic_and_data_videos_数据图表与科普动效视频/info_67_股票突破迷你折线卡片_AlphaStockSparkCard_9x16_4s.webm` (`27.2–31.2s`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_07_商业动能推进_CorporateMomentum_110bpm_low_subkick.wav` | `[VO_SLOT_06]` `00:27.0–00:31.4`: "外部买方花二十亿买下的表决权，会在三分钟内被自动稀释到不足三成。" |
| **S07** | `00:32.0–00:37.5` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_29_modern_elevator_lobby_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Vertigo pull down brushed-metal elevator corridor | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_01_变形镜头青蓝光斑横扫_AnamorphicCyanStreak_9x16.mp4` (`screen_blend`, `0.34`) | Hold `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_67_电梯抵达清脆提示与开门_ElevatorChimeAndDoorSlide.wav` @ `33.0s` | `[VO_SLOT_07]` `00:32.6–00:36.9`: "电梯还没降到一楼大堂，托管系统的自动触发邮件已经同步发往交易所。" |
| **S08** | `00:37.5–00:43.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_181_重型精钢银行金库大门空镜_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Switch to `lut_35`; hard punch on heavy vault steel bolts | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_03_拉丝钢金库机械快门_BrushedSteelVaultShutter_9x16.webm` (`visual_cut_peak_sec` @ `37.5s`) | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_11_极速悬念截断爬升_SuspenseRazorCutoffRiser_120bpm_4s.wav` -> `climax_drop` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_79_银行金库液压锁解锁_BankVaultHydraulicDisengage.wav` @ `38.0s` | `[VO_SLOT_08]` `00:38.2–00:42.5` (Commanding reversal): "与此同时，存放在托管金库里的核心专利质押权正式反锁生效。" |
| **S09** | `00:43.0–00:48.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_124_奢华商务黑金落地窗星芒_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Golden starlight glinting off executive tower glass | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`43.6–47.8s`, `POISON PILL · ACTIVE`) | Hold `climax_drop` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav` @ `43.2s` | `[VO_SLOT_09]` `00:43.6–00:47.9`: "今晚不是一场失守的董事会，而是一场请君入瓮的反收购。" |
| **S10** | `00:48.5–00:53.5` (`5.0s`) | `01_images_图片素材/scenes_AI场景底图/scene_01_霸总顶层落地窗夜景_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Slow dignified pull back from rain-lit tower window | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_30_爆款短剧情绪炸裂弹字_9x16.ass` | `outro_resolve` (`drums` muted, Gm pad linger) | `[VO_SLOT_10]` `00:49.1–00:52.8`: "明早九点半开盘，整座金融城都会看见这份公告。" |
| **S11** | `00:53.5–00:58.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_04_暗金宿命反转定格边框_GoldTwistCliffhanger_9x16_4.5s.mp4` | Locked black-gold twist bumper | `NEXT CHAPTER · MARKET OPEN 09:30` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_17_戏剧金库重门闭合余震_DramaticVaultSlamResonantResolve.wav` @ `53.6s` | `[VO_SLOT_11]` `00:54.2–00:57.2`: "第十四条款，正式启动。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Corporate Financial Pacing**: Uses `bundle_05` (`112 BPM` / `Gm`), `box_alpha_13` metric slide-in, and `info_67` spark card to marry legal drama with boardroom finance precision.
- **Compiler Pack Binding**: Packaged in `script_pack_11_courtroom_legal_thriller.json` (`episode_id: "script_43"`).
