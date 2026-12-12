# Script 01 — The Unopened Hospital Locker / 未开启的病房铁柜

> **Genre / 题材**: Modern Urban Suspense & Mystery (`9:16` Vertical Short Drama)  
> **Runtime / 总时长**: `54.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% empty architectural sets, macro evidence inserts, atmospheric rain B-roll, and `[VO_SLOT]` external narrator timing tracks (zero human faces or code-drawn figures).

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：凌晨两点零七分，安静的特护病房走廊尽头，一间已办理退院手续的 407 病房灯却仍亮着。病床旁那只贴着医院封条的铁柜从未被家属打开。当夜班记录与窗外暴雨声叠合，镜头从空旷走廊逐步推入铁柜前的铜锁、火漆信封与停跳的腕表，揭开一个藏在病历夹外的十二年旧案——最后在封条撕开的一瞬切入猩红悬念定格。
- **EN Logline**: At 02:07 AM, Suite 407 stands vacated yet lit at the end of a sterile hospital corridor. Inside the bedside steel locker sealed since discharge lies an unclaimed wax envelope and a cracked watch—unraveling a twelve-year alibi purely through architectural silence, macro clues, and rhythmic voiceover cues.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_04_都市悬疑112BPM短剧反转阶梯_UrbanSuspense112Stair_30s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_01_都市悬疑成套配乐包_UrbanSuspenseKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_101_医院无菌冷青剧场调_HospitalSterileTeal.cube` | Intensity `0.78`, `pre_overlays` |
| Twist LUT (Shots 08–10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube` | Intensity `0.68`, crushed blacks |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` | `overlay_blend`, opacity `0.24`, loop |
| Halation Accent | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` | `screen_blend`, opacity `0.30` on Shots 06 & 09 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass` | Lower-middle safe zone `Y=1480` |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` (`96 BPM` / `Dm` / `30.0s` seamless loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_lead_melody.wav`
- **Primary Ambience Beds (`-24 dB`)**:
  - Corridor (`00:00.0–00:19.0`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_02_night_hospital_corridor_30s.wav`
  - VIP Suite (`00:19.0–00:54.0`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_01_vip_hospital_room_30s.wav`
- **Convolution Reverb for External `[VO_SLOT]`**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_08_hospital_corridor_1.45s.wav` (`8%` wet for whispered interior memory cues).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_41_暗夜暴雨城市俯瞰雨丝_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Aerial rain soak over dark city blocks | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_09_红色警戒战术雷达锁定_RedAlertRadarLock_9x16_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_13_黑色纪录片石板竖标_NoirDocSlateStrip_9x16.webm` (`1.2–4.2s`, text: `CASE 407 · 02:07 AM`) | `intro_hook` (`bundle_01`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_03_超低频滑音爬升_SubPitchGlideRiser_2s.wav` @ `2.5s` | `[VO_SLOT_01]` `00:00.8–00:04.1` (Calm, low-register hook): "退院记录写着昨夜十一点清空，但四零七病房的灯至今没熄。" |
| **S02** | `00:04.5–00:10.0` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_02_hospital_corridor_night_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Fluorescent corridor perspective stretch | Hard cut on bass downbeat; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass` burns line 2 | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted, `_harmony_pad -4dB`); `scape_02` rises `-22 dB` | `[VO_SLOT_02]` `00:05.0–00:09.5`: "整层走廊只有尽头那扇门缝里漏出一道惨白的冷光。" |
| **S03** | `00:10.0–00:15.5` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_01_vip_hospital_room_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Slow `4°` canted angle into empty VIP room | Cross-dissolve `0.4s`; subtle `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_17_战术警示脉冲边框_TacticalWarningFrame_9x16.webm` (`0.35` opacity) | Hold `dialogue_voice_pocket`; layer `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_01_黑色侦探脉冲_NoirDetective_90bpm_low_subkick.wav` @ `-16 dB` | `[VO_SLOT_03]` `00:10.6–00:15.0`: "病床平整得像从未住过人，唯独床尾铁柜上的封条被换成了新的日期。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_28_antique_brass_padlock_chain_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Crop center `9:16` macro drift across brass shackle | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_03_动态圆形聚光追随遮罩_CircularSpotlightFollow_9x16_4s.mp4` highlighting scratch marks on lock | `tension_build` (`drums 0dB`, `bass 0dB`); `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_02_金属弓弦刮擦攀升_MetallicBowScrapeSwell_2s.wav` @ `19.0s` | `[VO_SLOT_04]` `00:16.0–00:20.2`: "三把钥匙都在前台登记簿上签名入库，可锁孔边缘却有昨晚留下的新划痕。" |
| **S05** | `00:21.0–00:26.0` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_16_golden_antique_skeleton_key_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Rapid punch-in onto tooth notches of fourth key | Cut via `03_transitions_视频转场/trans_103_碎裂玻璃晶格遮罩_VoronoiGlassShard_LumaMatte_9x16.mp4` (`visual_cut_peak_sec` aligned @ `21.0s`) | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_28_金属巨门轰鸣撞击_MetallicTitanBoom_3p5s.wav` peak @ `21.0s`; return `dialogue_voice_pocket` | `[VO_SLOT_05]` `00:21.7–00:25.6`: "直到清洁车底掉出这把没有编号的黄铜钥匙。" |
| **S06** | `00:26.0–00:32.0` (`6.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_02_crimson_wax_sealed_envelope_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Double-pulse heartbeat micro-zoom on intact crimson wax | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_01_刑侦红线线索节点网_DetectiveRedThreadWeb_9x16_4s.mp4` (`screen_blend`, `0.45` opacity) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_10_悬疑心跳追逐_SuspenseHeartbeat_118bpm_low_subkick.wav` | `[VO_SLOT_06]` `00:26.6–00:31.4`: "柜子最深处没有病历，只有一个未拆封的火漆信封，寄件时间是十二年前。" |
| **S07** | `00:32.0–00:37.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_24_fountain_pen_blank_parchment_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Overhead slow glide past uncapped pen & blank transfer form | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm` (`32.5–36.5s`, text: `EVIDENCE #02 · BLANK SIGNATURE`) | Hold `tension_build`; cue `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_13_暗夜心跳高压攀升_DarkHeartbeatTensionCutoff_120bpm_4s.wav` @ `33.5s` (razor cutoff at `37.5s`) | `[VO_SLOT_07]` `00:32.6–00:36.8`: "旁边压着一张空白的监护转移书，墨水还没有完全干透。" |
| **S08** | `00:37.5–00:43.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_25_broken_wristwatch_midnight_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Hard impact jolt on cracked crystal frozen at `00:00` | Switch LUT to `lut_03_悬疑冷调高反差_ThrillerColdNoir.cube`; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_15_悬疑故障闪烁红白_9x16.ass` glitch flash on key reveal | `0.25s` total silence before impact, then `climax_drop` (`4 stems @ 0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav` | `[VO_SLOT_08]` `00:38.2–00:42.5` (Sharp, urgent): "而压在信封上的这块碎表，正是当年失踪值班医生的随身物。" |
| **S09** | `00:43.0–00:49.5` (`6.5s`) | `08_broll_videos_动态自然空镜视频/broll_86_午夜暴雨霓虹无人街角_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back into torrential neon rain outside the hospital gate | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_12_反转寂静真空急刹_PlotTwistVacuumCutoff_120bpm_4s.wav` @ `45.5s` | Hold `climax_drop` until `48.8s`, then vacuum cutoff to bare roomtone `scape_01` | `[VO_SLOT_09]` `00:43.6–00:48.8`: "也就是说，昨晚根本没有病人办退院——有人一直在四零七里，等我们打开这只铁柜。" |
| **S10** | `00:49.5–00:54.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_03_猩红悬念定格脉冲边框_CrimsonCliffhangerPulse_9x16_4s.mp4` | Static locked freeze over `set_02_hospital_corridor_night_9x16.png` (`screen_blend` crimson frame) | Endcard caption: `EPISODE 02 · WHO SIGNED AT 02:07?` (`preset_07_悬疑惊悚红黑冲击标题_9x16.ass`) | `outro_resolve` (`drums` muted, lingering Dm pad tail fade-out `1.2s`) | `[VO_SLOT_10]` `00:50.2–00:53.0` (Whisper): "下集，翻开信封里的第一页。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Timeline Renderer Hook**: Directly compiles into `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py` via `script_pack_01_urban_suspense.json` (`episode_id: "script_01"`).
- **Zero-People Guardrail**: All ten shots use empty sets (`set_01`, `set_02`), macro props (`insert_02`, `insert_16`, `insert_24`, `insert_25`, `insert_28`), and empty rain B-roll (`broll_41`, `broll_86`). Insert human voiceover only at external `[VO_SLOT_01..10]` windows.
