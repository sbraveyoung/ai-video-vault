# Script 21 — Liquidity Cycles Visualized / 宏观流动性周期全解析

> **Genre / 题材**: Financial & Macro-Economy Deep Explainer (`16:9` Widescreen Mid-Video)  
> **Runtime / 总时长**: `128.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely newsroom virtual sets, animated data charts, quantitative orderbook overlays, vault architecture, and `[VO_SLOT]` macroeconomic commentary windows.

---

## 1. Premise & Structural Arc / 专题大纲与三段论结构

- **ZH 专题简述**：为什么资产价格总在基本面尚未见底时提前反弹？这支两分钟横屏深度科普以“央行资产负债表—商业银行信贷乘数—风险资产估值水位”三层传导管道为骨架，通过 L 型侧栏图表、递增柱状图、K 线脉冲与全息数据中枢，把抽象的宏观流动性潮汐拆解为观众一眼看懂的水位模型。
- **EN Explainer Thesis**: Why do asset prices rebound months before economic headlines improve? This 128-second widescreen explainer visualizes the three-stage liquidity conduit—central-bank reserve expansion, commercial credit transmission, and risk-asset multiple repricing—using precision animated charts, broadcast plates, and dynamic stem ducking.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json` + `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_11_横屏120BPM宽银幕电影节奏_Cinema120Widescreen_30s_16x9.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_104_摩天总裁蓝金商战调_SkyscraperCEOBlueGold.cube` | Intensity `0.68`, authoritative navy-gold broadcast palette |
| Chart Neutral LUT (Shots 04, 06, 09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_100_经典广播级精准平衡还原调_ClassicBroadcastBalanced.cube` | Intensity `0.55`, keeps emerald/gold chart legends crisp |
| Subtle Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` | `overlay_blend`, opacity `0.12` |
| Persistent Progress Bar | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_12_动态横向章节进度条_DynamicChapterProgressBar_16x9.webm` | `alpha_over`, top/bottom edge across Shots 02–11 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_11_财经蓝金高亮_16x9.ass` | Clean navy-gold financial captions (`Y=960`) |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json` (`112 BPM` / `Gm` / `30.0s` loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_lead_melody.wav`
- **Ambience & Voice Roomtone**:
  - Broadcast Desk Air (`-27 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav`
  - External `[VO_SLOT]` Studio Polish IR: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`5%` subtle warmth).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:08.0` (`8.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_07_金融财经大屏玻璃网格律动_FinanceGlassGrid_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop `8s` glide into illuminated glass trading grid | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_20_财经K线飙升能量爆发_CandlestickSurge_16x9_3s.mp4` (`screen_blend`, `0.0–3.0s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm` (`2.5–7.5s`, text: `宏观专题 · 流动性潮汐周期`) | `intro_hook` (`bundle_05`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_08_铜管合成号角澎湃_BrassySynthHornSwell_2s.wav` @ `1.2s` | `[VO_SLOT_01]` `00:01.0–00:07.4` (Authoritative macro anchor): "为什么经济数据还在探底，市场却常常提前半年拐头向上？答案藏在一个决定所有资产定价的底层变量里——宏观流动性周期。" |
| **S02** | `00:08.0–00:19.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_96_深海蓝金流体丝绸微粒_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Loop fluid blue-gold tide metaphor representing capital water-level | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_11_章节片头卡片PART01_ChapterPart01_16x9_4s.mp4` (`screen_blend`, `8.0–11.5s`) + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_20_浮空磨砂数据卡片框_GlassmorphicDataCardBox_16x9.webm` (`12.0–18.5s`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted, `_harmony_pad -4dB`) | `[VO_SLOT_02]` `00:09.0–00:18.2`: "如果把全球股市、债市与大宗商品想象成停在港湾里的船队，企业盈利只是船体重量，而流动性，才是托起整片海面的潮汐水位。" |
| **S03** | `00:19.0–00:30.0` (`11.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_15_vintage_marble_bank_hall_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop marble central-bank architecture symbolizing reserve issuance | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_32_解说图表L型侧栏滑入遮罩_LShapedExplainerSidePanel_16x9_4s.mp4` (`19.5–29.5s`) hosting `info_01` metric summary | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_07_商业动能推进_CorporateMomentum_110bpm_low_subkick.wav` @ `-16 dB` | `[VO_SLOT_03]` `00:19.8–00:29.2`: "第一层闸门是基础货币：央行通过公开市场操作、降准与资产购买，向银行体系注入超额准备金，决定了水库上游的蓄水量。" |
| **S04** | `00:30.0–00:41.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_01_霓虹青蓝递增柱状图_RisingBarChart_16x9_5s.mp4` | Static crisp data plate (`loop`, `2x` slow ramp to `11s`) over `vset_01` dark glass backdrop | Apply `lut_100`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_02_极简白金双栏字幕条_EditorialWhiteGold_16x9.webm` (`30.5–39.5s`, text: `STAGE 1 · M0 基础货币扩张`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_04]` `00:30.8–00:40.2`: "但仅仅印钱并不会立刻推高实体通胀。观察这组阶梯柱状图：只有当商业银行愿意放贷、信用乘数重新抬升，资金才会流出金融空转池。" |
| **S05** | `00:41.0–00:52.0` (`11.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_18_bank_vault_steel_door_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Slow dolly pressure toward sealed vault representing credit-freeze bottleneck | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_11_横屏变形镜头蓝光横扫套件_AnamorphicFlareSweep_16x9_60fps.mp4` @ `41.0s` + `22_infographic_and_data_videos_数据图表与科普动效视频/info_09_50占比科技环形仪表盘_RingGauge50_16x9_4s.mp4` (`screen_blend`, right third) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_05]` `00:41.8–00:51.2`: "这就是历史上多次出现‘宽货币却紧信用’的原因——当企业和家庭都在修复资产负债表，银行金库再满，信贷意愿也只停在半程。" |
| **S06** | `00:52.0–01:03.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_05_翡翠绿牛市突破折线图_BullBreakoutCurve_16x9_5s.mp4` | Clean chart lock (`loop` hold on breakout peak) over `vset_07` glass grid | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_08_量化金融盘口动量网格_QuantOrderbookWaveGrid_16x9_4s.mp4` (`screen_blend`, `0.35`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_01_反向镲片微光抽吸_ReverseCymbalShimmerSuckback_2s.wav` @ `61.0s` | `[VO_SLOT_06]` `00:52.8–01:02.2`: "转折点往往出现在流动性二阶导数翻正的那一刻：哪怕绝对增速仍在低位，只要边际收缩停止，对利率最敏感的长久期资产便率先突破。" |
| **S07** | `01:03.0–01:14.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop orbital sweep across multi-asset liquidity hub | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_22_横屏财经科普极简白金章节卡_FinanceMinimalCard_16x9_3.5s.mp4` (`63.0–66.5s`, text: `PART 02 · 四象限传导顺序`) | `dialogue_voice_pocket` (fresh analytical chapter reset) | `[VO_SLOT_07]` `01:04.2–01:13.2`: "历史复盘显示，每一轮典型周期平均历时五十四至六十五个月，资金沿着四个清晰象限依次接力。" |
| **S08** | `01:14.0–01:26.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_13_三环并列数据占比仪表_TripleRingGauges_16x9_5s.mp4` | Clean `16:9` dashboard plate (`loop`) flanked by `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_22_财经蓝白双层空白字幕带_FinanceTickerStrip_16x9_4s.mp4` | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm` (`74.5–85.0s`, text: `复苏 -> 过热 -> 滞胀 -> 衰退`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_09_商业动能推进_CorporateMomentum_110bpm_high_tick_hat.wav` | `[VO_SLOT_08]` `01:14.8–01:25.2`: "衰退尾声主权债率先走强；流动性触底回升后成长股领涨；信用全面扩张阶段商品与周期接棒；而当通胀倒逼央行收水，现金便重新成为稀缺筹码。" |
| **S09** | `01:26.0–01:37.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_07_青金K线波动趋势动画_CandlestickPulse_16x9_5s.mp4` | Crisp candlestick telemetry loop over `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_01_深色玻璃新闻演播厅流光_NewsroomGlassLoop_16x9_6s.mp4` | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_04_历史时间轴脉冲标尺_TimelineScrubberRuler_16x9_4s.mp4` (`screen_blend`, bottom scrubber) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav` (`93.0–97.0s`) | `[VO_SLOT_09]` `01:26.8–01:36.2`: "普通投资者最容易犯的错误，是用滞后六个月的财报情绪，去对抗已经转向的利率和流动性曲线。" |
| **S10** | `01:37.0–01:49.0` (`12.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_05_executive_boardroom_skyline_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Commanding skyline reveal above financial district | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_13_章节片头卡片PART03_ChapterPart03_16x9_4s.mp4` + `22_infographic_and_data_videos_数据图表与科普动效视频/info_23_红蓝VS双条实力对比槽_DualBarVS_16x9_4s.mp4` (`screen_blend`) | `climax_drop` (`bundle_05` full 4 stems @ `0dB`, energetic macro synthesis) | `[VO_SLOT_10]` `01:37.8–01:48.2` (Synthesis climax): "因此跟踪三大领先指标——全球央行净流动性、商业银行信贷脉冲与美元融资利差，比猜测单日涨跌更能看清潮水的方向。" |
| **S11** | `01:49.0–02:01.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_19_深夜跨海大桥霓虹车轨_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Loop illuminated bridge traffic flowing like capital arteries | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_11_财经蓝金高亮_16x9.ass` closing takeaway quote | `outro_resolve` (`drums` muted; crisp reflective harmonic pulse) | `[VO_SLOT_11]` `01:49.8–02:00.2`: "看懂潮汐的人，不会在退潮时盲目加杠杆，也不会在涨潮前夜把船锚死在岸边。" |
| **S12** | `02:01.0–02:08.0` (`7.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4` | Dual recommended-video slots (`+2.0s` smooth tail hold) | Left slot: `国债收益率曲线拆解` · Right slot: `全球资本轮动` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_12]` `02:01.8–02:06.8`: "下期我们继续拆解国债收益率曲线倒挂背后的数学逻辑，欢迎订阅收藏。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Voice Pocket Discipline**: Keep `bundle_05` strictly in `dialogue_voice_pocket` (`_lead_melody` muted) during dense data explanations (S02–S04, S07–S08) so numerical terms remain crystal clear at `-14 LUFS` master output.
- **Compiler Pack Binding**: Packaged in `script_pack_06_finance_explainer.json` (`episode_id: "script_21"`).
