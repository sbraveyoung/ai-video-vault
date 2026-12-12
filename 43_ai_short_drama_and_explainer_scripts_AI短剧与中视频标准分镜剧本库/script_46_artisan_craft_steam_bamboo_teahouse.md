# Script 46 — Steam Over the Bamboo Teahouse / 竹林茶舍一壶烟

> **Genre / 题材**: Culinary, Tea & Artisan Craft Micro-Documentary (`9:16` Vertical Craft Essay)  
> **Runtime / 总时长**: `46.0s` (`9` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% empty bamboo tea rooms, woven bamboo overhead plates, steaming celadon tea B-roll, and `[VO_SLOT]` voiceover tracks.

---

## 1. Premise & Structural Arc / 微纪录片立意与三幕结构

- **ZH 梗概**：午后骤雨掠过翠竹林海，一座隐在石阶尽头的木构茶舍静得只剩水声。从竹帘拨开的细微沙响，到炭炉水壶初起鱼眼泡、沸水高冲入盏、茶烟与线香缓慢缠绕，九个呼吸感十足的竖屏镜头带你听见东方茶席最纯粹的时间密度。
- **EN Logline**: A sudden afternoon shower sweeps across emerald bamboo hills, leaving a timber teahouse quiet save for boiling spring water. From parted bamboo blinds to the rising kettle whistle, high-arc celadon pour, and curling incense smoke, nine meditative vertical shots capture the tactile calm of traditional tea craft.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_30_三拍暖烛治愈慢旅拍_Waltz34CandleHealing_45s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_112_禅意竹林翡翠薄雾调_ZenBambooJadeMist.cube` | Intensity `0.74`, `pre_overlays`, rich moss-jade greens & soft parchment whites |
| Evening Warmth LUT (Shots 07–09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_82_京都苔雨幽绿静谧胶片调_KyotoMossRain.cube` | Intensity `0.66`, tranquil wet-cedar twilight balance |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` | `overlay_blend`, opacity `0.16`, loop |
| Foreground Frame | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_01_虚化竹叶四角前景遮挡_BokehBambooCorners_9x16.png` | `alpha_over`, natural bamboo bokeh vignette on S02 & S05 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_32_治愈系手写感柔光淡入_9x16.ass` | Soft airy fade-in lines |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_06_cozy_acoustic_healing.json` (`90 BPM` / `G`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_lead_melody.wav`
- **Ambience & Roomtone (`-23 dB`)**:
  - Full Piece: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav`
- **Voice IR & Closing Sonic Logo**:
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_07_bamboo_tea_pavilion_1.10s.wav` (`8%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_28_空山笛韵纯泛音收束_SereneMountainFluteTimbreOvertoneResolve.wav` @ `42.0s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_82_翠竹林海雾霭石阶古刹_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Mist sliding silently between tall green bamboo stalks | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm` (`0.8–4.4s`, `BAMBOO TEAHOUSE · RAIN HOUR`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_55_竹帘清脆拨开沙沙_BambooCurtainRustlePart.wav` @ `1.2s` | `[VO_SLOT_01]` `00:00.7–00:04.5` (Unhurried, intimate): "山雨刚落进竹林，木檐下的茶席已经烧好了第一壶山泉。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_170_禅意竹林中式茶室空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Gentle breathing hold inside empty timber tea sanctuary | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_01_虚化竹叶四角前景遮挡_BokehBambooCorners_9x16.png` (`alpha_over`, `0.65`) | Switch -> `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_59_雨滴急敲玻璃窗簇响_RaindropWindowGlassTapCluster.wav` @ `6.2s` | `[VO_SLOT_02]` `00:05.6–00:10.0`: "窗外湿冷，屋内却因为炭火与竹席，多出一层温润的干燥感。" |
| **S03** | `00:10.5–00:15.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_148_俯拍禅意竹席茶台斑驳日影微动_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Overhead dappled shadow play across woven bamboo mat | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_01_毛玻璃金句弹入卡片_GlassmorphicQuotePop_9x16.webm` (`11.0–15.0s`, `92°C · FIRST INFUSION`) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_35_金属水壶哨音微升_MetalKettleWhistleRise.wav` @ `11.8s` | `[VO_SLOT_03]` `00:11.1–00:15.0`: "听见铁壶从细碎蟹眼泡转为低沉松风声，水温恰好停在九十二度。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_189_雨窗青瓷热茶袅袅特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Close study of rising tea vapor against rain-beaded glass | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_29_翡翠金丝绸流波扫屏_EmeraldGoldSilkWave_9x16.webm` (`visual_cut_peak_sec` @ `15.5s`) | `tension_build` (`harmony_pad` + `bass` warm lift) + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_21_热茶注入青瓷杯_HotTeaPourCeladonCup.wav` @ `16.3s` | `[VO_SLOT_04]` `00:16.2–00:20.4`: "细水沿杯壁缓缓旋入，嫩芽舒展，白雾在窗光里升起又散开。" |
| **S05** | `00:21.0–00:26.0` (`5.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/plate_04_温润编织竹席禅意茶台_WovenBambooTeaMat_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Calm overhead diagonal slide over fine bamboo weave | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_19_暖调生活奶油圆角标_WarmCreamRoundedBadge_9x16.webm` (`21.6–25.4s`, `SPRING LEAF · SLOW BREW`) | `climax_drop` (full gentle acoustic melody) + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_22_青花瓷茶杯轻落杯碟_PorcelainTeacupOnSaucer.wav` @ `22.4s` | `[VO_SLOT_05]` `00:21.6–00:25.4`: "第一道茶汤清冽带兰香，第二道才显出高山春露的甘厚。" |
| **S06** | `00:26.0–00:31.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_121_古风香炉青烟禅意竹刹_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Silk-like incense smoke floating past bamboo eaves | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/depthmatte_09_下三分之一字幕压暗渐变遮罩_BottomThirdSubtitleScrim_9x16.png` (`0.40`) | Hold `climax_drop` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_01_反向镲片微光抽吸_ReverseCymbalShimmerSuckback_2s.wav` @ `29.4s` | `[VO_SLOT_06]` `00:26.6–00:30.9`: "茶烟与沉香并肩上升，把整座城市的催促隔在十里山路之外。" |
| **S07** | `00:31.5–00:36.5` (`5.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_13_zen_bamboo_tea_room_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Switch to `lut_82`; serene pull-back framing low wooden table | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_13_建筑木纹百叶窗开合_WoodenSlattedBlinds_9x16.webm` (`visual_cut_peak_sec` @ `31.5s`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_07]` `00:32.1–00:35.9`: "饮茶最动人的从来不是器具贵贱，而是心甘情愿慢下来的二十分钟。" |
| **S08** | `00:36.5–00:41.5` (`5.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_07_lantern_riverside_tea_dock_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Dusk lantern reflections shivering on tea-dock river | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_32_治愈系手写感柔光淡入_9x16.ass` | `outro_resolve` (`drums` muted, acoustic tail) | `[VO_SLOT_08]` `00:37.0–00:40.9`: "雨停时，檐角灯笼亮起，溪水正把余温带往山脚。" |
| **S09** | `00:41.5–00:46.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_12_柔和光晕治愈收尾底卡_HealingGlowOutro_9x16_4.5s.mp4` | Warm soft-glow healing outro bumper | `TEA CRAFT SERIES · STILLNESS IN STEAM` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_28_空山笛韵纯泛音收束_SereneMountainFluteTimbreOvertoneResolve.wav` @ `42.0s` | `[VO_SLOT_09]` `00:42.2–00:45.2`: "今日一壶，留给竹风与自己。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Sensory Foley Progression**: Chains `foley_55` (bamboo blinds) -> `foley_59` (rain on glass) -> `foley_35` (kettle rise) -> `foley_21` (hot tea pour) -> `foley_22` (porcelain set down) for immersive ASMR craft storytelling.
- **Compiler Pack Binding**: Packaged in `script_pack_12_culinary_tea_artisan_craft.json` (`episode_id: "script_46"`).
