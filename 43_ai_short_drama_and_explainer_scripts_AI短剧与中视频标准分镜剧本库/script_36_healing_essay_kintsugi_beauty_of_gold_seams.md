# Script 36 — Kintsugi — The Beauty of Gold Seams / 金缮：裂痕里的光

> **Genre / 题材**: Healing Visual Essay & Slow Cinema (`16:9` Widescreen Wabi-Sabi Philosophy Essay)  
> **Runtime / 总时长**: `96.0s` (`10` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely traditional porcelain kiln courtyards, shattered glass on marble, gold-mended kintsugi porcelain, sunlit art studios, golden-marble light bokeh, and `[VO_SLOT]` meditative reflection.

---

## 1. Premise & Structural Arc / 散文意境与慢电影节奏

- **ZH 意境简述**：当一件心爱的器物意外摔碎，我们第一反应往往是丢弃或竭力遮掩裂缝。可古老的东方金缮工艺却反其道而行——用天然生漆一点点黏合碎片，在等待数周阴干之后，亲手撒上纯金粉，让伤痕成为整件作品最耀眼的纹路。这支九十六秒视觉散文，以器喻人，献给每一个正在修复裂痕的灵魂。
- **EN Poetic Concept**: When a cherished vessel shatters, our instinct is to discard it or hide the fracture. The ancient craft of kintsugi does the opposite—joining shards with natural lacquer and dusting every fault line in pure gold so breakage becomes luminous history. This 96-second slow-cinema essay turns ceramic repair into a tender philosophy of resilience.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与慢电影质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_02_古风仙侠温润胶片_GuofengWarmJade.cube` | Intensity `0.74`, warm porcelain matte & luminous 24k gold sheen |
| Gallery Loft LUT (Shots 05 & 08) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_127_工业艺术阁楼粉彩轻调_IndustrialArtLoftPastel.cube` | Intensity `0.68`, soft museum-daylight plaster grace |
| 35mm Daylight Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` | `overlay_blend`, opacity `0.16` |
| 6×7 Rebate Frame (For Vertical Vase Macro) | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_08_中画幅6x7胶片黑边画框_MediumFormat6x7Rebate_16x9.png` | Frames `insert_21_kintsugi_gold_porcelain_vase_9x16.png` gracefully inside `16:9` art-print diptych without distortion! |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass` | Contemplative bilingual subtitles |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM` / `C`)
- **Ambience & Space**:
  - Sunlit Art Loft Studio (`-23 dB`, tactile craft calm): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_31_sunlit_art_loft_studio_30s.wav`
  - Zen Bamboo Room (`-24 dB`, Shots 06–07): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav`
  - Wooden Study IR (`[VO_SLOT]` warm philosophical voiceover): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav` (`9%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.5` (`9.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_18_traditional_porcelain_kiln_courtyard_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Quiet morning light over weathered brick porcelain kiln courtyard | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_16_奢华香槟金细线底板_LuxuryChampagnePlate_16x9.webm` (`2.0–8.0s`, text: `KINTSUGI · 金缮：裂痕里的光`) | `outro_resolve` (`drums` muted; poised solo piano) + `scape_31` sunlit craft stillness | `[VO_SLOT_01]` `00:01.6–00:08.4` (Calm, resonant essayist): "我们从小被教导要追求完美无瑕——一旦器物跌落碎裂，似乎就意味着价值的终结。" |
| **S02** | `00:09.5–00:19.0` (`9.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_03_shattered_wineglass_marble_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Still meditative focus over fractured crystal shards resting on pale stone | `03_transitions_视频转场/trans_104_碎裂玻璃晶格遮罩_VoronoiGlassShard_LumaMatte_16x9.mp4` (`gentle 0.9s` glass-break transition @ `9.5s`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:10.6–00:17.8`: "可若仔细端详每一道裂口，会发现破碎本身并不是失败的证明，它只是说明这件器物曾经真实地被使用、被握在掌心。" |
| **S03** | `00:19.0–00:29.0` (`10.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_31_sunlit_art_loft_studio_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Quiet daylight studio workbench bathed in warm slant light | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass` | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:20.2–00:27.8`: "几百年前的东方匠人发明了‘金缮’：不拿廉价胶水仓促粘合，也不试图抹平痕迹，而是把修复当成一场全新的创作。" |
| **S04** | `00:29.0–00:39.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_45_黑金大理石微距柔光光斑_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Loop organic veins of radiant gold meandering across dark stone texture | `03_transitions_视频转场/trans_102_水墨晕染蔓延遮罩_InkBleedBloom_LumaMatte_16x9.mp4` @ `29.0s` | `intro_hook` (delicate piano theme enters gently) | `[VO_SLOT_04]` `00:30.2–00:37.8`: "天然生漆混入瓦灰，一层层填进缝隙，放进荫室静候数周自然干燥——时间是修复里最急不得的一味药。" |
| **S05** | `00:39.0–00:49.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_62_极简美术馆白墙胶片质感_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop soft gallery plaster shadows emphasizing wabi-sabi restraint | Apply `lut_127_工业艺术阁楼粉彩轻调_IndustrialArtLoftPastel.cube` | Hold `intro_hook` (`2.2s` pure contemplative pause at end) | `[VO_SLOT_05]` `00:40.2–00:46.8`: "接着用最细的碳块反复打磨至与瓷面齐平，直到指尖抚过裂痕，只感到温润而非尖锐。" |
| **S06** | `00:49.0–00:59.5` (`10.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_21_kintsugi_gold_porcelain_vase_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Framed as a centered art-print plate inside `gate_08` `6×7` black rebate over soft blurred `broll_45` | Restore `lut_02`; `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_08_中画幅6x7胶片黑边画框_MediumFormat6x7Rebate_16x9.png` (`alpha_over`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` (`-14 dB` @ `57.5s`) | `tension_build` (`-3 dB` lush string rise) | `[VO_SLOT_06]` `00:50.2–00:58.2`: "最后一步，用毛笔蘸取纯金粉轻轻点扫在生漆将干未干的细线上——原本最脆弱的伤口，此刻化作整只瓷瓶独一无二的金色山河。" |
| **S07** | `00:59.5–01:10.0` (`10.5s`) | `08_broll_videos_动态自然空镜视频/broll_17_侘寂茶室竹影温暖晨光_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Loop sunlit tatami room glowing with morning bamboo shadows | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_12_横屏胶片漏光琥珀烧灼套件_CinemaLightLeakBurn_16x9_60fps.mp4` @ `59.5s` | `climax_drop` (`bundle_04` full soaring emotional piano & strings @ `-1 dB`) + `scape_13` subtle serene air | `[VO_SLOT_07]` `01:00.8–01:08.8` (Moving philosophical heart): "器物如此，人心亦然。真正让人变得深邃宽厚的，从来不是一路顺遂的空白，而是你亲手把自己从碎片里重新拼好的那段岁月。" |
| **S08** | `01:10.0–01:20.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_80_荷塘月色古典水榭萤火_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Loop tranquil evening lotus pavilion with golden firefly sparks | Apply `lut_127` soft twilight glow | `dialogue_voice_pocket` (gentle breath after climax) | `[VO_SLOT_08]` `01:11.2–01:18.8`: "不必急着向世界隐瞒走过的弯路，那些结痂后的裂纹，恰恰是光能够照进来的地方。" |
| **S09** | `01:20.0–01:29.5` (`9.5s`) | `08_broll_videos_动态自然空镜视频/broll_18_阳光白纱客厅柔光粒子_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Slow pull-out through radiant sunlit curtains & floating golden dust | `preset_05_电影宽银幕中英双语暖白_16x9.ass` closing epigram | `outro_resolve` (`drums` muted; lingering warm piano cadence) | `[VO_SLOT_09]` `01:21.2–01:28.2`: "愿我们都能带着金色缝隙，更加笃定而温柔地盛住往后的每一个清晨。" |
| **S10** | `01:29.5–01:36.0` (`6.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_23_横屏悲情留白大提琴定版卡_TragicMinimalCard_16x9_4.5s.mp4` | Minimalist slow-cinema outro (`+2.0s` smooth fade) | Caption: `金缮 · 裂痕里的光` | `outro_resolve` fade-out `2.0s` | `[VO_SLOT_10]` *(Silent breathing outro)* |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Aspect Integrity on S06**: Because `insert_21_kintsugi_gold_porcelain_vase_9x16.png` is portrait `9:16`, composite it centered inside `gate_08_中画幅6x7胶片黑边画框_MediumFormat6x7Rebate_16x9.png` (`scale_mode: contain`) over a soft dark-gold `broll_45` matte so the gold seam vase looks like a deliberate museum art plate with zero crop loss.
- **Compiler Pack Binding**: Packaged in `script_pack_09_healing_slow_cinema.json` (`episode_id: "script_36"`).
