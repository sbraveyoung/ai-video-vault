# Script 25 — Physics of Light & Optical Prisms / 光的色散与棱镜光学史

> **Genre / 题材**: Science, Architecture & History Documentary (`16:9` Widescreen Science Docu)  
> **Runtime / 总时长**: `124.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely optical prisms, sunlight caustics on water, holo science rings, cleanroom optical benches, spectral dispersion overlays, and `[VO_SLOT]` science documentary narration.

---

## 1. Premise & Structural Arc / 纪录片主线与章节结构

- **ZH 内容主线**：看似透明无色的阳光，究竟藏着怎样的电磁秘密？本片从一块静置在暗室里的三角玻璃棱镜出发，沿着“白光分解—不同波长的折射速率差异—水下焦散与大气散射—现代光纤与天文光谱学”四重阶梯，用极富诗意的光学实景与激光扫描叠加层，把十七世纪以来改变人类视野的色散物理学拍成一部光影交响诗。
- **EN Documentary Arc**: What hidden spectrum lives inside seemingly colorless daylight? Beginning with a glass prism splitting a narrow sunbeam, this 124-second science documentary journeys through wavelength-dependent refractive indices, underwater light caustics, atmospheric twilight scattering, and modern spectroscopy—pairing poetic natural light with laser-optics HUDs.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与光学质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_08_纪录片清澈蓝天高透_CrispNatureDaylight.cube` | Intensity `0.68`, crystal-clear optical neutrality & pure spectrum hues |
| Lab Optics LUT (Shots 04, 09–10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` | Intensity `0.72` |
| Prism Edge Dispersion FX | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_08_宽银幕棱镜色散光棱_PrismEdgeDispersion_16x9.mp4` | `screen_blend`, opacity `0.38` on Shots 01, 03 & 10 |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` | `overlay_blend`, opacity `0.15` |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass` | Bilingual physics terminology captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json` (`104 BPM` / `F` / `30.0s` loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_lead_melody.wav`
- **Ambience & Space**:
  - Quiet Lecture Hall & Optical Lab (`-26 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_11_university_classroom_sunset_30s.wav` (Shots 01–04) -> `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav` (Shots 05–10).
  - External `[VO_SLOT]` Documentary Booth IR: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`6%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.0` (`9.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Meditative push into glass prism fanning white ray into crisp rainbow | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_02_棱镜碎裂传送门爆发_GlassPrismBurst_16x9_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_02_极简白金双栏字幕条_EditorialWhiteGold_16x9.webm` (`2.2–8.2s`, text: `OPTICS · 光的色散与棱镜物理学`) | `intro_hook` (`bundle_11`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `1.2s` | `[VO_SLOT_01]` `00:00.9–00:08.3` (Curious, luminous science narrator): "几个世纪以来，人们一直以为纯白日光是最单一的元素，彩虹只是玻璃本身染上的颜色——直到一块简单的三棱镜改写了整个光学史。" |
| **S02** | `00:09.0–00:19.0` (`10.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_11_university_classroom_sunset_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Golden sunset shafts cutting across empty classic lecture desks | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_11_章节片头卡片PART01_ChapterPart01_16x9_4s.mp4` (`screen_blend`, `9.0–12.5s`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) + `scape_11` warm hush | `[VO_SLOT_02]` `00:09.8–00:18.2`: "在一间遮住窗帘的暗室里，仅仅开出一道毫米级缝隙让日光穿过两块串联棱镜，第二块棱镜竟无法把单色红光再次拆散。" |
| **S03** | `00:19.0–00:30.0` (`11.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Loop luminous science rings symbolizing electromagnetic wave spectrum | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_08_宽银幕棱镜色散光棱_PrismEdgeDispersion_16x9.mp4` (`screen_blend`, `0.38`) + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_20_浮空磨砂数据卡片框_GlassmorphicDataCardBox_16x9.webm` (`380 nm – 750 nm`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:19.8–00:29.2`: "这证明色彩并非玻璃的魔法，而是白光天生就由波长从三百八十到七百五十纳米的无数电磁波共同编织而成。" |
| **S04** | `00:30.0–00:41.0` (`11.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_12_chemistry_research_lab_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Optical bench perspective illustrating refractive index deceleration | Apply `lut_111`; `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_18_赛博光学深度激光扫描网_OpticalDepthLaserGrid_16x9_4s.mp4` (`screen_blend`, `0.42`) | `tension_build` (`drums 0dB`, `bass 0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_04_现代科技科普_TechExplainer_100bpm_low_subkick.wav` | `[VO_SLOT_04]` `00:30.8–00:40.2`: "为什么不同颜色会分开？因为光在真空里步调一致，但一闯入石英或玻璃介质，短波蓝紫光与原子电子相互作用更剧烈，减速更明显，偏折角也最大。" |
| **S05** | `00:41.0–00:52.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_46_碧波水面阳光焦散波光_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Loop shimmering solar caustics dancing across clear water surface | Restore `lut_08`; `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_22_正弦液态波浪分屏遮罩_SinusoidalLiquidDivider_16x9_4s.mp4` (`41.0–45.0s`) | Hold `tension_build` | `[VO_SLOT_05]` `00:41.8–00:51.2`: "大自然本身就是一座宏伟的光学实验室：每一次波纹起伏，曲面水体都在扮演成千上万枚移动透镜，把阳光聚焦成游动的焦散网格。" |
| **S06** | `00:52.0–01:03.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_64_深海蓝金光线水下焦散_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Loop deep underwater sun rays showing selective red-wavelength absorption | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_02_极简白金双栏字幕条_EditorialWhiteGold_16x9.webm` (`52.5–62.0s`, text: `水下衰减 · 红光率先消失`) | `dialogue_voice_pocket` (serene aquatic pause) | `[VO_SLOT_06]` `00:52.8–01:02.2`: "潜入水下十米，长波红光几乎已被水分子吸收殆尽，唯有穿透力更强的青蓝光一路直抵深处——这是自然界最直观的光谱过滤器。" |
| **S07** | `01:03.0–01:14.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_11_高原镜面盐湖晚霞光晕_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop vast highland mirror-lake twilight scattering | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_14_横屏宽银幕史诗黑金片头卡_EpicGoldChapter_16x9_4.5s.mp4` (`63.0–67.0s`, text: `PART 02 · 大气散射与宇宙指纹`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_07]` `01:04.5–01:13.2`: "抬起头看傍晚的天空，斜射日光穿越更厚的大气层，蓝光沿途被瑞利散射滤净，留给盐湖地平线的便只剩醇厚炽烈的晚霞红金。" |
| **S08** | `01:14.0–01:25.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_43_纯白未来实验室全息网格_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop ultra-clean photonics grid representing fiber-optic WDM multiplexing | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_16_青光折线目标指引标注_CalloutPointerCyan_16x9_4s.mp4` (`screen_blend`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_08]` `01:14.8–01:24.2`: "今天，色散原理早已走出实验室：一根比发丝还细的光纤，正是靠波分复用技术让上百种不同波长的光互不干扰地并行奔跑。" |
| **S09** | `01:25.0–01:36.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_119_宽银幕235极光银河星云宇宙_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Loop galactic starfield representing astronomical absorption-line spectroscopy | Apply `lut_111`; `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_04_历史时间轴脉冲标尺_TimelineScrubberRuler_16x9_4s.mp4` (`screen_blend`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `94.0s` | Hold `tension_build` crescendo | `[VO_SLOT_09]` `01:25.8–01:35.2`: "更不可思议的是，当我们把几百万光年外的星光送入高精度光栅，光谱里细微的黑色吸收暗线，就像条形码一样暴露了恒星的元素配方。" |
| **S10** | `01:36.0–01:48.0` (`12.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Return full circle to crystal prism splitting pure beam | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_08_宽银幕棱镜色散光棱_PrismEdgeDispersion_16x9.mp4` + `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_11_横屏变形镜头蓝光横扫套件_AnamorphicFlareSweep_16x9_60fps.mp4` @ `96.0s` | `climax_drop` (`bundle_11` full soaring horizon orchestra @ `0dB`) | `[VO_SLOT_10]` `01:36.8–01:47.2` (Poetic scientific climax): "人类从未踏足过遥远的星云，却仅凭一块玻璃折射出的七色光谱，就读懂了整个宇宙的化学身世。" |
| **S11** | `01:48.0–01:57.0` (`9.0s`) | `08_broll_videos_动态自然空镜视频/broll_24_云端群山日出流金光束_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Loop golden crepuscular sunbeams fanning above mountain clouds | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass` closing philosophical line | `outro_resolve` (`drums` muted; radiant warm F-major chord) | `[VO_SLOT_11]` `01:48.8–01:56.2`: "每一次凝视阳光，其实都在凝视宇宙寄给地球的最长一封信。" |
| **S12** | `01:57.0–02:04.0` (`7.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_24_横屏终章宿命宏大落幕底卡_SeasonFinaleOutro_16x9_5s.mp4` | Grand documentary outro (`+2.0s` smooth decay) | Series caption: `科学纪录片 · 下期：古石穹顶的建筑声学密码` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_12]` `01:57.8–02:02.8`: "下期我们走进千年石砌穹顶，聆听看不见的声波建筑学。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Visual Symmetry**: Open (S01) and climax (S10) on `insert_22_optical_prism_rainbow_beam_16x9.png` enhanced with `camfx_08_宽银幕棱镜色散光棱_PrismEdgeDispersion_16x9.mp4` to frame the entire 2-minute scientific arc around one unforgettable optical image.
- **Compiler Pack Binding**: Packaged in `script_pack_07_science_arch_history_docu.json` (`episode_id: "script_25"`).
