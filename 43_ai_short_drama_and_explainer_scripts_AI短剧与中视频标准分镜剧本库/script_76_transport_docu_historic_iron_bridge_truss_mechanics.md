# Script 76 — Historic Iron Bridge Truss Mechanics / 百年铁桥桁架与跨海索缆力学纪实

> **Genre**: Maritime, Rail & Aviation Engineering Documentary (`16:9` · `132.0s` · `13` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_10_youtube_longform_16x9.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_25_history_civilization_chapter_narration.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_20_中式斗拱石拱桥构造_TimberStoneArchAssembly_16x9.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — stone arches, canyon suspension bridges, sea crossings, `[VO_SLOT]` cues.

## 1. Premise & Arc / 工程纪录片大纲与结构

- **ZH**：从纯受压的江南石拱、山地悬索，到铆接三角形钢铁桁架与千米级跨海斜拉桥，十三个宽银幕纪实镜头用直白力学拆解人类如何把沉重的桥面弯矩分解为纯净拉力与压力，如何在台风中靠流线型箱梁消除涡激共振，并用光纤传感器监听百年铁桥的心跳。
- **EN**: From compression-only stone arches and canyon suspensions to riveted triangular iron trusses and wind-tuned sea-crossing decks, thirteen documentary shots unpack how engineers decompose bending forces into tension and compression, defeat aerodynamic vortex flutter, and monitor bridge health like an EKG.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_38_横屏九十秒三幕东方美学纪录_Guofeng3ActDocumentary_90s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_16_史诗大片预告成套配乐包_EpicTrailerKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_80_暖金人文纪录片平衡色调_GoldenDocumentaryBalance.cube` (`0.68`); Storm S07–S09 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_81_北欧峡湾冷灰石板电影调_NordicFjordSlate.cube` (`0.72`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` (`0.16`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_29_高端纪录片极简底衬_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json` (`104 BPM` / `F`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_20_rooftop_helipad_twilight_30s.wav` (`-25 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` (`7%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_38_历史档案暖黑胶竖琴收束_HistoricalArchiveWarmVinylHarpCadence.wav` @ `126.2s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`13` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4) | Curve (`32_`) & Graphics/Wipe | Score (`40_`) & Foley | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10s`) | `broll_19` Night sea bridge | `camcurve_12_drone_orbital_glide` · `hook_22` + `l3rd_alpha_14` | `intro_hook` + `foley_57` @ `0.5s` | `[VO_SLOT_01]` `00:00.8–00:09.2` (Doc narrator): "造桥，本质是一场与引力及狂风的几何谈判——用最轻的材料，跨过最宽的深渊。" |
| **S02** | `00:10.0–00:20.0` (`10s`) | `broll_09` Stone arch bridge | `camcurve_07_cinematic_slow_push_in` · Pure compression arch paths | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:10.6–00:19.2`: "两千年来，石拱桥靠拱圈把重力全转为沿弧传递的压力，越压越紧，却受自重所限。" |
| **S03** | `00:20.0–00:30.0` (`10s`) | `era_broll_03` Misty arch bridge | `camcurve_19_micro_breathing_interview_lock` · `box_alpha_06`; wipe `alpha_trans_34` | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:20.6–00:29.2`: "直到工业革命捧出高抗拉锻铁与结构钢，工程师才把实心梁挖空成通透的三角形桁架。" |
| **S04** | `00:30.0–00:40.0` (`10s`) | `era_broll_06` Canyon suspension | `camcurve_01_docu_handheld_breathe` · Post-wipe `alpha_trans_34` | `tension_build` + `foley_60` @ `31.4s` | `[VO_SLOT_04]` `00:30.6–00:39.2`: "为何桁架全由三角形拼成？因为三角形是平面唯一边长固定就绝不变形的刚性单元。" |
| **S05** | `00:40.0–00:50.0` (`10s`) | `broll_112` Bridge mono EKG | `camcurve_07_cinematic_slow_push_in` · Top compression / bottom tension | `tension_build` | `[VO_SLOT_05]` `00:40.6–00:49.2`: "列车驶过桥中，上弦杆承压、下弦杆受拉，斜腹杆把剪力导向桥墩，以轻材扛万吨。" |
| **S06** | `00:50.0–01:00.0` (`10s`) | `info_16` Milestone timeline | `camcurve_23_smooth_kenburns_diag_tl_br` · 50m iron to 2000m cable spans | `tension_build` | `[VO_SLOT_06]` `00:50.6–00:59.2`: "跨度破三百米后，钢桁与悬索联手，可历史惨痛教训教会人类：静态承重远远不够。" |
| **S07** | `01:00.0–01:10.0` (`10s`) | `broll_73` Storm dark sea | `camcurve_17_ship_deck_ocean_sway` · `lut_81` vortex shedding | `tension_build` + `riser_08` @ `67.5s` | `[VO_SLOT_07]` `01:00.6–01:09.2`: "风掠桥面边缘会交替脱落卡门涡街，一旦与桥梁固有频率共振，钢铁也会扭转断裂。" |
| **S08** | `01:10.0–01:20.0` (`10s`) | `broll_156` Storm ocean epic | `camcurve_14_crash_zoom_punch_in` · Wipe out `alpha_trans_20` | `climax_drop` (`soaring horizon`) | `[VO_SLOT_08]` `01:10.6–01:19.2` (Peak): "现代工程师借来机翼剖面：带风嘴的流线型扁平钢箱梁与中央开槽，把狂风切成平稳气流。" |
| **S09** | `01:20.0–01:30.0` (`10s`) | `broll_30` Calm fjord dawn | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_20` + `box_alpha_12` | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:20.6–01:29.2`: "如今百年钢桥与跨海长虹体内布满光纤应变仪，昼夜回传挠度、温差与索力心跳。" |
| **S10** | `01:30.0–01:40.0` (`10s`) | `hud_16` Seismic spectrum | `camcurve_19_micro_breathing_interview_lock` · Structural harmonics monitor | `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:30.6–01:39.2`: "哪怕一枚铆钉松动或拉索阻尼偏移，频谱微变就会提前数月向养护团队发出预警。" |
| **S11** | `01:40.0–01:51.0` (`11s`) | `broll_112` Bridge heartbeat | `camcurve_09_macro_focus_drift_float` · Riveted iron to smart cables | `dialogue_voice_pocket` | `[VO_SLOT_11]` `01:40.6–01:50.2`: "百年过去，许多老铁桥仍在日夜承载列车——它们靠的不是蛮力，而是顺应自然力的几何。" |
| **S12** | `01:51.0–02:02.0` (`11s`) | `broll_19` Illuminated bridge | `camcurve_08_cinematic_slow_pull_out` · `preset_29` closing thesis | `outro_resolve` (`drums muted`) | `[VO_SLOT_12]` `01:51.6–02:01.2`: "站在桥上，脚下每根斜杆都在默默分担彼此的重量——这是土木工程最浪漫的隐喻。" |
| **S13** | `02:02.0–02:12.0` (`10s`) | `bumper_24` Finale outro | Grand endcard · `ENGINEERING CHRONICLES · COMPLETE` | `outro_resolve` + `mnemonic_38` @ `126.2s` | `[VO_SLOT_13]` `02:02.8–02:10.4`: "感谢收看交通工程纪实系列，下次踏上桥面时，别忘了抬头看看那组三角形桁架。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_19_transport_engineering_documentary.json` (`episode_id: "script_76"`).

```json
{"schema_version":"1.0","recipe_id":"cat43_script_76","title_zh":"百年铁桥桁架与跨海索缆力学纪实","title_en":"Historic Iron Bridge Truss Mechanics","genre":"transport_engineering_documentary","canvas":{"width":1920,"height":1080,"fps":30,"aspect_ratio":"16:9"},"video_master":{"crf":18,"preset":"medium","fade_in":0.35,"fade_out":0.8},"global_lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_80_暖金人文纪录片平衡色调_GoldenDocumentaryBalance.cube","intensity":0.68,"stage":"pre_overlays"},
"shots":[
{"id":"S01","path":"08_broll_videos_动态自然空镜视频/broll_19_深夜跨海大桥霓虹车轨_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S02","path":"08_broll_videos_动态自然空镜视频/broll_09_江南烟雨石桥流云细雨_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S03","path":"38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_03_misty_jiangnan_arch_bridge_9x16_6s.mp4","duration":10.0,"loop":true,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_34_古陶青铜几何浮雕砖墙_TerracottaBronzeWall_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S04","path":"38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_06_bamboo_canyon_bridge_9x16_6s.mp4","duration":10.0,"loop":true},
{"id":"S05","path":"08_broll_videos_动态自然空镜视频/broll_112_跨海大桥银盐黑白心电波_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S06","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_16_横向里程碑发光时间轴_HorizontalTimeline_16x9_5s.mp4","duration":10.0,"loop":true},
{"id":"S07","path":"08_broll_videos_动态自然空镜视频/broll_73_雷暴乌云闪电怒海狂涛_16x9_6s.mp4","duration":10.0,"loop":true,"lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_81_北欧峡湾冷灰石板电影调_NordicFjordSlate.cube","intensity":0.72,"stage":"pre_overlays"}},
{"id":"S08","path":"08_broll_videos_动态自然空镜视频/broll_156_银留漂白高反差雷暴怒海史诗_16x9_6s.mp4","duration":10.0,"loop":true,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_20_复古35mm黑底胶片片头条_Vintage35mmFilmLeader_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S09","path":"08_broll_videos_动态自然空镜视频/broll_30_挪威峡湾静水白雾黎明_16x9_6s.mp4","duration":10.0,"loop":true,"lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_81_北欧峡湾冷灰石板电影调_NordicFjordSlate.cube","intensity":0.72,"stage":"pre_overlays"}},
{"id":"S10","path":"37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_16_地震声呐双通道频谱扫频_SeismicSonarSpectrum_16x9_4s.mp4","duration":10.0,"loop":true},
{"id":"S11","path":"08_broll_videos_动态自然空镜视频/broll_112_跨海大桥银盐黑白心电波_16x9_6s.mp4","duration":11.0,"loop":true},
{"id":"S12","path":"08_broll_videos_动态自然空镜视频/broll_19_深夜跨海大桥霓虹车轨_16x9_6s.mp4","duration":11.0,"loop":true},
{"id":"S13","path":"30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_24_横屏终章宿命宏大落幕底卡_SeasonFinaleOutro_16x9_5s.mp4","duration":10.0,"loop":true}
],"overlays":[
{"path":"35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_22_胶片场记闪光快门定格_FilmShutterSnap_16x9_3s.mp4","mode":"auto","start":0.0,"duration":2.4,"opacity":0.45},
{"path":"42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_14_黑色纪录片石板竖标_NoirDocSlateStrip_16x9.webm","mode":"auto","start":1.0,"duration":7.5,"opacity":0.9},
{"path":"46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_06_剪报荧光笔划亮摘录框_NewspaperHighlighterSweep_16x9.webm","mode":"auto","start":21.0,"duration":7.5,"opacity":0.9},
{"path":"46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_12_鎏金编辑分割线金句显影_GoldEditorialDividerReveal_16x9.webm","mode":"auto","start":81.0,"duration":7.5,"opacity":0.9}
],"audio":{
"bgm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_harmony_pad.wav","loop":true,"gain_db":-18.5,"fade_in":0.4,"fade_out":1.2},
"rhythm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_drums.wav","loop":true,"gain_db":-17.5,"fade_in":0.4,"fade_out":1.0},
"ambience":{"path":"36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_20_rooftop_helipad_twilight_30s.wav","loop":true,"gain_db":-25.0,"fade_in":0.5,"fade_out":1.0},
"sfx":[
{"path":"41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_57_雷鸣大木鼓单声重击_ThunderousWoodenDrumStrike.wav","at":0.5,"align_peak":true,"gain_db":-11.0},
{"path":"33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_08_铜管合成号角澎湃_BrassySynthHornSwell_2s.wav","at":67.5,"align_peak":true,"gain_db":-10.5},
{"path":"45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_38_历史档案暖黑胶竖琴收束_HistoricalArchiveWarmVinylHarpCadence.wav","at":126.2,"align_peak":true,"gain_db":-8.0}
],"master":{"target_lufs":-14.0,"true_peak_db":-1.5,"lra":11.0}
},"subtitles":{"path":"12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_29_高端纪录片极简底衬_16x9.ass","box_bg":false}}
```
