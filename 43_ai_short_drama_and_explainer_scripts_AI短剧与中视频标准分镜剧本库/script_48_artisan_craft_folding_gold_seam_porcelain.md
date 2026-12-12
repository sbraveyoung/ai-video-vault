# Script 48 — Folding the Gold-Seam Porcelain / 金缮修瓷：裂痕生金

> **Genre / 题材**: Culinary, Tea & Artisan Craft Micro-Documentary (`9:16` Vertical Craft Essay)  
> **Runtime / 总时长**: `52.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% walnut craft desks, kintsugi gold-porcelain macro inserts, hourglass sand B-roll, and `[VO_SLOT]` voiceover tracks.

---

## 1. Premise & Structural Arc / 微纪录片立意与三幕结构

- **ZH 梗概**：一只陪伴三代人的青瓷花瓶跌落成七片，与其掩藏残缺，不如以天然大漆、糯米糊与二十四开赤金粉沿裂纹重新接骨描金。十个克制而富哲思的器物微距镜头，见证破碎如何经由数周阴干与反复打磨，长出独一无二的金色年轮。
- **EN Logline**: When an heirloom celadon vase fractures into seven shards, natural tree lacquer, rice paste, and brushed 24k gold dust honor every break rather than hiding it. Ten contemplative vertical craft shots trace weeks of curing, polishing, and gilding—turning breakage into luminous permanence.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_30_三拍暖烛治愈慢旅拍_Waltz34CandleHealing_45s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_80_暖金人文纪录片平衡色调_GoldenDocumentaryBalance.cube` | Intensity `0.74`, `pre_overlays`, tactile walnut warmth & luminous gold glint |
| Gold-Seam Finale LUT (Shots 07–10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_99_香槟鎏金高奢柔和光泽调_ChampagneLuxuryGlow.cube` | Intensity `0.68`, museum-grade specular sheen along gilded seams |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` | `overlay_blend`, opacity `0.18`, loop |
| Maple Depth Accent | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_07_秋日红枫虚化边角前景_AutumnMapleBokeh_9x16.png` | `alpha_over`, quiet seasonal warmth on S08 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass` | Warm gilded serif lines |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM` / `C`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_lead_melody.wav`
- **Ambience & Roomtone (`-24 dB`)**:
  - Full Piece: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_31_sunlit_art_loft_studio_30s.wav`
- **Voice IR & Closing Sonic Logo**:
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav` (`8%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_25_水墨卷轴醒木与竖琴_InkScrollWarmWoodenClapperHarp.wav` @ `48.0s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_217_胡桃木手作俯拍桌面缓推滑轨_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Center `9:16` glide across warm walnut restoration workbench | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`0.8–4.4s`, `KINTSUGI · GOLD SEAM CRAFT`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_24_碎玻璃渣轻响滑落_GlassShardsSettlingTrickle.wav` @ `0.5s` | `[VO_SLOT_01]` `00:00.7–00:04.4` (Gentle reflective tone): "当一只传世青瓷意外跌碎，现代修复想抹去裂痕，而金缮选择把它点亮。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/plate_01_暖胡桃木手作俯拍桌面_WalnutCraftDesk_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Overhead wood-grain canvas staging seven dry-fit shards | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_15_三要点极简清单展板_ThreePointChecklistReveal_9x16.webm` (`5.6–9.6s`, `01 LACQUER · 02 CURE · 03 GOLD`) | Switch -> `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_37_丝绸桌布拂动展开_SilkTableclothRustleSweep.wav` @ `6.0s` | `[VO_SLOT_02]` `00:05.6–00:09.9`: "先用生漆调和瓦灰与糯米糊，一毫米一毫米对齐七块瓷片的断面。" |
| **S03** | `00:10.5–00:16.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_191_水晶沙漏流沙微距特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro falling golden grains signifying 21-day humid cure | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass` | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:11.0–00:15.4`: "大漆在干燥空气里不会凝固，必须放进恒湿阴室，安静等待三周聚合。" |
| **S04** | `00:16.0–00:21.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_149_俯拍暖阳亚麻布艺台面自然晨光_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Morning sunlight warming woven linen polishing surface | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_09_液态拉丝鎏金缎带_LiquidGoldRibbonSweep_9x16.webm` (`visual_cut_peak_sec` @ `16.0s`) | `tension_build` (`harmony_pad` strings lift gently) | `[VO_SLOT_04]` `00:16.6–00:20.9`: "阴干之后再用细炭水磨平整，直到指尖抚过接口，再也摸不出高低。" |
| **S05** | `00:21.5–00:27.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_33_流金丝绸微距粒子奢华_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Molten-gold dust drifting like fine 24k powder on lacquer | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `25.0s` | Hold `tension_build` | `[VO_SLOT_05]` `00:22.1–00:26.4`: "最屏息的一步，是在半干的朱漆细线上，用丝绵轻轻扫入赤金粉。" |
| **S06** | `00:27.0–00:33.0` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_230_金缮修复青瓷古瓶微距特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Reveal of gilded gold seams gleaming along celadon curve | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_11_鎏金编辑分割线金句显影_GoldEditorialDividerReveal_9x16.webm` (`27.6–31.6s`, `FRACTURE BECOMES LINEAGE`) | `climax_drop` (soaring piano & strings) + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_22_青花瓷茶杯轻落杯碟_PorcelainTeacupOnSaucer.wav` @ `27.8s` | `[VO_SLOT_06]` `00:27.6–00:32.4` (Luminous): "刹那之间，原本脆弱的伤痕长成一道金色脉络，像闪电定格在山岚之上。" |
| **S07** | `00:33.0–00:38.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_21_kintsugi_gold_porcelain_vase_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Switch to `lut_99`; museum stillness holding finished kintsugi vase | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`33.6–37.8s`, `24K GOLD · TREE LACQUER`) | Hold `climax_drop` | `[VO_SLOT_07]` `00:33.6–00:37.9`: "它不再是出厂时千篇一律的完美器皿，而是世间唯一带着记忆重生的孤品。" |
| **S08** | `00:38.5–00:43.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_37_深红枫叶禅意雨滴庭院_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Raindrops resting on autumn crimson maple in courtyard | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_07_秋日红枫虚化边角前景_AutumnMapleBokeh_9x16.png` (`0.55`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_08]` `00:39.0–00:42.9`: "万事万物都会经历磨损与裂隙，关键在于我们如何安放它们。" |
| **S09** | `00:43.5–00:48.0` (`4.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_14_crystal_hourglass_sand_macro_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Soft pull back as golden grains settle | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_09_液态拉丝鎏金缎带_LiquidGoldRibbonSweep_9x16.webm` (`visual_cut_peak_sec` @ `43.5s`) | `outro_resolve` (`drums` muted, serene C-major chord) | `[VO_SLOT_09]` `00:44.0–00:47.4`: "裂痕从不是终点，而是光透进来的地方。" |
| **S10** | `00:48.0–00:52.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_02_黑金流光高奢章节卡_BlackGoldChapter_9x16_4s.mp4` | Black-gold museum craft closing card | `CRAFT ARCHIVE · GOLD SEAM PORCELAIN` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_25_水墨卷轴醒木与竖琴_InkScrollWarmWoodenClapperHarp.wav` @ `48.0s` | `[VO_SLOT_10]` `00:48.5–00:51.4`: "以金补缺，岁月生辉。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Liquid Gold Transitions**: `alpha_trans_09_液态拉丝鎏金缎带_LiquidGoldRibbonSweep_9x16.webm` echoes the actual kintsugi lacquer-gilding brushstroke visually at S04 and S09.
- **Compiler Pack Binding**: Packaged in `script_pack_12_culinary_tea_artisan_craft.json` (`episode_id: "script_48"`).
