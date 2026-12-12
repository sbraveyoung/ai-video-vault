# Script 07 — The Sword in the Mossy Cliff / 青苔绝壁断剑

> **Genre / 题材**: Historical Palace & Wuxia Mystery (`9:16` Vertical Wuxia Action-Mystery Short)  
> **Runtime / 总时长**: `52.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely cloud-shrouded cliffs, bamboo canyon bridges, bronze sword hilts, mossy locket relics, and external `[VO_SLOT]` voice cues.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：云海深处的青苔绝壁石缝间，插着半截锈蚀却未卷刃的青铜断剑，剑柄缠绳早在十年前风化殆尽。江湖传言十年前崖顶双雄同归于尽，但当镜头沿索桥、残阶与青苔间的银锁一路追索，石壁上那道自下而上的剑痕揭穿了真相：那一剑不是为了杀敌，而是为了斩断追兵索道、护住山谷里最后一枚平安符。
- **EN Logline**: Half-buried in a moss-draped cliff fissure above the clouds sits a bronze sword hilt whose blade never dulled. Legend claims two rivals perished atop the summit ten years ago—until canyon bridges, temple ruins, and an upward-carved gouge in wet stone prove the final stroke severed the pursuers' bridge to save a hidden relic below.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_08_国风武侠136BPM急促战鼓连斩_Wuxia136BattleCut_30s_9x16.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_112_禅意竹林翡翠薄雾调_ZenBambooJadeMist.cube` | Intensity `0.80`, deep jade moss & misty canyon slate |
| Sunset Flashback LUT (Shots 08–09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_02_古风仙侠温润胶片_GuofengWarmJade.cube` | Intensity `0.74`, gilded amber cliff sunset |
| Film Texture | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` | `overlay_blend`, opacity `0.20` |
| Sword Slash Transition | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_01_极速光刃闪白冲击套件_LaserBladeFlash_9x16_60fps.mp4` | `screen_blend` peak synced to drum hits |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_20_古风金墨卷轴_9x16.ass` | Dynamic ink-gold calligraphy captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_07_wuxia_epic_battle.json` (`128 BPM` / `Em` / `30.0s` loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_07_wuxia_epic_battle_128bpm_Em_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_07_wuxia_epic_battle_128bpm_Em_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_07_wuxia_epic_battle_128bpm_Em_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_07_wuxia_epic_battle_128bpm_Em_lead_melody.wav`
- **Ambience & Space**:
  - Bamboo Pavilion Mountain Wind (`-23 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav`
  - Vast Canyon Reverb IR: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` (`15%` wet on `[VO_SLOT]` legend narration).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_24_cliffside_stone_pagoda_steps_clouds_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Ascending tilt up cloud-wrapped stone steps | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_11_泼墨金箔惊雷画卷展开_InkGoldScrollUnfurl_9x16_3s.mp4` (`0.0–2.5s`) | `intro_hook` (`bundle_07`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_24_国风雷霆蓄势高潮_GuofengThunderBuildRiser_120bpm_8s.wav` (tail `2.0–4.5s`) | `[VO_SLOT_01]` `00:00.7–00:04.1` (Gritty martial-arts storyteller): "十年前断云崖一役，江湖人只记得崖顶折了半柄青铜剑。" |
| **S02** | `00:04.5–00:10.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_17_bronze_sword_hilt_stone_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_11_wuxia_sword_clash_shockwave.json` · Vertical `9:16` crop slamming onto bronze sword hilt embedded in rock | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_01_极速光刃闪白冲击套件_LaserBladeFlash_9x16_60fps.mp4` @ `4.5s` | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_30_古战场巨鼓天地重击_ColossalWarDrumDrop_4s.wav` peak @ `4.5s`; drop to `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:05.2–00:09.5`: "十年风雨把剑穗吹成了青苔，可石缝里的刃口却至今亮得照人。" |
| **S03** | `00:10.0–00:15.5` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_06_bamboo_canyon_bridge_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Swaying fog across narrow bamboo canyon suspension bridge | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm` (`10.5–14.5s`, text: `断云索桥 · 剑痕逆向`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_22_古风武侠战鼓_WuxiaWarDrums_132bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:10.6–00:15.0`: "说书人总讲这是两位宗师争锋失手留下的败笔，可真正懂剑的人只看一眼就沉默了。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_15_翡翠竹海石阶流动白雾_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Mist gliding over damp emerald stone steps | `03_transitions_视频转场/trans_07_云雾缭绕穿云遮罩_CloudMistWipe_LumaMatte_1080p60.mp4` @ `15.5s` | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:16.1–00:20.4`: "崖壁上那道三尺深痕，起势在低处，收锋却指着半空中的吊桥主缆。" |
| **S05** | `00:21.0–00:26.5` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_15_mossy_sunken_stone_temple_ruins_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_21_reveal_crane_descend.json` · Vertical crane descend into forgotten sunken stone ruins | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_01_对角利刃分屏滑入_DiagonalRazorSplitSlide_9x16_4s.mp4` (`21.0–24.5s`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_23_古风武侠战鼓_WuxiaWarDrums_132bpm_mid_taiko_snare.wav` @ `-13 dB` | `[VO_SLOT_05]` `00:21.6–00:25.9`: "那根本不是决斗的招式——那是借山风回身一记断桥截路，把百名追兵拦在了绝壁之外。" |
| **S06** | `00:26.5–00:32.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_26_silver_locket_mossy_stone_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Tender macro hover over tarnished silver locket nestled in damp moss | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_20_古风金墨卷轴_9x16.ass` highlights engraved crest | Sudden drop to `dialogue_voice_pocket` (emotional silence) | `[VO_SLOT_06]` `00:27.1–00:31.5`: "顺着断缆垂落的石窝往下寻三丈，青苔盖着一枚从未打开过的旧银锁。" |
| **S07** | `00:32.0–00:37.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_82_翠竹林海雾霭石阶古刹_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_03_whip_pan_right_snap.json` · Fast bamboo wind rush transitioning toward dusk cliff | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_16_古风战鼓滚奏急刹_WuxiaWarDrumRollCutoff_120bpm_4s.wav` (`33.5–37.5s`) | `tension_build` crescendo -> hard silence cutoff @ `37.5s` | `[VO_SLOT_07]` `00:32.6–00:36.9`: "当年背剑上崖的人从未败给对手，他只是把生路留给了山谷里的渡舟，自己把剑永远钉在了云端。" |
| **S08** | `00:37.5–00:43.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_79_悬崖古松残阳叠嶂暖金_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_11_wuxia_sword_clash_shockwave.json` · Golden sunset ridge reveal over ancient cliff pine | Switch LUT to `lut_02_古风仙侠温润胶片_GuofengWarmJade.cube`; `av_trans_01_极速光刃闪白冲击套件_LaserBladeFlash_9x16_60fps.mp4` @ `37.5s` | `climax_drop` (`bundle_07` all 4 stems @ `0dB`) + `riser_30` colossal drum boom | `[VO_SLOT_08]` `00:38.2–00:42.5` (Heroic resonance): "青铜会生锈，铁索会断绝，唯有那一剑护下的山河无恙。" |
| **S09** | `00:43.0–00:48.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_76_仙侠云海浮峰飞瀑亭台_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Sweeping pull-out over sunlit cloud peaks & waterfalls | `03_transitions_视频转场/trans_101_水墨晕染蔓延遮罩_InkBleedBloom_LumaMatte_9x16.mp4` @ `47.2s` | `outro_resolve` (`drums` muted; soaring xiao/strings fade) | `[VO_SLOT_09]` `00:43.6–00:47.5`: "十年后云海再起，终于有人读懂了石壁上的那道逆痕。" |
| **S10** | `00:48.0–00:52.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_06_仙侠玉光流云章节卡_XianxiaCloudChapter_9x16_3.8s.mp4` | Locked jade cloud chapter card (`+0.2s` fade) | Endcard caption: `青苔断剑录 · 终章待续` | `outro_resolve` soft decay to wind hush | `[VO_SLOT_10]` `00:48.6–00:51.3`: "而银锁里的地契，指向了下一座孤城。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Rhythm Sync**: Align S02 (`4.5s`) and S08 (`37.5s`) blade-slash transitions precisely to `beatgrid_08` war-drum downbeats (`136 BPM` visual snap, `128 BPM` score lock).
- **Compiler Pack Binding**: Packaged in `script_pack_02_palace_wuxia.json` (`episode_id: "script_07"`).
