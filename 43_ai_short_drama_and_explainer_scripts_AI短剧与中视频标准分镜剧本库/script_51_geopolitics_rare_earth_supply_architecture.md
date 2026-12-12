# Script 51 — Rare-Earth Supply Architecture / 稀土精炼与关键矿产供应链

> **Genre / 题材**: Geopolitics, Trade & Energy Mid-Video Explainer (`16:9` Widescreen Industrial Deep-Dive)  
> **Runtime / 总时长**: `134.0s` (`13` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% mineral canyon B-roll, clean chemical laboratories, treemap/heatmap/radar data visualizations, and `[VO_SLOT]` cues.

---

## 1. Premise & Structural Arc / 深度中视频大纲与三幕结构

- **ZH 梗概**：名为“稀土”，这十七种元素在地壳里其实并不罕见，甚至比铜更丰富。真正构成全球产业最高护城河的，不是露天矿坑，而是紧随其后的数百级串级溶剂萃取化学分离、重稀土提纯与钕铁硼烧结永磁体制造。十三个宽银幕硬核分镜，拆解一块风机电机磁钢背后横跨十年的化工与装备壁垒。
- **EN Logline**: Despite their name, rare-earth elements are more abundant in Earth's crust than copper. The true strategic moat is not excavation, but hundreds of cascaded solvent-extraction stages, heavy rare-earth separation chemistry, and sintered permanent-magnet fabrication. Thirteen widescreen shots map the real industrial architecture behind critical minerals.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_18_财经科普105BPM精密数据时钟_Finance105ClockGrid_60s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`.

---

## 2. Look, Color & Visual System Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_90_钛合金科幻冷钢金属影调_TitaniumSciFiSteel.cube` | Intensity `0.66`, `pre_overlays`, industrial metallurgical steel precision |
| Ore Canyon LUT (Shots 01–02 & 11) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_83_撒哈拉琥珀沙尘炙热电影调_SaharaAmberDust.cube` | Intensity `0.68`, raw mineral terrain warmth |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` | `overlay_blend`, opacity `0.16`, loop |
| Molecular HUD | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_14_分子双螺旋遥测线框网格_HelixTelemetryGrid_16x9_4s.mp4` | `screen_blend`, opacity `0.42` on S03–S04 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_31_商业财经数据高亮标尺_16x9.ass` | Precision data-ruler captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json` (`112 BPM` / `Gm`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_lead_melody.wav`
- **Ambience & Voice IR**:
  - Lab Bed (`-26 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav`
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`4%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_36_数据看板疾速钟音汇总_DataDashboardRapidChimeSummaryCue.wav` @ `129.4s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_32_红岩大峡谷晨光金色光晕_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Stratified red mineral rock strata (`lut_83`) | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_14_黑曜石聚光灯高奢升台_ObsidianSpotlightPodium_16x9_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm` (`1.5–9.0s`, `RARE EARTHS · REFINING MOAT`) | `intro_hook` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_08_铜管合成号角澎湃_BrassySynthHornSwell_2s.wav` @ `1.5s` | `[VO_SLOT_01]` `00:00.8–00:09.2` (Incisive analytical tone): "如果告诉你，稀土在地壳里的储量其实比铜还多，为什么全球高端制造却总在为它焦头烂额？" |
| **S02** | `00:10.0–00:20.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_23_火山熔岩裂纹飞舞火星_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Glowing mineral veins signifying raw ore smelting | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_10_赛博全息信息面板展开_CyberHologramUnfold_16x9.webm` (`11.0–18.5s`, `17 ELEMENTS · CO-MINGLED ORES`) | Switch -> `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_34_壁炉炭火噼啪爆裂_FireplaceEmberPopSizzle.wav` @ `11.5s` | `[VO_SLOT_02]` `00:10.6–00:19.2`: "因为这十七种化学性质几乎孪生的金属极少单独成矿，往往以极低品位混杂在同一块岩石里，还伴生着放射性元素。" |
| **S03** | `00:20.0–00:31.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_180_现代科研化学实验室空镜_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Clean separation lab glassware & benchwork | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_14_分子双螺旋遥测线框网格_HelixTelemetryGrid_16x9_4s.mp4` (`screen_blend`, `0.42`) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_39_玻璃烧瓶轻碰脆响_GlassLabFlaskClink.wav` @ `21.2s` | `[VO_SLOT_03]` `00:20.6–00:30.2`: "把矿石挖出来只完成了链条的头一公里；真正卡脖子的，是将钕、镨、镝、铽逐一拆分到四个九纯度的串级萃取工艺。" |
| **S04** | `00:31.0–00:41.5` (`10.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_12_chemistry_research_lab_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Laboratory reagent benches for cascade extraction logic | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_16_赛博霓虹碳纤维六角蜂巢_CyberCarbonHexWipe_16x9.webm` (`visual_cut_peak_sec` @ `31.0s`) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_40_化学沸液气泡爆裂_BoilingChemLiquidBubbles.wav` @ `32.4s` | `[VO_SLOT_04]` `00:31.7–00:40.8`: "一座现代化分离厂需要数百个混合澄清槽串联运转，酸碱试剂配比、环保尾水闭环与工艺诀窍必须历经数年连续调试。" |
| **S05** | `00:41.5–00:52.0` (`10.5s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_46_比例嵌套树状资本矩阵_TreemapCapitalBlocks_16x9_4s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Treemap showing global mining vs refining concentration | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_22_科学蓝图网格标注条_BlueprintGridRibbon_16x9.webm` (`42.5–50.5s`, `UPSTREAM MINE vs MIDSTREAM REFINE`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_07_商业动能推进_CorporateMomentum_110bpm_low_subkick.wav` | `[VO_SLOT_05]` `00:42.1–00:51.2`: "于是全球格局出现鲜明剪刀差：原矿分布相对多元，但中游精炼与金属还原产能却高度集中于成熟化工集群。" |
| **S06** | `00:52.0–01:02.5` (`10.5s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_48_全球供应链吞吐脉冲网_SupplyChainPulseNet_16x9_4s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Global cross-border magnet & oxide shipment flows | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_14_财经核心指标滑入卡片_FinancialMetricSlideCard_16x9.webm` (`53.0–61.0s`, `NdFeB MAGNETS · EV & WIND`) | Hold `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_73_数字遥测数据流蜂鸣簇_DigitalTelemetryBeepCluster.wav` @ `53.2s` | `[VO_SLOT_06]` `00:52.6–01:01.8`: "每一台海上风力发电机需要数百公斤稀土永磁，而每一辆高性能电驱汽车同样离不开耐高温重稀土晶界扩散工艺。" |
| **S07** | `01:02.5–01:13.0` (`10.5s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_36_六维能力雷达蛛网图_Radar6AxisExpand_16x9_4s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · 6-axis industrial barrier radar (capex, chemistry, permits, power, talent, recycling) | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_16_青光折线目标指引标注_CalloutPointerCyan_16x9_4s.webm` (`63.5–71.5s`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_19_科幻跃迁充能截断_SciFiWarpChargeCutoff_120bpm_4s.wav` (`69.0–73.0s`) | `[VO_SLOT_07]` `01:03.1–01:12.2`: "想从零重建一条独立精炼线，不仅要跨越五到八年的环评与资本周期，还要在周期低谷里扛住剧烈的现货价格洗牌。" |
| **S08** | `01:13.0–01:24.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_44_发光相关性热力矩阵图_HeatmapMatrixWave_16x9_4s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_15_elastic_pop_bounce_in.json` · Element-by-sector risk heatmap matrix | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_12_黑曜石板岩几何瓷砖瀑布_ObsidianSlateTileCascade_16x9.webm` (`visual_cut_peak_sec` @ `73.0s`) | `climax_drop` (`bundle_05` peak analytical punch) | `[VO_SLOT_08]` `01:13.7–01:23.2` (Core insight): "真正决定产业定价权的，从来不是谁脚下有矿，而是谁掌握了从氧化物、合金熔炼到烧结磁体的完整工程闭环。" |
| **S09** | `01:24.0–01:34.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_214_未来实验室白昼转赛博警戒暗夜延时_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Day-to-night lab timelapse framing magnet-free motor R&D | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_16_三要点极简清单展板_ThreePointChecklistReveal_16x9.webm` (`85.0–92.5s`, `RECYCLING · LOW-DY · RELUCTANCE`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:24.6–01:33.2`: "面对供给集中度，工程界正同步推进三条解法：退役电机磁体闭环回收、少重稀土配方，以及无稀土开关磁阻电机。" |
| **S10** | `01:34.0–01:44.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_63_暗青科技磨砂全息雷达_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Strategic materials telemetry overview | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_18_科技渐变动态折角标_TechGradientCornerTag_16x9.webm` (`95.0–102.5s`, `URBAN MINING · CIRCULAR MAGNETS`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:34.6–01:43.2`: "但在未来十年内，从数据中心液冷泵到精密工业机器人，高能量密度稀土永磁依然是难以绕开的物理标杆。" |
| **S11** | `01:44.0–01:54.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_61_星空沙漠银河拱桥苍凉_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Vast desert night (`lut_83`) bridging geology and high tech | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_31_商业财经数据高亮标尺_16x9.ass` | `outro_resolve` (`drums` muted, contemplative Gm chord) | `[VO_SLOT_11]` `01:44.6–01:53.2`: "元素周期表里那排低调的镧系金属，藏着工业文明从化石燃料迈向电气化时代的真正底层门票。" |
| **S12** | `01:54.0–02:04.0` (`10.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_01_深色玻璃新闻演播厅流光_NewsroomGlassLoop_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Clean closing studio wrap | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_02_毛玻璃金句弹入卡片_GlassmorphicQuotePop_16x9.webm` (`115.0–122.5s`) | Hold `outro_resolve` | `[VO_SLOT_12]` `01:54.6–02:03.2`: "读懂化工分离与制造规模，才算真正读懂关键矿产博弈的本质。" |
| **S13** | `02:04.0–02:14.0` (`10.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4` | Mid-video endcard dual-card hold (`loop` 10s) | `NEXT EPISODE · SOVEREIGN DEBT WAVES` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_36_数据看板疾速钟音汇总_DataDashboardRapidChimeSummaryCue.wav` @ `129.4s` | `[VO_SLOT_13]` `02:04.8–02:12.5`: "欢迎订阅关注，下一期我们拆解全球主权债务再融资浪潮与利率周期。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Four-Chart Analytical Core**: S05–S08 stack `info_46` (Treemap), `info_48` (Supply Net), `info_36` (6-Axis Radar), and `info_44` (Heatmap Matrix) for dense, zero-fluff industrial journalism.
- **Compiler Pack Binding**: Packaged in `script_pack_13_geopolitics_trade_energy.json` (`episode_id: "script_51"`).
