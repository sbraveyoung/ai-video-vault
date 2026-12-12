# Script 40 — Modular Studio Architecture / 模块化虚拟影棚系统发布

> **Genre / 题材**: Tech Keynote & Product Launch Narrative (`16:9` Widescreen Virtual Production Launch)  
> **Runtime / 总时长**: `92.0s` (`11` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely virtual studio sets (wood slats, champagne cyc, concrete podcast, Chinese lattice, science rings, warm gold study), four-quadrant split mattes, and `[VO_SLOT]` product launch presentation.

---

## 1. Premise & Structural Arc / 发布会影片大纲与模块化叙事

- **ZH 创意简述**：一支面向内容工作室、播客主理人与数字制片团队的模块化虚拟影棚系统发布短片。全片用九十二秒直观展示“同一块物理背景如何在一秒内热切换为六套电影级虚拟演播空间”——从原木访谈棚、清水混凝土播客墙、香槟无影弧棚、新中式雕花格栅到高端暖金书房，零人物实拍即可呈现惊艳的置景自由度与低成本高产出优势。
- **EN Keynote Narrative**: A 92-second product launch film introducing a modular virtual production studio ecosystem. Demonstrating instant one-click set swaps across six architectural virtual sets—wood-slat talk studio, concrete podcast wall, champagne cyclorama, Oriental lattice sanctuary, science holo-stage, and warm gold study—through sleek split-screen mattes and lighting continuity cues.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_13_科技发布126BPM全息科普节拍_TechKeynote126Grid_30s_16x9.json`.

---

## 2. Look, Color & Visual System Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_100_经典广播级精准平衡还原调_ClassicBroadcastBalanced.cube` | Intensity `0.58`, faithful architectural lighting fidelity across all 6 sets |
| Launch Polish LUT (Shots 08–10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_130_超清商业广告Rec709增强调_HyperCrispCommercialRec709Boost.cube` | Intensity `0.62`, vibrant commercial showcase finish |
| Multi-Set Split Mattes | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_06_三栏竖条手风琴级联遮罩_ThreeStripVerticalAccordion_16x9_4s.mp4` + `matte_24_四象限错落入场分屏遮罩_FourQuadrantStaggeredReveal_16x9_4s.mp4` | Showcases multi-set instant hot-swapping |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_25_奢品极简衬线大片_16x9.ass` | Clean architectural keynote typography |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json` (`116 BPM` / `D`)
- **Ambience & Space**:
  - Quiet Studio Floor Air (`-27 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_31_sunlit_art_loft_studio_30s.wav`
  - External `[VO_SLOT]` Broadcast Polish IR: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`5%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:08.0` (`8.0s`) | `08_broll_videos_动态自然空镜视频/broll_65_极简深灰水泥光影展台_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop minimalist raw concrete studio stage waiting to be transformed | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_26_极简包豪斯动态几何裂变_BauhausSplitReveal_16x9_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_18_科技渐变动态折角标_TechGradientCornerTag_16x9.webm` (`2.2–7.5s`, text: `MODULAR STUDIO OS · ONE ROOM, INFINITE SETS`) | `intro_hook` (`bundle_10`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `1.4s` | `[VO_SLOT_01]` `00:00.9–00:07.4` (Visionary design keynote tone): "一个二十平米的普通房间，如何同时装下财经新闻厅、原木访谈棚、高奢弧形影棚与东方禅意茶室？今天，我们用模块化虚拟置景彻底改写制片物理边界。" |
| **S02** | `00:08.0–00:16.5` (`8.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_02_原木格栅访谈演播厅呼吸灯_WoodSlatBreathLoop_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Loop warm wood-slat interview set with subtle breathing accent light | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_06_三栏竖条手风琴级联遮罩_ThreeStripVerticalAccordion_16x9_4s.mp4` (`8.0–12.0s`) + `l3rd_alpha_10_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_16x9.webm` (`SET 01 · WOOD SLAT INTERVIEW`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:08.6–00:15.8`: "传统实景搭建每换一档栏目就要拆墙重装、重新布光，动辄耗费数周与数十万预算。" |
| **S03** | `00:16.5–00:25.0` (`8.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_03_清水混凝土播客墙暖光扫掠_ConcretePodcastSweep_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Loop architectural concrete podcast set with dynamic warm light sweep | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_11_横屏变形镜头蓝光横扫套件_AnamorphicFlareSweep_16x9_60fps.mp4` @ `16.5s` + `l3rd_alpha_10` (`SET 02 · CONCRETE PODCAST`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_07_商业动能推进_CorporateMomentum_110bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:17.1–00:24.4`: "模块化虚拟影棚把建筑材质、真实色温光影与无缝循环动效封装成即插即用的标准场景母版——上午录深度播客，下午就能切换高奢商业访谈。" |
| **S04** | `00:25.0–00:33.5` (`8.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_05_香槟金无影弧棚柔光漂移_ChampagneCycDrift_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop champagne gold cyclorama studio drifting softly | `l3rd_alpha_16_奢华香槟金细线底板_LuxuryChampagnePlate_16x9.webm` (`25.5–32.5s`, text: `SET 03 · CHAMPAGNE CYCLORAMA`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_04]` `00:25.6–00:32.8`: "每一套场景都预校准了三点柔光漫反射与地平线透视灭点，让前景抠像人物与背景景深自然贴合，彻底告别廉价绿幕悬浮感。" |
| **S05** | `00:33.5–00:42.0` (`8.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_06_新中式雕花格栅禅光流动_ChineseLatticeGlow_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Loop tranquil Chinese lattice sanctuary with flowing warm shadow light | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_12_双开剧场幕布中心揭幕遮罩_DualCurtainTheaterReveal_16x9_4s.mp4` (`33.5–37.5s`) + `l3rd_alpha_08_国风玉翠水墨卷轴标_JadeInkScrollTab_16x9.webm` (`SET 04 · ORIENTAL LATTICE`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_05]` `00:34.1–00:41.4`: "从人文茶话、国风科普到全球财经演播，只需在时间轴里替换一行路径，整间影棚的材质、色温与配套环境声场便同步完成迁移。" |
| **S06** | `00:42.0–00:50.5` (`8.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_10_高端书房暖金散景演播背景_WarmGoldBokehStudio_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Loop prestige executive study with rich warm golden depth bokeh | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_19_聚光圆框追踪指引线_SpotlightPointer_16x9_4s.mp4` (`screen_blend`, highlighting shallow-DOF bokeh falloff) | Hold `tension_build` | `[VO_SLOT_06]` `00:42.6–00:49.8`: "更支持配套 LUT 色彩联动与三维实景俯拍台面，让口播主机位与产品微距特写保持浑然一体的光学基因。" |
| **S07** | `00:50.5–00:59.0` (`8.5s`) | `29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板/rig_24_横屏一主两副多视角演播框_HorizHeroPlus2Side_16x9_4s.mp4` | Loop 3-slot live broadcast rig showcasing simultaneous Hero Set + Data Panel + Overhead Product Plate | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_24_四象限错落入场分屏遮罩_FourQuadrantStaggeredReveal_16x9_4s.mp4` (`50.5–54.5s`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_17_高奢香槟微光蓄势_LuxuryShimmerBuildCutoff_120bpm_4s.wav` (`55.0–59.0s`) | Hold `tension_build` -> clean breath @ `59.0s` | `[VO_SLOT_07]` `00:51.1–00:58.2`: "一套多机位画中画骨架，让三人小团队也能跑出大型卫视级演播厅的日更产能。" |
| **S08** | `00:59.0–01:08.0` (`9.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_15_elastic_pop_bounce_in.json` · Full keynote bloom across holo-science stage + KPI summary | Apply `lut_130`; `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_13_横屏全息激光矩阵扫描套件_HoloLaserGridImpact_16x9_60fps.mp4` @ `59.0s` + `22_infographic_and_data_videos_数据图表与科普动效视频/info_13_三环并列数据占比仪表_TripleRingGauges_16x9_5s.mp4` (`screen_blend`) | `climax_drop` (`bundle_10` full triumphant innovation theme @ `0dB`) | `[VO_SLOT_08]` `00:59.8–01:07.4` (Launch climax): "成本降低百分之八十五，换景耗时从三天缩短至三秒，同时原生兼容横屏中视频与竖屏短视频双画幅。" |
| **S09** | `01:08.0–01:16.0` (`8.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_31_sunlit_art_loft_studio_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Sunlit creative studio loft highlighting human creative freedom | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_18_科技渐变动态折角标_TechGradientCornerTag_16x9.webm` (`68.5–75.2s`, text: `16 VIRTUAL SETS · 24 OVERHEAD PLATES`) | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:08.6–01:15.4`: "十六套无缝循环虚拟影棚、二十四套俯拍产品台面与配套空间混响，现已全部开放离线本地调用。" |
| **S10** | `01:16.0–01:24.0` (`8.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_08_极简科技白棚冷光呼吸墙_CleanTechWhiteWall_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Architectural clean white pull-out framing final slogan | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_25_奢品极简衬线大片_16x9.ass` centered launch motto | `outro_resolve` (`drums` muted; radiant D-major closing chord) | `[VO_SLOT_10]` `01:16.6–01:23.2`: "空间有限，但镜头里的世界，从此无限宽广。" |
| **S11** | `01:24.0–01:32.0` (`8.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_21_横屏赛博霓虹双推荐窗片尾_DualEndcardCyber_16x9_4s.mp4` | Modular Studio launch closing slate (`+4.0s` smooth tail hold) | `[STUDIO_LOGO_SLOT]` · `MODULAR STUDIO ARCHITECTURE · READY TODAY` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_11]` `01:24.8–01:30.6`: "欢迎体验模块化虚拟影棚系统，开启你的下一场创意发布会。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Rapid Set-Swap Showcase**: S02–S06 demonstrate five distinct `19_.../vset_*` seamless loops back-to-back (`Wood Slat -> Concrete -> Champagne Cyc -> Oriental Lattice -> Warm Gold Study`), proving instant set versatility in under 42 seconds.
- **Compiler Pack Binding**: Packaged in `script_pack_10_tech_keynote_launch.json` (`episode_id: "script_40"`).
