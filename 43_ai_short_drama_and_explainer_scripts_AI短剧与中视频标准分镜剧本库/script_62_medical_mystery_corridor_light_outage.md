# Script 62 — Corridor Light Outage / 深夜急诊长廊停电

> **Genre**: Medical & Hospital Night-Shift Mystery (`9:16` · `56.0s` · `10` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_01_suspense_golden_3s_twist_hook.md`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — nocturnal hospital corridors, rain windows, apothecary annex sets, and macro clues.

## 1. Premise & Arc / 梗概与结构

- **ZH**：暴雨雷电劈过配电楼，三楼东侧外科长廊陷入整整四十七秒黑暗。全院柴油备用电源毫秒级切换，唯独通往管制药库的走廊与老院药房档案柜未亮应急灯。雨窗、拉闸曲线、冷链柜撬痕与沾着手套碎屑的黄铜挂锁，十镜揭穿一场借雷暴掩护的内鬼调包案。
- **EN**: Lightning rocks the hospital substation and plunges East Surgical Wing into a 47-second blackout—yet backup power fires everywhere except the controlled-pharmacy corridor. Ten vertical shots follow rain-slick windows, a scraped brass padlock, and an unmarked master key to expose a staged storm-cover bypass.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_04_都市悬疑112BPM短剧反转阶梯_UrbanSuspense112Stair_30s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_101_医院无菌冷青剧场调_HospitalSterileTeal.cube` (`0.74`); Outage S05–S06 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube` (`0.78`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` (`overlay_blend`, `0.22`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_15_悬疑故障闪烁红白_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` (`96 BPM` / `Dm` — drums, bass, harmony_pad, lead_melody).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_02_night_hospital_corridor_30s.wav` (`-24 dB`), `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_30_traditional_apothecary_hall_30s.wav`, IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_08_hospital_corridor_1.45s.wav` (`9%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_14_倒计时滴答转超低重击_TickingClockToSubImpactSignature.wav` @ `51.8s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`10` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`35_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.5` (`5.5s`) | `broll_08` Rainstorm neon night | `camcurve_05_seismic_impact_trauma_shake` · `hook_15` + `l3rd_alpha_05` (`BLACKOUT · 00:47`) | `intro_hook` + `riser_29` EMP drop @ `0.2s` | `[VO_SLOT_01]` `00:00.7–00:04.9` (Urgent thriller): "暴雨夜一次普通跳闸，全院应急供电零点三秒恢复——唯独三楼药库走廊黑了四十七秒。" |
| **S02** | `00:05.5–00:11.0` (`5.5s`) | `broll_166` Night hospital corridor | `camcurve_22_horror_twitch_glitch_jolt` · `box_alpha_17` (`BREAKER B3 MANUAL TRIP`) | `dialogue_voice_pocket` + `foley_59` window rain @ `6.6s` | `[VO_SLOT_02]` `00:06.1–00:10.5`: "配电日志里没有雷击过载波形，三号分闸显示的却是标准手动断开曲线。" |
| **S03** | `00:11.0–00:16.5` (`5.5s`) | `broll_168` Rainy floor-to-ceiling glass | `camcurve_01_docu_handheld_breathe` · `23_/fg_anim_04` glass rain; wipe out `alpha_trans_03` | `dialogue_voice_pocket` + `foley_47` window latch @ `13.0s` | `[VO_SLOT_03]` `00:11.5–00:16.0`: "楼梯间半开的消防窗台还滴着雨水，有人趁停电把盲区连成直通药房的暗道。" |
| **S04** | `00:16.5–00:22.0` (`5.5s`) | `set_30` Traditional apothecary annex | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_03` brushed steel shutter | `tension_build` + `foley_11` drawer slide @ `18.0s` | `[VO_SLOT_04]` `00:17.2–00:21.5`: "等应急灯重新亮起，门禁没有报警，老院连廊的备用冷链柜却多了一道撬痕。" |
| **S05** | `00:22.0–00:28.0` (`6.0s`) | `38_/era_21` Walnut apothecary room | `camcurve_09_macro_focus_drift_float` · `lut_03` + `46_/box_07` dossier card (`BATCH #09-C`) | `tension_build` + `foley_39` glass flask clink @ `24.1s` | `[VO_SLOT_05]` `00:22.5–00:27.4`: "架上十二支对照样本排得整整齐齐，只有第三排最里面的那支瓶底温度高了四度。" |
| **S06** | `00:28.0–00:34.0` (`6.0s`) | `27_/insert_28` Brass padlock & chain | `camcurve_06_heartbeat_double_pulse_zoom` · `hud_alpha_17` tactical warning pulse | `tension_build` + `foley_08` padlock snap @ `29.2s` | `[VO_SLOT_06]` `00:28.6–00:33.3`: "机械备用锁扣看似严丝合缝，锁芯凹槽却卡着半截刚才沾上的橡胶手套碎屑。" |
| **S07** | `00:34.0–00:39.5` (`5.5s`) | `27_/insert_16` Antique master key | `camcurve_14_crash_zoom_punch_in` · Wipe out `alpha_trans_11` obsidian tile cascade | `climax_drop` + `foley_07` key turn @ `34.4s` | `[VO_SLOT_07]` `00:34.6–00:38.9` (Twist): "能同时拿到配电室总钥匙和老药库机械钥匙的人，今晚夜班名单上绝不超过两位。" |
| **S08** | `00:39.5–00:45.5` (`6.0s`) | `broll_167` Dark tungsten duty room | `camcurve_13_dutch_angle_tension_tilt` · Canted light over duty roster desk | `climax_drop` + `riser_28` metallic boom @ `39.7s` | `[VO_SLOT_08]` `00:40.2–00:44.9`: "他算准停电四十七秒足以避开走廊主摄，却忘了配电箱自带独立的离线红外计数。" |
| **S09** | `00:45.5–00:51.5` (`6.0s`) | `broll_86` Rainy empty street corner | `camcurve_08_cinematic_slow_pull_out` · `l3rd_alpha_13` (`IR LOG · 02:41:09`) | `climax_drop` -> cut drums @ `50.8s` | `[VO_SLOT_09]` `00:46.1–00:50.8`: "那张离线内存卡此刻就在我口袋里，雨刚停，交接班的钟声只剩最后十分钟。" |
| **S10** | `00:51.5–00:56.0` (`4.5s`) | `bumper_04` Gold twist cliffhanger | Locked cliffhanger frame · `preset_15` title `NEXT EPISODE · THE UNLABELLED VIAL` | `outro_resolve` + `mnemonic_14` @ `51.8s` | `[VO_SLOT_10]` `00:52.2–00:55.1`: "那支温热的试剂瓶，究竟藏着谁不敢见光的化验结果？" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_16_medical_night_shift_mystery.json` (`episode_id: "script_62"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_62",
  "title_zh": "深夜急诊长廊停电",
  "title_en": "Corridor Light Outage",
  "genre": "medical_night_shift_mystery",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.35, "fade_out": 0.8},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_101_医院无菌冷青剧场调_HospitalSterileTeal.cube", "intensity": 0.74, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_08_暗夜暴雨霓虹细雨淅沥_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S02", "path": "08_broll_videos_动态自然空镜视频/broll_166_深夜医院冷光走廊空镜_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S03", "path": "08_broll_videos_动态自然空镜视频/broll_168_雨夜都市落地窗卧室空镜_9x16_6s.mp4", "duration": 5.5, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_03_拉丝钢金库机械快门_BrushedSteelVaultShutter_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_30_traditional_apothecary_hall_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.1},
    {"id": "S05", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_21_victorian_walnut_apothecary_room_16x9.png", "duration": 6.0, "ken_burns": "pan_left", "zoom_amount": 0.08, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube", "intensity": 0.78, "stage": "pre_overlays"}},
    {"id": "S06", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_28_antique_brass_padlock_chain_16x9.png", "duration": 6.0, "ken_burns": "zoom_in", "zoom_amount": 0.12, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube", "intensity": 0.78, "stage": "pre_overlays"}},
    {"id": "S07", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_16_golden_antique_skeleton_key_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.14, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_11_黑曜石板岩几何瓷砖瀑布_ObsidianSlateTileCascade_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S08", "path": "08_broll_videos_动态自然空镜视频/broll_167_冷峻暗黑审讯室悬疑空镜_9x16_6s.mp4", "duration": 6.0, "loop": true},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_86_午夜暴雨霓虹无人街角_9x16_6s.mp4", "duration": 6.0, "loop": true},
    {"id": "S10", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_04_暗金宿命反转定格边框_GoldTwistCliffhanger_9x16_4.5s.mp4", "duration": 4.5, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_15_突发快讯几何光带横扫_FlashRibbonWipe_9x16_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.4, "opacity": 0.55},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm", "mode": "auto", "start": 0.9, "duration": 3.9, "opacity": 0.9},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_17_暖调通知浮窗下滑提示条_WarmNotificationToast_9x16.webm", "mode": "auto", "start": 6.2, "duration": 4.0, "opacity": 0.9},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_17_战术警示脉冲边框_TacticalWarningFrame_9x16.webm", "mode": "auto", "start": 28.5, "duration": 4.9, "opacity": 0.85}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_harmony_pad.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_drums.wav", "loop": true, "gain_db": -16.0, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_02_night_hospital_corridor_30s.wav", "loop": true, "gain_db": -24.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_29_电脉冲震荡低频轰击_CyberEMPSubDrop_3s.wav", "at": 0.2, "align_peak": true, "gain_db": -10.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_08_厚重黄铜挂锁扣合_HeavyBrassPadlockSnap.wav", "at": 29.2, "align_peak": true, "gain_db": -11.0},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_28_金属巨门轰鸣撞击_MetallicTitanBoom_3p5s.wav", "at": 39.7, "align_peak": true, "gain_db": -10.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_14_倒计时滴答转超低重击_TickingClockToSubImpactSignature.wav", "at": 51.8, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_15_悬疑故障闪烁红白_9x16.ass", "box_bg": false}
}
```
