# Script 49 — Maritime Chokepoints & Global Freight / 海运咽喉与全球航运命脉

> **Genre / 题材**: Geopolitics, Trade & Energy Mid-Video Explainer (`16:9` Widescreen Documentary Analysis)  
> **Runtime / 总时长**: `126.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% dark-glass newsroom sets, orbital globe scans, supply-chain infographics, maritime B-roll, and `[VO_SLOT]` explainer tracks.

---

## 1. Premise & Structural Arc / 深度中视频大纲与三幕结构

- **ZH 梗概**：全球超过八成实体贸易依靠远洋航运完成，而整套体系却被屈指可数的几道狭长海峡与人工运河牢牢锁住咽喉。一旦某处通行受阻，集装箱绕行将使单程多出十二天航期、吞噬近一成全球有效运力，并迅速传导至保费、现货油价与终端制造库存。十二个节奏严谨的宽银幕分镜，拆解海运咽喉如何决定现代经济的隐形通胀神经。
- **EN Logline**: Over eighty percent of physical world trade moves by ocean freight—yet the entire network funnels through a handful of narrow straits and artificial canals. Twelve widescreen explainer shots unpack how a single rerouting shock absorbs global container capacity, spikes marine war-risk premiums, and ripples into manufacturing inventories worldwide.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_18_财经科普105BPM精密数据时钟_Finance105ClockGrid_60s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`.

---

## 2. Look, Color & Visual System Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_100_经典广播级精准平衡还原调_ClassicBroadcastBalanced.cube` | Intensity `0.62`, `pre_overlays`, authoritative newsroom clarity |
| Maritime Storm LUT (Shots 04 & 09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_81_北欧峡湾冷灰石板电影调_NordicFjordSlate.cube` | Intensity `0.70`, oceanic slate gravity |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` | `overlay_blend`, opacity `0.15`, loop |
| Chapter Progress HUD | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_12_动态横向章节进度条_DynamicChapterProgressBar_16x9.webm` | `alpha_over`, persistent top-edge explainer progress |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_11_财经蓝金高亮_16x9.ass` | Clean navy-gold analytical captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json` (`112 BPM` / `Gm`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_lead_melody.wav`
- **Ambience & Voice IR**:
  - Newsroom Bed (`-27 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav`
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`5%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_40_权威新闻室低鼓与钟声标识_AuthorityNewsroomLowTomBellSignature.wav` @ `121.2s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_106_太空地球全息线框扫描_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Orbital wireframe globe highlighting maritime corridors | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_16_突发快讯几何光带横扫_FlashRibbonWipe_16x9_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm` (`1.5–9.0s`, `MARITIME CHOKEPOINTS · 80% OF TRADE`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_72_雷达声呐单次脉冲滴声_RadarSonarSinglePing.wav` @ `1.2s` | `[VO_SLOT_01]` `00:00.8–00:09.2` (Measured geopolitical anchor): "全球超过百分之八十的商品贸易都在海面上流转，但把四大洲拧成一张网的，其实是不到六道窄得惊人的海运咽喉。" |
| **S02** | `00:10.0–00:20.0` (`10.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_01_深色玻璃新闻演播厅流光_NewsroomGlassLoop_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Dark-glass broadcast briefing room | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_20_全球航线贸易走廊弧线网_GlobalTradeArcOverlay_16x9_4s.mp4` (`screen_blend`, `0.55`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:10.7–00:19.2`: "从连接亚欧的人工运河、承运全球近三成原油的海峡，到吃水受降雨制约的跨洋船闸，每一处都是现代物流的刚性单点。" |
| **S03** | `00:20.0–00:31.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_21_全球经纬雷达网格扫描_GlobalLatLonRadar_16x9_5s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Lat-lon radar sweep across shipping choke coordinates | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_04_脉冲GPS地图路径标点_PulsingGpsRoutePin_16x9.webm` (`21.0–29.5s`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_07_商业动能推进_CorporateMomentum_110bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:20.6–00:30.2`: "在风平浪静的年份，这些水道让远洋运输成本压低到每件商品不足几美分，撑起了全球零库存即时制造体系。" |
| **S04** | `00:31.0–00:42.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_73_雷暴乌云闪电怒海狂涛_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_17_ship_deck_ocean_sway.json` · Switch to `lut_81`; storm surge representing route disruption | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_32_新闻快讯红白极速斜切条_BreakingNewsSlashBars_16x9.webm` (`visual_cut_peak_sec` @ `31.0s`) | `tension_build` (`drums 0dB`, `bass 0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_03_超低频滑音爬升_SubPitchGlideRiser_2s.wav` @ `39.0s` | `[VO_SLOT_04]` `00:31.7–00:41.2`: "可一旦地缘冲突、极端干旱或搁浅事故封锁任何一道咽喉，整条航运链就会在七十二小时内出现雪崩式连锁反应。" |
| **S05** | `00:42.0–00:53.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_48_全球供应链吞吐脉冲网_SupplyChainPulseNet_16x9_4s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Pulsing supply-chain throughput graph showing reroute drag | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_14_财经核心指标滑入卡片_FinancialMetricSlideCard_16x9.webm` (`43.0–51.5s`, `+12 DAYS · -9% EFFECTIVE FLEET`) | Hold `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_73_数字遥测数据流蜂鸣簇_DigitalTelemetryBeepCluster.wav` @ `43.2s` | `[VO_SLOT_05]` `00:42.6–00:52.2`: "商船被迫绕行大陆南端，单程拉长十二天以上——这相当于凭空抽走了全球近十分之一的有效集装箱运力。" |
| **S06** | `00:53.0–01:04.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_19_深夜跨海大桥霓虹车轨_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Night port-bridge highway traffic mirroring port backlog | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_06_突发新闻绯红强调条_BreakingCrimsonRibbon_16x9.webm` (`54.0–62.5s`, `WAR-RISK INSURANCE ×4.5`) | Hold `tension_build` | `[VO_SLOT_06]` `00:53.6–01:03.2`: "更隐蔽的成本飙升来自伦敦与新加坡航运保单：战争险附加费会在两周内翻上数倍，直接推高每箱现货运价。" |
| **S07** | `01:04.0–01:15.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_34_多流向桑基现金流图_SankeyCashFlow_16x9_4s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Sankey cost pass-through from bunker fuel to retail shelf | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_22_财经蓝白双层空白字幕带_FinanceTickerStrip_16x9_4s.mp4` (`screen_blend`, `0.55`) | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_11_极速悬念截断爬升_SuspenseRazorCutoffRiser_120bpm_4s.wav` (`71.0–75.0s`) | `[VO_SLOT_07]` `01:04.6–01:14.2`: "从燃油消耗、滞港集装箱积压到上游化肥与液化天然气交割延期，运价冲击通常在六到八周后精准写进消费通胀表。" |
| **S08** | `01:15.0–01:26.0` (`11.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_07_金融财经大屏玻璃网格律动_FinanceGlassGrid_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_15_elastic_pop_bounce_in.json` · Macro finance grid synthesizing strategic resilience | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_26_磨砂青蓝玻璃百叶遮幕_FrostedCyanGlassLouver_16x9.webm` (`visual_cut_peak_sec` @ `75.0s`) + `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_16_三要点极简清单展板_ThreePointChecklistReveal_16x9.webm` (`76.0–84.5s`) | `climax_drop` (`bundle_05` full broadcast energy) | `[VO_SLOT_08]` `01:15.7–01:25.2` (Analytical peak): "因此各国正在重画三张安全底牌：跨洲陆运铁路走廊、区域近岸制造集群，以及至少九十天的战略库存缓冲。" |
| **S09** | `01:26.0–01:36.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_30_挪威峡湾静水白雾黎明_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Switch to `lut_81`; calm northern fjord hinting at high-latitude trade lanes | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_10_卫星轨道坐标锁定扫描_OrbitalGpsCrosshairSweep_16x9_4s.mp4` (`screen_blend`, `0.40`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:26.6–01:35.2`: "从北极季节性航道到跨洋陆桥，新通道或许能分担一成五的边际货运，却在数十年内仍无法替代低成本远洋巨轮。" |
| **S10** | `01:36.0–01:46.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_63_暗青科技磨砂全息雷达_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Digital twin maritime scheduling dashboard feel | `22_infographic_and_data_videos_数据图表与科普动效视频/info_62_双仪表盘速度表刻度盘_AlphaDualSpeedGauge_16x9_4s.webm` (`97.0–104.5s`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:36.6–01:45.2`: "真正决定供应链韧性的，不只是造出更大的船，而是谁能提前三个月读懂海峡通行密度与保险定价曲线。" |
| **S11** | `01:46.0–01:56.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_88_太空空间站舷窗蔚蓝地球_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Wide blue planet reminding viewers of physical geography | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_11_财经蓝金高亮_16x9.ass` | `outro_resolve` (`drums` muted, dignified Gm chord) | `[VO_SLOT_11]` `01:46.6–01:55.2`: "金融市场可以用光速报价，但真正养活现代文明的能源与粮食，依然被海水与海峡的物理尺度牢牢定义。" |
| **S12** | `01:56.0–02:06.0` (`10.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4` | Dual-recommendation mid-video endcard (`loop` 10s tail) | `NEXT EXPLAINER · GRID STORAGE & SOLAR` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_40_权威新闻室低鼓与钟声标识_AuthorityNewsroomLowTomBellSignature.wav` @ `121.2s` | `[VO_SLOT_12]` `01:56.8–02:04.2`: "如果你喜欢硬核地缘经济拆解，欢迎订阅频道，下期我们解析全球光伏电网储能架构。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Mid-Video Data Cadence**: Alternates architectural/oceanic B-roll (`broll_106`, `broll_73`, `broll_19`, `broll_30`) with animated data graphs (`info_21`, `info_48`, `info_34`) every 10–11s to maximize 16:9 average view duration.
- **Compiler Pack Binding**: Packaged in `script_pack_13_geopolitics_trade_energy.json` (`episode_id: "script_49"`).
