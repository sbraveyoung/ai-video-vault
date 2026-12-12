# Script 73 — High-Speed Welded-Rail Acoustics / 无缝钢轨与高铁车厢声学工程

> **Genre**: Maritime, Rail & Aviation Engineering Documentary (`16:9` · `112.0s` · `12` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_10_youtube_longform_16x9.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_23_acoustics_film_industry_behind_scenes.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_18_十二段音频频谱均衡器_AudioSpectrumEQ12Band_16x9.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — railway cabins, vintage sleepers, acoustic spectra, `[VO_SLOT]` cues.

## 1. Premise & Arc / 工程纪录片大纲与结构

- **ZH**：老式绿皮卧铺驶过铁道时规律的“哐当”声，为何在时速三百五十公里的高铁车厢里彻底消失？十二个宽银幕纪录镜头对比传统有缝鱼尾板与超长无缝闪光焊轨，拆解弹性扣件如何吞掉热胀冷缩应力，以及气动导流罩与悬浮铝蜂窝地板如何把时速三百五的风噪压进图书馆分贝线。
- **EN**: Why did the rhythmic clack of vintage sleeper rails vanish inside 350 km/h high-speed trains? Twelve widescreen documentary shots contrast jointed rails against continuously welded steel, elastic ballastless fasteners, aerodynamic nose cones, and floating acoustic floors that hold cabin noise below library quiet.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_108_高速日光通透锐利调_HighSpeedDaylightCrisp.cube` (`0.68`); Winter S05–S06 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_117_冬雪站台冷冽冰蓝调_SnowyWinterPlatformIce.cube` (`0.66`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` (`0.15`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_29_高端纪录片极简底衬_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json` (`104 BPM` / `F`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_09_highspeed_train_cabin_30s.wav` (`-24 dB`), `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_19_snowy_train_platform_night_30s.wav`, IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_02_car_interior_0.40s.wav` (`5%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_37_播报章节木琴三音分隔_BroadcastChapterDividerWoodenMarimbaTriad.wav` @ `106.5s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`12` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe | Score (`40_`) & Foley | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.0` (`9.0s`) | `broll_169` High-speed cabin window | `camcurve_18_train_rail_cadence_bob` · `hook_22` + `l3rd_alpha_14` (`WELDED RAIL · 350 KM/H`) | `intro_hook` + `foley_78` train pass @ `0.5s` | `[VO_SLOT_01]` `00:00.7–00:08.3` (Documentary voice): "时速三百五十公里贴地飞行，高脚杯里的水面却几乎纹丝不动——这背后藏着百年铁道声学的彻底革命。" |
| **S02** | `00:09.0–00:18.5` (`9.5s`) | `era_broll_09` Vintage sleeper train | `camcurve_18_train_rail_cadence_bob` · Nostalgic jointed-track cadence comparison | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:09.6–00:17.8`: "记忆里老式火车催眠般的‘哐当、哐当’，其实来自每二十五米钢轨间预留的十毫米热胀冷缩轨缝。" |
| **S03** | `00:18.5–00:28.0` (`9.5s`) | `era_02` Vintage sleeper compartment | `camcurve_07_cinematic_slow_push_in` · `box_alpha_14` (`25M JOINT GAP -> SHOCK`) ; wipe `alpha_trans_04` | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:19.1–00:27.3`: "车轮每滚过一次接头，就会对轮缘和路基施加一次高频冲击；速度超过两百公里，撞击噪声与金属疲劳会呈几何倍数暴涨。" |
| **S04** | `00:28.0–00:37.5` (`9.5s`) | `broll_19` Night sea-bridge rail lines | `camcurve_12_drone_orbital_glide` · Post-wipe `alpha_trans_04` brushed steel shutter | `tension_build` | `[VO_SLOT_04]` `00:28.6–00:36.8`: "现代高速铁路把五百米长钢轨在工地闪光对焊成上百公里一根整体，彻底消灭车轮撞击缝隙的物理源头。" |
| **S05** | `00:37.5–00:47.0` (`9.5s`) | `broll_172` Snowy night train platform | `camcurve_01_docu_handheld_breathe` · `lut_117` winter freeze stress tension | `tension_build` + `foley_60` icy wind @ `39.0s` | `[VO_SLOT_05]` `00:38.1–00:46.3`: "可没了缝隙，冬夏六十度温差下的钢轨膨胀去哪了？秘密藏在精确锁定的中和轨温与成排弹性扣件里。" |
| **S06** | `00:47.0–00:56.5` (`9.5s`) | `info_30` 32-band acoustic spectrum | `camcurve_07_cinematic_slow_push_in` · Visualizing wheel-rail rumble vs aero hiss crossover | `tension_build` | `[VO_SLOT_06]` `00:47.6–00:55.8`: "钢轨被预先拉伸锁定后死死压在无砟轨道板上，热膨胀不再表现为位移，而是转化为钢材内部可控的弹性压应力。" |
| **S07** | `00:56.5–01:06.0` (`9.5s`) | `vset_03` Acoustic concrete wall | `camcurve_09_macro_focus_drift_float` · Explaining 300 km/h aerodynamic dipole crossover | `tension_build` + `riser_07` @ `63.5s` | `[VO_SLOT_07]` `00:57.1–01:05.3`: "消灭轮轨敲击只是第一关：速度突破三百公里后，气动风噪按速度六次方飙升，迅速取代机械声成为最大噪声源。" |
| **S08** | `01:06.0–01:15.5` (`9.5s`) | `broll_56` Winding alpine corridor | `camcurve_14_crash_zoom_punch_in` · Wipe out `alpha_trans_36` + `box_alpha_16` (`NOSE · PANTOGRAPH · FLOOR`) | `climax_drop` (`soaring horizon strings`) | `[VO_SLOT_08]` `01:06.6–01:14.8` (Peak): "从流线型长车头、转向架全包裙板到低阻受电弓导流罩，每一毫米曲面都在削平空气脱落涡流。" |
| **S09** | `01:15.5–01:25.0` (`9.5s`) | `info_62` Dual speed & dB gauge | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_36` showing 62 dBA cabin floor | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:16.1–01:24.3`: "再叠加上中空双层微孔吸音铝型材车体与弹性橡胶悬浮地板，客舱内噪声稳稳压在六十二分贝上下。" |
| **S10** | `01:25.0–01:34.5` (`9.5s`) | `broll_169` Quiet sunlit rail window | `camcurve_19_micro_breathing_interview_lock` · Peaceful moving scenery framing engineering quiet | `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:25.6–01:33.8`: "甚至连每夜零点后的钢轨打磨车，都会把轨顶微米级波磨抛光成镜面，只为守住次日清晨那份平稳。" |
| **S11** | `01:34.5–01:44.0` (`9.5s`) | `broll_26` Snow mountains & stream | `camcurve_08_cinematic_slow_pull_out` · `preset_29` documentary closing line | `outro_resolve` (`drums muted`) | `[VO_SLOT_11]` `01:35.1–01:43.3`: "极致的工程从不大声炫耀速度，它让你在疾驰万里时，依然听得见窗外风过山谷的安静。" |
| **S12** | `01:44.0–01:52.0` (`8.0s`) | `bumper_19` Dual dark endcard | Documentary endcard · `NEXT · PRESSURIZED JET CABIN` | `outro_resolve` + `mnemonic_37` @ `106.5s` | `[VO_SLOT_12]` `01:44.8–01:50.8`: "下期我们飞上万米高空，拆解增压客舱精密的流体力学呼吸系统。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_19_transport_engineering_documentary.json` (`episode_id: "script_73"`).

```json
{"schema_version":"1.0","recipe_id":"cat43_script_73","title_zh":"无缝钢轨与高铁车厢声学工程","title_en":"High-Speed Welded-Rail Acoustics","genre":"transport_engineering_documentary","canvas":{"width":1920,"height":1080,"fps":30,"aspect_ratio":"16:9"},"video_master":{"crf":18,"preset":"medium","fade_in":0.35,"fade_out":0.8},"global_lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_108_高速日光通透锐利调_HighSpeedDaylightCrisp.cube","intensity":0.68,"stage":"pre_overlays"},
"shots":[
{"id":"S01","path":"08_broll_videos_动态自然空镜视频/broll_169_高铁车厢窗景静谧空镜_9x16_6s.mp4","duration":9.0,"loop":true},
{"id":"S02","path":"38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_09_vintage_sleeper_train_16x9_6s.mp4","duration":9.5,"loop":true},
{"id":"S03","path":"38_era_period_drama_sets_年代剧与民国古风实景空镜/era_02_vintage_sleeper_train_compartment_16x9.png","duration":9.5,"ken_burns":"zoom_in","zoom_amount":0.08,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_04_拉丝钢金库机械快门_BrushedSteelVaultShutter_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S04","path":"08_broll_videos_动态自然空镜视频/broll_19_深夜跨海大桥霓虹车轨_16x9_6s.mp4","duration":9.5,"loop":true},
{"id":"S05","path":"08_broll_videos_动态自然空镜视频/broll_172_深夜大雪火车站台空镜_9x16_6s.mp4","duration":9.5,"loop":true,"lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_117_冬雪站台冷冽冰蓝调_SnowyWinterPlatformIce.cube","intensity":0.66,"stage":"pre_overlays"}},
{"id":"S06","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_30_32段青紫均衡器频谱柱_EqualizerSpectrum_16x9_5s.mp4","duration":9.5,"loop":true},
{"id":"S07","path":"19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_03_清水混凝土播客墙暖光扫掠_ConcretePodcastSweep_16x9_6s.mp4","duration":9.5,"loop":true},
{"id":"S08","path":"08_broll_videos_动态自然空镜视频/broll_56_盘山公路航拍秋色暖胶片_9x16_6s.mp4","duration":9.5,"loop":true,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_36_极速动感黑曜石竖条扫屏_MotionBlurObsidianBars_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S09","path":"19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_01_深色玻璃新闻演播厅流光_NewsroomGlassLoop_16x9_6s.mp4","duration":9.5,"loop":true},
{"id":"S10","path":"08_broll_videos_动态自然空镜视频/broll_169_高铁车厢窗景静谧空镜_9x16_6s.mp4","duration":9.5,"loop":true},
{"id":"S11","path":"08_broll_videos_动态自然空镜视频/broll_26_川西雪山草甸溪流清风_16x9_6s.mp4","duration":9.5,"loop":true},
{"id":"S12","path":"30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4","duration":8.0,"loop":true}
],"overlays":[
{"path":"35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_22_胶片场记闪光快门定格_FilmShutterSnap_16x9_3s.mp4","mode":"auto","start":0.0,"duration":2.4,"opacity":0.45},
{"path":"42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_14_黑色纪录片石板竖标_NoirDocSlateStrip_16x9.webm","mode":"auto","start":1.0,"duration":7.0,"opacity":0.9},
{"path":"46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_16_三要点极简清单展板_ThreePointChecklistReveal_16x9.webm","mode":"auto","start":67.0,"duration":7.5,"opacity":0.9},
{"path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_62_双仪表盘速度表刻度盘_AlphaDualSpeedGauge_16x9_4s.webm","mode":"auto","start":76.5,"duration":7.5,"opacity":0.9}
],"audio":{
"bgm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_harmony_pad.wav","loop":true,"gain_db":-18.5,"fade_in":0.4,"fade_out":1.2},
"rhythm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_drums.wav","loop":true,"gain_db":-17.5,"fade_in":0.4,"fade_out":1.0},
"ambience":{"path":"36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_09_highspeed_train_cabin_30s.wav","loop":true,"gain_db":-24.0,"fade_in":0.5,"fade_out":1.0},
"sfx":[
{"path":"41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_78_高铁疾驰呼啸掠过_HighSpeedTrainPassByWhoosh.wav","at":0.5,"align_peak":true,"gain_db":-11.5},
{"path":"33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_07_真空呼啸抽吸反转_WhooshVacuumSuckback_2s.wav","at":63.5,"align_peak":true,"gain_db":-11.0},
{"path":"45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_37_播报章节木琴三音分隔_BroadcastChapterDividerWoodenMarimbaTriad.wav","at":106.5,"align_peak":true,"gain_db":-8.0}
],"master":{"target_lufs":-14.0,"true_peak_db":-1.5,"lra":11.0}
},"subtitles":{"path":"12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_29_高端纪录片极简底衬_16x9.ass","box_bg":false}}
```
