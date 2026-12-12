# Script 15 — The Hologram Prism Anomaly / 全息棱镜折射异象

> **Genre / 题材**: Sci-Fi & Neo-Noir Thriller (`9:16` Vertical Optical Lab Sci-Fi Short)  
> **Runtime / 总时长**: `50.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely clean-room optical benches, crystal dispersion prisms, rainbow light beams, laser depth meshes, and external `[VO_SLOT]` voice cues.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：洁净光学科研室的防震台上，一块纯度 `99.999%` 的单晶石英棱镜正接受单色激光标定。按照斯涅尔折射定律，出射光谱应该精确分成七条稳定色带——可就在实验室主灯熄灭的瞬间，监控画面捕捉到了第八道不属于可见光谱的偏移折射角，它在白墙上投出了整座实验室四十分钟前的建筑轮廓。
- **EN Logline**: On an isolation bench inside an empty optical lab, a monochromatic laser passes through a hyper-pure quartz prism. Snell's law predicts seven clean spectral bands—yet the moment overhead lights shut down, an eighth impossible angle refracts across the wall, projecting the laboratory's exact spatial state from forty minutes earlier.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_09_星际科幻128BPM故障微粒跃迁_SciFi128WarpGrid_30s_9x16.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` | Intensity `0.80`, ultra-clean sterile quartz & cyan optics |
| Spectral Climax LUT (Shots 07–08) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_14_赛博紫青高饱和夜景_CyberVioletCyan.cube` | Intensity `0.72` |
| Chromatic Dispersion FX | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_07_棱镜边缘色散脉冲光晕_PrismaticChromaticPulse_9x16.mp4` | `screen_blend`, opacity `0.42` on refraction beats |
| Prism Transition | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_07_棱镜彩虹折射横扫套件_PrismRainbowSweep_9x16_60fps.mp4` | Signature optical transition at `15.0s` & `35.0s` |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_16_科技全息青色扫描_9x16.ass` | Clean laser-cyan scientific subtitle lines |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_03_cyberpunk_neon_drive.json` (`120 BPM` / `Fm`)
- **Ambience & Space**:
  - Optical Cleanroom Hum (`-23 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav`
  - External `[VO_SLOT]` Precision Lab Air: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav` (`6%` subtle crisp room tail).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_94_水晶棱镜彩虹折射展台_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Floating macro focus over luminous crystal prism & spectrum arc | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_01_棱镜碎裂传送门爆发_GlassPrismBurst_9x16_3s.mp4` (`screen_blend`, `0.0–2.6s`) | `intro_hook` (`bundle_03`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `2.4s` | `[VO_SLOT_01]` `00:00.7–00:04.1` (Crisp scientific thriller narrator): "所有光学教科书都写着，一束白光穿过三棱镜，只会分出七道顺向光谱。" |
| **S02** | `00:04.5–00:10.0` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_12_chemistry_research_lab_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Center `9:16` crop gliding along spotless glass research bench | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_17_科技渐变动态折角标_TechGradientCornerTag_9x16.webm` (`5.0–9.2s`, text: `OPTICS LAB B · INDEX 1.544`) | Switch -> `dialogue_voice_pocket` + `scape_12` cleanroom vent | `[VO_SLOT_02]` `00:05.1–00:09.5`: "但在三号无尘光室里，这块新烧结的合成晶体却在零点关灯后给出了第八个折射角。" |
| **S03** | `00:10.0–00:15.0` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Vertical crop pushing tightly onto sharp spectral edge | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_17_赛博光学深度激光扫描网_OpticalDepthLaserGrid_9x16_4s.mp4` (`screen_blend`, `0.45`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_04_现代科技科普_TechExplainer_100bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:10.6–00:14.5`: "那道光束并非向前发散，而是违背常理地折回入射面，延迟了整整两千四百秒。" |
| **S04** | `00:15.0–00:20.0` (`5.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_16_竖屏赛博暗紫虚拟舱呼吸_CyberPodBreath_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Punch-in into dark holographic chamber projection | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_07_棱镜彩虹折射横扫套件_PrismRainbowSweep_9x16_60fps.mp4` @ `15.0s` | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:15.6–00:19.5`: "也就是说，晶体内部囚禁了光子整整四十分钟——像一只用玻璃制成的光学黑匣子。" |
| **S05** | `00:20.0–00:25.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Vertical crop scanning holographic reconstruction mesh | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_11_神经网络突触信号传播图_NeuralSynapseGraph_9x16_4s.mp4` (`screen_blend`, `0.42`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_04_赛博数字故障蓄能_CyberDigitalGlitchBuildup_2s.wav` @ `23.5s` | `[VO_SLOT_05]` `00:20.6–00:25.0`: "用相位反演算法把那道慢光重新展开，全息墙上居然浮现出清场前实验室的立体光影。" |
| **S06** | `00:25.5–00:30.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_94_水晶棱镜彩虹折射展台_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Macro pulse on refracted internal crystal facet | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_07_棱镜边缘色散脉冲光晕_PrismaticChromaticPulse_9x16.mp4` (`screen_blend`, `0.46`) | `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_19_科幻跃迁充能截断_SciFiWarpChargeCutoff_120bpm_4s.wav` (`26.5–30.5s`) | `[VO_SLOT_06]` `00:26.1–00:29.9`: "实验台明明在十一点就被彻底擦空，可被晶体留住的四十分钟前画面里——" |
| **S07** | `00:30.5–00:36.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Impact flash revealing second phantom prism shadow | Switch to `lut_14`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_03_赛博青霓虹切角HUD条_CyberNeonHudStrip_9x16.webm` (`31.0–35.2s`, text: `PHOTON MEMORY · T-40 MIN`) | `climax_drop` (`bundle_03` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_29_电脉冲震荡低频轰击_CyberEMPSubDrop_3s.wav` @ `30.5s` | `[VO_SLOT_07]` `00:31.2–00:35.5` (Awe-struck revelation): "桌角清晰映出一份早被焚毁的核心公式原稿——光替人类记住了所有被抹去的证据。" |
| **S08** | `00:36.0–00:41.5` (`5.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_11_竖屏深空蓝霓虹直播间循环_NeonStreamWall_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Ascending reveal across illuminated telemetry beams | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_07_棱镜彩虹折射横扫套件_PrismRainbowSweep_9x16_60fps.mp4` @ `36.0s` | Hold `climax_drop` | `[VO_SLOT_08]` `00:36.6–00:41.0`: "这不是光学故障，这是人类第一次在室温下捕获了具备记忆能力的固态光晶。" |
| **S09** | `00:41.5–00:46.0` (`4.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_12_chemistry_research_lab_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back across empty cleanroom bench into cool silence | Restore `lut_111`; subtle prism flare fade | `outro_resolve` (`drums` muted; crystalline synth fade) | `[VO_SLOT_09]` `00:42.1–00:45.6`: "从此以后，任何经过这间实验室的一束光，都不会再真正消失。" |
| **S10** | `00:46.0–00:50.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_08_AI矩阵脉冲片头定版卡_AIMatrixIdentCard_9x16_3.5s.mp4` | Locked matrix bumper (`+0.5s` fade) | Endcard caption: `THE 8TH REFRACTION · ARCHIVED` | `outro_resolve` fade-out `1.0s` | `[VO_SLOT_10]` `00:46.6–00:49.3`: "下一集，回放四十分钟前的最后一帧。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Optical Blend Rule**: Always composite `camfx_07_棱镜边缘色散脉冲光晕_PrismaticChromaticPulse_9x16.mp4` and `av_trans_07` in RGB (`format=gbrp`, `blend=all_mode=screen`) so rainbow dispersion preserves pure saturation without muddy dark grays.
- **Compiler Pack Binding**: Packaged in `script_pack_04_scifi_noir.json` (`episode_id: "script_15"`).
