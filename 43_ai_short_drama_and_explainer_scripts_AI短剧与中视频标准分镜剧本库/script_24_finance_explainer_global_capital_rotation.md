# Script 24 — Global Capital Rotation / 全球资本轮动与资产周期

> **Genre / 题材**: Financial & Macro-Economy Deep Explainer (`16:9` Widescreen Global Asset Allocation Explainer)  
> **Runtime / 总时长**: `150.0s` (`13` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely orbital trade arcs, multi-asset donut/gauge animations, gold-black studio plates, industrial & natural resource B-roll, and `[VO_SLOT]` macroeconomic voiceover cues.

---

## 1. Premise & Structural Arc / 专题大纲与三段论结构

- **ZH 专题简述**：为什么过去十年高歌猛进的资产，下一个十年常常跑输看似沉闷的传统板块？这支两分半钟深度长科普以“实际利率、美元周期、资本开支短缺”三大齿轮为轴心，串联全球航线弧线、四色占比环图、大宗商品火山金脉与科技全息网格，完整还原跨国资金在现金、主权债、实物资源与科技权益之间周而复始的大轮动逻辑。
- **EN Explainer Thesis**: Why do one decade's market leaders often lag neglected sectors over the next ten years? Centered on three gears—real yields, currency cycles, and multi-year capex underinvestment—this 150-second widescreen explainer visualizes how global capital rotates rhythmically across sovereign debt, hard commodities, industrial infrastructure, and frontier technology.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_104_摩天总裁蓝金商战调_SkyscraperCEOBlueGold.cube` | Intensity `0.72`, deep global-finance blue & bullion gold |
| Commodities Accent LUT (Shots 07–08) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_05_自然风光落日流金_GoldenHourSunset.cube` | Intensity `0.62`, rich hard-asset gold & mineral contrast |
| Film Polish | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` | `overlay_blend`, opacity `0.12` |
| Chapter Progress HUD | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_12_动态横向章节进度条_DynamicChapterProgressBar_16x9.webm` | `alpha_over` across Shots 02–12 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_11_财经蓝金高亮_16x9.ass` | Blue-gold macro emphasis |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json` (`112 BPM` / `Gm`)
- **Ambience & Space**:
  - Financial Control Room (`-27 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav`
  - External `[VO_SLOT]` Broadcast Polish IR: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`5%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop luminous global capital telemetry nexus | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_18_全息立方体矩阵聚能脉冲_HoloCubePulse_16x9_3s.mp4` (`screen_blend`, `0.0–3.0s`) + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_20_全球航线贸易走廊弧线网_GlobalTradeArcOverlay_16x9_4s.mp4` (`screen_blend`, `2.5–10.0s`) | `intro_hook` (`bundle_05`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_08_铜管合成号角澎湃_BrassySynthHornSwell_2s.wav` @ `1.4s` | `[VO_SLOT_01]` `00:01.0–00:09.2` (Sweeping macro storyteller): "全球金融市场有一条很少被写进教科书、却支配了近百年财富迁移的铁律：没有任何一类资产能够连续称霸两个十年。" |
| **S02** | `00:10.0–00:22.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_28_霓虹四色环形甜甜圈图_AnimatedDonutChart_16x9_5s.mp4` | Four-asset allocation donut loop (`Equities`, `Sovereign Bonds`, `Hard Assets`, `Cash`) over `vset_07` | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm` (`10.5–21.0s`, text: `全球资本轮动 · 四大资产池`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:10.8–00:21.2`: "跨国机构资金就像永不停歇的候鸟，根据回报率差值与风险溢价，在权益、债券、实物商品与现金四个蓄水池之间反复迁徙。" |
| **S03** | `00:22.0–00:34.0` (`12.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_07_金融财经大屏玻璃网格律动_FinanceGlassGrid_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Loop glass matrix framing `info_09` real-yield gauge | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_11_章节片头卡片PART01_ChapterPart01_16x9_4s.mp4` + `22_infographic_and_data_videos_数据图表与科普动效视频/info_09_50占比科技环形仪表盘_RingGauge50_16x9_4s.mp4` (`screen_blend`, right panel) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_07_商业动能推进_CorporateMomentum_110bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:22.8–00:33.2`: "驱动轮动的第一只手是‘实际利率’——名义利率减去通胀预期。当实际利率处于零甚至负值区间，未来十年的现金流折现值被成倍放大，轻资产科技成长股享受最高估值红利。" |
| **S04** | `00:34.0–00:46.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_43_纯白未来实验室全息网格_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop futuristic lab symbolizing frontier innovation equity surge | `22_infographic_and_data_videos_数据图表与科普动效视频/info_05_翡翠绿牛市突破折线图_BullBreakoutCurve_16x9_5s.mp4` (`screen_blend`, bottom-right inset) | Hold `dialogue_voice_pocket` | `[VO_SLOT_04]` `00:34.8–00:45.2`: "可当资金过度涌向软件与虚拟叙事，另一端却悄悄埋下伏笔——矿山、电网、航运与能源基础设施连续多年得不到足够资本开支。" |
| **S05** | `00:46.0–00:58.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_21_全球经纬雷达网格扫描_GlobalLatLonRadar_16x9_5s.mp4` | Global currency-flow radar loop paired with `hud_08` momentum grid | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_08_量化金融盘口动量网格_QuantOrderbookWaveGrid_16x9_4s.mp4` (`screen_blend`, `0.38`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_05]` `00:46.8–00:57.2`: "第二只手是全球主导货币的强弱周期。强势周期如同虹吸泵，把新兴市场与离岸流动性不断抽回核心货币资产；而一旦利差见顶回落，资金又会反向涌向低估值洼地。" |
| **S06** | `00:58.0–01:10.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_03_双色对比分组柱状图_GroupedBarChart_16x9_5s.mp4` | Side-by-side grouped chart contrasting `Developed Growth` vs `Emerging & Real Assets` (`loop`) | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_32_解说图表L型侧栏滑入遮罩_LShapedExplainerSidePanel_16x9_4s.mp4` (`58.0–69.0s`) | Hold `tension_build` | `[VO_SLOT_06]` `00:58.8–01:09.2`: "复盘上世纪七十年代至今的五轮十年级切换，每当核心资产估值溢价拉大到历史九十分位以上，均值回归的重力就会开始显现。" |
| **S07** | `01:10.0–01:22.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_93_炽热火山熔岩金脉火星_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Loop molten mineral veins symbolizing hard-asset & commodity supercycle | Switch briefly to `lut_05_自然风光落日流金_GoldenHourSunset.cube`; `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_22_横屏财经科普极简白金章节卡_FinanceMinimalCard_16x9_3.5s.mp4` (`70.0–73.5s`, text: `PART 02 · 资本开支周期与实物重估`) | `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_08_商业动能推进_CorporateMomentum_110bpm_mid_taiko_snare.wav` | `[VO_SLOT_07]` `01:11.2–01:21.2`: "这就是第三只手——漫长的资本开支周期。新建一座大型铜矿或电网枢纽需要七到十年，供应刚性一旦遇上新能源与算力基建的新增需求，实物资产便迎来漫长重估。" |
| **S08** | `01:22.0–01:34.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_45_黑金大理石微距柔光光斑_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Loop gold-flecked obsidian marble symbolizing precious metals & sovereign reserve hedge | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_02_极简白金双栏字幕条_EditorialWhiteGold_16x9.webm` (`82.5–93.0s`, text: `CAPEX CYCLE · 7–10 YEARS`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_08]` `01:22.8–01:33.2`: "同时，当各国财政赤字高位常态化，无主权信用违约风险的实物储备资产，也会重新回到央行与大型主权基金的资产配置底仓。" |
| **S09** | `01:34.0–01:46.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_11_90占比鎏金环形仪表盘_RingGauge90_16x9_4s.mp4` | Golden concentration gauge (`loop`) warning against single-style crowding over `vset_01` | Restore `lut_104`; `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_22_财经蓝白双层空白字幕带_FinanceTickerStrip_16x9_4s.mp4` | `tension_build` | `[VO_SLOT_09]` `01:34.8–01:45.2`: "历史上每一次大轮动开启前，市场情绪总是惊人一致——几乎所有研报都在论证旧赢家将永远上涨，而新周期的种子恰恰在无人问津的角落发芽。" |
| **S10** | `01:46.0–01:58.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_13_三环并列数据占比仪表_TripleRingGauges_16x9_5s.mp4` | Balanced three-pillar portfolio framework (`Growth Innovation`, `Real Cashflow`, `Sovereign & Hard Hedge`) | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_04_历史时间轴脉冲标尺_TimelineScrubberRuler_16x9_4s.mp4` (`screen_blend`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_01_反向镲片微光抽吸_ReverseCymbalShimmerSuckback_2s.wav` @ `116.0s` | `[VO_SLOT_10]` `01:46.8–01:57.2`: "既然无人能精准押中每一次拐点，成熟配置的核心就不是把全部筹码押在单一象限，而是用低相关性资产构建能穿越季节更替的平衡组合。" |
| **S11** | `01:58.0–02:10.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_96_深海蓝金流体丝绸微粒_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Loop radiant capital currents converging smoothly | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_11_横屏变形镜头蓝光横扫套件_AnamorphicFlareSweep_16x9_60fps.mp4` @ `118.0s` | `climax_drop` (`bundle_05` full 4 stems @ `0dB`, broad synthesis climax) | `[VO_SLOT_11]` `01:58.8–02:09.2` (Grand takeaway): "顺应实际利率、盯紧资本开支缺口、敬畏估值重力——当全球资本再次换轨，你就能从容站在新周期的起点。" |
| **S12** | `02:10.0–02:22.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_19_深夜跨海大桥霓虹车轨_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back over luminous night trade bridge | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_11_财经蓝金高亮_16x9.ass` closing maxim | `outro_resolve` (`drums` muted; poised strings settle) | `[VO_SLOT_12]` `02:10.8–02:21.0`: "财富从不消失，它只是换一种形态，流向下一个十年最稀缺的生产要素。" |
| **S13** | `02:22.0–02:30.0` (`8.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_20_横屏黑金双推荐窗高奢片尾_DualEndcardGold_16x9_4.5s.mp4` | Dual gold recommendation endcard (`+3.5s` smooth hold) | Left: `流动性周期全解析` · Right: `国债收益率曲线机制` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_13]` `02:22.8–02:28.8`: "感谢收看本期宏观深度专题，点击屏幕卡片继续探索完整系列。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Mid-Video Retention Rule**: Place chapter title cards at `22s` (`PART 01`) and `70s` (`PART 02`) with `hud_alpha_12` continuous chapter progress rail so 2.5-minute finance viewers always feel clear forward momentum.
- **Compiler Pack Binding**: Packaged in `script_pack_06_finance_explainer.json` (`episode_id: "script_24"`).
