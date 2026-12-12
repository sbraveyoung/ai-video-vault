# Script 47 — Roasting the Single-Origin Bean / 单一产区咖啡烘焙志

> **Genre / 题材**: Culinary, Tea & Artisan Craft Micro-Documentary (`9:16` Vertical Craft Essay)  
> **Runtime / 总时长**: `44.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% highland terrace aerials, dark-slate roastery counters, steaming espresso macro inserts, and `[VO_SLOT]` voiceover windows.

---

## 1. Premise & Structural Arc / 微纪录片立意与三幕结构

- **ZH 梗概**：从海拔一千八百米云雾梯田，到清晨六点的深灰岩板烘焙吧台，一粒单一产区生豆要跨过八分钟美拉德反应与一爆临界点，才能在九巴萃取压力下凝出榛果色丝绒油脂。十个干脆温润的匠艺空镜，拍出精品咖啡不靠喧嚣的感官说服力。
- **EN Logline**: From mist-wrapped 1,800-meter mountain terraces to a dawn dark-slate roastery bar, a single-origin green bean crosses eight minutes of Maillard browning and first crack before blooming into hazelnut crema under nine bars of pressure—told purely through craft surfaces, steam, and tactile audio.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_10_治愈慢生活96BPM昼夜柔光旅拍_Healing96SlowLife_60s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_15_治愈咖啡馆Vlog成套配乐包_CozyCafeVlogKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_125_精品烘焙咖啡棕暖调_SpecialtyCoffeeRoastBrown.cube` | Intensity `0.78`, `pre_overlays`, rich roasted-chestnut midtones & creamy highlights |
| Espresso Macro LUT (Shots 06–09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_92_意式浓缩深烘咖啡暗暖调_EspressoDarkCoffee.cube` | Intensity `0.70`, deep cocoa shadow velvet |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` | `overlay_blend`, opacity `0.20`, loop |
| Warm Edge Bokeh | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_15_暖金六角变形散景漂移_GoldenHexAnamorphicBokeh_9x16_4s.webm` | `alpha_over`, opacity `0.45` on S07–S08 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_06_治愈系奶油柔和微阴影_9x16.ass` | Cream-white minimalist craft typography |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_06_cozy_acoustic_healing.json` (`90 BPM` / `G`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_lead_melody.wav`
- **Ambience & Roomtone (`-23 dB`)**:
  - Full Piece: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_27_coffee_roastery_morning_30s.wav`
- **Voice IR & Closing Sonic Logo**:
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`5%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_44_暖咖电钢琴大七和弦收束_WarmCafeElectricPianoMajor7thResolve.wav` @ `40.0s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_59_翡翠梯田晨雾鸟瞰流云_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Aerial mist drifting across highland origin slopes | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_19_暖调生活奶油圆角标_WarmCreamRoundedBadge_9x16.webm` (`0.8–4.2s`, `1800M · SINGLE ORIGIN`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_28_木质火柴划燃起火_WoodenMatchStrikeIgnite.wav` @ `1.4s` | `[VO_SLOT_01]` `00:00.6–00:04.0` (Warm artisanal cadence): "一杯好咖啡的风味地图，从海拔一千八百米的清晨山雾就已写定。" |
| **S02** | `00:04.5–00:09.0` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_226_暖调精品咖啡烘焙吧台空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Morning sunlight warming timber & brass roastery counter | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_06_治愈系奶油柔和微阴影_9x16.ass` | Switch -> `dialogue_voice_pocket` + `scape_27` gentle kettle & grinder murmur | `[VO_SLOT_02]` `00:05.0–00:08.5`: "清晨六点，烘焙室还没迎来第一位客人，滚筒已经预热到两百零五度。" |
| **S03** | `00:09.0–00:13.5` (`4.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/plate_14_原木橡木美食料理案板俯拍_OakCulinaryBoard_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Overhead oak craft board for bean sorting & roast chart | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_17_暖调通知浮窗下滑提示条_WarmNotificationToast_9x16.webm` (`9.5–13.0s`, `FIRST CRACK · 196°C`) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_34_壁炉炭火噼啪爆裂_FireplaceEmberPopSizzle.wav` @ `10.5s` | `[VO_SLOT_03]` `00:09.5–00:13.0`: "生豆脱去青草气，在美拉德反应里由浅绿转为焦糖琥珀。" |
| **S04** | `00:13.5–00:18.0` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_154_竖屏深灰岩板咖啡吧台暖边柔光_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Rim-lit dark slate brew counter | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_39_极简暖沙圆角卡片堆叠_WarmSandCardStack_9x16.webm` (`visual_cut_peak_sec` @ `13.5s`) | `tension_build` (`bass` & light brush rhythm enter) | `[VO_SLOT_04]` `00:14.1–00:17.5`: "多烘十五秒会焦苦，早下豆十秒又发涩——风味藏在极其狭窄的窗口里。" |
| **S05** | `00:18.0–00:22.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_218_黑岩板料理俯拍台面缓推滑轨_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Slider push over textured black basalt tasting counter | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_17_鎏金双段信息标注锚点_CalloutPinGold_9x16_4s.webm` (`18.4–22.0s`, `9 BAR · 27 SEC`) | Hold `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_27_意式咖啡机蒸汽嘶鸣_EspressoSteamHissBurst.wav` @ `19.6s` | `[VO_SLOT_05]` `00:18.6–00:22.0`: "静置养豆七天，细磨布粉，九个大气压的蒸汽瞬间苏醒。" |
| **S06** | `00:22.5–00:27.5` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_27_steaming_espresso_glass_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_15_elastic_pop_bounce_in.json` · Switch to `lut_92`; vertical macro center on golden espresso crema | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_11_鎏金编辑分割线金句显影_GoldEditorialDividerReveal_9x16.webm` (`23.0–27.0s`, `CREMA · BERGAMOT & CACAO`) | `climax_drop` (warm rich acoustic groove) + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_31_陶瓷咖啡匙搅拌轻碰_CeramicCoffeeSpoonStirClink.wav` @ `24.2s` | `[VO_SLOT_06]` `00:23.1–00:26.9`: "虎斑油脂像丝绒般漫过杯口，柑橘酸甜与黑巧尾韵同时绽放。" |
| **S07** | `00:27.5–00:32.0` (`4.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_27_coffee_roastery_counter_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Quiet architectural portrait of sun-slanted espresso bar | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_15_暖金六角变形散景漂移_GoldenHexAnamorphicBokeh_9x16_4s.webm` (`27.8–31.8s`, `0.45`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_07]` `00:28.0–00:31.5`: "不加糖浆、不靠滤镜，烘焙师唯一的工作，是让产区自己开口说话。" |
| **S08** | `00:32.0–00:36.0` (`4.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/plate_22_深灰岩板极简咖啡吧台俯拍_DarkSlateBarTop_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Clean slate space ready for roast-profile card | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_23_奢华香槟大理石斜切合拢_ChampagneMarblePanels_9x16.webm` (`visual_cut_peak_sec` @ `32.0s`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_08]` `00:32.6–00:35.6`: "从泥土雨水到手中余香，每一步都被温度精确铭记。" |
| **S09** | `00:36.0–00:40.0` (`4.0s`) | `08_broll_videos_动态自然空镜视频/broll_28_梯田云雾日出流云航拍_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Golden sunrise cresting mountain coffee ridge | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_06_治愈系奶油柔和微阴影_9x16.ass` | `outro_resolve` (`drums` muted, bright warm decay) | `[VO_SLOT_09]` `00:36.5–00:39.5`: "早安，把山野的阳光装进这一杯。" |
| **S10** | `00:40.0–00:44.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_12_柔和光晕治愈收尾底卡_HealingGlowOutro_9x16_4.5s.mp4` | Soft sunrise outro hold (`4.0s` trimmed) | `ROASTERY JOURNAL · SMALL BATCH` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_44_暖咖电钢琴大七和弦收束_WarmCafeElectricPianoMajor7thResolve.wav` @ `40.0s` | `[VO_SLOT_10]` `00:40.5–00:43.3`: "慢烘细萃，风味自来。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Roastery Foley Precision**: `foley_28` (match ignite) -> `foley_34` (first-crack roast pop) -> `foley_27` (9-bar steam burst) -> `foley_31` (ceramic spoon clink) -> `mnemonic_44` (warm cafe Rhodes chord).
- **Compiler Pack Binding**: Packaged in `script_pack_12_culinary_tea_artisan_craft.json` (`episode_id: "script_47"`).
