# Script 23 — Bond Yield Curve Mechanics / 国债收益率曲线倒挂机制

> **Genre / 题材**: Financial & Macro-Economy Deep Explainer (`16:9` Widescreen Fixed-Income Explainer)  
> **Runtime / 总时长**: `132.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely institutional financial screens, animated yield curves, marble bank halls, clockwork chronometers, and `[VO_SLOT]` fixed-income narration.

---

## 1. Premise & Structural Arc / 专题大纲与三段论结构

- **ZH 专题简述**：为什么华尔街与全球宏观交易员最警惕的信号，不是股市暴跌，而是“两年期与十年期国债收益率倒挂”——而且真正的衰退冲击，往往发生在曲线从倒挂重新“解除变陡”之后？本片用最清晰的债券价格与贴现公式可视化，带观众彻底搞懂期限溢价、政策利率锚点与解除倒挂的延迟效应。
- **EN Explainer Thesis**: Why is an inverted 2s10s sovereign yield curve feared across institutional desks—and why do downturns historically strike only after the curve *un-inverts* back upward? This 132-second widescreen explainer breaks down duration math, policy-rate anchoring, and bull-steepening mechanics with crisp visual diagrams.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_104_摩天总裁蓝金商战调_SkyscraperCEOBlueGold.cube` | Intensity `0.70`, institutional slate blue & warm gold curve highlights |
| Precision Data LUT (Shots 04–05, 08) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_100_经典广播级精准平衡还原调_ClassicBroadcastBalanced.cube` | Intensity `0.50` |
| Film Polish | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` | `overlay_blend`, opacity `0.12` |
| Time-Lag Motif | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_24_精密毫秒计时器表盘扫针_PrecisionChronometerDial_16x9_4s.mp4` | Visualizes the `12–18 month` policy transmission lag |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_21_财经彭博数据条_16x9.ass` | Institutional ticker-style clean captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json` (`112 BPM` / `Gm`)
- **Ambience & Voice Space**:
  - Boardroom Quiet Bed (`-27 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav`
  - External `[VO_SLOT]` Booth IR: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`5%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.0` (`9.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_07_金融财经大屏玻璃网格律动_FinanceGlassGrid_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop illuminated financial matrix | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_20_财经K线飙升能量爆发_CandlestickSurge_16x9_3s.mp4` (`screen_blend`, `0.0–3.0s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm` (`2.2–8.5s`, text: `2Y vs 10Y · 收益率曲线倒挂机制`) | `intro_hook` (`bundle_05`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_01_反向镲片微光抽吸_ReverseCymbalShimmerSuckback_2s.wav` @ `1.5s` | `[VO_SLOT_01]` `00:00.9–00:08.4` (Sharp institutional analyst): "在所有宏观指标里，有一个看似枯燥的折线图却在过去半个世纪里反复准确亮起红灯——国债收益率曲线倒挂。" |
| **S02** | `00:09.0–00:20.0` (`11.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_19_vintage_marble_bank_hall_brass_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Slow diagonal glide across timeless sovereign bank hall | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_11_章节片头卡片PART01_ChapterPart01_16x9_4s.mp4` (`screen_blend`, `9.0–12.5s`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:09.8–00:19.2`: "正常情况下，你把钱借给国家十年，承担的通胀与不确定性远大于借两年，因此十年期利率理应高于两年期——这就是向上倾斜的期限溢价。" |
| **S03** | `00:20.0–00:31.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_01_霓虹青蓝递增柱状图_RisingBarChart_16x9_5s.mp4` | Normal upward-sloping term-structure bars (`loop`) over `vset_01` | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_20_浮空磨砂数据卡片框_GlassmorphicDataCardBox_16x9.webm` (`alpha_over`, top-left legend) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_07_商业动能推进_CorporateMomentum_110bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:20.8–00:30.2`: "就像银行存款，定期五年的利息通常高于三个月。只要曲线向右上方平稳延伸，就说明市场相信未来经济还会温和增长。" |
| **S04** | `00:31.0–00:42.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_23_红蓝VS双条实力对比槽_DualBarVS_16x9_4s.mp4` | Contrast bar showing `2Y Short Rate` surging above `10Y Long Rate` (`loop`) | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_02_极简白金双栏字幕条_EditorialWhiteGold_16x9.webm` (`31.5–41.0s`, text: `短端锚定央行 · 长端定价未来`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_04]` `00:31.8–00:41.2`: "可一旦进入高通胀加息周期，两年期收益率紧盯央行政策利率急速飙升；与此同时，长端资金却预见到高利率终将压垮增长，反而抢买十年期国债锁定收益。" |
| **S05** | `00:42.0–00:53.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_05_翡翠绿牛市突破折线图_BullBreakoutCurve_16x9_5s.mp4` | Animated line cross-over visualization over dark financial screen | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_32_解说图表L型侧栏滑入遮罩_LShapedExplainerSidePanel_16x9_4s.mp4` (`42.0–52.0s`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_05]` `00:42.8–00:52.2`: "债券价格与收益率天生呈反向跷跷板：长债被疯狂抢购，十年期收益率被生生压低到两年期下方——曲线正式发生倒挂。" |
| **S06** | `00:53.0–01:04.0` (`11.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_18_bank_vault_steel_door_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Steel vault representing bank net-interest-margin squeeze | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_11_横屏变形镜头蓝光横扫套件_AnamorphicFlareSweep_16x9_60fps.mp4` @ `53.0s` + `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_16_青光折线目标指引标注_CalloutPointerCyan_16x9_4s.mp4` (`screen_blend`) | Hold `tension_build` | `[VO_SLOT_06]` `00:53.8–01:03.2`: "倒挂不仅是一个预测信号，它本身就是破坏机制：商业银行原本靠‘借短放长’赚取息差，一旦短端融资成本高于长期贷款回报，放贷意愿就会迅速冻结。" |
| **S07** | `01:04.0–01:16.0` (`12.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_09_暗夜蓝紫LED矩阵演播墙_LEDMatrixBlueViolet_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Loop dark LED matrix hosting chronometer time-lag overlay | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_24_精密毫秒计时器表盘扫针_PrecisionChronometerDial_16x9_4s.mp4` (`screen_blend`, `0.50`) + `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_22_横屏财经科普极简白金章节卡_FinanceMinimalCard_16x9_3.5s.mp4` (`64.0–67.5s`) | `dialogue_voice_pocket` (crucial counter-intuitive reveal) | `[VO_SLOT_07]` `01:05.2–01:15.2`: "这里藏着最容易误导大众的认知盲区：很多人看见曲线持续倒挂一年却相安无事，便宣称‘这次不一样’，却忘了货币政策的滞后期通常长达十二至十八个月。" |
| **S08** | `01:16.0–01:28.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_07_青金K线波动趋势动画_CandlestickPulse_16x9_5s.mp4` | Dynamic market volatility loop illustrating bull-steepening reversal | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_04_历史时间轴脉冲标尺_TimelineScrubberRuler_16x9_4s.mp4` (`screen_blend`) + `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_21_突发快讯红金空白横幅条_BreakingNewsStrip_16x9_4s.mp4` (`screen_blend`, `82.0–86.0s`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav` (`84.0–88.0s`) | `[VO_SLOT_08]` `01:16.8–01:27.2`: "真正拉响警报的，其实是曲线重新回正的‘牛陡解除倒挂’——因为那意味着就业或信贷已经出现裂痕，市场正在倒逼央行紧急大幅降息。" |
| **S09** | `01:28.0–01:40.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_45_黑金大理石微距柔光光斑_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Calm prestigious gold-marble macro anchoring risk-management thesis | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm` (`88.5–99.0s`, text: `区分两种回正 · 牛陡 vs 熊陡`) | `climax_drop` (`bundle_05` full 4 stems @ `0dB`) | `[VO_SLOT_09]` `01:28.8–01:39.2` (Core analytical insight): "所以看懂收益率曲线，关键是区分两种解除方式：由长端上行推动的‘熊陡’往往对应通胀与发债供给，而由短端急跌引发的‘牛陡’，才是周期切换的发令枪。" |
| **S10** | `01:40.0–01:52.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_13_三环并列数据占比仪表_TripleRingGauges_16x9_5s.mp4` | Triple-ring portfolio balance summary (`Cash`, `Duration`, `Quality Equity`) | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_22_财经蓝白双层空白字幕带_FinanceTickerStrip_16x9_4s.mp4` | Hold `climax_drop` -> smooth ease to `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:40.8–01:51.2`: "它从不是水晶球，而是一张给全市场信用成本体检的心电图——读懂它的呼吸节奏，才能在利率拐点前合理配置久期与现金。" |
| **S11** | `01:52.0–02:04.0` (`12.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_05_executive_boardroom_skyline_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back across skyline financial district | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_21_财经彭博数据条_16x9.ass` final summary headline | `outro_resolve` (`drums` muted; poised strings decay) | `[VO_SLOT_11]` `01:52.8–02:03.2`: "债市永远比新闻标题更早说话。下一期，我们将把利率坐标放到全球地图上，看懂跨国资本轮动的底层规律。" |
| **S12** | `02:04.0–02:12.0` (`8.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4` | Dual recommended slots (`+3.0s` smooth tail) | Left: `全球资本轮动与资产周期` · Right: `全球供应链咽喉` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_12]` `02:04.8–02:10.8`: "欢迎点赞订阅，打开右侧继续观看宏观深度系列。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Visual Rhythm**: Keep every data shot (`S03–S05`, `S08`, `S10`) paired with a contrasting architectural breath shot (`S02`, `S06`, `S09`, `S11`) so a `132s` fixed-income tutorial feels like a high-budget financial documentary rather than a static slide deck.
- **Compiler Pack Binding**: Packaged in `script_pack_06_finance_explainer.json` (`episode_id: "script_23"`).
