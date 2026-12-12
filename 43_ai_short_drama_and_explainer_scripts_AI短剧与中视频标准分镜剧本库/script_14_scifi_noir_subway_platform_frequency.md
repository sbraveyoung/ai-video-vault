# Script 14 — Subway Platform Frequency / 午夜地铁站台的异常频率

> **Genre / 题材**: Sci-Fi & Neo-Noir Thriller (`9:16` Vertical Urban Sci-Fi Mystery Short)  
> **Runtime / 总时长**: `52.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely empty sodium-lit midnight subway platforms, neon rain reflections, seismic sonar spectrum HUDs, and `[VO_SLOT]` voiceover timing tracks.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：每晚零点四十二分，末班地铁收车后的空荡站台会自动响起一段 `19.2 Hz` 的次声波共振——人耳几乎无法察觉，却让站台顶灯与轨道积水同时泛起规则涟漪。当声呐频谱仪锁定第三根钢柱后方的屏蔽门，一段来自地下废弃环线的加密时间信标正在逐帧回传七年后的天气坐标。
- **EN Logline**: At 00:42 every night after the final train departs, a deserted sodium-lit subway platform vibrates with an inaudible `19.2 Hz` infrasound pulse, rippling trackside puddles in geometric rings. Dual-channel sonar HUDs trace the resonance behind Platform Pillar Three—unlocking an anomalous broadcast arriving from a closed loop seven years ahead of schedule.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_06_赛博雨夜暗黑成套配乐包_CyberpunkRainNoirKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_124_午夜地铁钠灯黄绿影调_MidnightSubwaySodiumVapor.cube` | Intensity `0.82`, eerie sodium-vapor green-gold tunnel cast |
| Anomaly Shift LUT (Shots 07–09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_14_赛博紫青高饱和夜景_CyberVioletCyan.cube` | Intensity `0.74`, chromatic temporal-drift hue shift |
| Film Grain & Glitch | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_15_复古VHS水平追踪扫描飘移_VHSTrackingShimmer_9x16_4s.mp4` | `screen_blend`, opacity `0.22` when `19.2 Hz` pulse peaks |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_03_赛博科幻青紫发光扫描_9x16.ass` | Glowing cyan-violet scanline subtitle styling |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_03_cyberpunk_neon_drive.json` (`120 BPM` / `Fm`)
- **Ambience & Space**:
  - Midnight Subway Platform (`-21 dB`, continuous bed): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_26_subway_platform_night_30s.wav`
  - Tunnel Reverb IR for external `[VO_SLOT]` PA-broadcast echoes: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_11_subway_tunnel_2.40s.wav` (`16%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_26_subway_platform_night_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_10_cctv_micro_jitter_lock.json` · Surveillance lock looking down empty sodium-lit platform | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_05_赛博霓虹矩阵光速隧道_CyberMatrixTunnel_9x16_3s.mp4` (`screen_blend`, `0.0–2.5s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_03_赛博青霓虹切角HUD条_CyberNeonHudStrip_9x16.webm` (`1.2–4.5s`, text: `LINE 04 · 00:42 AM · 19.2 HZ`) | `intro_hook` (`bundle_03`) + `scape_26` deep tunnel draft | `[VO_SLOT_01]` `00:00.7–00:04.5` (Low, hypnotic sci-fi narrator): "末班车停运十七分钟后，四号线地下站台却总会准时迎来一阵谁也看不见的列车风。" |
| **S02** | `00:05.0–00:10.0` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_19_neon_rain_puddle_ripples_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Center `9:16` crop tracking rhythmic ripples across dark wet tile | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_15_地震声呐双通道频谱扫频_SeismicSonarSpectrum_9x16_4s.mp4` (`screen_blend`, `0.50`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:05.6–00:09.5`: "声学工程师在轨道积水旁架起探头，测到了精确到小数点后两位的十九点二赫兹脉冲。" |
| **S03** | `00:10.0–00:15.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_60_暗夜霓虹赛博脉冲港风_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Pulsing neon reflections flickering along wet concrete archway | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_03_赛博科幻青紫发光扫描_9x16.ass` burns telemetry line | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_03_超低频滑音爬升_SubPitchGlideRiser_2s.wav` @ `13.5s` | `[VO_SLOT_03]` `00:10.6–00:15.0`: "这个频率既不是盾构机震动，也不是变电站电流——它的波形呈现标准的二进制摩斯间隔。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_11_竖屏深空蓝霓虹直播间循环_NeonStreamWall_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Slow glide across pulsing signal telemetry grid | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_05_全息雷达目标瞄准环_HolographicRadarReticle_9x16_4s.mp4` (`screen_blend`, `0.55`) | `tension_build` (`drums 0dB`, `bass 0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_17_赛博霓虹工业_CyberpunkIndustrial_124bpm_mid_taiko_snare.wav` | `[VO_SLOT_04]` `00:16.1–00:20.4`: "解码器连续运算六小时，把声波还原成三组冷冰冰的经纬度与海平面气压值。" |
| **S05** | `00:21.0–00:26.5` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_26_subway_platform_night_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Vertigo zoom down third steel pillar toward dark closed tunnel mouth | `03_transitions_视频转场/trans_111_赛博扫描块故障擦除遮罩_CyberScanBlockGlitch_LumaMatte_9x16.mp4` @ `21.0s` | Hold `tension_build` + `scape_26` heightened tunnel wind | `[VO_SLOT_05]` `00:21.6–00:25.9`: "最令人背脊发凉的不是信号来源——屏蔽门外侧的隧道早在十年前就已经用混凝土彻底封死。" |
| **S06** | `00:26.5–00:31.5` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_14_crystal_hourglass_sand_macro_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_22_horror_twitch_glitch_jolt.json` · Glitch micro-jolt on suspended hourglass grains defying tempo | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_23_精密毫秒计时器表盘扫针_PrecisionChronometerDial_9x16_4s.mp4` (`screen_blend`, `0.50`) | `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_15_霓虹电弧过载急停_NeonArcOverloadCutoff_120bpm_4s.wav` (`27.5–31.5s`) | `[VO_SLOT_06]` `00:27.1–00:30.9`: "而那组气压数据后面的年份时间戳，赫然写着七年之后的今天。" |
| **S07** | `00:31.5–00:37.5` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_123_赛博霓虹粉青斜雨轻轨_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Kinetic trauma shake as violet-cyan futuristic rail flashes by | Switch to `lut_14_赛博紫青高饱和夜景_CyberVioletCyan.cube`; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_24_赛博扫描故障花字_9x16.ass` | `climax_drop` (`bundle_03` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_29_电脉冲震荡低频轰击_CyberEMPSubDrop_3s.wav` @ `31.5s` | `[VO_SLOT_07]` `00:32.2–00:37.0` (Electrifying sci-fi twist): "整条废弃隧道成了天然的时间波导——未来的调度中心，正在沿着钢铁轨道向我们发送预警。" |
| **S08** | `00:37.5–00:43.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_84_赛博雨夜高架轻轨霓虹_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Punch-in on glowing rail horizon | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_03_赛博青霓虹切角HUD条_CyberNeonHudStrip_9x16.webm` (`38.0–42.4s`, text: `SIGNAL DECODED · +7 YEARS`) | Hold `climax_drop` | `[VO_SLOT_08]` `00:38.1–00:42.5`: "明晚零点四十二分，信号将进入第二段频率——而且这次，它要求站台回传应答。" |
| **S09** | `00:43.0–00:48.0` (`5.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_26_subway_platform_night_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back into silent sodium tunnel as lamps steady | Restore `lut_124`; `film_15` flicker fades out | `outro_resolve` (`drums` muted; cold echoing Fm pad) | `[VO_SLOT_09]` `00:43.6–00:47.5`: "如果你在末班车后听见铁轨轻鸣，别急着离开站台。" |
| **S10** | `00:48.0–00:52.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_08_AI矩阵脉冲片头定版卡_AIMatrixIdentCard_9x16_3.5s.mp4` | Locked AI matrix pulse card (`+0.5s` fade) | Endcard caption: `FREQUENCY 19.2 · STAND BY` | `outro_resolve` fade-out `1.0s` | `[VO_SLOT_10]` `00:48.6–00:51.3`: "也许下一趟车，来自七年后。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Sub-Bass Safety**: Keep the symbolic `19.2 Hz` pulse musical by using `riser_29` (`35–65 Hz` audible chest punch) rather than raw infrasound so phone speakers translate the tension cleanly.
- **Compiler Pack Binding**: Packaged in `script_pack_04_scifi_noir.json` (`episode_id: "script_14"`).
