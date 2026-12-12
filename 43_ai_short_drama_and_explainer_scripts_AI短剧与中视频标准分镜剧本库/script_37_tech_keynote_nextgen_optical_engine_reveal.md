# Script 37 — Next-Gen Optical Engine Reveal / 新一代光学计算引擎发布

> **Genre / 题材**: Tech Keynote & Product Launch Narrative (`16:9` Widescreen Hardware Reveal Film)  
> **Runtime / 总时长**: `86.0s` (`11` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — brand-agnostic hardware launch film built from clean tech white stages, frosted acrylic cyan podiums, optical prisms, laser depth grids, and `[VO_SLOT]` keynote presenter narration.

---

## 1. Premise & Structural Arc / 发布会影片大纲与三幕节奏

- **ZH 创意简述**：一支零商标绑定的旗舰级光学影像/光子计算硬件发布会主片，沿用经典硅谷级“破题痛点—精密光学揭幕—实测倍率提升—全场光影定版”四步曲线。通过极简科技白棚、磨砂亚克力青光展台、棱镜色散光棱与 `116 BPM` 科技发布会四轨分轨配乐，让任何硬件 3D 渲染或产品静帧都能无缝嵌入发布会高光时刻。
- **EN Keynote Narrative**: A brand-agnostic flagship hardware reveal film built around a crisp keynote arc: breaking physical light bottlenecks, unveiling precision multi-element optics on a frosted cyan podium, visualizing `3.4x` throughput gains with telemetry charts, and closing on an iconic minimalist studio lockup.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_13_科技发布126BPM全息科普节拍_TechKeynote126Grid_30s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`.

---

## 2. Look, Color & Optical Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` | Intensity `0.74`, surgical glass cyan & pure titanium white |
| Hero Reveal LUT (Shots 07–09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_130_超清商业广告Rec709增强调_HyperCrispCommercialRec709Boost.cube` | Intensity `0.64`, dazzling keynote contrast |
| Prism Dispersion FX | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_08_宽银幕棱镜色散光棱_PrismEdgeDispersion_16x9.mp4` | `screen_blend`, opacity `0.38` on hero unveil |
| Laser Matrix Transition | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_13_横屏全息激光矩阵扫描套件_HoloLaserGridImpact_16x9_60fps.mp4` | Marks hardware reveal beat (`44.5s`) |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_25_奢品极简衬线大片_16x9.ass` | Ultra-clean minimalist keynote typography |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json` (`116 BPM` / `D` / `30.0s` loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_lead_melody.wav`
- **Ambience & Voice Polish**:
  - Clean Tech Lab Floor (`-28 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav`
  - External `[VO_SLOT]` Keynote Stage Clarity IR: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav` (`4%` crisp presence).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:07.0` (`7.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_08_极简科技白棚冷光呼吸墙_CleanTechWhiteWall_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop luminous architectural white-room breath | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_02_棱镜碎裂传送门爆发_GlassPrismBurst_16x9_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_18_科技渐变动态折角标_TechGradientCornerTag_16x9.webm` (`2.2–6.5s`, text: `KEYNOTE 2026 · OPTICAL ENGINE`) | `intro_hook` (`bundle_10`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `1.0s` | `[VO_SLOT_01]` `00:00.8–00:06.4` (Confident, inspiring keynote voice): "过去十年，算力芯片不断突破纳米极限，但真正卡住视觉体验上限的，一直是光进入镜组的那第一毫秒。" |
| **S02** | `00:07.0–00:14.5` (`7.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Precision macro glide across glass prism refracting narrow light ray | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_18_赛博光学深度激光扫描网_OpticalDepthLaserGrid_16x9_4s.mp4` (`screen_blend`, `0.42`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:07.6–00:13.9`: "传统多片球面玻璃在暗光下会损失超过四成光子，同时带来无法彻底消除的边缘色散与畸变。" |
| **S03** | `00:14.5–00:22.0` (`7.5s`) | `08_broll_videos_动态自然空镜视频/broll_43_纯白未来实验室全息网格_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop futuristic white photonics lab tracing micro-lens array | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_16_青光折线目标指引标注_CalloutPointerCyan_16x9_4s.mp4` (`screen_blend`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_04_现代科技科普_TechExplainer_100bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:15.1–00:21.4`: "于是我们从第一性原理出发，把自由曲面超透镜与硬件级光子路径追踪合二为一，彻底重写了成像链路。" |
| **S04** | `00:22.0–00:29.5` (`7.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Loop concentric optical calibration rings | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_10_环形AI扫描进度瞄准镜_CircularAiScanReticle_16x9.webm` (`alpha_over`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:22.6–00:28.9`: "每一枚微米级纳米柱都能独立校正不同波长相位，让红、绿、蓝三原色在传感器平面精确汇聚于同一点。" |
| **S05** | `00:29.5–00:37.0` (`7.5s`) | `08_broll_videos_动态自然空镜视频/broll_63_暗青科技磨砂全息雷达_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop optical depth calibration grid | `22_infographic_and_data_videos_数据图表与科普动效视频/info_23_红蓝VS双条实力对比槽_DualBarVS_16x9_4s.mp4` (`screen_blend`, `+340% Photon Efficiency`) | Hold `tension_build` | `[VO_SLOT_05]` `00:30.1–00:36.4`: "对比上一代旗舰模组，暗光进光效率提升三点四倍，而整套镜组厚度反而削减了百分之三十八。" |
| **S06** | `00:37.0–00:44.5` (`7.5s`) | `08_broll_videos_动态自然空镜视频/broll_65_极简深灰水泥光影展台_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Slow spotlight sweep building anticipation across monolithic stage | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_19_科幻跃迁充能截断_SciFiWarpChargeCutoff_120bpm_4s.wav` (`40.5–44.5s`, clean keynote breath cutoff) | Hold `tension_build` crescendo -> razor pause @ `44.5s` | `[VO_SLOT_06]` `00:37.6–00:43.8`: "今天，我们非常自豪地向各位正式揭晓——新一代光子计算引擎核心模组。" |
| **S07** | `00:44.5–00:53.0` (`8.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/pro_podium_03_frosted_acrylic_cyan_tech_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_15_elastic_pop_bounce_in.json` · Hero hardware reveal stage (center `[520, 180, 880, 680]` reserved for 3D product render!) | Apply `lut_130`; `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_13_横屏全息激光矩阵扫描套件_HoloLaserGridImpact_16x9_60fps.mp4` @ `44.5s` + `camfx_08_宽银幕棱镜色散光棱_PrismEdgeDispersion_16x9.mp4` | `climax_drop` (`bundle_10` full celebratory keynote anthem @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav` @ `44.5s` | `[VO_SLOT_07]` `00:45.3–00:52.4` (Iconic product unveil): "零色散超光学架构、十二比特全链路实时流水线——为每一个微光瞬间而生。" |
| **S08** | `00:53.0–01:01.0` (`8.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_13_三环并列数据占比仪表_TripleRingGauges_16x9_5s.mp4` | Three headline KPI rings (`3.4× Light`, `-38% Depth`, `120 fps RAW`) over `vset_09` dark LED wall | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_10_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_16x9.webm` (`53.5–60.2s`, text: `BENCHMARK · 120FPS 12-BIT RAW`) | Hold `climax_drop` | `[VO_SLOT_08]` `00:53.6–01:00.2`: "从极夜星野到高速运动抓拍，十二比特原生动态范围以每秒一百二十帧无损直出，延迟低至一点二毫秒。" |
| **S09** | `01:01.0–01:09.0` (`8.0s`) | `08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Loop neural-optical co-processing hub | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_12_神经网络突触信号传播图_NeuralSynapseGraph_16x9_4s.mp4` (`screen_blend`, `0.42`) | `dialogue_voice_pocket` (poised ecosystem summary) | `[VO_SLOT_09]` `01:01.6–01:08.2`: "更开放的开发者光学接口将同步开源，让科研显微、工业质检与移动影像创作者共享同一套底层光引擎。" |
| **S10** | `01:09.0–01:18.0` (`9.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_08_极简科技白棚冷光呼吸墙_CleanTechWhiteWall_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Loop crisp architectural pull-out framing hero slogan | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_25_奢品极简衬线大片_16x9.ass` centered keynote tagline | `outro_resolve` (`drums` muted; bright uplifting D-major chord) | `[VO_SLOT_10]` `01:09.8–01:17.0`: "当光不再被妥协，创作者的想象力，便拥有了全新的边界。" |
| **S11** | `01:18.0–01:26.0` (`8.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_21_横屏赛博霓虹双推荐窗片尾_DualEndcardCyber_16x9_4s.mp4` | Keynote product availability slate (`+4.0s` smooth logo hold) | `[PRODUCT_LOGO_SLOT]` · `AVAILABLE Q4 · DEVELOPER SDK LIVE` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_11]` `01:18.8–01:24.5`: "新一代光学计算引擎，今天起正式开启全球开发者预约。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Hardware Composite Slot**: Shot 07 (`pro_podium_03_frosted_acrylic_cyan_tech_16x9.png`) keeps clean acrylic center reflection space ready for any transparent `.png` or `13_` `.webm` 3D turntable hardware overlay!
- **Compiler Pack Binding**: Packaged in `script_pack_10_tech_keynote_launch.json` (`episode_id: "script_37"`).
