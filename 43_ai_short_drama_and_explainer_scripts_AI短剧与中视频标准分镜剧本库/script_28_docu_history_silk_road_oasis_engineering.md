# Script 28 — Silk Road Oasis Engineering / 丝路绿洲驿站与水利智慧

> **Genre / 题材**: Science, Architecture & History Documentary (`16:9` Widescreen Silk Road Historical Engineering Docu)  
> **Runtime / 总时长**: `138.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely Silk Road desert caravanserais, Dunhuang grotto light shafts, starry desert canyons, brass compass & blank parchment maps, trade-route overlays, and `[VO_SLOT]` historical engineering narration.

---

## 1. Premise & Structural Arc / 纪录片主线与章节结构

- **ZH 专题简述**：年蒸发量是降雨量上百倍的干旱戈壁，如何支撑起绵延七千公里、延续千年的丝绸之路商贸大动脉？本片聚焦“坎儿井地下暗渠抗蒸发水利—夯土驿站夜间辐射降温—三十公里一日驿距补给网”三大古代系统工程，在敦煌赭石暖金影调与星空大漠光影中，呈现人类在极限自然里写就的生存算法。
- **EN Documentary Arc**: How did a seven-thousand-kilometer trade highway flourish for a millennium across deserts where evaporation exceeds rainfall a hundredfold? Exploring subterranean qanat/karez aqueducts, thermal-mass rammed-earth caravanserais, and thirty-kilometer relay logistics, this 138-second documentary illuminates ancient desert engineering in golden ochre cinema scale.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_17_大漠敦煌暖金赭石_DunhuangOchre.cube` | Intensity `0.80`, rich ochre sandstone & golden desert shafts |
| Night Oasis LUT (Shots 05 & 11) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_18_深海静谧冷蓝_DeepOceanBlue.cube` | Intensity `0.62`, crisp starlit desert indigo |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` | `overlay_blend`, opacity `0.18` |
| Route & Compass HUD | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_16_顶部航向罗盘标尺条_CompassHeadingTapeHud_16x9.webm` | `alpha_over` on caravan-distance logistics shots |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass` | Warm widescreen bilingual documentary subtitles |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json` (`104 BPM` / `F` / `30.0s` loop)
- **Ambience & Space**:
  - Open Canyon & Grotto Air (`-25 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_32_luxury_stone_spa_pool_30s.wav` (for subterranean aqueduct water resonance Shots 04–05!)
  - Grand Canyon Reverb IR (`[VO_SLOT]` prologue & epilogue): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` (`12%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_13_silk_road_desert_caravanserai_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop golden sun sweeping over silent earthen desert caravanserai | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_12_泼墨金箔惊雷画卷展开_InkGoldScrollUnfurl_16x9_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_16_奢华香槟金细线底板_LuxuryChampagnePlate_16x9.webm` (`2.4–9.2s`, text: `丝路工程志 · 绿洲驿站与地下暗渠`) | `intro_hook` (`bundle_11`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_08_铜管合成号角澎湃_BrassySynthHornSwell_2s.wav` @ `1.5s` | `[VO_SLOT_01]` `00:01.0–00:09.2` (Warm, epic historian voice): "在年降水量不足四十毫米的炽热戈壁，一支满载丝绸与瓷器的商队如何穿越千里无人区？答案并非奇迹，而是一套精密运转千年的绿洲工程系统。" |
| **S02** | `00:10.0–00:21.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_32_红岩大峡谷晨光金色光晕_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop red-rock canyon sunlit basin illustrating snowmelt watershed | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_20_全球航线贸易走廊弧线网_GlobalTradeArcOverlay_16x9_4s.mp4` (`screen_blend`, `0.42`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:10.8–00:20.2`: "塔里木与河西走廊四周矗立着海拔五千米的终年雪山，可雪水一旦流入地表干热砾石，短短几公里内就会蒸发、渗漏殆尽。" |
| **S03** | `00:21.0–00:33.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_26_川西雪山草甸溪流清风_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Loop alpine snowmelt stream descending toward piedmont gravel | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_11_章节片头卡片PART01_ChapterPart01_16x9_4s.mp4` (`21.0–24.5s`) + `hud_alpha_04_脉冲GPS地图路径标点_PulsingGpsRoutePin_16x9.webm` | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:21.8–00:32.2`: "古代水利工匠没有选择修建昂贵易干的明渠，而是顺着冲积扇自然坡度，向地下掘进十米至百米深，打通了一条条避开烈日的地下暗河——坎儿井。" |
| **S04** | `00:33.0–00:45.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_64_深海蓝金光线水下焦散_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop subterranean flowing water light metaphor | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_32_解说图表L型侧栏滑入遮罩_LShapedExplainerSidePanel_16x9_4s.mp4` (`33.0–44.0s`) + `22_infographic_and_data_videos_数据图表与科普动效视频/info_11_90占比鎏金环形仪表盘_RingGauge90_16x9_4s.mp4` (`-90% EVAPORATION`) | Hold `dialogue_voice_pocket` + `scape_32` cool underground stream echo | `[VO_SLOT_04]` `00:33.8–00:44.2`: "靠纯粹重力自流，无需任何水泵或燃料；每隔几十米垂直开凿一座通风竖井用来清淤定位，将酷暑蒸发损耗一口气压低了九成以上。" |
| **S05** | `00:45.0–00:57.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_61_星空沙漠银河拱桥苍凉_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Loop starlit desert sky contrasting day-night thermal extremes | Apply `lut_18_深海静谧冷蓝_DeepOceanBlue.cube`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_16_奢华香槟金细线底板_LuxuryChampagnePlate_16x9.webm` (`45.5–56.0s`, text: `昼夜温差 30°C · 夯土热惰性墙体`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_05]` `00:45.8–00:56.2`: "水解决了，第二道难题是酷热与沙暴。沙漠正午地面超过五十度，入夜又骤降逼近冰点，孤零零的驿站怎样让远行商旅安稳过夜？" |
| **S06** | `00:57.0–01:09.0` (`12.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_09_silk_road_desert_caravanserai_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Courtyard archway framing thick rammed-earth walls & deep shaded arcades | Restore `lut_17`; `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_16_青光折线目标指引标注_CalloutPointerCyan_16x9_4s.mp4` (`screen_blend`, annotating recessed courtyard arches) | Hold `tension_build` | `[VO_SLOT_06]` `00:57.8–01:08.2`: "一米厚的夯土高墙具备极高的热惯性：白天缓慢吸收热浪，延迟十二小时到深夜才向室内释放余温；而高耸的风塔则把凉爽的夜风引导入回廊蓄冷。" |
| **S07** | `01:09.0–01:21.0` (`12.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_12_brass_compass_blank_parchment_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Brass compass over route parchment mapping 30 km relay cadence | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_14_横屏宽银幕史诗黑金片头卡_EpicGoldChapter_16x9_4.5s.mp4` (`69.0–73.0s`, text: `PART 02 · 三十公里黄金驿距`) + `hud_alpha_16` compass bar | `dialogue_voice_pocket` | `[VO_SLOT_07]` `01:10.2–01:20.2`: "沿着绿洲链条，古代交通网每隔二十五到三十公里便设一座驿站——这正好是重载驼队日行一日的体能上限。" |
| **S08** | `01:21.0–01:33.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_01_霓虹青蓝递增柱状图_RisingBarChart_16x9_5s.mp4` | Loop relay-throughput & water-storage efficiency chart over `era_09` darkened plate | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_04_历史时间轴脉冲标尺_TimelineScrubberRuler_16x9_4s.mp4` (`screen_blend`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_08]` `01:21.8–01:32.2`: "驿站既提供免费清水、草料与修鞍铁匠，也承担文书接力与治安庇护——把危机四伏的死亡荒漠，拆解成了一连串可计算、可补给的安全节点。" |
| **S09** | `01:33.0–01:45.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_81_敦煌大漠石窟圣光微尘_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Loop sacred dust motes dancing inside golden desert grotto light | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_12_横屏胶片漏光琥珀烧灼套件_CinemaLightLeakBurn_16x9_60fps.mp4` @ `93.0s` | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_01_反向镲片微光抽吸_ReverseCymbalShimmerSuckback_2s.wav` @ `103.0s` | `[VO_SLOT_09]` `01:33.8–01:44.2`: "水源留住了绿洲，驿站串起了商队，而商队带来的不仅是香料与丝绢，更是天文学、造纸术、音乐与跨越洲际的文明对话。" |
| **S10** | `01:45.0–01:57.0` (`12.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_13_silk_road_desert_caravanserai_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop sun-drenched oasis walls shimmering in evening gold | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_16_奢华香槟金细线底板_LuxuryChampagnePlate_16x9.webm` (`105.5–116.0s`, text: `零能耗水利 · 延续千年的生态智慧`) | `climax_drop` (`bundle_11` full soaring travel horizon orchestra @ `0dB`) | `[VO_SLOT_10]` `01:45.8–01:56.2` (Elevated documentary climax): "在气候变化与水资源日益紧缺的今天，这些不依赖一度电的地下暗渠与被动式降温庭院，正重新启发着当代干旱城市的绿色建筑设计。" |
| **S11** | `01:57.0–02:10.0` (`13.0s`) | `08_broll_videos_动态自然空镜视频/broll_61_星空沙漠银河拱桥苍凉_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Loop tranquil Milky Way curving above ancient desert arch | Apply `lut_18`; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass` closing meditation | `outro_resolve` (`drums` muted; expansive warm strings settle) | `[VO_SLOT_11]` `01:57.8–02:09.0`: "风沙可以掩埋城墙，却掩埋不了人类顺应自然而非征服自然的工程远见。" |
| **S12** | `02:10.0–02:18.0` (`8.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_20_横屏黑金双推荐窗高奢片尾_DualEndcardGold_16x9_4.5s.mp4` | Dual gold documentary endcard (`+3.5s` hold) | Left: `唐代斗拱抗震奇迹` · Right: `光的色散与棱镜史` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_12]` `02:10.8–02:16.8`: "感谢观看建筑与科学纪录系列，点击屏幕推荐继续探索更多人类工程传奇。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Color Contrast**: Use `lut_17_大漠敦煌暖金赭石_DunhuangOchre.cube` as the dominant sunlit sandstone look and contrast S05 & S11 with `lut_18_深海静谧冷蓝_DeepOceanBlue.cube` so the desert's extreme `30°C` day-night thermal cycle reads immediately to the eye.
- **Compiler Pack Binding**: Packaged in `script_pack_07_science_arch_history_docu.json` (`episode_id: "script_28"`).
