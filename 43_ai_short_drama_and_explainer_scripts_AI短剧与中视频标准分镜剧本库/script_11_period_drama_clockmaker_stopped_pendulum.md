# Script 11 — The Clockmaker's Stopped Pendulum / 钟表匠停摆的钟摆

> **Genre / 题材**: Republic & Period Drama (`9:16` Vertical Period Mystery & Craftsmanship Short)  
> **Runtime / 总时长**: `52.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely antique brass clockmaker benches, vintage bookstores, pocket watches, crystal hourglasses, music-box cylinders, and `[VO_SLOT]` voiceover tracks.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：老街钟表铺里三十八座西洋挂钟向来误差不超过两秒，唯独工作台正上方那座紫铜落地大钟停在清晨六点十五分，整整停了十年。老匠人从未修过它——直到铺子清点旧账那天，打开摆锤背面的暗舱，里面不是配重铅块，而是一张被折成方寸的旧书店收据与一枚编号刻反的黄铜齿轮。原来他停住的不是时间，而是一段等待归人的约定。
- **EN Logline**: Thirty-eight antique clocks tick in flawless unison across a brass clockmaker's workshop—all except the grand pendulum frozen at 06:15 for a decade. When the brass bob is finally unscrewed, inside lies no lead weight, but a folded bookstore receipt and a reverse-stamped gear preserving a ten-year promise.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_14_复古港风霓虹成套配乐包_RetroHongKongKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_122_古董旧书店琥珀暖影调_AntiqueBookstoreAmber.cube` | Intensity `0.80`, rich burnished brass & warm dust motes |
| Warm Memory LUT (Shots 08–09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube` | Intensity `0.74` |
| Analog Dust | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_13_超8毫米放映机尘埃划痕_Super8DustScratches_9x16_4s.mp4` | `screen_blend`, opacity `0.22` |
| Clock Wipe Motif | `03_transitions_视频转场/trans_105_径向钟表光圈扫掠遮罩_RadialClockIris_LumaMatte_9x16.mp4` | Motif transition at `09.5s` and `36.5s` |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass` | Refined antique serif in lower third |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM` / `C`)
- **Ambience & Space**:
  - Antique Bookstore & Workshop (`-23 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_24_vintage_bookstore_aisle_30s.wav`
  - Wooden Study Tick & Air (`-24 dB`, Shots 05–08): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav`
  - Reverb IR for external `[VO_SLOT]`: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav` (`10%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_10_antique_clockmaker_workshop_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Center `9:16` crop gliding across warm brass gears & workbench loupes | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_23_精密毫秒计时器表盘扫针_PrecisionChronometerDial_9x16_4s.mp4` (`screen_blend`, `0.38`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`1.0–4.5s`, text: `永安钟表铺 · 06:15`) | `intro_hook` (`bundle_04`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_09_机械发条加速爬升_ClockworkAccelerationRiser_2s.wav` @ `3.0s` | `[VO_SLOT_01]` `00:00.7–00:04.5` (Gentle, reflective): "全城最准的钟表铺里，有三十八座挂钟齐声报时，唯独正中那座铜摆停了整整十年。" |
| **S02** | `00:05.0–00:09.5` (`4.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_04_antique_brass_clockmaker_workshop_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Slow upward drift across gleaming brass escapements & suspended pendulums | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass` burns line 2 | Switch -> `dialogue_voice_pocket` + `scape_24` quiet timber roomtone | `[VO_SLOT_02]` `00:05.5–00:09.1`: "学徒们问过无数次，老师傅只笑笑说——少了一枚配不上的游丝。" |
| **S03** | `00:09.5–00:15.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_01_antique_pocket_watch_velvet_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Macro zoom into open gold pocket watch frozen at dawn | `03_transitions_视频转场/trans_105_径向钟表光圈扫掠遮罩_RadialClockIris_LumaMatte_9x16.mp4` @ `9.5s` | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_03_黑色侦探脉冲_NoirDetective_90bpm_high_tick_hat.wav` @ `-16 dB` | `[VO_SLOT_03]` `00:10.1–00:14.4`: "其实铺子抽屉里备着整整十二枚同规格发条，他从没打算让六点十五分往前再走一格。" |
| **S04** | `00:15.0–00:20.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_14_crystal_hourglass_sand_macro_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Vertical macro following final golden grains settling in glass bulb | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_15_复古拱门钥匙孔虹膜揭幕遮罩_AntiqueKeyholeArchIris_9x16_4s.mp4` (`15.0–18.5s`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:15.6–00:19.9`: "直到老铺拆迁前夜，拧开黄铜摆锤背面的螺盖，掉出来的根本不是铅块。" |
| **S05** | `00:20.5–00:26.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_32_brass_music_box_cylinder_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Center `9:16` push onto tiny engraved brass cylinder teeth | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` (`0.22`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `24.0s` | `[VO_SLOT_05]` `00:21.1–00:25.4`: "那是一截刻着反向编号的八音盒铜芯，和一张旧书店十年前的寄售回执。" |
| **S06** | `00:26.0–00:31.5` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_24_vintage_bookstore_aisle_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Golden afternoon shafts angling down tall wooden bookstore aisle | `03_transitions_视频转场/trans_115_胶片灼烧毛边斜向擦除遮罩_FilmBurnRaggedStrip_LumaMatte_9x16.mp4` @ `26.0s` | `dialogue_voice_pocket` + `scape_14` soft wooden hush | `[VO_SLOT_06]` `00:26.6–00:30.9`: "顺着回执上的架位号，在老书店顶层找到一本从未有人借阅的拉丁文天文学图谱。" |
| **S07** | `00:31.5–00:36.5` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_16_golden_antique_skeleton_key_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Slow dramatic zoom on antique skeleton key tucked inside book spine | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`32.0–35.8s`, text: `图谱夹层 · 六点十五分的钥匙`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_01_反向镲片微光抽吸_ReverseCymbalShimmerSuckback_2s.wav` @ `34.5s` | `[VO_SLOT_07]` `00:32.1–00:35.9`: "扉页上写着一行小字：‘清晨六点十五分潮落之时，用这把钥匙替我把家书交回故园’。" |
| **S08** | `00:36.5–00:42.5` (`6.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_03_1980s_sunlit_brick_courtyard_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Warm sunlit courtyard bricks catching early golden morning light | Switch to `lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube`; `trans_105_径向钟表光圈扫掠遮罩_RadialClockIris_LumaMatte_9x16.mp4` @ `36.5s` | `climax_drop` (`bundle_04` full soaring piano & strings @ `0dB`) | `[VO_SLOT_08]` `00:37.2–00:42.0` (Warm, moving realization): "原来老匠人每天擦拭那只停摆的铜钟，不是为了留住过去，而是把一个没说出口的承诺，守成了全城最准的刻度。" |
| **S09** | `00:42.5–00:47.5` (`5.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_02_1980s_sunlit_brick_courtyard_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Sunlit courtyard leaves trembling gently in morning breeze | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_05_超8毫米单齿孔复古片门_Super8SingleSprocket_9x16.png` (`alpha_over`) | `outro_resolve` (`drums` muted; tender piano arpeggio) | `[VO_SLOT_09]` `00:43.1–00:47.0`: "当那把钥匙重新转动时，整间铺子的钟摆，终于迎来了六点十六分。" |
| **S10** | `00:47.5–00:52.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_12_柔和光晕治愈收尾底卡_HealingGlowOutro_9x16_4.5s.mp4` | Soft warm glow outro card | Endcard caption: `时间从未停摆 · 只是在等回音` | `outro_resolve` fade-out `1.2s` | `[VO_SLOT_10]` `00:48.2–00:51.2`: "你心里，也有一座停在某个清晨的钟吗？" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Emotional Pacing**: Unlike pure thriller cuts, let `bundle_04` (`75 BPM`) breathe cleanly during S08–S09 (`climax_drop` -> `outro_resolve`) without harsh percussion hits so the emotional reveal lands with cinema warmth.
- **Compiler Pack Binding**: Packaged in `script_pack_03_period_drama.json` (`episode_id: "script_11"`).
