# Script 06 — Rain Over the Crimson Courtyard / 朱墙夜雨

> **Genre / 题材**: Historical Palace & Wuxia Mystery (`9:16` Vertical Court Mystery Short)  
> **Runtime / 总时长**: `54.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — built solely from empty red-silk courtyards, plum-snow moon gates, spilled pearls, celadon tea steam, and `[VO_SLOT]` voiceover timing markers.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：大婚前夕，深院红绸在骤雨中浸透成暗沉的绛色。檐下青瓷茶盏还冒着细微热气，门槛内侧却散落着一串绷断的南海东珠——珍珠滚落的方向，并非朝向内室，而是整齐地指向通往梅园月洞门的水渠石缝。一局原本要嫁祸给深院旧人的毒茶案，被一串散珠的方向彻底改写。
- **EN Logline**: On the eve of an imperial union, sudden rain darkens the crimson silk canopies of an empty courtyard. Beneath the eaves, a celadon teacup still steams while a snapped pearl necklace scatters across silk—every pearl rolling not inward toward the chamber, but straight toward the drainage grate beneath the plum-garden moon gate.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_04_古风宫廷权谋成套配乐包_AncientPalaceKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_115_朱红丝绸宫廷夜宴调_CrimsonSilkPalaceNight.cube` | Intensity `0.78`, rich wet silk & deep rain slate |
| Cold Garden LUT (Shots 07–08) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_12_江南水墨青灰低饱和_InkWashDesat.cube` | Intensity `0.66`, stark ink-wash contrast at the moon gate |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` | `overlay_blend`, opacity `0.18` |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass` | Warm gilded serif centered in safe lower third |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json` (`80 BPM` / `Am`)
- **Ambience & Reverb**:
  - Rainy Crimson Courtyard (`-21 dB`, hero acoustic texture): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_16_red_silk_rainy_courtyard_30s.wav`
  - Zen Tea Pavilion Interior (`-24 dB`, Shots 03–04): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav`
  - Reverb IR for inner-monologue `[VO_SLOT]`: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_15_ancient_palace_courtyard_2.90s.wav` (`14%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_16_red_silk_festive_courtyard_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Slow solemn push through rain-darkened silk banners | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_07_绯红丝绸帷幕剧场拉开_CrimsonSilkCurtain_9x16_3s.mp4` (`screen_blend`, `0.0–2.6s`) | `intro_hook` (`bundle_02`) + `scape_16` steady courtyard rain | `[VO_SLOT_01]` `00:00.8–00:04.5` (Poetic, tense): "喜绸挂满西院那夜，一场急雨把朱砂灯笼淋得像将熄的炭火。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_09_steaming_celadon_teacup_rain_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro focus drift across rising mist above celadon porcelain rim | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm` (`5.5–9.8s`, text: `亥时初刻 · 廊下残茶`) | Switch -> `dialogue_voice_pocket` + `scape_13` subtle rain drip | `[VO_SLOT_02]` `00:05.5–00:09.9`: "檐下石桌上摆着一盏刚沏好的雨前茶，茶面浮沫还未散尽，院里却已空无一人。" |
| **S03** | `00:10.5–00:16.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_18_spilled_pearl_necklace_silk_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Sharp punch-in onto severed silk thread & rolling luminous pearls | `03_transitions_视频转场/trans_109_同心水波涟漪扩散遮罩_ConcentricWaterRipple_LumaMatte_9x16.mp4` @ `10.5s` | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `10.5s`; stay `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:11.2–00:15.4`: "唯一凌乱的，是散在绛色锦缎上的十八颗南海珠——丝线断口平齐，像是被利刃一刀挑断。" |
| **S04** | `00:16.0–00:21.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_11_crimson_rose_petals_wet_stone_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Wet courtyard stone strewn with crushed dark crimson petals | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_21_正弦液态波浪分屏遮罩_SinusoidalLiquidDivider_9x16_4s.mp4` (`16.0–19.5s`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:16.5–00:20.9`: "内侍都说这是主人仓皇逃离时扯断的珠链，可顺着青石板上的落花往回找——" |
| **S05** | `00:21.5–00:27.0` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_13_zen_bamboo_tea_room_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Quiet bamboo-screen chamber with spotless dry floor | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass` highlights dry threshold anomaly | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_02_金属弓弦刮擦攀升_MetallicBowScrapeSwell_2s.wav` @ `25.0s` | `[VO_SLOT_05]` `00:22.1–00:26.4`: "内室门槛干爽得没有半点泥水，倒像是有人刻意把珍珠撒在廊下，引走巡夜侍卫的目光。" |
| **S06** | `00:27.0–00:32.5` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_22_moongate_snowy_plum_garden_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Slow hypnotic glide through stone moon gate into cold plum garden | Apply `lut_12_江南水墨青灰低饱和_InkWashDesat.cube`; `03_transitions_视频转场/trans_101_水墨晕染蔓延遮罩_InkBleedBloom_LumaMatte_9x16.mp4` @ `27.0s` | `dialogue_voice_pocket` (hollow space contrast) | `[VO_SLOT_06]` `00:27.6–00:31.9`: "真正失踪的并非茶室里的主客，而是那封藏在东珠夹层里的和亲密约。" |
| **S07** | `00:32.5–00:38.5` (`6.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_08_moongate_snowy_plum_garden_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Subtle heartbeat zoom on drifting petals & chill mist beyond moon gate | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_17_湿版火棉胶银盐边缘微光_WetPlateCollodionShimmer_9x16_4s.mp4` (`screen_blend`, `0.25`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_16_古风战鼓滚奏急刹_WuxiaWarDrumRollCutoff_120bpm_4s.wav` (`34.5–38.5s`) | `[VO_SLOT_07]` `00:33.1–00:37.8`: "数一数锦缎上的珠子：整串原为十九颗，唯独少了最中间那枚空心金珠。" |
| **S08** | `00:38.5–00:44.5` (`6.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_07_ancient_bronze_oil_lamp_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Dramatic flare jolt as bronze lamp illuminates water reflections | Restore `lut_115`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm` (`39.0–43.5s`, text: `第十九颗空心珠 · 密约已换`) | `climax_drop` (`bundle_02` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_30_古战场巨鼓天地重击_ColossalWarDrumDrop_4s.wav` @ `38.5s` | `[VO_SLOT_08]` `00:39.2–00:44.0` (Resolute reveal): "雨夜落珠不是惊慌失措，而是一场借雨声掩盖的绝地换信。" |
| **S09** | `00:44.5–00:49.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_77_朱红宫墙飞雪傲梅古韵_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Receding view of red palace walls & cold plum blossoms | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_20_古风金墨卷轴_9x16.ass` closing epigram | `outro_resolve` (`drums` muted; weeping strings decay) | `[VO_SLOT_09]` `00:45.1–00:49.0`: "天亮之前，整座深宫还以为这只是一场寻常的春雨。" |
| **S10** | `00:49.5–00:54.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_05_古风朱印水墨转章卡_InkSealChapterWipe_9x16_4.5s.mp4` | Locked ink-seal chapter card | Endcard caption: `下集 · 第十九颗珠` | `outro_resolve` fade-out `1.2s` into rain tail | `[VO_SLOT_10]` `00:50.2–00:53.2`: "可梅园外的快马，已经踏出三百里了。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Audio Priority**: Keep `scape_16_red_silk_rainy_courtyard_30s.wav` continuous across S01–S09 at `-22 dB` with a gentle `600 Hz` low-pass during interior S05 so exterior rain feels muffled behind wooden lattice doors.
- **Compiler Pack Binding**: Packaged in `script_pack_02_palace_wuxia.json` (`episode_id: "script_06"`).
