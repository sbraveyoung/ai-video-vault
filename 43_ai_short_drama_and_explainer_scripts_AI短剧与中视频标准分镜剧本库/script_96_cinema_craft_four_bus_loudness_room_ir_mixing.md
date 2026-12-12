# Script 96 — Four-Bus Loudness & Room-IR Spatial Mixing / 四总线响度母带与空间脉冲混音

> **Genre**: Cinema Craft, Color Science & Sound Design Breakdown (`16:9` · `130.0s` · `12` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_14_podcast_video_16x9.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_23_acoustics_film_industry_behind_scenes.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_18_十二段音频频谱均衡器_AudioSpectrumEQ12Band_16x9.svg` + `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_10_均衡器脉冲柱_EqualizerPulseBars.json`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — wooden acoustic studios, cathedral naves, marble museum domes, stone pools, VU meters, `[VO_SLOT]` cues.

## 1. Premise & Arc / 音频工程与混音大纲

- **ZH**：为什么同样一段口播配上同样的背景乐，专业影棚母带听起来通透立耳、怎么换手机耳机都不糊，而业余混音总像贴在玻璃上打架？十二个系统化的宽银幕声学镜头穿梭木质声学格栅棚、哥特石砌大教堂、大理石穹顶博物馆与石窟静池，拆解四总线增益阶梯、一千至三千五百赫兹人声槽、房间脉冲卷积混响与双遍 EBU R128 响度母带工程。
- **EN**: Why does a professionally mastered voice-and-score mix stay effortless across studio monitors and phone speakers while amateur blends feel flat and muddy? Twelve widescreen acoustics shots travel from treated wood booths through gothic cathedrals, marble rotundas, and stone caverns to decode 4-bus gain staging, vocal pockets, room-IR convolution, and dual-pass EBU R128 loudness mastering.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_37_横屏九十秒三幕科技硬件评测_TechHardware3ActReview_90s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_80_暖金人文纪录片平衡色调_GoldenDocumentaryBalance.cube` (`0.70`); Spatial IR S06–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_119_新古典美术馆石雕灰调_NeoclassicalMuseumStone.cube` (`0.68`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` (`0.14`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_31_商业财经数据高亮标尺_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_12_lighthearted_pizzicato_explainer.json` (`110 BPM` / `A`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_31_sunlit_art_loft_studio_30s.wav` (`-26 dB`), IR showcase `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`0.50s`), `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav` (`3.10s`), `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` (`4.20s`).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_39_清净播客片尾木吉他弹拨_CleanPodcastOutroAcousticPluckCadence.wav` @ `123.2s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`12` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`22_`/`37_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.5` (`10.5s`) | `broll_221` Warm acoustic wood studio | `camcurve_07_cinematic_slow_push_in` · `l3rd_alpha_10` Frosted pill (`AUDIO MASTERING · 4-BUS + IR`) | `intro_hook` + `foley_71` clean tone @ `0.6s` | `[VO_SLOT_01]` `00:00.8–00:09.7` (Clean studio clarity): "决定一支视频听起来像纪录片还是粗糙录音笔的，往往不是话筒价格，而是混音台里看不见的四总线结构与空间纵深。" |
| **S02** | `00:10.5–00:21.5` (`11.0s`) | `plate_09` Acoustic wood slat studio | `camcurve_19_micro_breathing_interview_lock` · `info_60` 4-column bar race (`VOICE · BGM · AMBIENCE · SFX`) | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:11.1–00:20.7`: "把所有声音硬塞在同一平面必然互相遮蔽；工业级混音首先拆出四条独立总线：人声、配乐、环境底噪与动效瞬态。" |
| **S03** | `00:21.5–00:32.5` (`11.0s`) | `info_30` 32-band audio EQ spectrum | `camcurve_07_cinematic_slow_push_in` · `46_/box_alpha_14` metric (`VOICE -6dB · BGM -20dB · AMB -26dB`) | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:22.1–00:31.7`: "四条总线按清晰阶梯排座：人声锚定负六至负三分贝，配乐落在负二十分贝铺底，环境声退到负二十六分贝托住空气感。" |
| **S04** | `00:32.5–00:43.5` (`11.0s`) | `vset_02` Wood slat studio light loop | `camcurve_23_smooth_kenburns_diag_tl_br` · 4-stem dynamic pocket (`lead_melody` muted, `1–3.5 kHz` carved `-3.4 dB`) | `tension_build` | `[VO_SLOT_04]` `00:33.1–00:42.7`: "更聪明的做法是用四轨分轨配乐：口播一开口自动静音主旋律轨，并在一千到三千五百赫兹挖出人声槽，不压响度也能听得清清楚楚。" |
| **S05** | `00:43.5–00:54.5` (`11.0s`) | `38_/era_11` 1970s radio broadcast booth | `camcurve_01_docu_handheld_breathe` · Dry booth (`ir_03` `0.50s`) vs cavernous reverberation; wipe `alpha_trans_14` wood blinds | `tension_build` + `foley_70` crisp switch @ `44.8s` | `[VO_SLOT_05]` `00:44.1–00:53.7`: "解决了频段打架，接下来是“空间真伪”：干录室里录出的声音贴着耳膜，放进教堂或古堡空镜里就会立刻出戏。" |
| **S06** | `00:54.5–01:05.5` (`11.0s`) | `38_/era_broll_12` Candlelit gothic cathedral | `camcurve_20_dramatic_reveal_tilt_up` · Post-wipe `alpha_trans_14`; `lut_119` + `ir_16` `4.20s` RT60 cathedral tail | `tension_build` + `foley_58` resonant bell @ `56.0s` | `[VO_SLOT_06]` `00:55.1–01:04.7`: "此时卷积混响脉冲响应就派上用场——把真实建筑里测得的声学指纹卷进音效，木棚零点五秒、教堂四点二秒，耳朵瞬间信以为真。" |
| **S07** | `01:05.5–01:16.5` (`11.0s`) | `broll_228` Marble museum rotunda dome | `camcurve_12_drone_orbital_glide` · `lut_119` marble dome early reflections (`ir_13` `3.10s`) | `climax_drop` (`full bright A-major groove`) | `[VO_SLOT_07]` `01:06.1–01:15.7` (Spatial insight): "但实战里只需混入百分之六到十的湿声，就能让脚步、翻书与钟鸣稳稳坐进大理石穹顶，同时不糊掉一丝字头辅音。" |
| **S08** | `01:16.5–01:27.5` (`11.0s`) | `broll_184` Stone thermal spa pool | `camcurve_09_macro_focus_drift_float` · `lut_119` aqueous early reflections + `hud_alpha_06` dual VU meter | `climax_drop` + `foley_33` cavern water drop @ `78.0s` | `[VO_SLOT_08]` `01:17.1–01:26.7`: "与此同时，立体声像把环境底噪微微推宽到两侧，把核心口播与超低贝斯牢牢钉在正中单声道轴线，手机外放绝不相位抵消。" |
| **S09** | `01:27.5–01:38.5` (`11.0s`) | `turn_48` Vinyl platter & tonearm 360 | `camcurve_19_micro_breathing_interview_lock` · `46_/box_alpha_16` (`-14 LUFS · -1.5 dBTP · LRA 11`) | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:28.1–01:37.7`: "最后一步交给双遍 EBU R128 响度母带：第一遍完整扫描全片积分响度与真峰值，第二遍线性校准到负十四 LUFS。" |
| **S10** | `01:38.5–01:49.5` (`11.0s`) | `vset_02` Studio mastering console glow | `camcurve_07_cinematic_slow_push_in` · True peak ceiling `-1.5 dBTP` preventing AAC/Opus platform clipping | `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:39.1–01:48.7`: "把真峰值安全天花板压在负一点五 dBTP，无论流媒体二次转码成什么有损格式，高潮瞬态都不会出现刺耳破音。" |
| **S11** | `01:49.5–02:01.0` (`11.5s`) | `broll_221` Quiet sunlit studio | `camcurve_08_cinematic_slow_pull_out` · `preset_31` closing engineering manifesto | `outro_resolve` (`drums muted`) | `[VO_SLOT_11]` `01:50.1–02:00.2`: "好画面吸引目光，好声音留住停留时长——当四条总线与真实空间严丝合缝，观众便彻底忘记了自己正在看一块屏幕。" |
| **S12** | `02:01.0–02:10.0` (`9.0s`) | `bumper_19` Dual recommendation endcard | Cinema craft finale · `CINEMA CRAFT SERIES COMPLETE` | `outro_resolve` + `mnemonic_39` @ `123.2s` | `[VO_SLOT_12]` `02:01.7–02:08.8`: "胶片晕光、真空静默、变形散景与空间母带，四堂电影工艺课全部归档。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_24_cinema_craft_color_sound_design.json` (`episode_id: "script_96"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_96",
  "title_zh": "四总线响度母带与空间脉冲混音",
  "title_en": "Four-Bus Loudness & Room-IR Spatial Mixing",
  "genre": "cinema_craft_color_sound_design",
  "canvas": {"width": 1920, "height": 1080, "fps": 30, "aspect_ratio": "16:9"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.4, "fade_out": 0.9},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_80_暖金人文纪录片平衡色调_GoldenDocumentaryBalance.cube", "intensity": 0.7, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_221_暖木声学播客演播室缓推空镜_16x9_6s.mp4", "duration": 10.5, "loop": true},
    {"id": "S02", "path": "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/plate_09_暖调原木声学格栅访谈背景_AcousticWoodSlatStudio_16x9.png", "duration": 11.0, "ken_burns": "zoom_in", "zoom_amount": 0.06},
    {"id": "S03", "path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_30_32段青紫均衡器频谱柱_EqualizerSpectrum_16x9_5s.mp4", "duration": 11.0, "loop": true},
    {"id": "S04", "path": "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_02_原木格栅访谈演播厅呼吸灯_WoodSlatBreathLoop_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S05", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_11_1970s_analog_radio_broadcast_booth_16x9.png", "duration": 11.0, "ken_burns": "pan_right", "zoom_amount": 0.08, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_14_建筑木纹百叶窗开合_WoodenSlattedBlinds_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S06", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_12_candlelit_gothic_cathedral_16x9_6s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_119_新古典美术馆石雕灰调_NeoclassicalMuseumStone.cube", "intensity": 0.68, "stage": "pre_overlays"}},
    {"id": "S07", "path": "08_broll_videos_动态自然空镜视频/broll_228_古典大理石博物馆穹顶大厅空镜_16x9_6s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_119_新古典美术馆石雕灰调_NeoclassicalMuseumStone.cube", "intensity": 0.68, "stage": "pre_overlays"}},
    {"id": "S08", "path": "08_broll_videos_动态自然空镜视频/broll_184_奢华石砌私汤静水温泉池_16x9_6s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_119_新古典美术馆石雕灰调_NeoclassicalMuseumStone.cube", "intensity": 0.68, "stage": "pre_overlays"}},
    {"id": "S09", "path": "13_3d_turntables_3D模型动态旋转视频/turn_48_黑胶唱盘与精密唱臂360旋转_16x9_1920x1080.mp4", "duration": 11.0, "loop": true},
    {"id": "S10", "path": "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_02_原木格栅访谈演播厅呼吸灯_WoodSlatBreathLoop_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S11", "path": "08_broll_videos_动态自然空镜视频/broll_221_暖木声学播客演播室缓推空镜_16x9_6s.mp4", "duration": 11.5, "loop": true},
    {"id": "S12", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4", "duration": 9.0, "loop": true}
  ],
  "overlays": [
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_10_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_16x9.webm", "mode": "auto", "start": 0.9, "duration": 7.0, "opacity": 0.9},
    {"path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_60_悬浮四栏柱状竞速对比卡_AlphaBarRace4Col_16x9_4s.webm", "mode": "auto", "start": 11.5, "duration": 8.0, "opacity": 0.9},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_14_财经核心指标滑入卡片_FinancialMetricSlideCard_16x9.webm", "mode": "auto", "start": 22.5, "duration": 8.0, "opacity": 0.9},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_06_双声道VU音频电平轨_DualStereoVuMeter_16x9.webm", "mode": "auto", "start": 77.0, "duration": 10.0, "opacity": 0.85},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_16_三要点极简清单展板_ThreePointChecklistReveal_16x9.webm", "mode": "auto", "start": 88.5, "duration": 8.5, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_12_lighthearted_pizzicato_explainer_110bpm_A_harmony_pad.wav", "loop": true, "gain_db": -18.5, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_12_lighthearted_pizzicato_explainer_110bpm_A_drums.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_31_sunlit_art_loft_studio_30s.wav", "loop": true, "gain_db": -26.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_71_全息界面玻璃开机铃音_HolographicUIGlassPowerUp.wav", "at": 0.6, "align_peak": true, "gain_db": -12.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_70_鼠标清脆微动双击_MouseDoubleClickCrisp.wav", "at": 44.8, "align_peak": true, "gain_db": -12.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_58_古寺铜钟深沉悠鸣_TempleBronzeBellToll.wav", "at": 56.0, "align_peak": true, "gain_db": -11.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_33_水滴回响坠入石潭_WaterDropletsEchoStonePool.wav", "at": 78.0, "align_peak": true, "gain_db": -12.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_39_清净播客片尾木吉他弹拨_CleanPodcastOutroAcousticPluckCadence.wav", "at": 123.2, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_31_商业财经数据高亮标尺_16x9.ass", "box_bg": false}
}
```
