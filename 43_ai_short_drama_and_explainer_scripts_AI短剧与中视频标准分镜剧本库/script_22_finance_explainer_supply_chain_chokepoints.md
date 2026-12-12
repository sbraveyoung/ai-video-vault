# Script 22 — Supply-Chain Chokepoints / 全球供应链咽喉节点拆解

> **Genre / 题材**: Financial & Macro-Economy Deep Explainer (`16:9` Widescreen Geoeconomic Explainer)  
> **Runtime / 总时长**: `140.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely global trade-arc HUD overlays, lat/lon radar meshes, coastal sea cliffs, highway arteries, grouped comparison charts, and `[VO_SLOT]` analytical narration.

---

## 1. Premise & Structural Arc / 专题大纲与三段论结构

- **ZH 专题简述**：全球超过八成的商品贸易依靠海运完成，而整张万亿美元级贸易网络，却集中在少数几条宽度不足数十公里的海峡运河与高端芯片单点产能上。本片以“地理咽喉—制造单点—库存牛鞭效应”三层结构，结合全球航线弧线网、雷达经纬图与分组柱状图，直观展示一次局部延误如何引发跨洲价格连锁反应。
- **EN Explainer Thesis**: Over eighty percent of world merchandise volume moves by sea, funneling through a handful of narrow maritime straits and single-node precision hubs. Combining trade-corridor arc HUDs, lat/lon radars, and multi-bar comparison charts, this 140-second explainer dissects how localized bottlenecks cascade into global inflation waves.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_104_摩天总裁蓝金商战调_SkyscraperCEOBlueGold.cube` | Intensity `0.70`, oceanic steel-blue & maritime amber accents |
| Maritime Realism LUT (Shots 03 & 07) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_08_纪录片清澈蓝天高透_CrispNatureDaylight.cube` | Intensity `0.62` |
| Subtle Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` | `overlay_blend`, opacity `0.12` |
| Persistent Map Progress | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_16_顶部航向罗盘标尺条_CompassHeadingTapeHud_16x9.webm` | `alpha_over` on geographic corridor shots |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_04_视频号极简知识黑底白字卡片_16x9.ass` | Crisp white-on-obsidian knowledge explainer cards |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json` (`112 BPM` / `Gm`)
- **Ambience & Voice Space**:
  - Newsroom Control Air (`-27 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav`
  - External `[VO_SLOT]` Studio Booth IR: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`5%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_21_全球经纬雷达网格扫描_GlobalLatLonRadar_16x9_5s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop global lat/lon radar sweep | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_16_突发快讯几何光带横扫_FlashRibbonWipe_16x9_3s.mp4` (`0.0–2.8s`) + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_20_全球航线贸易走廊弧线网_GlobalTradeArcOverlay_16x9_4s.mp4` (`screen_blend`, `2.5–10.0s`) | `intro_hook` (`bundle_05`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_03_超低频滑音爬升_SubPitchGlideRiser_2s.wav` @ `1.5s` | `[VO_SLOT_01]` `00:01.0–00:09.2` (Crisp geo-economic narrator): "当一条宽度不到三百米的运河停摆六天，为什么一万公里外的工厂会同时缺料停产？因为全球供应链从不是均匀铺开的网，而是一连串高度脆弱的咽喉节点。" |
| **S02** | `00:10.0–00:22.0` (`12.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_01_深色玻璃新闻演播厅流光_NewsroomGlassLoop_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Loop dark-glass analytics backdrop framing data cards | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm` (`10.5–20.5s`, text: `GLOBAL MARITIME SHARE · 80%+`) + `22_infographic_and_data_videos_数据图表与科普动效视频/info_11_90占比鎏金环形仪表盘_RingGauge90_16x9_4s.mp4` (`screen_blend`, right panel) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:10.8–00:21.2`: "过去三十年，跨国制造为了追求极致低库存，把零配件外包拆解到几十个国家和地区，准时制生产几乎把缓冲垫压缩到了零。" |
| **S03** | `00:22.0–00:34.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_73_雷暴乌云闪电怒海狂涛_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_17_ship_deck_ocean_sway.json` · Loop stormy maritime sea lane under dark clouds | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_04_脉冲GPS地图路径标点_PulsingGpsRoutePin_16x9.webm` (`alpha_over`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_07_商业动能推进_CorporateMomentum_110bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:22.8–00:33.2`: "第一类咽喉是物理海峡与运河：全球三分之一的集装箱船与近半数海运能源，必须经过少数几个狭窄航道，一旦绕行好望角，单程就会立刻多出十至十四天。" |
| **S04** | `00:34.0–00:46.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_03_双色对比分组柱状图_GroupedBarChart_16x9_5s.mp4` | Clean grouped bar plate (`loop`) contrasting normal transit days vs rerouted transit days & freight rates | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_32_解说图表L型侧栏滑入遮罩_LShapedExplainerSidePanel_16x9_4s.mp4` (`34.0–45.0s`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_04]` `00:34.8–00:45.2`: "航期拉长不只是运费翻倍那么简单——它在瞬间锁死了全球百分之十以上的有效运力，让回程空箱在错误的大陆堆积如山。" |
| **S05** | `00:46.0–00:58.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_63_暗青科技磨砂全息雷达_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop holographic logistics radar | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_22_横屏财经科普极简白金章节卡_FinanceMinimalCard_16x9_3.5s.mp4` (`46.0–49.5s`, text: `PART 02 · 单点技术与矿产瓶颈`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_05]` `00:47.2–00:57.2`: "比航道更隐蔽的，是第二类咽喉——上游特种材料、精密光刻光学器件与关键化工前驱体的高度单点集中。" |
| **S06** | `00:58.0–01:10.0` (`12.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_12_chemistry_research_lab_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Cleanroom laboratory symbolizing hyper-specialized industrial inputs | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_02_动态目标框引线标注_TargetBracketCallout_16x9.webm` (`alpha_over`) + `22_infographic_and_data_videos_数据图表与科普动效视频/info_28_霓虹四色环形甜甜圈图_AnimatedDonutChart_16x9_5s.mp4` (`screen_blend`, left third) | Hold `tension_build` | `[VO_SLOT_06]` `00:58.8–01:09.2`: "一台售价数万美元的整车或服务器，往往会因为一颗成本不到两美元的电源管理芯片或特种树脂断供，而被迫整线停摆。" |
| **S07** | `01:10.0–01:22.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_19_深夜跨海大桥霓虹车轨_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop illuminated highway freight corridor | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_11_横屏变形镜头蓝光横扫套件_AnamorphicFlareSweep_16x9_60fps.mp4` @ `70.0s` + `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_22_财经蓝白双层空白字幕带_FinanceTickerStrip_16x9_4s.mp4` | `dialogue_voice_pocket` | `[VO_SLOT_07]` `01:10.8–01:21.2`: "接着，第三重放大器开始发威——供应链管理中最著名的‘牛鞭效应’。终端需求只波动百分之五，传到上游原材料端往往被放大成百分之五十的订单海啸。" |
| **S08** | `01:22.0–01:34.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_07_青金K线波动趋势动画_CandlestickPulse_16x9_5s.mp4` | High-volatility commodity price wave loop over `vset_07` | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_08_量化金融盘口动量网格_QuantOrderbookWaveGrid_16x9_4s.mp4` (`screen_blend`, `0.38`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_08_商业动能推进_CorporateMomentum_110bpm_mid_taiko_snare.wav` | `[VO_SLOT_08]` `01:22.8–01:33.2`: "为了防止缺货，每一级经销商都会重复超额下单；一旦航道恢复、新产能落地，过度囤积的库存又会在六个月后反过来砸穿出厂价。" |
| **S09** | `01:34.0–01:46.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_23_红蓝VS双条实力对比槽_DualBarVS_16x9_4s.mp4` | Clean VS bar plate comparing `Just-in-Time` efficiency vs `Just-in-Case` resilience | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_02_极简白金双栏字幕条_EditorialWhiteGold_16x9.webm` (`94.5–105.0s`, text: `效率优先 vs 韧性冗余`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_08_铜管合成号角澎湃_BrassySynthHornSwell_2s.wav` @ `104.0s` | `[VO_SLOT_09]` `01:34.8–01:45.2`: "于是过去五年，全球产业格局正从追求最低成本的‘准时制’，集体转向多区域备份、近岸重构的‘韧性冗余模式’。" |
| **S10** | `01:46.0–01:59.0` (`13.0s`) | `08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Loop illuminated supply-chain neural hub | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_20_全球航线贸易走廊弧线网_GlobalTradeArcOverlay_16x9_4s.mp4` (`screen_blend`, `0.50`) | `climax_drop` (`bundle_05` full 4 stems @ `0dB`, broad strategic conclusion) | `[VO_SLOT_10]` `01:46.8–01:58.2` (Strategic synthesis): "冗余意味着更高的资本开支和结构性成本中枢，但也催生了港口自动化、替代材料与区域物流基建的新一轮长期红利。" |
| **S11** | `01:59.0–02:12.0` (`13.0s`) | `08_broll_videos_动态自然空镜视频/broll_24_云端群山日出流金光束_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Loop sweeping horizon symbolizing reconstructed global corridors | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_04_视频号极简知识黑底白字卡片_16x9.ass` closing summary card | `outro_resolve` (`drums` muted; poised broadcast chord tail) | `[VO_SLOT_11]` `01:59.8–02:11.0`: "看懂每一条航线与核心零部件的替代弹性，就能在下次外部冲击来临时，提前区分谁是受损者，谁握着定价权。" |
| **S12** | `02:12.0–02:20.0` (`8.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4` | Dual endcard hold (`+3.0s` smooth pause) | Left: `流动性周期全解析` · Right: `全球资本轮动` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_12]` `02:12.8–02:18.8`: "感谢收看，点击左侧继续观看宏观流动性周期深度拆解。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Looping B-Roll**: Every `6s` loopable B-roll (`broll_19`, `broll_63`, `broll_73`, `broll_89`, `vset_01`) supports seamless `loop: true` inside `ai_timeline_renderer.py` to fill `10–13s` mid-video narration segments cleanly.
- **Compiler Pack Binding**: Packaged in `script_pack_06_finance_explainer.json` (`episode_id: "script_22"`).
