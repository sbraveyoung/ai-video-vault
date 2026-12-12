# Script 45 — Celadon Kiln Dawn / 晨雾青瓷开窑记

> **Genre / 题材**: Culinary, Tea & Artisan Craft Micro-Documentary (`9:16` Vertical Craft Essay)  
> **Runtime / 总时长**: `48.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% atmospheric kiln architecture, glowing embers, celadon macro inserts, mountain mist B-roll, and `[VO_SLOT]` voiceover windows.

---

## 1. Premise & Structural Arc / 微纪录片立意与三幕结构

- **ZH 梗概**：山谷拂晓五点十五分，龙窑历经七十二小时柴烧与慢冷，窑门砖缝间仍透着余温。随着晨雾穿过翠竹台阶，一只经历一千三百度还原焰淬炼的青瓷茶盏终于亮相——雨过天青的釉面在细微开片声中苏醒，把山岚、松灰与火候凝成掌心温润。
- **EN Logline**: At 05:15 in a mist-draped mountain valley, seventy-two hours of pine-wood reduction firing finally cool behind brick kiln arches. As dawn light drifts through bamboo mist, a jade-celadon teacup reveals translucent crackle glaze forged by clay, ash, and fire—told entirely through sensory spaces and macro craft textures.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_10_治愈慢生活96BPM昼夜柔光旅拍_Healing96SlowLife_60s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_02_古风仙侠温润胶片_GuofengWarmJade.cube` | Intensity `0.72`, `pre_overlays`, celadon jade midtones & warm dawn skin-free highlights |
| Mist Accent LUT (Shots 06–09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_98_烟雨翠竹新中式水墨影调_MistyBambooInk.cube` | Intensity `0.64`, cool mountain mist contrast |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` | `overlay_blend`, opacity `0.18`, loop |
| Foreground Depth | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_13_柔焦竹叶微风摆动前景_SwayingBambooLeavesAlpha_9x16_4s.webm` | `alpha_over`, soft organic bamboo depth on S03 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_20_古风金墨卷轴_9x16.ass` | Refined serif craft poetry |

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
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_07_bamboo_tea_pavilion_1.10s.wav` (`7%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_22_青瓷编钟与竹风和鸣_CeladonChimeBellBambooWindResolve.wav` @ `43.8s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_18_traditional_porcelain_kiln_courtyard_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Center `9:16` push across dew-wet brick kiln courtyard | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_11_泼墨金箔惊雷画卷展开_InkGoldScrollUnfurl_9x16_3s.mp4` (`screen_blend`, `0.0–2.4s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm` (`1.0–4.2s`, `05:15 · KILN OPENING`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_50_碎石小径急促脚步_FootstepsBriskGravel.wav` @ `0.4s` | `[VO_SLOT_01]` `00:00.6–00:04.0` (Warm poetic narrator): "清晨五点十五分，山谷还浸在浓雾里，龙窑已经封火冷却了整整三天。" |
| **S02** | `00:04.5–00:09.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_199_壁炉暗红余烬星火特写_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Center macro glow of fading pine-wood embers | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_20_古风金墨卷轴_9x16.ass` | Switch -> `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_34_壁炉炭火噼啪爆裂_FireplaceEmberPopSizzle.wav` @ `5.0s` | `[VO_SLOT_02]` `00:05.0–00:09.0`: "一千三百度的还原焰，把松木灰与瓷土里的微量铁元素熔成一体。" |
| **S03** | `00:09.5–00:14.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_15_翡翠竹海石阶流动白雾_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Mountain fog drifting up mossy bamboo stone steps | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_13_柔焦竹叶微风摆动前景_SwayingBambooLeavesAlpha_9x16_4s.webm` (`10.0–14.0s`) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_33_水滴回响坠入石潭_WaterDropletsEchoStonePool.wav` @ `10.8s` | `[VO_SLOT_03]` `00:10.0–00:14.0`: "开窑从不看钟表，只听山风穿过竹林、砖窑自然降到掌心温度。" |
| **S04** | `00:14.5–00:19.5` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_04_glowing_jade_treasure_box_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Warm reveal of translucent jade glaze sheen | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_07_水墨豪放斜扫笔触_SumiInkBrushCurtain_9x16.webm` (`visual_cut_peak_sec` @ `14.5s`) | `tension_build` (`harmony_pad` blooms warmly) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `17.4s` | `[VO_SLOT_04]` `00:15.1–00:19.0`: "同一窑装进去上百件素坯，最后能烧出温润如玉的，往往不过三五成。" |
| **S05** | `00:19.5–00:25.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_09_steaming_celadon_teacup_rain_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro stillness across celadon teacup catching morning rainlight | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_19_古风水墨卷轴字幕展开_AncientInkScrollUnfurl_9x16.webm` (`20.0–24.0s`, `1300°C · REDUCTION GLAZE`) | `climax_drop` (gentle luminous acoustic ensemble) + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_22_青花瓷茶杯轻落杯碟_PorcelainTeacupOnSaucer.wav` @ `20.2s` | `[VO_SLOT_05]` `00:20.1–00:24.4`: "这正是古人写下的雨过天青——不刺眼，却把一整场山雨收进了釉层。" |
| **S06** | `00:25.0–00:30.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_189_雨窗青瓷热茶袅袅特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Switch to `lut_98`; curled steam rising off fresh celadon cup | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_04_玻璃雨滴滑落透明前景_GlassRainStreaks_9x16_4s.webm` (`25.4–29.4s`, `0.50` opacity) | Hold `climax_drop` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_21_热茶注入青瓷杯_HotTeaPourCeladonCup.wav` @ `25.8s` | `[VO_SLOT_06]` `00:25.6–00:29.9`: "第一壶沸水冲入杯中，冰裂纹会发出极其轻微的清响，像瓷器在呼吸。" |
| **S07** | `00:30.5–00:35.0` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_34_清晨翠叶露珠丁达尔光_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Macro sunlight piercing emerald dewdrop leaves | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm` (`31.0–34.6s`, `CLAY · ASH · MORNING MIST`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_07]` `00:31.0–00:34.5`: "泥土原本沉重，经过水洗、拉坯与烈火，反倒生出露珠般的清透。" |
| **S08** | `00:35.0–00:39.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_187_微光碧玉珍宝匣特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Quiet ceramic luster gleaming in dawn shaft | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_29_翡翠金丝绸流波扫屏_EmeraldGoldSilkWave_9x16.webm` (`visual_cut_peak_sec` @ `35.0s`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_08]` `00:35.6–00:39.0`: "匠人把最好的光阴交给火候，把不确定交给山风。" |
| **S09** | `00:39.5–00:43.5` (`4.0s`) | `08_broll_videos_动态自然空镜视频/broll_21_桂林漓江烟雨峰林白雾_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Wide misty peaks mirroring celadon hue | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_20_古风金墨卷轴_9x16.ass` | `outro_resolve` (`drums` muted, warm G-major swell) | `[VO_SLOT_09]` `00:40.0–00:43.1`: "好器物从不喧哗，只等你静下来喝完这一杯晨茶。" |
| **S10** | `00:43.5–00:48.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_05_古风朱印水墨转章卡_InkSealChapterWipe_9x16_4.5s.mp4` | Ink seal craft closing bumper | `ARTISAN SERIES · CELADON KILN DAWN` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_22_青瓷编钟与竹风和鸣_CeladonChimeBellBambooWindResolve.wav` @ `43.8s` | `[VO_SLOT_10]` `00:44.2–00:47.1`: "晨雾散尽，新窑开封。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Elemental Visual Arc**: Cycles deliberately from brick kiln (`era_18`) -> fire (`broll_199`) -> mist (`broll_15`) -> glazed celadon (`insert_09`, `broll_189`) -> misty peaks (`broll_21`).
- **Compiler Pack Binding**: Packaged in `script_pack_12_culinary_tea_artisan_craft.json` (`episode_id: "script_45"`).
