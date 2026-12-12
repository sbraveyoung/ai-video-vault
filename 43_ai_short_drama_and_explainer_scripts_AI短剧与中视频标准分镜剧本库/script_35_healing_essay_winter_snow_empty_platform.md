# Script 35 — Winter Snow on an Empty Platform / 无人站台的冬雪

> **Genre / 题材**: Healing Visual Essay & Slow Cinema (`16:9` Widescreen Winter Contemplation)  
> **Runtime / 总时长**: `92.0s` (`10` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely snowy fjords, frozen pine lakes, warm vintage sleeper train compartments, crackling cabin fireplaces, and unhurried `[VO_SLOT]` winter contemplation.

---

## 1. Premise & Structural Arc / 散文意境与慢电影节奏

- **ZH 意境简述**：一列冬季慢车穿过暴风雪与冰湖松林，在无人的小站短暂停留三分钟。窗外是零下十五度的冰蓝寒风，车厢与木屋壁炉内却是橘红色的温暖炭火。这支九十二秒慢电影通过冷暖极致的色彩呼吸，抚慰岁末疲惫的旅人：世界很冷，但总有一盏为你亮着的炉火与一趟不赶时间的慢车。
- **EN Poetic Concept**: A winter sleeper train glides past snowbound fjords and frozen pine lakes, pausing three quiet minutes at a deserted station. Contrasting crisp glacial blues outside with amber cabin lamps and fireplace embers inside, this 92-second visual essay offers end-of-year solace through slow cinema stillness.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与慢电影质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Winter Exterior LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_117_冬雪站台冷冽冰蓝调_SnowyWinterPlatformIce.cube` | Intensity `0.78`, crystalline Nordic snow & pale twilight blue |
| Warm Cabin/Hearth LUT (Shots 04, 07–08) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube` | Intensity `0.76`, glowing amber fireplace & brass-lamp refuge |
| 35mm Tungsten Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_06_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_16x9_4s.mp4` | `overlay_blend`, opacity `0.18` |
| Widescreen Rounded Gate | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_12_院线239圆角放映机遮幅_Cinema239RoundedMask_16x9.png` | `alpha_over`, cinematic 2.39:1 winter letterbox |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass` | Warm ivory bilingual subtitles |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM` / `C` / `30.0s` loop)
- **Ambience & Space**:
  - Snowy Night Platform (`-22 dB`, Shots 01–03, 05–06, 09): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_19_snowy_train_platform_night_30s.wav`
  - Vintage Train Cabin (`-24 dB`, Shots 04 & 07): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_09_highspeed_train_cabin_30s.wav`
  - Warm Cabin IR (`[VO_SLOT]` spoken prose): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav` (`8%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.5` (`9.5s`) | `08_broll_videos_动态自然空镜视频/broll_67_挪威峡湾极地暴风急雪_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop swirling winter snowflakes drifting across dark fjord waters | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_20_暖调生活奶油圆角标_WarmCreamRoundedBadge_16x9.webm` (`2.0–8.0s`, text: `冬日慢电影 · 无人站台的雪`) | `outro_resolve` (`drums` muted; delicate solo piano) + `scape_19` winter breeze | `[VO_SLOT_01]` `00:01.8–00:08.5` (Gentle, comforting voice): "大雪下起来的时候，整座世界像是突然被按下了静音键，连远处的铁轨声都变得柔软起来。" |
| **S02** | `00:09.5–00:19.0` (`9.5s`) | `08_broll_videos_动态自然空镜视频/broll_51_碧蓝冰湖松林极地寒霜_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop pale glacial lake framed by frost-dusted evergreens | Smooth `0.8s` cross-dissolve; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass` | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:10.6–00:17.8`: "这一年你或许赶过太多早班车，答过太多催促的讯息，却很少允许自己在一个陌生的冬日小站停下来发三分钟呆。" |
| **S03** | `00:19.0–00:28.5` (`9.5s`) | `08_broll_videos_动态自然空镜视频/broll_30_挪威峡湾静水白雾黎明_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Loop silver winter dawn mist hovering over mirror-still water | Subtle dissolve (`0.8s`) | Hold `dialogue_voice_pocket` (`2.2s` quiet winter air at end) | `[VO_SLOT_03]` `00:20.2–00:26.2`: "其实雪从来不急着去往哪里——它只是慢慢落下，把崎岖不平的道路暂时盖平。" |
| **S04** | `00:28.5–00:38.0` (`9.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_09_vintage_sleeper_train_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_18_train_rail_cadence_bob.json` · Loop warm mahogany sleeper cabin glowing softly against snowy window | Switch to `lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube`; swap bed -> `scape_09` gentle cabin rhythm | `intro_hook` (warm piano + soft strings emerge) | `[VO_SLOT_04]` `00:29.6–00:36.8`: "推开温暖的木质车厢门，玻璃窗凝着细碎水雾，外面零下十五度的风雪瞬间成了无声的默片。" |
| **S05** | `00:38.0–00:47.5` (`9.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_02_vintage_sleeper_train_compartment_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Slow drift past brass reading lamp & quiet cushioned window seat | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_12_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_16x9_4s.mp4` (`screen_blend`, `0.18`) | Hold `intro_hook` | `[VO_SLOT_05]` `00:39.2–00:46.2`: "没有人问你下一站要交什么答卷，只需要听着车轮有节奏地轻叩铁轨，让紧绷了一年的肩膀慢慢沉下来。" |
| **S06** | `00:47.5–00:57.0` (`9.5s`) | `08_broll_videos_动态自然空镜视频/broll_44_雪夜木屋壁炉火星暖火_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop crackling cabin hearth sparks illuminating snowy dusk window | Keep `lut_09` rich hearth warmth | `tension_build` (`-4 dB` tender orchestral warmth) | `[VO_SLOT_06]` `00:48.6–00:55.8`: "人生大概总有几段特别寒冷的季节，可也正因为外面的夜色够深，屋里的一点炉火才显得格外珍贵。" |
| **S07** | `00:57.0–01:06.5` (`9.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_20_glowing_fireplace_embers_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Gentle macro breathing pulse over amber glowing hearth embers | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` (`-15 dB` @ `64.5s`) | Hold `tension_build` smooth rise | `[VO_SLOT_07]` `00:58.2–01:05.0`: "不必强迫自己在冬天开花。种子在厚雪底下安静休眠，并不是停滞，而是在积攒开春破土的力气。" |
| **S08** | `01:06.5–01:17.0` (`10.5s`) | `08_broll_videos_动态自然空镜视频/broll_52_云海日落金色天际极光_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Loop luminous golden twilight & aurora shimmering above endless winter clouds | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_12_横屏胶片漏光琥珀烧灼套件_CinemaLightLeakBurn_16x9_60fps.mp4` @ `66.5s` | `climax_drop` (`bundle_04` full lush emotional strings & piano @ `-1 dB`) | `[VO_SLOT_08]` `01:07.8–01:15.8` (Hopeful, deeply soothing): "等这趟慢车穿过最长的隧道，天际线总会亮起一抹温柔的微光——你已经走过最冷的那段路了。" |
| **S09** | `01:17.0–01:25.5` (`8.5s`) | `08_broll_videos_动态自然空镜视频/broll_51_碧蓝冰湖松林极地寒霜_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back across peaceful snowbound pine horizon | Restore `lut_117`; `preset_05_电影宽银幕中英双语暖白_16x9.ass` closing dedication | `outro_resolve` (`drums` muted; lingering solo piano decay) + `scape_19` soft breeze | `[VO_SLOT_09]` `01:18.2–01:24.2`: "晚安，愿你在漫长冬夜里，总有热茶与暖灯相伴。" |
| **S10** | `01:25.5–01:32.0` (`6.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_23_横屏悲情留白大提琴定版卡_TragicMinimalCard_16x9_4.5s.mp4` | Minimalist slow-cinema slate (`+2.0s` gentle fade) | Caption: `冬日散文 · 无人站台的雪` | `outro_resolve` fade-out `2.0s` | `[VO_SLOT_10]` *(Silent breathing outro)* |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Thermal Color Arc**: Deliberately alternate cold snow exteriors (`lut_117` in S01–S03 & S09) against incandescent cabin warmth (`lut_09` in S04–S07) so the viewer experiences the psychological relief of stepping inside out of a blizzard.
- **Compiler Pack Binding**: Packaged in `script_pack_09_healing_slow_cinema.json` (`episode_id: "script_35"`).
