# Script 13 — Vault Door 09 Breach / 九号金库钢门失守

> **Genre / 题材**: Sci-Fi & Neo-Noir Thriller (`9:16` Vertical Cyber-Heist Short)  
> **Runtime / 总时长**: `54.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely reinforced steel bank vaults, holographic data cores, vault decryption HUD rings, laser depth scans, and `[VO_SLOT]` voiceover timing tracks.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：地下六层的九号量子冷库拥有十二吨合金圆门与三重光学激光网，系统日志却在凌晨三点零一分显示“无入侵、无开门、零气压波动”——然而库内核心密钥槽的重量传感器减轻了整整四十二克。镜头顺着金库密码轮、深度扫描网与雨夜轻轨切入：窃贼从未撬开门锁，而是利用共振声波改写了气压校准芯片，让金库自己判定“大门仍处于闭合状态”。
- **EN Logline**: Six levels underground, Vault 09's twelve-ton steel wheel logs zero door movement and zero barometric drift at 03:01 AM—yet its optical cradle is forty-two grams lighter. Through cold steel symmetry, decryption HUDs, and resonant acoustic sweeps, the audit discovers the door was never forced; its calibration sensor was spoofed from inside the cooling loop.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_09_星际科幻128BPM故障微粒跃迁_SciFi128WarpGrid_30s_9x16.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube` | Intensity `0.82`, titanium cold steel & cyan specular highlights |
| Cyber Exterior LUT (Shots 06 & 09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_07_赛博夜景霓虹增强_CyberNeonNight.cube` | Intensity `0.74` |
| Optical Flare | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_01_变形镜头青蓝光斑横扫_AnamorphicCyanStreak_9x16.mp4` | `screen_blend`, opacity `0.40` on breach cuts |
| Subtle Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` | `overlay_blend`, opacity `0.16` |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_16_科技全息青色扫描_9x16.ass` | Precision telemetry captioning |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_03_cyberpunk_neon_drive.json` (`120 BPM` / `Fm` / `30.0s` loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_03_cyberpunk_neon_drive_120bpm_Fm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_03_cyberpunk_neon_drive_120bpm_Fm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_03_cyberpunk_neon_drive_120bpm_Fm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_03_cyberpunk_neon_drive_120bpm_Fm_lead_melody.wav`
- **Ambience & Space**:
  - Steel Vault Sub-Resonance (`-22 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_18_bank_vault_steel_door_30s.wav`
  - Metallic Vault Convolution IR for `[VO_SLOT]` security logs: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_10_steel_bank_vault_2.10s.wav` (`14%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_18_bank_vault_steel_door_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Vertical `9:16` centered push straight into massive titanium vault wheel | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_03_黑金机械虹膜金库解锁_GoldenVaultIris_9x16_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_03_赛博青霓虹切角HUD条_CyberNeonHudStrip_9x16.webm` (`1.2–4.3s`, text: `VAULT 09 · INTEGRITY 100%`) | `intro_hook` (`bundle_03`) + `scape_18` hollow sub-steel air | `[VO_SLOT_01]` `00:00.7–00:04.1` (Clinical cyber-noir voice): "十二吨重的九号量子金库钢门一整夜纹丝未动，可里面的核心密匙已经凭空消失。" |
| **S02** | `00:04.5–00:10.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_10_cctv_micro_jitter_lock.json` · Center `9:16` crop watching pulsing blue-gold telemetry columns | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_21_机械金库密码轮解密环_VaultDecryptionWheel_9x16_4s.mp4` (`screen_blend`, `0.55`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:05.1–00:09.5`: "三重虹膜锁、热成像与气压平衡阀全部亮着绿灯，审计日志里找不到任何入侵记录。" |
| **S03** | `00:10.0–00:15.5` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_12_chemistry_research_lab_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Vertical crop pushing down gleaming clean-room cryo manifold | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_17_赛博光学深度激光扫描网_OpticalDepthLaserGrid_9x16_4s.mp4` (`screen_blend`, `0.48`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_16_赛博霓虹工业_CyberpunkIndustrial_124bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:10.6–00:15.0`: "唯一露出破绽的，是冷媒管线上一个延迟了零点零四秒的声呐回波。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_28_antique_brass_padlock_chain_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro focus drift across mechanical backup bypass bolt | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_09_环形AI扫描进度瞄准镜_CircularAiScanReticle_9x16.webm` (`alpha_over`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:16.1–00:20.4`: "把零点零四秒换算成金属传声距离，正好等于主轴背面那条被遗忘的机械检修暗栓。" |
| **S05** | `00:21.0–00:26.5` (`5.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_16_竖屏赛博暗紫虚拟舱呼吸_CyberPodBreath_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Breathing cyber pod lighting simulating sensor spoofing loop | `03_transitions_视频转场/trans_111_赛博扫描块故障擦除遮罩_CyberScanBlockGlitch_LumaMatte_9x16.mp4` @ `21.0s` + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_15_地震声呐双通道频谱扫频_SeismicSonarSpectrum_9x16_4s.mp4` (`screen_blend`, `0.42`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_04_赛博数字故障蓄能_CyberDigitalGlitchBuildup_2s.wav` @ `24.5s` | `[VO_SLOT_05]` `00:21.6–00:25.9`: "对方没有破解防火墙，而是提前在压力校准芯片里写入了一段三分钟的循环假心跳。" |
| **S06** | `00:26.5–00:32.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_84_赛博雨夜高架轻轨霓虹_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_03_whip_pan_right_snap.json` · Whip-pan to neon elevated monorail slicing rain sky | Switch to `lut_07_赛博夜景霓虹增强_CyberNeonNight.cube`; `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_01_变形镜头青蓝光斑横扫_AnamorphicCyanStreak_9x16.mp4` | `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_18_赛博霓虹工业_CyberpunkIndustrial_124bpm_high_tick_hat.wav` | `[VO_SLOT_06]` `00:27.1–00:31.4`: "当全城安保盯着屏幕上完美的绿色曲线时，真正开启的钢门已经把数据匣送上了凌晨三点的货运轻轨。" |
| **S07** | `00:32.0–00:37.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_10_locked_antique_iron_chest_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Rapid punch-in onto cold steel latch & empty cradle slot | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_03_赛博青霓虹切角HUD条_CyberNeonHudStrip_9x16.webm` (`32.5–36.8s`, text: `MASS DELTA · -42.0 GRAMS`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_14_警报合成器临界截断_SirenSynthCriticalCutoff_120bpm_4s.wav` (`33.5–37.5s`) | `[VO_SLOT_07]` `00:32.6–00:36.8`: "而唯一能把假心跳注入底层固件的端口，只存在于金库内部的总控台。" |
| **S08** | `00:37.5–00:43.5` (`6.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_18_bank_vault_steel_door_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Hard slam zoom as red alert lights flood titanium vault door | Restore `lut_116`; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_24_赛博扫描故障花字_9x16.ass` + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_17_战术警示脉冲边框_TacticalWarningFrame_9x16.webm` | `climax_drop` (`bundle_03` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_28_金属巨门轰鸣撞击_MetallicTitanBoom_3p5s.wav` @ `37.5s` | `[VO_SLOT_08]` `00:38.2–00:43.0` (Stark revelation): "九号金库从来没有被外部攻破——因为下达自检屏蔽指令的，正是系统最高管理员本身。" |
| **S09** | `00:43.5–00:49.5` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_123_赛博霓虹粉青斜雨轻轨_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Neon slanted rain receding over speeding monorail | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_09_星际曲速流光拉伸套件_WarpStreakJump_9x16_60fps.mp4` @ `49.0s` | `outro_resolve` (`drums` muted; brooding Fm synth pad) | `[VO_SLOT_09]` `00:44.1–00:48.9`: "四十二克的密钥已在雨夜出城，而封锁警报，此刻才刚刚拉响。" |
| **S10** | `00:49.5–00:54.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_07_赛博故障能量开场面板_CyberGlitchOpener_9x16_3.5s.mp4` | Locked cyber glitch panel (`+1.0s` tail hold) | Endcard caption: `PROTOCOL 09 · OVERRIDE ACTIVE` | `outro_resolve` fade-out `1.0s` + EMP sub-decay | `[VO_SLOT_10]` `00:50.2–00:53.2`: "下集，拦截三号货运轻轨。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Sync Discipline**: Hard-align S08 `riser_28_金属巨门轰鸣撞击_MetallicTitanBoom_3p5s.wav` (`sync_peak_sec`) onto `37.5s` right after the `riser_14` razor silence cutoff for maximum theatrical contrast.
- **Compiler Pack Binding**: Packaged in `script_pack_04_scifi_noir.json` (`episode_id: "script_13"`).
