# Script 16 — Deep Space Signal Decay / 深空信标衰减记录

> **Genre / 题材**: Sci-Fi & Neo-Noir Thriller (`9:16` Vertical Hard Sci-Fi Cosmic Short)  
> **Runtime / 总时长**: `58.0s` (`11` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely orbital station windows overlooking Earth, deep purple nebulae, orbital GPS reticles, holographic data cores, and `[VO_SLOT]` mission log cues.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：距地球十二亿公里的深空信标“远航七号”，按设计寿命本应在三年前耗尽同位素电池。可就在轨道中继站准备注销频段的最后一小时，深空阵列收到了一段逐秒衰减的微弱心跳脉冲——它并非在坠向沉默，而是每隔十一秒把自身最后百分之一的算力折叠成一组坐标，指向木卫二冰壳下方一处温度反常的蓝光裂谷。
- **EN Logline**: Twelve hundred million kilometers from Earth, deep-space beacon Relay-07 should have gone dark three years ago. In the final hour before orbital control retires its frequency, a decaying telemetry heartbeat arrives—sacrificing its last one percent of battery every eleven seconds to transmit coordinates for a thermal rift glowing beneath an icy moon.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_13_星际宇宙科幻成套配乐包_CosmicSciFiKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_18_深海静谧冷蓝_DeepOceanBlue.cube` | Intensity `0.78`, abyssal space indigo & orbital cyan |
| Supernova Climax LUT (Shots 08–09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_14_赛博紫青高饱和夜景_CyberVioletCyan.cube` | Intensity `0.68`, luminous nebula violet & starlight |
| Film Texture | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` | `overlay_blend`, opacity `0.18` (IMAX cosmic clean grain) |
| Orbital Warp Transition | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_09_星际曲速流光拉伸套件_WarpStreakJump_9x16_60fps.mp4` | Used on long-distance telemetry jumps (`15.5s` & `42.5s`) |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_16_科技全息青色扫描_9x16.ass` | Telemetry log header + clean lower captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_03_cyberpunk_neon_drive.json` (`120 BPM` / `Fm` — run half-time atmospheric spacing via stem automation!)
- **Ambience & Space**:
  - Orbital Station Hull Air (`-24 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_10_private_jet_cabin_30s.wav` (pressurized cabin drone filtered smoothly at `4 kHz`)
  - Vast Cosmic Reverb IR for external `[VO_SLOT]` beacon transmissions: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` (`16%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_29_深空宇宙紫蓝星云星尘_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Slow drift into vast violet-blue interstellar dust clouds | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_23_宇宙星云超新星曲速跃迁_CosmicSupernovaWarp_9x16_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_03_赛博青霓虹切角HUD条_CyberNeonHudStrip_9x16.webm` (`1.4–4.8s`, text: `RELAY-07 · 1.2B KM · POWER 1.4%`) | `intro_hook` (`bundle_03`) + `scape_10` pressurized hull hum | `[VO_SLOT_01]` `00:00.8–00:04.5` (Solemn cosmic log voice): "十二亿公里外，一枚本该在三年前彻底休眠的深空信标，今夜突然恢复了回波。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_88_太空空间站舷窗蔚蓝地球_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Center `9:16` crop floating past curved blue Earth limb through viewport | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_09_卫星轨道坐标锁定扫描_OrbitalGpsCrosshairSweep_9x16_4s.mp4` (`screen_blend`, `0.48`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:05.6–00:09.9`: "近地轨道接收站距离注销它的频段只剩五十八分钟，信号强度却低到几乎淹没在宇宙微波底噪里。" |
| **S03** | `00:10.5–00:15.5` (`5.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_11_竖屏深空蓝霓虹直播间循环_NeonStreamWall_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_10_cctv_micro_jitter_lock.json` · Locked telemetry screen scrolling decaying signal-to-noise bars | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_15_地震声呐双通道频谱扫频_SeismicSonarSpectrum_9x16_4s.mp4` (`screen_blend`, `0.50`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_04_现代科技科普_TechExplainer_100bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:11.1–00:15.0`: "它每隔十一秒发射一次脉冲，而每发完一次，剩余电量就不可逆地跌落零点二个百分点。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_119_宽银幕235极光银河星云宇宙_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Vertical crop pushing deep into luminous galactic band | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_09_星际曲速流光拉伸套件_WarpStreakJump_9x16_60fps.mp4` @ `15.5s` | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:16.2–00:20.4`: "这不像自动巡检报错——它正在主动关闭加热器、姿态陀螺与全部冗余模块，只为省下最后一口气。" |
| **S05** | `00:21.0–00:26.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Vertical pulse across golden-blue telemetry nodes | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_09_环形AI扫描进度瞄准镜_CircularAiScanReticle_9x16.webm` (`alpha_over`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_03_超低频滑音爬升_SubPitchGlideRiser_2s.wav` @ `24.5s` | `[VO_SLOT_05]` `00:21.6–00:25.9`: "第四次脉冲抵达地球时，数据包终于拼出了一幅外太阳系冰卫的高程热力图。" |
| **S06** | `00:26.5–00:32.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_16_冰川蓝洞极境晶莹光晕_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Glacial blue ice cavern symbolizing sub-surface frozen moon ocean | `03_transitions_视频转场/trans_109_同心水波涟漪扩散遮罩_ConcentricWaterRipple_LumaMatte_9x16.mp4` @ `26.5s` | `dialogue_voice_pocket` (eerie frozen wonder) | `[VO_SLOT_06]` `00:27.1–00:31.4`: "在零下两百度的冰盖深处，信标用最后一道红外镜头扫到了持续喷涌的温热羽流。" |
| **S07** | `00:32.0–00:37.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_38_神秘溶洞荧光蓝潭水滴_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Bioluminescent cyan underground pool glistening in total darkness | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_03_赛博青霓虹切角HUD条_CyberNeonHudStrip_9x16.webm` (`32.5–36.8s`, text: `THERMAL ANOMALY · +4.2°C`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_22_深空超新星蓄能攀升_DeepSpaceSupernovaRiser_120bpm_8s.wav` (tail `33.5–37.5s` -> breath hold) | `[VO_SLOT_07]` `00:32.6–00:36.9`: "液态水、热源与有机分子光谱同时命中——电量表此时跳到了最后的零点一。" |
| **S08** | `00:37.5–00:43.5` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_29_深空宇宙紫蓝星云星尘_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Sweeping cosmic flare as final coordinate packet locks in | Switch to `lut_14`; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_16_科技全息青色扫描_9x16.ass` displays locked coordinates | `climax_drop` (`bundle_03` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav` @ `37.5s` | `[VO_SLOT_08]` `00:38.2–00:43.0` (Awe and gratitude): "远航七号在坠入冰暗引力井前的最后一秒，把这串坐标送回了人类怀里。" |
| **S09** | `00:43.5–00:48.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_88_太空空间站舷窗蔚蓝地球_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Gentle pull-out framing luminous blue Earth hanging in black void | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_09_星际曲速流光拉伸套件_WarpStreakJump_9x16_60fps.mp4` @ `43.5s` | `outro_resolve` (`drums` muted; warm melancholic Fm pad) | `[VO_SLOT_09]` `00:44.1–00:48.0`: "十一秒过去，再没有下一次脉冲——但它的任务，已经完成了。" |
| **S10** | `00:48.5–00:53.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_06_极光雪原银河漫天飘雪_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Rising tilt toward shimmering polar aurora & Milky Way | Restore `lut_18`; soft dissolve to endcard | Hold `outro_resolve` delicate tail | `[VO_SLOT_10]` `00:49.1–00:52.9`: "而远航八号的发射倒计时，正在今夜重新点亮。" |
| **S11** | `00:53.5–00:58.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_08_AI矩阵脉冲片头定版卡_AIMatrixIdentCard_9x16_3.5s.mp4` | Locked cosmic telemetry endcard (`+1.0s` hold) | Endcard caption: `END OF TRANSMISSION · RELAY-07` | `outro_resolve` fade-out `1.2s` into space silence | `[VO_SLOT_11]` `00:54.2–00:57.1`: "致敬每一位驶向深空的无声信使。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Dynamic Range**: Treat S06 (`broll_16` ice cavern) and S07 (`broll_38` glowing cyan pool) as crisp visual metaphors for an extrasolar sub-glacial ocean; keep `hud_09` and `l3rd_alpha_03` subtle (`opacity 0.55–0.75`) so cosmic beauty breathes.
- **Compiler Pack Binding**: Packaged in `script_pack_04_scifi_noir.json` (`episode_id: "script_16"`).
