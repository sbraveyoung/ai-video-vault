# Script 19 — Porcelain Craftsmanship Heritage / 窑火青瓷造物志

> **Genre / 题材**: Luxury E-Commerce & Commercial Storytelling (`9:16` Vertical Oriental Craft Brand Film)  
> **Runtime / 总时长**: `44.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely ancient porcelain kiln courtyards, ember fire, celadon teacups, kintsugi gold-seamed porcelain vases, moss riverstone podiums, and `[VO_SLOT]` artisan narration.

---

## 1. Premise & Structural Arc / 创意概念与节奏结构

- **ZH 创意简述**：新中式高定器物品牌短片，以“泥、水、火、釉、器”五重造物哲学串起四十余秒东方美学叙事。镜头从山间翡翠苔石与窑场庭院起步，经一千三百度窑火余烬淬炼，最终定格在雨滴相伴的青瓷茶盏与金缮瓷瓶之上——不炫耀价格，而以千锤百炼的时间密度建立溢价心智。
- **EN Creative Concept**: An artisanal heritage commercial tracing five elements of fine celadon craft—earth, spring water, kiln fire, mineral glaze, and timeless vessel. Moving from emerald riverstones and traditional kiln courtyards through glowing embers into rain-steamed celadon and gallery-lit porcelain, it builds luxury desire through tactile patience.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_10_高奢商业广告成套配乐包_LuxuryCommercialKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_02_古风仙侠温润胶片_GuofengWarmJade.cube` | Intensity `0.78`, luminous jade-celadon glaze & warm kiln amber |
| Gallery Hero LUT (Shots 08–09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_107_高奢大理石杂志冷白调_LuxuryMarbleEditorial.cube` | Intensity `0.70`, museum-grade specular precision |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` | `overlay_blend`, opacity `0.18` |
| Ink-Wipe Transition | `03_transitions_视频转场/trans_101_水墨晕染蔓延遮罩_InkBleedBloom_LumaMatte_9x16.mp4` | Organic glaze-flow wipe between kiln fire & finished porcelain |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass` | Refined classical serif in lower safe zone |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json` (`80 BPM` / `Am` — stately modern-oriental pacing!)
- **Ambience & Space**:
  - Zen Tea Pavilion & Rain (`-23 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav`
  - Museum Marble Gallery (`-25 dB`, Shots 08–10): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav`
  - Reverb IR for contemplative `[VO_SLOT]` voiceover: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_07_bamboo_tea_pavilion_1.10s.wav` (`10%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/pro_podium_05_emerald_moss_riverstone_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Tactile drift across damp moss & smooth mineral riverstone | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_11_泼墨金箔惊雷画卷展开_InkGoldScrollUnfurl_9x16_3s.mp4` (`screen_blend`, `0.0–2.5s`, `0.55` opacity) | `intro_hook` (`bundle_02`) + `scape_13` subtle mountain hush | `[VO_SLOT_01]` `00:00.7–00:04.1` (Calm, dignified craft narrator): "一块山间高岭土，要历经七十二道无声工序，才能学会盛住一捧春雨。" |
| **S02** | `00:04.5–00:09.0` (`4.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_18_traditional_porcelain_kiln_courtyard_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Center `9:16` crop gliding past stacked bisque ceramics & brick kiln courtyard | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm` (`5.0–8.5s`, text: `古法柴窑 · 七十二道工序`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:05.0–00:08.5`: "揉泥、拉坯、利坯、阴干——急不得半分，也省不得一刻。" |
| **S03** | `00:09.0–00:13.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_121_古风香炉青烟禅意竹刹_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Rising tendrils of pale kiln smoke drifting against dark timber | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass` burns verse line | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:09.5–00:13.0`: "入窑一色，出窑万彩，真正的釉色全交给火焰与时间做主。" |
| **S04** | `00:13.5–00:18.0` (`4.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_20_glowing_fireplace_embers_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Vertical crop pulsing gently over `1310°C` incandescent kiln embers | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` (`screen_blend`, `0.28`) | `tension_build` (`drums 0dB`, `bass 0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_17_高奢香槟微光蓄势_LuxuryShimmerBuildCutoff_120bpm_4s.wav` (`14.0–18.0s`) | `[VO_SLOT_04]` `00:14.0–00:17.3`: "一千三百一十度松木柴火连续烧炼三天三夜，矿石釉浆融化为玉。" |
| **S05** | `00:18.0–00:22.5` (`4.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_09_steaming_celadon_teacup_rain_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Hero vertical tilt across translucent rain-washed celadon tea cup | `03_transitions_视频转场/trans_101_水墨晕染蔓延遮罩_InkBleedBloom_LumaMatte_9x16.mp4` @ `18.0s` | `climax_drop` (`bundle_02` warm full orchestral bloom @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `18.0s` | `[VO_SLOT_05]` `00:18.6–00:22.0`: "开窑刹那，雨过天青——冰裂细纹发出如玉磬般的清脆轻鸣。" |
| **S06** | `00:22.5–00:27.0` (`4.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_13_zen_bamboo_tea_room_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Slow meditative push across sunlit tatami & bamboo tea alcove | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_11_双开剧场幕布中心揭幕遮罩_DualCurtainTheaterReveal_9x16_4s.mp4` (`22.5–26.0s`) | `dialogue_voice_pocket` (serene tea-room stillness) | `[VO_SLOT_06]` `00:23.0–00:26.5`: "置茶一盏，不炫其华，只让掌心的温热与器物的清润彼此应和。" |
| **S07** | `00:27.0–00:31.5` (`4.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_21_kintsugi_gold_porcelain_vase_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro focus glide tracing 24k gold seam across matte porcelain vessel | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`27.5–31.0s`, text: `限量典藏 · 一器一编号`) | `tension_build` gentle swell | `[VO_SLOT_07]` `00:27.5–00:31.0`: "哪怕流年留痕，以大漆描金修补，器物依然愈久弥珍。" |
| **S08** | `00:31.5–00:36.0` (`4.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_15_竖屏艺术画廊射灯微尘光_GallerySpotDust_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Museum spotlight beam illuminating dust motes over central display pedestal | Switch to `lut_107_高奢大理石杂志冷白调_LuxuryMarbleEditorial.cube`; swap bed -> `scape_21` gallery air | `climax_drop` serene final chord | `[VO_SLOT_08]` `00:32.0–00:35.5`: "天青造物典藏系列——让千年窑火，成为案头日常。" |
| **S09** | `00:36.0–00:40.0` (`4.0s`) | `08_broll_videos_动态自然空镜视频/broll_125_日系淡蓝水晶展台柔光慢镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Pale celadon crystal plinth glowing cleanly for gift-box overlay | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_17_鎏金双段信息标注锚点_CalloutPinGold_9x16_4s.mp4` (`screen_blend`) | `outro_resolve` (`drums` muted; lingering strings) | `[VO_SLOT_09]` `00:36.5–00:39.5`: "每件作品均附窑口火印与匠人收藏证书。" |
| **S10** | `00:40.0–00:44.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_05_古风朱印水墨转章卡_InkSealChapterWipe_9x16_4.5s.mp4` | Trim `4.0s` vermilion seal heritage endcard | `[LOGO_SLOT]` · `窑火青瓷 · 敬请鉴赏` | `outro_resolve` fade-out `1.2s` | `[VO_SLOT_10]` `00:40.5–00:43.2`: "点击预约本期开窑限量席位。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Element Progression**: Notice the intentional color arc across the five crafting stages: mossy jade (`S01`) -> kiln terracotta (`S02`) -> incandescent ember red (`S04`) -> rain-washed celadon (`S05–S07`) -> bright museum gallery stone (`S08–S09`).
- **Compiler Pack Binding**: Packaged in `script_pack_05_luxury_commercial.json` (`episode_id: "script_19"`).
