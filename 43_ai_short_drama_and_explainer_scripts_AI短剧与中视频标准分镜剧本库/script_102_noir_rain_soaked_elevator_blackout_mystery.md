# Script 102 — Rain-Soaked Elevator Blackout Mystery / 暴雨夜停电电梯密室悬疑：十三楼断电

> **Genre**: Vertical Locked-Room Urban Suspense Short Drama (`9:16` · `50.0s` · `9` Shots · `30 fps` · `1080×1920`)  
> **Paired Executable Pack (`43_`)**: `43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_pack_26_noir_mystery_horology_vertical.json` (`episode_id: "script_102"`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_03_wechat_channels_9x16.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_01_suspense_golden_3s_twist_hook.md`  
> **Vector Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_15_几何沙漏金沙循环_GeometricHourglassSand_9x16.svg` · `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_04_四角取景框锁定_CornerViewfinderLockOn.json`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — empty rain-slick lobby, elevator doors, garage, broken midnight watch; external `[VO_SLOT]` / `[EXT_AROLL_SLOT]` tracks stay outside vault media.

---

## 1. Premise & External-vs-Vault Track Separation / 剧情大纲与外置/库内轨分离

- **ZH**：暴雨雷电劈落大厦变压器，零点零七分电梯骤停在并不存在标识的十三层夹层。九个冷青暗调竖屏空镜以停摆电梯厅、断电地下车库、碎裂零点腕表与监控红点框层层收紧密室压迫感——待备用电源重启开门，轿厢空无一物，只剩一张刷在三分钟后的顶楼门禁记录。
- **EN**: Lightning strikes a downtown transformer at 00:07, trapping a service elevator between floors during a torrential storm. Nine cold-cyan vertical empty-set shots tighten across the empty elevator lobby, flooded garage, midnight broken watch, and CCTV reticle—until emergency power restores and reveals an access swipe timestamped three minutes ahead.
- **External vs. Vault Track Contract**:
  - **External Tracks (Not Stored in Vault)**: `[VO_SLOT_01..09]` dry thriller narration (convolved with `ir_05_concrete_interrogation_0.85s.wav` at 16% wet) + optional `[EXT_AROLL_SLOT_A]` (`S05` 1.2s external floor-display overlay text).
  - **On-Disk Vault Tracks (`01_`–`50_`)**: Verified empty architecture (`01_` + `08_`), `27_` macro watch insert, `44_` steel vault shutter wipe, `32_` CCTV alpha frame, `40_` noir 4-stem score, `41_` elevator chime & vault clang foley.

---

## 2. Look, Color & 4-Stem Audio Bus / 调色、胶片与四轨声场

- **LUTs (`06_`)**: Global `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_38_哥特暗黑冷青低光_GothicDarkColdCyan.cube` (`0.78`); Blackout Climax S05–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube` (`0.74`).
- **Grain & Subs (`34_` / `12_`)**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` (`0.18`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_15_悬疑故障闪烁红白_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` (`96 BPM / Dm`); Pacing `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_04_都市悬疑112BPM短剧反转阶梯_UrbanSuspense112Stair_30s_9x16.json`.
- **Ambience, IR & Sonic Logo (`36_` / `45_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_02_night_hospital_corridor_30s.wav` (`-23 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav`, Logo `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_14_倒计时滴答转超低重击_TickingClockToSubImpactSignature.wav` @ `46.2s`.

---

## 3. Shot-by-Shot Production Breakdown / 逐镜头分镜表 (`9` Shots · `50.0s`)

| Shot | Timecode | Verified Vault Visual Path | Curve (`32_`) & Graphics/Wipe (`35_`/`37_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | External `[VO_SLOT]` Cue |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_08_暗夜暴雨霓虹细雨淅沥_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_09_红色警戒战术雷达锁定_RedAlertRadarLock_9x16_3s.mp4` + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm` | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_59_雨滴急敲玻璃窗簇响_RaindropWindowGlassTapCluster.wav` @ `0.5s` | `[VO_SLOT_01]` `00:00.6–00:04.8`: "零点零七分，一道雷劈断了整栋金融塔的主电缆。" |
| **S02** | `00:05.5–00:11.5` (`6.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_29_modern_elevator_lobby_9x16.png` (`zoom_in 0.11`) | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_alpha_02_监控CCTV角标呼吸红点_SurveillanceCCTVFrame_9x16.webm` | `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_67_电梯抵达清脆提示与开门_ElevatorChimeAndDoorSlide.wav` @ `6.2s` | `[VO_SLOT_02]` `00:06.1–00:10.8`: "三号货梯停在十三楼——可这栋楼的按键板上，根本没有十三层。" |
| **S03** | `00:11.5–00:17.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_161_冷峻刑侦临床暗黑悬疑地下车库_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_10_cctv_micro_jitter_lock.json` · Underground backup generator hum | `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_53_水泥长廊空旷回响步_FootstepsConcreteCorridorEcho.wav` @ `12.5s` | `[VO_SLOT_03]` `00:12.1–00:16.4`: "物业冲进地下配电室合闸时，监控画面整整丢失了四十二秒。" |
| **S04** | `00:17.0–00:22.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_166_深夜医院冷光走廊空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Wipe out `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_03_拉丝钢金库机械快门_BrushedSteelVaultShutter_9x16.webm` | `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_46_铁质牢门金库闸咣当_IronPrisonVaultGateClang.wav` @ `22.2s` | `[VO_SLOT_04]` `00:17.6–00:21.9`: "应急灯亮起的一瞬，冷白走廊里没有脚步，只有轿厢钢门缓缓滑开。" |
| **S05** | `00:22.5–00:28.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_25_broken_wristwatch_midnight_9x16.png` (`zoom_in 0.13`) | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · `lut_116` + `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_07_卷宗物证框印章定格动效_CaseFileStampFrame_9x16.webm` | `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_15_机械腕表上链咔哒_MechanicalWristwatchWindTick.wav` @ `23.4s` | `[VO_SLOT_05]` `00:23.1–00:27.4`: "轿厢地板角落静静躺着一块震碎表镜的机械表，指针死死卡在零点零七。" |
| **S06** | `00:28.0–00:33.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_167_冷峻暗黑审讯室悬疑空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · `lut_116` + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_03_历史时间轴脉冲标尺_TimelineScrubberRuler_9x16_4s.mp4` | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_12_反转寂静真空急刹_PlotTwistVacuumCutoff_120bpm_4s.wav` @ `31.0s` | `[VO_SLOT_06]` `00:28.6–00:32.8`: "所有人以为这是起意外被困——直到机房导出刷卡日志。" |
| **S07** | `00:33.5–00:39.5` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_174_深夜无人地铁站台空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · `lut_116` + wipe `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_35_极速动感黑曜石竖条扫屏_MotionBlurObsidianBars_9x16.webm` | `climax_drop` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav` @ `33.8s` | `[VO_SLOT_07]` `00:34.1–00:38.8`: "断电期间，顶楼机密库的门禁卡在零点十分被精准刷开，而持卡人正是被锁进三号梯的那位！" |
| **S08** | `00:39.5–00:46.0` (`6.5s`) | `08_broll_videos_动态自然空镜视频/broll_188_雨夜车镜散景水珠特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · `lut_116` wet rain reflection drifting | `outro_resolve` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_77_轿车钢门扎实闷响关闭_SteelCarDoorSolidThudShut.wav` @ `40.5s` | `[VO_SLOT_08]` `00:40.1–00:45.2`: "那块碎掉的腕表不是挣扎留下的，而是用来制造不在场证明的定时筹码。" |
| **S09** | `00:46.0–00:50.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_03_猩红悬念定格脉冲边框_CrimsonCliffhangerPulse_9x16_4s.mp4` | Locked pulse border · `preset_15` `FLOOR 13 · LOG MISMATCH` | `outro_resolve` + `mnemonic_14` @ `46.2s` | `[VO_SLOT_09]` `00:46.5–00:49.4`: "那场暴雨，真的是天灾吗？" |

---

## 4. Machine-Executable Binding / 自动化渲染引擎对接

Complete `timeline_edit_ready` (`26_` schema v1.0) is bundled in `43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_pack_26_noir_mystery_horology_vertical.json` (`episodes[1]`, `recipe_id: "cat43_script_102"`), pre-validated via `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py --dry-run`.
