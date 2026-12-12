# Script 82 — Laser Grid Calibration / 红外激光阵列零点校准

> **Genre**: Heist & Vault Security Thriller (`9:16` · `54.0s` · `10` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_02_douyin_9x16_1080p60.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_04_cyber_scifi_high_speed_decode.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_29_全息战术雷达扫描_HolographicRadarSweep_9x16.svg` + `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_08_脉冲雷达信标_PulsingRadarBeacon.json`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — museum marble halls, optical laser sweeps, crystal prism refraction, telemetry HUDs, `[VO_SLOT]` cues.

## 1. Premise & Arc / 梗概与结构

- **ZH**：午夜零点零三分，美术馆大理石穹顶大厅启动每二十四小时一次的红外激光零点校准，三十二束交叉光幕在四秒内逐排偏移两度。十个紧绷的竖屏镜头穿过电梯玄关、光学棱镜展台、百叶光栅与碳纤维转场，拆解一场利用中央空调热对流折射光路的无痕绕行术。
- **EN**: At 00:03 AM, the museum marble rotunda runs its daily optical-grid recalibration, tilting thirty-two infrared beams two degrees across four seconds. Ten razor-sharp vertical shots weave elevator lobbies, glass-prism refraction stages, laser depth scans, and thermal drift into a ghost-clean bypass without tripping a single sensor.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_23_半拍悬疑陷阱重坠_HalftimeTrap140to70_30s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_06_赛博雨夜暗黑成套配乐包_CyberpunkRainNoirKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` (`0.74`); Breach S06–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_90_钛合金科幻冷钢金属影调_TitaniumSciFiSteel.cube` (`0.72`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` (`0.16`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_37_科幻全息青光扫描_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_03_cyberpunk_neon_drive.json` (`120 BPM` / `Fm`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav` (`-24 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav` (`8%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_14_倒计时滴答转超低重击_TickingClockToSubImpactSignature.wav` @ `49.8s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`10` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`35_`/`37_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `broll_228` Museum marble rotunda | `camcurve_07_cinematic_slow_push_in` · `hook_09` Red alert radar + `l3rd_alpha_03` (`CALIBRATION · 00:03:00`) | `intro_hook` + `foley_72` sonar ping @ `0.5s` | `[VO_SLOT_01]` `00:00.6–00:04.5` (Crisp urgent): "零点零三分，大厅三十二束红外激光同时眨眼——那是整座安防系统唯一的四秒盲窗。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `set_21` Marble rotunda axis plate | `camcurve_10_cctv_micro_jitter_lock` · `hud_17` Optical depth laser grid overlay | `dialogue_voice_pocket` + `foley_73` telemetry beep @ `6.2s` | `[VO_SLOT_02]` `00:05.6–00:09.9`: "每束光幕间距只有十八厘米，任何实体挡光超过三毫秒，电磁门就会从天花板垂直坠落。" |
| **S03** | `00:10.5–00:16.0` (`5.5s`) | `set_29` Empty elevator lobby | `camcurve_02_suspense_dolly_zoom_vertigo` · `46_/box_alpha_09` hologram panel (`HVAC DRIFT +6.4°C`); wipe `alpha_trans_15` | `dialogue_voice_pocket` + `foley_67` elevator chime @ `11.5s` | `[VO_SLOT_03]` `00:11.1–00:15.4`: "他们没有切断总闸，而是在地下机房把南侧新风口调高了六度，制造出一道透明热空气幕。" |
| **S04** | `00:16.0–00:21.5` (`5.5s`) | `broll_94` Crystal prism refraction stage | `camcurve_09_macro_focus_drift_float` · Post-wipe `alpha_trans_15` carbon hex; optical refraction demonstration | `tension_build` + `foley_71` UI glass tone @ `17.2s` | `[VO_SLOT_04]` `00:16.6–00:20.9`: "冷热气团交界处折射率发生微小偏移，接收端以为光路笔直，实际光束已被抬高了十二厘米。" |
| **S05** | `00:21.5–00:27.0` (`5.5s`) | `38_/era_19` Vintage marble corridor | `camcurve_01_docu_handheld_breathe` · `hud_alpha_09` circular scan reticle sweeping floor seams | `tension_build` + `foley_49` marble echoes @ `22.8s` | `[VO_SLOT_05]` `00:22.1–00:26.4`: "校准程序从北墙扫到南廊，激光阵顺着大理石拼缝滑过，在地面投下一道狭窄的安全走廊。" |
| **S06** | `00:27.0–00:32.5` (`5.5s`) | `broll_151` Obsidian mirror plinth | `camcurve_06_heartbeat_double_pulse_zoom` · `lut_90` titanium steel + `hud_23` chronometer sweep | `tension_build` + `riser_15` neon arc cutoff @ `30.5s` | `[VO_SLOT_06]` `00:27.6–00:31.9`: "离核心展台只剩最后两米，倒计时跌进一点五秒——接收器突然捕捉到一丝异常散射！" |
| **S07** | `00:32.5–00:38.5` (`6.0s`) | `turn_38` Faceted emerald jewel rotation | `camcurve_14_crash_zoom_punch_in` · `lut_90` + `hud_alpha_17` tactical warning frame; wipe `alpha_trans_25` | `climax_drop` + `foley_80` shield power down @ `32.9s` | `[VO_SLOT_07]` `00:33.1–00:37.9` (Peak tension): "自动补偿镜面瞬间反转角度，红光擦过玻璃罩边缘零点三毫米，却恰好把折射光送回了接收孔！" |
| **S08** | `00:38.5–00:44.0` (`5.5s`) | `broll_161` Cold basement security garage | `camcurve_13_dutch_angle_tension_tilt` · Post-wipe `alpha_trans_25` frosted cyan louver; status green | `climax_drop` + `riser_29` EMP sub drop @ `38.9s` | `[VO_SLOT_08]` `00:39.1–00:43.4`: "零点零三分零四秒，系统日志写下冰冷一行：光学阵列自检通过，零偏移、零入侵。" |
| **S09** | `00:44.0–00:49.5` (`5.5s`) | `27_/insert_14` Crystal hourglass macro | `camcurve_08_cinematic_slow_pull_out` · Sand grains freeze against dark glass reflection | `outro_resolve` + `foley_61` shutter snap @ `45.2s` | `[VO_SLOT_09]` `00:44.6–00:48.9`: "监控画面完好无损，唯有展台玻璃内侧，留下一片尚未散尽的温热雾气。" |
| **S10** | `00:49.5–00:54.0` (`4.5s`) | `bumper_07` Cyber glitch opener/outro | Locked slate · `preset_37` next chapter `CASE 03 · VELVET DECOY` | `outro_resolve` + `mnemonic_14` @ `49.8s` | `[VO_SLOT_10]` `00:50.1–00:53.2` (Icy finish): "最完美的盲区，永远藏在校准合格的绿灯里。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_21_heist_vault_security_thrillers.json` (`episode_id: "script_82"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_82",
  "title_zh": "红外激光阵列零点校准",
  "title_en": "Laser Grid Calibration",
  "genre": "heist_vault_security_thrillers",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.25, "fade_out": 0.75},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube", "intensity": 0.74, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_228_古典大理石博物馆穹顶大厅空镜_16x9_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S02", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_21_museum_marble_rotunda_16x9.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.09},
    {"id": "S03", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_29_modern_elevator_lobby_9x16.png", "duration": 5.5, "ken_burns": "pan_left", "zoom_amount": 0.08, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_15_赛博霓虹碳纤维六角蜂巢_CyberCarbonHexWipe_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "08_broll_videos_动态自然空镜视频/broll_94_水晶棱镜彩虹折射展台_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S05", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_19_vintage_marble_bank_hall_brass_16x9.png", "duration": 5.5, "ken_burns": "pan_right", "zoom_amount": 0.08},
    {"id": "S06", "path": "08_broll_videos_动态自然空镜视频/broll_151_竖屏黑曜石奢华镜面展台流金扫光_9x16_6s.mp4", "duration": 5.5, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_90_钛合金科幻冷钢金属影调_TitaniumSciFiSteel.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S07", "path": "13_3d_turntables_3D模型动态旋转视频/turn_38_多面切工祖母绿宝石360旋转_9x16_1080x1920.mp4", "duration": 6.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_90_钛合金科幻冷钢金属影调_TitaniumSciFiSteel.cube", "intensity": 0.72, "stage": "pre_overlays"}, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_25_磨砂青蓝玻璃百叶遮幕_FrostedCyanGlassLouver_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S08", "path": "08_broll_videos_动态自然空镜视频/broll_161_冷峻刑侦临床暗黑悬疑地下车库_9x16_6s.mp4", "duration": 5.5, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_90_钛合金科幻冷钢金属影调_TitaniumSciFiSteel.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S09", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_14_crystal_hourglass_sand_macro_9x16.png", "duration": 5.5, "ken_burns": "zoom_out", "zoom_amount": 0.09},
    {"id": "S10", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_07_赛博故障能量开场面板_CyberGlitchOpener_9x16_3.5s.mp4", "duration": 4.5, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_09_红色警戒战术雷达锁定_RedAlertRadarLock_9x16_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.4, "opacity": 0.5},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_03_赛博青霓虹切角HUD条_CyberNeonHudStrip_9x16.webm", "mode": "auto", "start": 0.7, "duration": 3.8, "opacity": 0.9},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_17_赛博光学深度激光扫描网_OpticalDepthLaserGrid_9x16_4s.mp4", "mode": "auto", "start": 5.5, "duration": 4.4, "opacity": 0.5},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_09_赛博全息信息面板展开_CyberHologramUnfold_9x16.webm", "mode": "auto", "start": 11.2, "duration": 4.2, "opacity": 0.9},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_09_环形AI扫描进度瞄准镜_CircularAiScanReticle_9x16.webm", "mode": "auto", "start": 22.0, "duration": 4.5, "opacity": 0.85},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_17_战术警示脉冲边框_TacticalWarningFrame_9x16.webm", "mode": "auto", "start": 32.8, "duration": 4.8, "opacity": 0.85}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_03_cyberpunk_neon_drive_120bpm_Fm_harmony_pad.wav", "loop": true, "gain_db": -18.5, "fade_in": 0.3, "fade_out": 1.1},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_03_cyberpunk_neon_drive_120bpm_Fm_drums.wav", "loop": true, "gain_db": -17.0, "fade_in": 0.3, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav", "loop": true, "gain_db": -24.0, "fade_in": 0.4, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_72_雷达声呐单次脉冲滴声_RadarSonarSinglePing.wav", "at": 0.5, "align_peak": true, "gain_db": -10.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_67_电梯抵达清脆提示与开门_ElevatorChimeAndDoorSlide.wav", "at": 11.5, "align_peak": true, "gain_db": -11.5},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_15_霓虹电弧过载急停_NeonArcOverloadCutoff_120bpm_4s.wav", "at": 30.5, "align_peak": true, "gain_db": -10.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_80_科幻能量护盾降频关闭_SciFiEnergyShieldPowerDown.wav", "at": 32.9, "align_peak": true, "gain_db": -10.0},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_29_电脉冲震荡低频轰击_CyberEMPSubDrop_3s.wav", "at": 38.9, "align_peak": true, "gain_db": -10.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_14_倒计时滴答转超低重击_TickingClockToSubImpactSignature.wav", "at": 49.8, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_37_科幻全息青光扫描_9x16.ass", "box_bg": false}
}
```
