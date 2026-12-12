# Script 39 — Spatial Audio Acoustics Showcase / 空间音频卷积声场演示

> **Genre / 题材**: Tech Keynote & Product Launch Narrative (`16:9` Widescreen Spatial Audio Demo)  
> **Runtime / 总时长**: `88.0s` (`11` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely acoustic studio booths, grand stone rotundas, 32-band spectrum visualizers, dual VU meters, live `36_` convolution impulse response switching, and `[VO_SLOT]` acoustic showcase cues.

---

## 1. Premise & Structural Arc / 发布会演示大纲与听觉剧场

- **ZH 创意简述**：一支为耳机、空间音频引擎或专业音频插件打造的八十八秒声学发布会演示片。最大亮点在于直接把素材库 `36_` 中 4 套真实物理空间的卷积混响脉冲响应（`ir_03` 木质播客棚 `0.50s` -> `ir_09` 法庭大厅 `1.80s` -> `ir_13` 博物院穹顶 `3.10s` -> `ir_16` 大教堂峡谷 `4.20s`）编入时间轴，让戴上耳机的观众在画随声变中瞬间体验“一秒切换声学宇宙”。
- **EN Keynote Narrative**: An 88-second spatial-audio product showcase turning the keynote stage into a live acoustic teleportation engine. Cycling smoothly across four real `36_` convolution impulse responses (`0.50s` vocal booth to `4.20s` cathedral canyon) paired with live equalizer bars and VU meters, listeners feel physical space transform around them.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`.

---

## 2. Look, Color & Visual System Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` | Intensity `0.70`, sleek acoustic-engineering cyan & obsidian |
| Warm Wood Studio LUT (Shots 03 & 09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_123_五星酒店洞石温润暖调_FiveStarTravertineWarmth.cube` | Intensity `0.66`, intimate studio wood warmth |
| Persistent Live Audio HUD | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_06_双声道VU音频电平轨_DualStereoVuMeter_16x9.webm` | `alpha_over`, pinned lower-right on acoustic A/B tests |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_04_视频号极简知识黑底白字卡片_16x9.ass` | Clean studio-grade bilingual captions |

---

## 3. Master Audio Bus & 4-Stem + Live IR Switching / 四轨配乐与四空间卷积切换

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json` (`116 BPM` / `D`)
- **4 Live Convolution IR Demonstration States (`36_`)**:
  - State A (`00:15.0–00:23.0`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`RT60 = 0.50s`, dry broadcast intimacy)
  - State B (`00:23.0–00:31.0`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_09_courthouse_hall_1.80s.wav` (`RT60 = 1.80s`, crisp chamber reflections)
  - State C (`00:31.0–00:39.0`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav` (`RT60 = 3.10s`, bright marble rotunda bloom)
  - State D (`00:39.0–00:47.0`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` (`RT60 = 4.20s`, vast cathedral immersion)

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & Live IR (`36_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:07.5` (`7.5s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_30_32段青紫均衡器频谱柱_EqualizerSpectrum_16x9_5s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop luminous 32-band spatial spectrum bars | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_alpha_10_脉冲红点声波频谱环_LivePulseSpectrum_16x9.webm` (`0.0–4.0s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_18_科技渐变动态折角标_TechGradientCornerTag_16x9.webm` (`2.0–7.0s`, text: `SPATIAL ACOUSTICS · PUT ON HEADPHONES`) | `intro_hook` (`bundle_10`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_01_反向镲片微光抽吸_ReverseCymbalShimmerSuckback_2s.wav` @ `1.5s` | `[VO_SLOT_01]` `00:00.8–00:06.9` (Warm audiophile keynote voice): "接下来的八十秒，建议戴上耳机。我们将不移动一厘米麦克风，却带你瞬间穿越四座物理声场。" |
| **S02** | `00:07.5–00:15.0` (`7.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Loop 360-degree binaural HRTF acoustic sphere | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_06_全息雷达目标瞄准环_HolographicRadarReticle_16x9_4s.mp4` (`screen_blend`, `0.48`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:08.1–00:14.4`: "人类双耳判断空间大小的秘密，藏在直达声之后千分之几秒内抵达的早期反射与立体混响衰减曲线。" |
| **S03** | `00:15.0–00:23.0` (`8.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/plate_30_virtual_podcast_wood_studio_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Warm wooden broadcast booth illustrating tight zero-echo vocal clarity | Apply `lut_123`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_10_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_16x9.webm` (`SPACE 01 · WOOD BOOTH · RT60 0.50s`) | Convolve `[VO_SLOT_03]` -> `ir_03_podcast_wood_booth_0.50s.wav` (`12%` wet) | `[VO_SLOT_03]` `00:15.6–00:22.4` (Live Space A demo): "此刻你听见的是零点五秒木质录音棚——吸音棉吃掉多余反射，每一个气口与齿音都像贴在耳畔低语。" |
| **S04** | `00:23.0–00:31.0` (`8.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_03_grand_courtroom_empty_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Mid-size timber & marble auditorium reflections | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_16_地震声呐双通道频谱扫频_SeismicSonarSpectrum_16x9_4s.mp4` (`screen_blend`, `0.38`) + `l3rd_alpha_10` (`SPACE 02 · AUDITORIUM · RT60 1.80s`) | Convolve `[VO_SLOT_04]` -> `ir_09_courthouse_hall_1.80s.wav` (`18%` wet) + `scape_03` quiet air | `[VO_SLOT_04]` `00:23.6–00:30.4` (Live Space B demo): "一键切入一点八秒大理石议事厅——空间瞬间向外撑开二十米，声音立刻多了一份沉稳庄重的物理厚度。" |
| **S05** | `00:31.0–00:39.0` (`8.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_21_museum_marble_rotunda_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Ascending reveal toward towering domed marble ceiling | Restore `lut_111`; `l3rd_alpha_10` (`SPACE 03 · MARBLE ROTUNDA · RT60 3.10s`) | Convolve `[VO_SLOT_05]` -> `ir_13_museum_marble_rotunda_3.10s.wav` (`22%` wet) + `scape_21` rotunda air | `[VO_SLOT_05]` `00:31.6–00:38.4` (Live Space C demo): "再推到三点一秒圆形穹顶：高频泛音在穹壁之间旋转交错，营造出环绕头顶的真实高度维度。" |
| **S06** | `00:39.0–00:47.0` (`8.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_12_candlelit_gothic_cathedral_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Loop grand vaulted stone nave stretching into twilight | `l3rd_alpha_10` (`SPACE 04 · GRAND VAULT · RT60 4.20s`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_08_铜管合成号角澎湃_BrassySynthHornSwell_2s.wav` @ `45.0s` | Convolve `[VO_SLOT_06]` -> `ir_16_grand_cathedral_canyon_4.20s.wav` (`26%` wet); `tension_build` | `[VO_SLOT_06]` `00:39.6–00:46.2` (Live Space D demo): "直到四点二秒宏大石殿——同一段干声，在实时卷积引擎里瞬间化作史诗交响的现场。" |
| **S07** | `00:47.0–00:55.5` (`8.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_09_暗夜蓝紫LED矩阵演播墙_LEDMatrixBlueViolet_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_15_elastic_pop_bounce_in.json` · Crisp return to dry studio clarity showcasing zero-latency DSP specs | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_11_横屏变形镜头蓝光横扫套件_AnamorphicFlareSweep_16x9_60fps.mp4` @ `47.0s` + `22_infographic_and_data_videos_数据图表与科普动效视频/info_09_50占比科技环形仪表盘_RingGauge50_16x9_4s.mp4` (`< 0.8ms LATENCY`) | Return dry `[VO_SLOT]`; `climax_drop` (`bundle_10` full crisp 4-stem showcase @ `0dB`) | `[VO_SLOT_07]` `00:47.8–00:54.8` (Triumphant engineering milestone): "全部四重物理空间切换均在四十八千赫兹下实时卷积运算，端到端延迟低于零点八毫秒，CPU 占用不到百分之二。" |
| **S08** | `00:55.5–01:03.5` (`8.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_30_32段青紫均衡器频谱柱_EqualizerSpectrum_16x9_5s.mp4` | Loop real-time dynamic EQ carving demonstrating automatic vocal-clarity protection | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_06_双声道VU音频电平轨_DualStereoVuMeter_16x9.webm` + `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_19_聚光圆框追踪指引线_SpotlightPointer_16x9_4s.mp4` | Hold `climax_drop` | `[VO_SLOT_08]` `00:56.1–01:02.9`: "内置自适应人声清晰度护航算法，在任何宏大混响里自动保护千赫兹语音频段，绝不让对白淹没在回声尾音中。" |
| **S09** | `01:03.5–01:12.0` (`8.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_02_原木格栅访谈演播厅呼吸灯_WoodSlatBreathLoop_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Warm wooden podcast & creator studio showing daily workflow accessibility | Apply `lut_123`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_18_科技渐变动态折角标_TechGradientCornerTag_16x9.webm` (`16 REAL IR SPACES · 32 ROOMTONES`) | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:04.1–01:11.2`: "无论是短剧后期补录、播客精修还是游戏沉浸声景，十六套实测物理脉冲响应开箱即用。" |
| **S10** | `01:12.0–01:20.0` (`8.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_08_极简科技白棚冷光呼吸墙_CleanTechWhiteWall_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Clean white architectural pull-out | Restore `lut_111`; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_04_视频号极简知识黑底白字卡片_16x9.ass` closing slogan | `outro_resolve` (`drums` muted; crisp shimmering D-major pad) | `[VO_SLOT_10]` `01:12.6–01:19.2`: "闭上眼睛，让声音替画面建起整座建筑。" |
| **S11** | `01:20.0–01:28.0` (`8.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_21_横屏赛博霓虹双推荐窗片尾_DualEndcardCyber_16x9_4s.mp4` | Spatial audio release card (`+4.0s` smooth tail hold) | `[LOGO_SLOT]` · `SPATIAL ACOUSTICS ENGINE · TRY NOW` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_11]` `01:20.8–01:26.5`: "点击下方获取完整空间声场演示包，解锁你的立体声世界。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Real Convolution Hook**: During assembly, route `[VO_SLOT_03..06]` through FFmpeg's `afir` filter with the exact four `36_.../ir_*.wav` files cited above so the keynote audience hears real, physically accurate acoustic teleportation rather than synthetic delay!
- **Compiler Pack Binding**: Packaged in `script_pack_10_tech_keynote_launch.json` (`episode_id: "script_39"`).
