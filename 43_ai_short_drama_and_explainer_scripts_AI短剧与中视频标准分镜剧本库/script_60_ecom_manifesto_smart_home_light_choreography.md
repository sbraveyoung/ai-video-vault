# Script 60 — Modular Smart-Home Light Choreography / 模块化智能家居光影交响

> **Genre / 题材**: High-Retention E-Commerce & Product Manifesto (`16:9` Widescreen Smart-Living Commercial)  
> **Runtime / 总时长**: `56.0s` (`10` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% architectural living spaces, day-to-night apartment timelapses, marble kitchens, spa stone pools, and `[VO_SLOT]` manifesto tracks (zero brand trademarks or human models).

---

## 1. Premise & Structural Arc / 商业宣言片大纲与转化节奏

- **ZH 梗概**：一支零商标绑定的智能全屋照明/无主灯/节律光生态宽银幕宣言片。以清晨自然白纱柔光开篇，一路穿越客厅昼夜色温切换、大理石中岛烹饪高显色、原木格栅氛围灯带、私汤静水夜光与书房暖金散景，用五十六秒把“从冷硬开关升级为无感节律光场”的产品价值具象成电影级居住向往。
- **EN Logline**: A 56-second brand-agnostic widescreen smart-lighting manifesto tracing circadian illumination across a modern residence—from 5600K sunlit morning linen through same-angle dusk transitions, high-CRI marble kitchen task light, wood-slat ambient strips, and warm 2700K study scenes.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_13_科技发布126BPM全息科普节拍_TechKeynote126Grid_30s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`.

---

## 2. Look, Color & Visual System Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_86_暖白亚麻日光清透通透调_WarmLinenDaylight.cube` | Intensity `0.66`, `pre_overlays`, natural high-CRI architectural daylight |
| Evening Ambience LUT (Shots 06–09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_123_五星酒店洞石温润暖调_FiveStarTravertineWarmth.cube` | Intensity `0.68`, cozy 2700K architectural luxury glow |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` | `overlay_blend`, opacity `0.14`, loop |
| Notification UI Accent | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_18_暖调通知浮窗下滑提示条_WarmNotificationToast_16x9.webm` | `alpha_over`, warm circadian scene-switch toast on S02 & S06 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_25_奢品极简衬线大片_16x9.ass` | Refined architectural keynote captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json` (`116 BPM` / `D`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_lead_melody.wav`
- **Ambience & Voice IR**:
  - Morning Home Air (`-26 dB`, S01–S05): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_06_sunlit_apartment_30s.wav`
  - Quiet Kitchen & Spa Air (`-26 dB`, S06–S10): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_08_marble_kitchen_30s.wav`
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav` (`5%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_01_晶透泛音微光和弦_GlassyHarmonicShimmerChord.wav` @ `51.6s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:06.0` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_18_阳光白纱客厅柔光粒子_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Sunlit sheer drapes waking a modern living room | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_26_极简包豪斯动态几何裂变_BauhausSplitReveal_16x9_3s.mp4` (`screen_blend`, `0.0–2.4s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_20_暖调生活奶油圆角标_WarmCreamRoundedBadge_16x9.webm` (`1.0–5.4s`, `CIRCADIAN LIGHT · 07:00 WAKE`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_47_玻璃窗扣咔嗒滑开_GlassWindowLatchClickSlide.wav` @ `0.6s` | `[VO_SLOT_01]` `00:00.7–00:05.3` (Warm visionary lifestyle voice): "好的家居照明从不刺眼，它应该像清晨穿过白纱的阳光一样，懂你每一小时的节律。" |
| **S02** | `00:06.0–00:12.0` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_140_同机位延时现代客厅晴日转雨夜蓝调_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Same-camera daylight-to-rain-blue-hour living room timelapse | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_18_暖调通知浮窗下滑提示条_WarmNotificationToast_16x9.webm` (`6.6–10.8s`, `AUTO SCENE · 5600K -> 3200K`) | Switch -> `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_71_全息界面玻璃开机铃音_HolographicUIGlassPowerUp.wav` @ `6.8s` | `[VO_SLOT_02]` `00:06.6–00:11.3`: "传统顶灯只有开与关两个极端；模块化节律光引擎则随窗外天色平滑迁移色温与照度。" |
| **S03** | `00:12.0–00:17.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_177_豪宅大理石中岛奢华厨房_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · High-CRI pendant & under-cabinet lighting over marble island | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_10_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_16x9.webm` (`12.6–16.8s`, `Ra97 FULL SPECTRUM · KITCHEN ISLAND`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:12.6–00:16.9`: "走进中岛厨房，全光谱高显色洗墙灯自动亮起，食材本色与大理石纹理纤毫毕现。" |
| **S04** | `00:17.5–00:23.0` (`5.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_02_原木格栅访谈演播厅呼吸灯_WoodSlatBreathLoop_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Recessed warm linear LED strips breathing behind oak slats | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_40_极简暖沙圆角卡片堆叠_WarmSandCardStack_16x9.webm` (`visual_cut_peak_sec` @ `17.5s`) | `tension_build` (`drums` & modern crisp bass enter) | `[VO_SLOT_04]` `00:18.2–00:22.4`: "隐藏式磁吸轨道与嵌入式柔光灯槽见光不见灯，让建筑线条自己成为光源。" |
| **S05** | `00:23.0–00:28.5` (`5.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_08_极简科技白棚冷光呼吸墙_CleanTechWhiteWall_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Precision 0.1% flicker-free dimming demonstration wall | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_16_三要点极简清单展板_ThreePointChecklistReveal_16x9.webm` (`23.6–27.8s`, `0.1% DIMMING · ZERO FLICKER · LOCAL MESH`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `26.5s` | `[VO_SLOT_05]` `00:23.6–00:27.9`: "千分之一深度无级调光加上本地局域网低延迟协议，即使断网也能在零点一秒内全域联动。" |
| **S06** | `00:28.5–00:34.5` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_184_奢华石砌私汤静水温泉池_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Switch to `lut_123`; serene nocturnal water-reflection mood lighting | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_24_奢华香槟大理石斜切合拢_ChampagneMarblePanels_16x9.webm` (`visual_cut_peak_sec` @ `28.5s`) + `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_18_暖调通知浮窗下滑提示条_WarmNotificationToast_16x9.webm` (`29.2–33.6s`, `EVENING SPA · 2700K LOW GLARE`) | `climax_drop` (`bundle_10` lush radiant D-major peak) + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_33_水滴回响坠入石潭_WaterDropletsEchoStonePool.wav` @ `29.4s` | `[VO_SLOT_06]` `00:29.2–00:33.9` (Serene triumph): "入夜后，一键切换静谧私汤模式：低位洗地暖光掠过石材与水面，卸下一整天疲惫。" |
| **S07** | `00:34.5–00:40.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_146_俯拍卡拉拉白玉大理石美妆台柔光_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Soft diffused Carrara surface staging modular control dial | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_19_聚光圆框追踪指引线_SpotlightPointer_16x9_4s.webm` (`35.2–39.2s`) | Hold `climax_drop` | `[VO_SLOT_07]` `00:35.1–00:39.4`: "只需轻旋无线桌面旋钮，从专注阅读、会客宴饮到观影沉浸，全家光影随心编排。" |
| **S08** | `00:40.0–00:45.5` (`5.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_10_高端书房暖金散景演播背景_WarmGoldBokehStudio_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Warm golden 2700K library bokeh inviting calm night reading | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_16_奢华香槟金细线底板_LuxuryChampagnePlate_16x9.webm` (`40.6–44.8s`, `SLEEP WIND-DOWN · 2200K AMBER`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_08]` `00:40.6–00:44.9`: "睡前一小时自动褪去蓝光波段，把房间交还给温柔的琥珀烛影与安静呼吸。" |
| **S09** | `00:45.5–00:51.5` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_162_高调明媚清透柔光白纱落地窗景_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Full circle returning to crisp morning light architecture | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_25_奢品极简衬线大片_16x9.ass` | `outro_resolve` (`drums` muted, luminous D-major pad) | `[VO_SLOT_09]` `00:46.1–00:50.8`: "我们重新设计的不是一盏灯，而是你与家共处的二十四小时光影情绪。" |
| **S10** | `00:51.5–00:56.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_14_横屏宽银幕史诗黑金片头卡_EpicGoldChapter_16x9_4.5s.mp4` | Architectural manifesto closing slate | `MODULAR LIGHT CHOREOGRAPHY · DESIGN YOUR HOME` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_01_晶透泛音微光和弦_GlassyHarmonicShimmerChord.wav` @ `51.6s` | `[VO_SLOT_10]` `00:52.2–00:55.2`: "模块化智能光影系统，让每个房间都拥有呼吸感。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Circadian Color Journey**: Transitions cleanly from morning `lut_86` (S01–S05) through `broll_140` same-camera dusk shift (S02) into evening 2700K `lut_123` (S06–S08) and back to morning white-drape brightness (S09).
- **Compiler Pack Binding**: Packaged in `script_pack_15_ecommerce_product_manifesto.json` (`episode_id: "script_60"`).
