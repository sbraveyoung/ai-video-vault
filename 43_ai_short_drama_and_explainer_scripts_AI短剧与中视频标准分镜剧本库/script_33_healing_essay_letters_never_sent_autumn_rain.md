# Script 33 — Letters Never Sent in Autumn Rain / 秋雨中未寄出的信

> **Genre / 题材**: Healing Visual Essay & Slow Cinema (`16:9` Widescreen Poetic Essay)  
> **Runtime / 总时长**: `88.0s` (`10` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely misty autumn maple valleys, rain-drenched stone bridges, sunlit studio desks, paper boats on dark rain canals, and unhurried `[VO_SLOT]` spoken-word essay breathing room.

---

## 1. Premise & Structural Arc / 散文意境与慢电影节奏

- **ZH 意境简述**：献给成年人的一封秋日视觉散文——我们这一生写过许多话，有些郑重封进信封却终究留在抽屉里，有些在秋雨落满枫叶谷的傍晚才真正与自己和解。全片坚持 `8–10 秒` 长镜头留白、零急促转场与零喧哗音效，以焦糖暖棕胶片调色与轻柔钢琴弦乐，营造可反复循环聆听的治愈慢电影质感。
- **EN Poetic Concept**: A slow-cinema autumn meditation on unspoken words—the letters folded neatly yet never mailed, softened over time by rain, maple valleys, and evening wetlands. Built around unhurried `8–10s` breathing holds, gentle 35mm daylight grain, and muted-drum piano stems that let silence speak between voiceover stanzas.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与慢电影质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_13_秋日暖棕焦糖胶片_AutumnCaramel.cube` | Intensity `0.78`, warm maple caramel & gentle twilight roll-off |
| Rain Mist LUT (Shots 04 & 06) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_16_日系富士清新胶片_FujiPro400H.cube` | Intensity `0.62`, delicate cool rain highlights |
| 35mm Daylight Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` | `overlay_blend`, opacity `0.18` |
| Widescreen Matte | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_12_院线239圆角放映机遮幅_Cinema239RoundedMask_16x9.png` | `alpha_over`, cinema 2.39:1 rounded poetic framing |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_14_浪漫旅拍柔光手写风_16x9.ass` | Soft handwritten-feel poetic lines inside lower black bar |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM` / `C` / `30.0s` loop)
- **Ambience & Space**:
  - Autumn Rain Bed (`-22 dB`, organic emotional spine): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_07_rainy_night_bedroom_30s.wav`
  - Sunlit Studio Loft Air (`-25 dB`, Shots 07–08): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_31_sunlit_art_loft_studio_30s.wav`
  - Warm Wooden Study IR (`[VO_SLOT]` intimate letter reading): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav` (`10%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.0` (`9.0s`) | `08_broll_videos_动态自然空镜视频/broll_10_秋日红叶山谷晨光溪流_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Unhurried loop over autumn red leaves & gentle morning creek | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_20_暖调生活奶油圆角标_WarmCreamRoundedBadge_16x9.webm` (`2.0–7.5s`, text: `秋日散文 · 那些未寄出的信`) | `outro_resolve` (`drums` muted from start; pure piano + strings) + `scape_07` soft rain | `[VO_SLOT_01]` `00:01.8–00:08.0` (Soft, unhurried essay voice): "每年第一场秋雨落下来的时候，总会想起抽屉最深处那几封贴好邮票、却一直没有投进邮筒的信。" |
| **S02** | `00:09.0–00:18.0` (`9.0s`) | `08_broll_videos_动态自然空镜视频/broll_111_秋日红叶丁达尔微尘光柱_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop sunbeams slicing through crimson autumn foliage & drifting dust motes | Gentle `0.8s` cross-dissolve; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_14_浪漫旅拍柔光手写风_16x9.ass` burns stanza 2 | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted, whisper-soft strings) | `[VO_SLOT_02]` `00:10.2–00:17.0`: "年轻时以为，所有告别都必须有一个郑重其事的句号，于是反复修改开头，却越写越不知如何落款。" |
| **S03** | `00:18.0–00:27.0` (`9.0s`) | `08_broll_videos_动态自然空镜视频/broll_09_江南烟雨石桥流云细雨_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Loop mist drifting slowly over wet stone arch bridge | `03_transitions_视频转场/trans_110_同心水波涟漪扩散遮罩_ConcentricWaterRipple_LumaMatte_16x9.mp4` @ `18.0s` | Hold `dialogue_voice_pocket` + `scape_07` rain presence `+2 dB` | `[VO_SLOT_03]` `00:19.2–00:25.8`: "后来才慢慢明白，很多情绪在落笔的那一刻就已经完成了它的使命，并不一定需要另一个人的回音。" |
| **S04** | `00:27.0–00:36.0` (`9.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_30_folded_paper_boat_dark_water_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Meditative float above small paper boat resting on quiet dark rain water | Apply `lut_16_日系富士清新胶片_FujiPro400H.cube` | Hold `dialogue_voice_pocket` (`2.5s` pure rain silence at end of shot!) | `[VO_SLOT_04]` `00:28.0–00:33.5`: "它们像一只只折好的纸船，顺着细雨飘向记不清名字的远方。" |
| **S05** | `00:36.0–00:45.0` (`9.0s`) | `08_broll_videos_动态自然空镜视频/broll_66_江南烟雨石桥水墨飞白_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Loop monochrome ink-wash rain stillness | `03_transitions_视频转场/trans_102_水墨晕染蔓延遮罩_InkBleedBloom_LumaMatte_16x9.mp4` @ `36.0s` | `intro_hook` (gentle piano melody re-enters cleanly) | `[VO_SLOT_05]` `00:37.2–00:43.8`: "那些当年急着想解释清楚的误会，隔着几场春夏秋冬回头再看，竟轻得像水面上一层薄雾。" |
| **S06** | `00:45.0–00:54.0` (`9.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_31_sunlit_art_loft_studio_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Sunbeams breaking softly across quiet empty loft studio after rain | Restore `lut_13_秋日暖棕焦糖胶片_AutumnCaramel.cube`; swap bed -> `scape_31` airy studio calm | `tension_build` (`-6 dB` gentle emotional swell, zero harsh drums) | `[VO_SLOT_06]` `00:46.2–00:52.8`: "雨停后的房间格外明亮。你拉开窗帘，发现风已经替你把潮湿的旧纸吹干了。" |
| **S07** | `00:54.0–01:03.0` (`9.0s`) | `08_broll_videos_动态自然空镜视频/broll_18_阳光白纱客厅柔光粒子_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Loop white linen curtains billowing softly with floating dust motes | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` (`-14 dB` delicate lift @ `61.0s`) | Hold warm swell -> bloom into S08 | `[VO_SLOT_07]` `00:55.2–01:01.8`: "未曾寄出的信并没有白写——它们安静地替你保存着那个曾经认真爱过、认真犹豫过的自己。" |
| **S08** | `01:03.0–01:13.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_50_黄昏雨后湿地金色光束_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Loop golden post-rain sun rays piercing wetland mist | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_12_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_16x9_4s.mp4` (`screen_blend`, `0.18` warm glow) | `climax_drop` (`bundle_04` full soaring piano & cello harmony @ `-1 dB`) | `[VO_SLOT_08]` `01:04.2–01:11.6` (Warm emotional release): "成长也许就是学会与未完成的遗憾温柔并肩，不必把每一段路都走回起点，也能安心走向下一个晴天。" |
| **S09** | `01:13.0–01:21.5` (`8.5s`) | `08_broll_videos_动态自然空镜视频/broll_48_金色麦浪田野清晨微尘_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Slow pull-out over sunlit golden autumn field | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass` closing title line | `outro_resolve` (`drums` muted; lingering tender C-major piano) | `[VO_SLOT_09]` `01:14.2–01:20.2`: "愿你今秋所遇的每一阵风，都有恰到好处的暖意。" |
| **S10** | `01:21.5–01:28.0` (`6.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_23_横屏悲情留白大提琴定版卡_TragicMinimalCard_16x9_4.5s.mp4` | Minimalist slow-cinema closing slate (`+2.0s` gentle fade to black) | Endcard caption: `慢电影散文集 · 致所有未寄出的温柔` | `outro_resolve` fade-out `2.0s` into rain hush | `[VO_SLOT_10]` *(Silent breathing space — zero voiceover; let piano decay naturally)* |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Slow Cinema Breathing Rule**: Never slam cuts on harsh transients; use `0.6–0.9s` gentle cross-dissolves across S01–S09 and leave S10 completely free of voiceover so the viewer exhales with the final C-major chord.
- **Compiler Pack Binding**: Packaged in `script_pack_09_healing_slow_cinema.json` (`episode_id: "script_33"`).
