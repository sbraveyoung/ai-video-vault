# Script 50 — Grid Storage & Solar Intermittency / 光伏鸭子曲线与电网储能架构

> **Genre / 题材**: Geopolitics, Trade & Energy Mid-Video Explainer (`16:9` Widescreen Energy Engineering)  
> **Runtime / 总时长**: `122.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% highland solar skies, clean science studio sets, dual-axis & stacked-area data graphics, and `[VO_SLOT]` voiceover tracks.

---

## 1. Premise & Structural Arc / 深度中视频大纲与三幕结构

- **ZH 梗概**：正午阳光下，光伏已是人类历史上度电成本最低的电源；可一到傍晚六点日落、空调与照明负荷同时抬头，电网必须在两小时内补齐数千万千瓦的骤降缺口。这正是能源工程著名的“鸭子曲线”。十二个宽银幕镜头讲透抽水蓄能、磷酸铁锂电化学储能与特高压跨区互济如何把五十赫兹工频牢牢钉死。
- **EN Logline**: At solar noon, photovoltaics deliver the cheapest electricity ever generated—yet by 18:00 sunset, demand spikes just as solar output plunges to zero. Twelve widescreen explainer shots unpack the famous Duck Curve, showing how pumped hydro, utility-scale LFP batteries, and ultra-high-voltage interconnects lock continental grid frequency at 50 Hz.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_36_微信中视频九十秒三幕深度科普_WeChatMidVideo3ActExplainer_90s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`.

---

## 2. Look, Color & Visual System Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` | Intensity `0.62`, `pre_overlays`, clean high-tech grid engineering palette |
| Solar Warmth LUT (Shots 01–02 & 11) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_05_自然风光落日流金_GoldenHourSunset.cube` | Intensity `0.65`, golden solar irradiance contrast |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` | `overlay_blend`, opacity `0.14`, loop |
| Technical Reticle | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_10_环形AI扫描进度瞄准镜_CircularAiScanReticle_16x9.webm` | `alpha_over`, telemetry lock on S04 & S08 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass` | Crisp bilingual science subtitles |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json` (`116 BPM` / `D`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_lead_melody.wav`
- **Ambience & Voice IR**:
  - Lab Hum Bed (`-27 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav`
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`4%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_34_科学频道晶透泛音音阶_ScienceChannelCrystallineHarmonicLadder.wav` @ `117.5s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_24_云端群山日出流金光束_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Golden dawn shafts pouring down mountain slopes (`lut_05`) | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_18_全息立方体矩阵聚能脉冲_HoloCubePulse_16x9_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_22_科学蓝图网格标注条_BlueprintGridRibbon_16x9.webm` (`1.5–9.0s`, `ENERGY GRID · SOLAR DUCK CURVE`) | `intro_hook` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `1.4s` | `[VO_SLOT_01]` `00:00.8–00:09.2` (Clear energetic science narrator): "正午十二点，阳光下的光伏组件已经能发出人类史上最便宜的电；可真正难倒电力工程师的，是太阳落山后的那三个小时。" |
| **S02** | `00:10.0–00:20.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_11_高原镜面盐湖晚霞光晕_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · High-altitude plateau dusk mirroring solar drop-off | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_14_财经核心指标滑入卡片_FinancialMetricSlideCard_16x9.webm` (`11.0–18.5s`, `12:00 SURPLUS -> 18:00 RAMP`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:10.6–00:19.2`: "电网不像仓库，电必须发出即消耗。白天光伏出力过剩甚至出现负电价，傍晚居民用电飙升时光伏却骤然归零。" |
| **S03** | `00:20.0–00:31.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_52_双轴宏观通胀利率交叉线_DualAxisMacroCross_16x9_4s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Dual-axis crossover visualizing solar generation vs net load ramp | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_16_青光折线目标指引标注_CalloutPointerCyan_16x9_4s.webm` (`21.5–29.5s`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_04_现代科技科普_TechExplainer_100bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:20.6–00:30.2`: "把净负荷按二十四小时画出来，中午深凹、傍晚陡升，形状像极了一只抬头游动的鸭子——这就是著名的光伏鸭子曲线。" |
| **S04** | `00:31.0–00:41.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_12_雷暴闪电惊雷氛围空镜_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Storm front illustrating sudden cloud-cover intermittency | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_10_环形AI扫描进度瞄准镜_CircularAiScanReticle_16x9.webm` (`32.0–39.5s`) | `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_73_数字遥测数据流蜂鸣簇_DigitalTelemetryBeepCluster.wav` @ `32.5s` | `[VO_SLOT_04]` `00:31.6–00:40.2`: "更棘手的是云层瞬间遮蔽或雷暴突袭：只要系统频率偏离五十赫兹超过零点五赫兹，发电机组就会自动脱网保护。" |
| **S05** | `00:41.0–00:52.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_107_数据中枢故障扫描电弧_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Grid overload glitch arc highlighting spinning-inertia loss | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_26_磨砂青蓝玻璃百叶遮幕_FrostedCyanGlassLouver_16x9.webm` (`visual_cut_peak_sec` @ `41.0s`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_15_霓虹电弧过载急停_NeonArcOverloadCutoff_120bpm_4s.wav` @ `47.5s` | `[VO_SLOT_05]` `00:41.7–00:51.2`: "传统火电与水电靠数百吨高速旋转的转子提供机械惯量，而光伏逆变器没有飞轮，一旦波动就必须靠毫秒级储能顶上。" |
| **S06** | `00:52.0–01:03.0` (`11.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Holo-science ring studio introducing 3-tier storage stack | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_16_三要点极简清单展板_ThreePointChecklistReveal_16x9.webm` (`53.0–61.5s`, `01 LFP · 02 PUMPED HYDRO · 03 UHV`) | `climax_drop` (`bundle_10` bright full-band energy) | `[VO_SLOT_06]` `00:52.6–01:02.2` (Illuminating): "全球电力系统给出的答案是一套三层储能金字塔：电化学电池抓毫秒调频，抽水蓄能扛十小时削峰，特高压跨时区搬运阳光。" |
| **S07** | `01:03.0–01:14.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_54_堆叠面积市场份额演进带_StackedAreaShare_16x9_4s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Stacked-area chart comparing dispatchable storage horizons | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_18_科技渐变动态折角标_TechGradientCornerTag_16x9.webm` (`64.0–72.5s`, `4-HOUR LFP · <50MS RESPONSE`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_07]` `01:03.6–01:13.2`: "构网型储能变流器能在五十毫秒内模拟同步发电机阻尼，让四小时级电池电站把正午弃光电量精准平移到晚高峰。" |
| **S08** | `01:14.0–01:25.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_43_纯白未来实验室全息网格_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Clean futuristic lab mapping next-gen sodium & flow cells | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_10_环形AI扫描进度瞄准镜_CircularAiScanReticle_16x9.webm` (`75.0–83.5s`) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_71_全息界面玻璃开机铃音_HolographicUIGlassPowerUp.wav` @ `75.2s` | `[VO_SLOT_08]` `01:14.6–01:24.2`: "但电池目前擅长日内搬移，若遇上连续五天阴雨，就轮到全钒液流电池、压缩空气与跨省抽水蓄能接棒托底。" |
| **S09** | `01:25.0–01:36.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_13_三环并列数据占比仪表_TripleRingGauges_16x9_5s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_15_elastic_pop_bounce_in.json` · Three headline grid KPI rings (cost drop, efficiency, uptime) | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_16_赛博霓虹碳纤维六角蜂巢_CyberCarbonHexWipe_16x9.webm` (`visual_cut_peak_sec` @ `85.0s`) | `climax_drop` (`bundle_10` soaring D-major lift) | `[VO_SLOT_09]` `01:25.7–01:35.2`: "过去十年，电化学储能系统成本暴跌逾八成，使得光储平准化度电成本开始在越来越多地区击穿新建燃气调峰机组。" |
| **S10** | `01:36.0–01:46.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · AI dispatch neural center balancing virtual power plants | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_19_聚光圆框追踪指引线_SpotlightPointer_16x9_4s.webm` (`97.0–104.5s`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:36.6–01:45.2`: "加上百万辆电动汽车与楼宇空调接入虚拟电厂，未来的电网不再是单向输电管道，而是实时双向呼吸的能源互联网。" |
| **S11** | `01:46.0–01:54.5` (`8.5s`) | `08_broll_videos_动态自然空镜视频/broll_52_云海日落金色天际极光_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Golden horizon fade (`lut_05`) showing peaceful dusk supply | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass` | `outro_resolve` (`drums` muted, radiant D-major pad) | `[VO_SLOT_11]` `01:46.6–01:53.8`: "征服太阳能的下半场，拼的不再是硅片效率，而是我们把正午阳光存进深夜的工程想象力。" |
| **S12** | `01:54.5–02:02.0` (`7.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_22_横屏财经科普极简白金章节卡_FinanceMinimalCard_16x9_3.5s.mp4` | Clean science/energy closing slate (`loop` 7.5s hold) | `NEXT EPISODE · RARE-EARTH SUPPLY CHAINS` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_34_科学频道晶透泛音音阶_ScienceChannelCrystallineHarmonicLadder.wav` @ `117.5s` | `[VO_SLOT_12]` `01:55.2–02:01.0`: "点赞收藏这期储能图谱，下集我们直击稀土精炼产业链。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Visual Contrast**: Warm solar landscapes (`broll_24`, `broll_11`, `broll_52`) bookend crisp cyan engineering telemetry (`info_52`, `info_54`, `info_13`, `vset_04`) to visually encode daylight vs. grid control.
- **Compiler Pack Binding**: Packaged in `script_pack_13_geopolitics_trade_energy.json` (`episode_id: "script_50"`).
