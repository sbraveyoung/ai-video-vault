# Script 90 — Atmospheric Jet-Stream Mechanics / 高空急流与地球大气环流力学

> **Genre**: Climate, Oceanography & Earth-Science Explainer (`16:9` · `128.0s` · `12` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_10_youtube_longform_16x9.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_18_hardcore_tech_principle_teardown.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_04_同心行星轨道力学_PlanetaryOrbitalMechanics_16x9.svg` + `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_30_全息战术雷达扫描_HolographicRadarSweep_16x9.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — orbital Earth horizons, synoptic lat-lon radars, storm clouds, heatwave deserts, `[VO_SLOT]` cues.

## 1. Premise & Arc / 科普纪录大纲与结构

- **ZH**：离地十公里的高空，奔涌着一条时速高达三百多公里的隐形空中江河——高空西风急流。十二个宽银幕地球科学镜头从轨道舷窗俯瞰蓝色大气层、经纬雷达网格、等高线气压槽与丝路戈壁热源，系统解析赤道极地温差、地球自转科里奥利力与罗斯贝波摆动如何共同左右风暴路径与极端寒潮。
- **EN**: Ten kilometers above Earth rushes an invisible atmospheric river exceeding 300 km/h—the planetary jet stream. Twelve widescreen Earth-science shots link orbital Earth vistas, latitude-longitude radar grids, synoptic heatmaps, and desert-to-ocean storm tracks to explain how thermal gradients, Coriolis deflection, and Rossby waves steer global weather.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_18_财经科普105BPM精密数据时钟_Finance105ClockGrid_60s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_08_纪录片清澈蓝天高透_CrispNatureDaylight.cube` (`0.70`); Storm Surge S08–S10 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_81_北欧峡湾冷灰石板电影调_NordicFjordSlate.cube` (`0.72`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` (`0.14`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_29_高端纪录片极简底衬_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json` (`116 BPM` / `D`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_10_private_jet_cabin_30s.wav` (`-25 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` (`7%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_07_洁净航天暖五度推升_CleanAerospaceWarmFifthSwell.wav` @ `121.4s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`12` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`22_`/`35_`/`37_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.5` (`10.5s`) | `broll_88` Orbital viewport blue Earth | `camcurve_07_cinematic_slow_push_in` · `hook_24` Cosmic warp + `l3rd_alpha_22` (`JET STREAM · 10 KM ALT`) | `intro_hook` + `foley_60` altitude wind gust @ `0.6s` | `[VO_SLOT_01]` `00:00.8–00:09.7` (Authoritative science): "为什么从东向西跨洋飞行常常比返程慢上两小时？答案藏在万米对流层顶那条看不见的高速风带里。" |
| **S02** | `00:10.5–00:21.5` (`11.0s`) | `broll_106` Earth holographic wireframe | `camcurve_12_drone_orbital_glide` · `hud_10` orbital GPS crosshair lock over mid-latitudes | `dialogue_voice_pocket` + `foley_73` telemetry cluster @ `11.8s` | `[VO_SLOT_02]` `00:11.1–00:20.7`: "赤道终年受太阳直射而暖空气膨胀抬升，极地寒冷下沉，两者在南北纬三十度与六十度附近形成剧烈气压梯度。" |
| **S03** | `00:21.5–00:32.5` (`11.0s`) | `info_21` Global lat-lon radar grid | `camcurve_19_micro_breathing_interview_lock` · `46_/box_alpha_16` 3-point checklist (`GRADIENT · CORIOLIS · ROSSBY`) | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:22.1–00:31.7`: "空气本想笔直冲向高纬，但地球自转产生的科里奥利力持续把气流向右偏转，最终拧成环绕半球的强劲西风带。" |
| **S04** | `00:32.5–00:43.5` (`11.0s`) | `broll_24` Cloud sea mountain sunrise | `camcurve_23_smooth_kenburns_diag_tl_br` · Troposphere boundary clouds; wipe `alpha_trans_26` cyan glass louver | `tension_build` | `[VO_SLOT_04]` `00:33.1–00:42.7`: "在约十公里高空，冷暖气团交锋界面像一道无形滑道，核心风速轻松突破每小时三百公里，航空界称之为高空急流。" |
| **S05** | `00:43.5–00:54.5` (`11.0s`) | `mbg_42` Topographic contour waves | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_26`; sinusoidal Rossby wave crests & troughs | `tension_build` | `[VO_SLOT_05]` `00:44.1–00:53.7`: "急流并不走直线，青藏高原与落基山脉等巨型地形会像河底礁石一样，把气流激荡出绵延数千公里的罗斯贝巨浪。" |
| **S06** | `00:54.5–01:05.5` (`11.0s`) | `38_/era_broll_13` Silk Road desert basin | `camcurve_01_docu_handheld_breathe` · Continental thermal contrast driving arid pressure ridges | `tension_build` | `[VO_SLOT_06]` `00:55.1–01:04.7`: "当高压脊稳稳停驻在中纬度大陆上空，暖空气被锁在穹顶之下，热浪与干旱便会一连数周盘踞不散。" |
| **S07** | `01:05.5–01:16.5` (`11.0s`) | `info_44` Heatmap correlation matrix | `camcurve_09_macro_focus_drift_float` · `info_64` ascending percent arc (`ARCTIC AMPLIFICATION`) | `tension_build` + `riser_03` sub pitch riser @ `73.5s` | `[VO_SLOT_07]` `01:06.1–01:15.7`: "而北极增温速度远超赤道，正在缩小南北温差——推动急流笔直奔跑的引擎一旦减弱，波浪振幅便急剧加大。" |
| **S08** | `01:16.5–01:27.5` (`11.0s`) | `broll_73` Storm lightning rough ocean | `camcurve_14_crash_zoom_punch_in` · `lut_81` Nordic slate + `l3rd_alpha_06` (`OMEGA BLOCKING · EXTREMES`) | `climax_drop` + `foley_57` thunder strike @ `77.0s` | `[VO_SLOT_08]` `01:17.1–01:26.7` (Dynamic peak): "剧烈弯曲的急流偶尔卡死成欧米茄字母形态，一边把北极寒潮直接甩向南方城市，另一边把暴雨系统锁在同一条流域。" |
| **S09** | `01:27.5–01:38.5` (`11.0s`) | `broll_12` Storm cloud lightning horizon | `camcurve_01_docu_handheld_breathe` · `lut_81` cyclonic shear along jet exit region; wipe `alpha_trans_12` | `climax_drop` | `[VO_SLOT_09]` `01:28.1–01:37.7`: "正因如此，同一周内北半球往往出现一边暴雪封城、另一边打破同期高温纪录的极端对照。" |
| **S10** | `01:38.5–01:49.5` (`11.0s`) | `broll_63` Dark cyan telemetry radar | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_12` obsidian cascade; numerical weather modeling | `dialogue_voice_pocket` + `foley_72` radar ping @ `99.8s` | `[VO_SLOT_10]` `01:39.1–01:48.7`: "现代气象卫星每十分钟采样一次全球水汽云导风，把急流波数变化提前十天喂给超算，为航线与防汛抢出宝贵窗口。" |
| **S11** | `01:49.5–02:00.0` (`10.5s`) | `broll_52` Golden cloud sea aurora sky | `camcurve_08_cinematic_slow_pull_out` · `preset_29` closing planetary equilibrium synthesis | `outro_resolve` (`drums out`) | `[VO_SLOT_11]` `01:50.1–01:59.2`: "万米高空那条无声奔腾的空气长河，连结着极冰、大洋与每一座城市窗外的阴晴冷暖。" |
| **S12** | `02:00.0–02:08.0` (`8.0s`) | `bumper_22` Minimal science chapter card | Science slate · `NEXT · GLACIAL MELT & ALBEDO FEEDBACK` | `outro_resolve` + `mnemonic_07` @ `121.4s` | `[VO_SLOT_12]` `02:00.7–02:06.8`: "下集奔赴北极冰盖，拆解白冰变深海如何按下地球升温的加速器。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_23_climate_oceanography_earth_science.json` (`episode_id: "script_90"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_90",
  "title_zh": "高空急流与地球大气环流力学",
  "title_en": "Atmospheric Jet-Stream Mechanics",
  "genre": "climate_oceanography_earth_science",
  "canvas": {"width": 1920, "height": 1080, "fps": 30, "aspect_ratio": "16:9"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.4, "fade_out": 0.9},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_08_纪录片清澈蓝天高透_CrispNatureDaylight.cube", "intensity": 0.7, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_88_太空空间站舷窗蔚蓝地球_16x9_6s.mp4", "duration": 10.5, "loop": true},
    {"id": "S02", "path": "08_broll_videos_动态自然空镜视频/broll_106_太空地球全息线框扫描_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S03", "path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_21_全球经纬雷达网格扫描_GlobalLatLonRadar_16x9_5s.mp4", "duration": 11.0, "loop": true},
    {"id": "S04", "path": "08_broll_videos_动态自然空镜视频/broll_24_云端群山日出流金光束_16x9_6s.mp4", "duration": 11.0, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_26_磨砂青蓝玻璃百叶遮幕_FrostedCyanGlassLouver_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S05", "path": "09_motion_backgrounds_动态循环背景视频/mbg_42_微光等高线地形波纹循环_TopographicContours_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S06", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_13_silk_road_desert_caravanserai_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S07", "path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_44_发光相关性热力矩阵图_HeatmapMatrixWave_16x9_4s.mp4", "duration": 11.0, "loop": true},
    {"id": "S08", "path": "08_broll_videos_动态自然空镜视频/broll_73_雷暴乌云闪电怒海狂涛_16x9_6s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_81_北欧峡湾冷灰石板电影调_NordicFjordSlate.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_12_雷暴闪电惊雷氛围空镜_16x9_6s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_81_北欧峡湾冷灰石板电影调_NordicFjordSlate.cube", "intensity": 0.72, "stage": "pre_overlays"}, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_12_黑曜石板岩几何瓷砖瀑布_ObsidianSlateTileCascade_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S10", "path": "08_broll_videos_动态自然空镜视频/broll_63_暗青科技磨砂全息雷达_16x9_6s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_81_北欧峡湾冷灰石板电影调_NordicFjordSlate.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S11", "path": "08_broll_videos_动态自然空镜视频/broll_52_云海日落金色天际极光_16x9_6s.mp4", "duration": 10.5, "loop": true},
    {"id": "S12", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_22_横屏财经科普极简白金章节卡_FinanceMinimalCard_16x9_3.5s.mp4", "duration": 8.0, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_24_宇宙星云超新星曲速跃迁_CosmicSupernovaWarp_16x9_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.6, "opacity": 0.42},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_22_科学蓝图网格标注条_BlueprintGridRibbon_16x9.webm", "mode": "auto", "start": 0.9, "duration": 7.0, "opacity": 0.9},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_10_卫星轨道坐标锁定扫描_OrbitalGpsCrosshairSweep_16x9_4s.mp4", "mode": "auto", "start": 11.2, "duration": 7.5, "opacity": 0.45},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_16_三要点极简清单展板_ThreePointChecklistReveal_16x9.webm", "mode": "auto", "start": 22.5, "duration": 7.5, "opacity": 0.9},
    {"path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_64_递增百分比弧形计数仪_AlphaAscPercentArc_16x9_4s.webm", "mode": "auto", "start": 66.5, "duration": 7.5, "opacity": 0.9},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_06_突发新闻绯红强调条_BreakingCrimsonRibbon_16x9.webm", "mode": "auto", "start": 77.2, "duration": 7.5, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_harmony_pad.wav", "loop": true, "gain_db": -18.5, "fade_in": 0.45, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_drums.wav", "loop": true, "gain_db": -17.5, "fade_in": 0.45, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_10_private_jet_cabin_30s.wav", "loop": true, "gain_db": -25.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_60_寒风呼啸掠过木檐_WindHowlingGustWoodenEaves.wav", "at": 0.6, "align_peak": true, "gain_db": -12.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_73_数字遥测数据流蜂鸣簇_DigitalTelemetryBeepCluster.wav", "at": 11.8, "align_peak": true, "gain_db": -12.0},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_03_超低频滑音爬升_SubPitchGlideRiser_2s.wav", "at": 73.5, "align_peak": true, "gain_db": -11.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_57_雷鸣大木鼓单声重击_ThunderousWoodenDrumStrike.wav", "at": 77.0, "align_peak": true, "gain_db": -10.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_72_雷达声呐单次脉冲滴声_RadarSonarSinglePing.wav", "at": 99.8, "align_peak": true, "gain_db": -11.5},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_07_洁净航天暖五度推升_CleanAerospaceWarmFifthSwell.wav", "at": 121.4, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_29_高端纪录片极简底衬_16x9.ass", "box_bg": false}
}
```
