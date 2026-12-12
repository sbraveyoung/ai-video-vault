# Script 53 — Geometry of Suzhou Moon-Gates / 苏州园林月洞门的框景几何

> **Genre / 题材**: Architectural & Urban Space Essay (`16:9` Widescreen Spatial Documentary)  
> **Runtime / 总时长**: `102.0s` (`11` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% Jiangnan water-town bridges, moon-gate silhouettes, carved lattice screens, day-to-night timelapses, and `[VO_SLOT]` essay narration.

---

## 1. Premise & Structural Arc / 建筑影像散文大纲与结构

- **ZH 梗概**：在寸土寸金的江南老城里，造园匠师如何把千里山水折进半亩白墙灰瓦？答案藏在一扇扇圆满的月洞门、冰裂纹漏窗与折线回廊里。十一个从容舒缓的宽银幕镜头，以光学取景器的眼光拆解古典园林的框景、借景、透景与昼夜光影编排。
- **EN Logline**: How did classical Jiangnan builders fold mountain-and-water vastness into half-acre walled gardens? Eleven serene widescreen essay shots decode the spatial geometry of circular moon-gates, carved lattice apertures, deflected sightlines, and dusk shadow theater as early architectural cinematography.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_38_横屏九十秒三幕东方美学纪录_Guofeng3ActDocumentary_90s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`.

---

## 2. Look, Color & Visual System Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_48_水墨青黛低饱和淡雅_InkWashCyanSlateMuted.cube` | Intensity `0.68`, `pre_overlays`, restrained Jiangnan whitewash & slate-tile balance |
| Evening Courtyard LUT (Shots 07–10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_02_古风仙侠温润胶片_GuofengWarmJade.cube` | Intensity `0.64`, warm lantern & water-reflection dusk |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` | `overlay_blend`, opacity `0.16`, loop |
| Architectural Framing Layers | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_17_中式园林月亮门剪影前景_MoonGateSilhouette_16x9.png` + `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_16_古风回纹雕花木格窗前景_AncientLatticeWindow_16x9.png` | `alpha_over`, authentic foreground aperture depth |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` | Fine architectural documentary typography |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json` (`80 BPM` / `Am pentatonic`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_lead_melody.wav`
- **Ambience & Voice IR**:
  - Courtyard Rain & Bamboo (`-24 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav`
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_15_ancient_palace_courtyard_2.90s.wav` (`7%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_21_古筝五声清越扫弦_GuzhengPentatonicSweepingGlissando.wav` @ `97.8s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.0` (`9.0s`) | `08_broll_videos_动态自然空镜视频/broll_09_江南烟雨石桥流云细雨_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Mist-draped stone arch bridge opening Jiangnan spatial study | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_08_国风玉翠水墨卷轴标_JadeInkScrollTab_16x9.webm` (`1.2–8.2s`, `ARCHITECTURAL ESSAY · MOON-GATE GEOMETRY`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_33_水滴回响坠入石潭_WaterDropletsEchoStonePool.wav` @ `1.5s` | `[VO_SLOT_01]` `00:00.8–00:08.3` (Poetic essay narrator): "如果说西方古典建筑把轴线交给一目了然的宏大广场，那么江南造园匠师，则把整座天地装进了一枚圆形画框。" |
| **S02** | `00:09.0–00:18.5` (`9.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_22_moongate_snowy_plum_garden_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Crop circular moon-gate framing plum & stone beyond | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_17_中式园林月亮门剪影前景_MoonGateSilhouette_16x9.png` (`alpha_over`) + `01_images_图片素材/overlays_UI贴纸与字幕条_透明PNG/ui_27_黄金螺旋构图参考线_1920x1080.png` (`0.35`) | Switch -> `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_44_沉重宫殿木门吱呀开_HeavyTimberPalaceDoorCreak.wav` @ `9.8s` | `[VO_SLOT_02]` `00:09.6–00:17.8`: "月洞门没有门扇，只是一道精准切开粉墙的圆孔。它的直径通常控制在两米二到两米六，恰好贴合人眼最舒展的视野弧度。" |
| **S03** | `00:18.5–00:28.0` (`9.5s`) | `08_broll_videos_动态自然空镜视频/broll_17_侘寂茶室竹影温暖晨光_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Shifting morning bamboo silhouettes across plaster wall | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_20_古风水墨卷轴字幕展开_AncientInkScrollUnfurl_16x9.webm` (`19.5–26.8s`, `KUANGJING · ARCHITECTURAL FRAMING`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:19.1–00:27.2`: "园林最妙的手法叫框景：粉墙把四周杂乱街市干净裁剪，只留下墙外一枝翠竹、半角飞檐与流动的晨光。" |
| **S04** | `00:28.0–00:38.0` (`10.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_06_新中式雕花格栅禅光流动_ChineseLatticeGlow_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Flowing light shifting behind carved timber screens | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_02_中式雕花宫门对开_ChinesePalaceDoors_16x9.webm` (`visual_cut_peak_sec` @ `28.0s`) + `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_16_古风回纹雕花木格窗前景_AncientLatticeWindow_16x9.png` | `tension_build` (`bass` & gentle plucked string lift) | `[VO_SLOT_04]` `00:28.7–00:37.2`: "紧接着是漏窗与雕花格栅——它们既阻挡脚步，又不隔绝清风与视线，让相邻两重院落若隐若现、彼此呼吸。" |
| **S05** | `00:38.0–00:47.5` (`9.5s`) | `08_broll_videos_动态自然空镜视频/broll_66_江南烟雨石桥水墨飞白_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Ink-wash architectural rhythm across crooked bridge spans | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_06_三栏竖条手风琴级联遮罩_ThreeStripVerticalAccordion_16x9_4s.mp4` (`38.5–42.5s`) | Hold `tension_build` | `[VO_SLOT_05]` `00:38.6–00:46.8`: "匠师还刻意打断直线路径，用九曲桥与折廊拉长步行时间，让半亩院子走出了移步换景的电影剪辑节奏。" |
| **S06** | `00:47.5–00:57.5` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_211_侘寂茶室白昼暖阳转深夜烛影延时_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Same-angle daylight-to-candlelight timelapse in courtyard tea room | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_08_国风玉翠水墨卷轴标_JadeInkScrollTab_16x9.webm` (`48.5–56.0s`, `SUNDIAL SHADOW CHOREOGRAPHY`) | `climax_drop` (lush pentatonic strings swelling smoothly) | `[VO_SLOT_06]` `00:48.1–00:56.8` (Wonder-filled): "白墙因此成了天然银幕：正午投下竹叶碎影，黄昏染上橘红斜阳，深夜则映出窗棂内一豆烛光。" |
| **S07** | `00:57.5–01:07.0` (`9.5s`) | `08_broll_videos_动态自然空镜视频/broll_137_同机位延时江南水巷白昼转夜雨暖灯_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Switch to `lut_02`; canal transition from rain daylight to warm lanterns | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_08_水墨豪放斜扫笔触_SumiInkBrushCurtain_16x9.webm` (`visual_cut_peak_sec` @ `57.5s`) | Hold `climax_drop` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_59_雨滴急敲玻璃窗簇响_RaindropWindowGlassTapCluster.wav` @ `58.5s` | `[VO_SLOT_07]` `00:58.2–01:06.2`: "甚至连天气也是建筑材料——一阵细雨打湿青砖与芭蕉，整座园林的明暗反差与回声质地便立刻切换成另一出戏。" |
| **S08** | `01:07.0–01:16.5` (`9.5s`) | `08_broll_videos_动态自然空镜视频/broll_80_荷塘月色古典水榭萤火_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Moonlit water pavilion reflecting dark timber roof curves | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_02_毛玻璃金句弹入卡片_GlassmorphicQuotePop_16x9.webm` (`68.0–75.0s`, `BORROWED LANDSCAPE · WATER MIRROR`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_08]` `01:07.6–01:15.8`: "水面把天空拉低到脚边，使狭长庭院瞬间获得双倍纵深；远处的宝塔与云影，也被悄悄借进自家池塘。" |
| **S09** | `01:16.5–01:26.0` (`9.5s`) | `08_broll_videos_动态自然空镜视频/broll_75_桂林喀斯特山水晨雾倒影_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Natural limestone peaks echoing stacked garden rockeries | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` | Hold `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:17.1–01:25.2`: "当代极简博物馆和电影摄影师至今仍在向月洞门取经——因为限制视野，恰恰是释放想象力最精准的杠杆。" |
| **S10** | `01:26.0–01:35.0` (`9.0s`) | `08_broll_videos_动态自然空镜视频/broll_49_水墨青绿淡雾晕染意境_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Ink-and-jade mist dissolving gently into quiet negative space | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_17_中式园林月亮门剪影前景_MoonGateSilhouette_16x9.png` | `outro_resolve` (`drums` muted, serene Am pentatonic tail) | `[VO_SLOT_10]` `01:26.6–01:34.2`: "一圆洞开，天地入画。穿过这扇门，脚步慢了，世界便大了。" |
| **S11** | `01:35.0–01:42.0` (`7.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_17_横屏古风宣纸朱印转章卡_InkSealChapterWipe_16x9_4.2s.mp4` | Classical Xuan-paper & seal closing slate (`loop` 7s) | `URBAN SPACE SERIES · SUZHOU GEOMETRY` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_21_古筝五声清越扫弦_GuzhengPentatonicSweepingGlissando.wav` @ `97.8s` | `[VO_SLOT_11]` `01:35.6–01:41.0`: "建筑空间影像散文，下期我们走进哥特石拱穹顶的声学奇迹。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Physical Aperture Framing**: Layers `fg_17_中式园林月亮门剪影前景_MoonGateSilhouette_16x9.png` and `fg_16_古风回纹雕花木格窗前景_AncientLatticeWindow_16x9.png` directly over live B-roll to visually demonstrate Kuangjing (框景) without diagrams.
- **Compiler Pack Binding**: Packaged in `script_pack_14_architecture_urban_space.json` (`episode_id: "script_53"`).
