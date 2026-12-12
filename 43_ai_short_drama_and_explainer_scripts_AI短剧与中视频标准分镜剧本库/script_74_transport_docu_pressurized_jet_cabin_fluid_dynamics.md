# Script 74 — Pressurized Jet Cabin Fluid Dynamics / 高空增压客舱的流体力学平衡

> **Genre**: Maritime, Rail & Aviation Engineering Documentary (`16:9` · `120.0s` · `12` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_10_youtube_longform_16x9.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_28_natural_science_optical_phenomena_doc.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_12_心跳地震示波脉冲_OscilloscopePulseTrace_16x9.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — brand-agnostic aircraft cabins, cloud layers, fluid charts, `[VO_SLOT]` cues.

## 1. Premise & Arc / 工程纪录片大纲与结构

- **ZH**：一万一千米巡航高空外，气温零下五十五度、气压不足海平面四分之一。为什么密闭客舱既没有像气球般胀裂，空气又能每三分钟彻底更新一次？十二个宽银幕镜头追踪引气热交换、顶棚至地板的垂直层流幕墙、高效微粒过滤与机尾排气阀的动态微调平衡。
- **EN**: At 11,000 meters where outside air freezes at -55°C and starves lungs of oxygen, how does a pressurized cabin breathe safely without rupturing? Twelve widescreen documentary shots follow compressor bleed cooling, vertical HEPA laminar curtains, oval window stress geometry, and rear outflow valve regulation.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_11_横屏120BPM宽银幕电影节奏_Cinema120Widescreen_30s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_109_私人飞机落日玫瑰金调_PrivateJetSunsetRoseGold.cube` (`0.68`); Altitude S05–S07 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_87_阿尔卑斯冷冽雪山晶莹调_CrispAlpineSnow.cube` (`0.64`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` (`0.14`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json` (`104 BPM` / `F`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_10_private_jet_cabin_30s.wav` (`-24 dB`), `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_20_rooftop_helipad_twilight_30s.wav`, IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_02_car_interior_0.40s.wav` (`5%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_07_洁净航天暖五度推升_CleanAerospaceWarmFifthSwell.wav` @ `114.2s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`12` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe | Score (`40_`) & Foley | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `broll_178` Pressurized jet cabin | `camcurve_07_cinematic_slow_push_in` · `hook_02` + `l3rd_alpha_10` (`FL360 · CABIN FLUIDS`) | `intro_hook` + `foley_71` @ `0.6s` | `[VO_SLOT_01]` `00:00.8–00:09.2` (Poised aerospace doc): "窗外只有薄薄几厘米铝合金蒙皮，却把温暖平静的客舱，与零下五十五度的稀薄平流层彻底隔成两个世界。" |
| **S02** | `00:10.0–00:20.0` (`10.0s`) | `broll_24` Cloud-sea golden sunrise | `camcurve_12_drone_orbital_glide` · High-altitude pressure differential explained | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:10.6–00:19.2`: "万米高空外界气压不到地面的四分之一，人如果不增压，不到三十秒就会因缺氧失去意识。" |
| **S03** | `00:20.0–00:30.0` (`10.0s`) | `set_10` Luxury jet cabin interior | `camcurve_19_micro_breathing_interview_lock` · `box_alpha_18` (`CABIN ALTITUDE · 1,800–2,400M`) ; wipe `alpha_trans_26` | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:20.6–00:29.2`: "客舱并不维持海平面气压，而是折中锚定在海拔两千米左右——既让人呼吸舒适，又大幅减轻机身蒙皮承受的金属疲劳。" |
| **S04** | `00:30.0–00:40.0` (`10.0s`) | `era_12` Gilded vintage opera hall | `camcurve_23_smooth_kenburns_diag_tl_br` · Post-wipe `alpha_trans_26` comparing hall draft vs sealed cylinder | `tension_build` | `[VO_SLOT_04]` `00:30.6–00:39.2`: "很多人误以为飞机会反复循环浑浊旧空气；实际上，机身是一套永不停歇的动态进排气平衡系统。" |
| **S05** | `00:40.0–00:50.0` (`10.0s`) | `broll_182` Twilight rooftop helipad | `camcurve_01_docu_handheld_breathe` · `lut_87` crisp alpine air intake & compression heat | `tension_build` + `foley_60` altitude gust @ `41.5s` | `[VO_SLOT_05]` `00:40.6–00:49.2`: "外界冰冷空气先经压气级加压升温至两百多度，顺便高温灭菌，再进入热交换器与涡轮冷却器精准降至二十二摄氏度。" |
| **S06** | `00:50.0–01:00.0` (`10.0s`) | `info_34` Sankey airflow loop | `camcurve_07_cinematic_slow_push_in` · 50% fresh + 50% HEPA filtered vertical curtain | `tension_build` | `[VO_SLOT_06]` `00:50.6–00:59.2`: "一半全新冷气与一半经手术室级高效微粒滤网净化的循环空气混合，从头顶风道垂直下沉，直接由座椅脚底抽走。" |
| **S07** | `01:00.0–01:10.0` (`10.0s`) | `vset_08` Clean airflow white studio | `camcurve_09_macro_focus_drift_float` · `box_alpha_10` (`AIR EXCHANGE · EVERY 2–3 MIN`) | `tension_build` + `riser_07` @ `67.5s` | `[VO_SLOT_07]` `01:00.6–01:09.2`: "这种顶吹底吸的层流切片，让前后排空气几乎互不串流，每两到三分钟就把整舱空气彻底刷新一遍。" |
| **S08** | `01:10.0–01:20.0` (`10.0s`) | `broll_88` Orbital blue horizon | `camcurve_14_crash_zoom_punch_in` · Wipe out `alpha_trans_24` marble panels; outflow valve | `climax_drop` (`expansive F-major swell`) | `[VO_SLOT_08]` `01:10.6–01:19.2` (Engineering peak): "而防止机身过压胀裂的守门人，就在机尾腹部的自动排气活门——计算机每秒微调开度，把内外压差钉死在安全阈值。" |
| **S09** | `01:20.0–01:30.0` (`10.0s`) | `info_64` Ascending pressure arc | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_24`; oval windows & breather hole | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:20.6–01:29.2`: "连你看到的圆角舷窗和下方那枚针尖通气孔，都是为了分散高空压差应力、避免直角撕裂金属并防止窗面结霜。" |
| **S10** | `01:30.0–01:40.0` (`10.0s`) | `broll_178` Warm golden cabin rest | `camcurve_09_macro_focus_drift_float` · Carbon-fiber fuselages raising humidity & lowering cabin altitude | `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:30.6–01:39.2`: "随着碳纤维复合材料机身普及，更强的抗压壳体让新一代客舱能维持更低等效海拔与更湿润空气，长途疲惫骤减。" |
| **S11** | `01:40.0–01:51.0` (`11.0s`) | `broll_52` Cloud-sea sunset horizon | `camcurve_08_cinematic_slow_pull_out` · `preset_05` bilingual closing reflection | `outro_resolve` (`drums muted`) | `[VO_SLOT_11]` `01:40.6–01:50.0`: "每一次平稳跨越云海，都是流体力学与材料结构在万米高空为我们撑起的一座隐形温室。" |
| **S12** | `01:51.0–02:00.0` (`9.0s`) | `bumper_20` Gold dual endcard | Mid-video endcard · `NEXT · SUBWAY TUNNEL VENTILATION` | `outro_resolve` + `mnemonic_07` @ `114.2s` | `[VO_SLOT_12]` `01:51.8–01:58.6`: "下期我们钻入地下三十米，看飞驰地铁如何用活塞风替整座地下城换气。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_19_transport_engineering_documentary.json` (`episode_id: "script_74"`).

```json
{"schema_version":"1.0","recipe_id":"cat43_script_74","title_zh":"高空增压客舱的流体力学平衡","title_en":"Pressurized Jet Cabin Fluid Dynamics","genre":"transport_engineering_documentary","canvas":{"width":1920,"height":1080,"fps":30,"aspect_ratio":"16:9"},"video_master":{"crf":18,"preset":"medium","fade_in":0.35,"fade_out":0.8},"global_lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_109_私人飞机落日玫瑰金调_PrivateJetSunsetRoseGold.cube","intensity":0.68,"stage":"pre_overlays"},
"shots":[
{"id":"S01","path":"08_broll_videos_动态自然空镜视频/broll_178_私人飞机豪华头等舱客舱_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S02","path":"08_broll_videos_动态自然空镜视频/broll_24_云端群山日出流金光束_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S03","path":"01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_10_private_jet_cabin_16x9.png","duration":10.0,"ken_burns":"zoom_in","zoom_amount":0.08,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_26_磨砂青蓝玻璃百叶遮幕_FrostedCyanGlassLouver_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S04","path":"38_era_period_drama_sets_年代剧与民国古风实景空镜/era_12_gilded_vintage_opera_theater_16x9.png","duration":10.0,"ken_burns":"pan_right","zoom_amount":0.08},
{"id":"S05","path":"08_broll_videos_动态自然空镜视频/broll_182_暮色摩天楼顶直升机停机坪_16x9_6s.mp4","duration":10.0,"loop":true,"lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_87_阿尔卑斯冷冽雪山晶莹调_CrispAlpineSnow.cube","intensity":0.64,"stage":"pre_overlays"}},
{"id":"S06","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_34_多流向桑基现金流图_SankeyCashFlow_16x9_4s.mp4","duration":10.0,"loop":true},
{"id":"S07","path":"19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_08_极简科技白棚冷光呼吸墙_CleanTechWhiteWall_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S08","path":"08_broll_videos_动态自然空镜视频/broll_88_太空空间站舷窗蔚蓝地球_16x9_6s.mp4","duration":10.0,"loop":true,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_24_奢华香槟大理石斜切合拢_ChampagneMarblePanels_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S09","path":"19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S10","path":"08_broll_videos_动态自然空镜视频/broll_178_私人飞机豪华头等舱客舱_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S11","path":"08_broll_videos_动态自然空镜视频/broll_52_云海日落金色天际极光_16x9_6s.mp4","duration":11.0,"loop":true},
{"id":"S12","path":"30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_20_横屏黑金双推荐窗高奢片尾_DualEndcardGold_16x9_4.5s.mp4","duration":9.0,"loop":true}
],"overlays":[
{"path":"35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_02_棱镜碎裂传送门爆发_GlassPrismBurst_16x9_3s.mp4","mode":"auto","start":0.0,"duration":2.5,"opacity":0.42},
{"path":"42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_10_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_16x9.webm","mode":"auto","start":1.0,"duration":7.5,"opacity":0.9},
{"path":"46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_18_暖调通知浮窗下滑提示条_WarmNotificationToast_16x9.webm","mode":"auto","start":21.0,"duration":7.2,"opacity":0.9},
{"path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_64_递增百分比弧形计数仪_AlphaAscPercentArc_16x9_4s.webm","mode":"auto","start":81.0,"duration":7.5,"opacity":0.9}
],"audio":{
"bgm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_harmony_pad.wav","loop":true,"gain_db":-18.5,"fade_in":0.4,"fade_out":1.2},
"rhythm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_drums.wav","loop":true,"gain_db":-17.5,"fade_in":0.4,"fade_out":1.0},
"ambience":{"path":"36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_10_private_jet_cabin_30s.wav","loop":true,"gain_db":-24.0,"fade_in":0.5,"fade_out":1.0},
"sfx":[
{"path":"41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_71_全息界面玻璃开机铃音_HolographicUIGlassPowerUp.wav","at":0.6,"align_peak":true,"gain_db":-12.0},
{"path":"33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_07_真空呼啸抽吸反转_WhooshVacuumSuckback_2s.wav","at":67.5,"align_peak":true,"gain_db":-11.0},
{"path":"45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_07_洁净航天暖五度推升_CleanAerospaceWarmFifthSwell.wav","at":114.2,"align_peak":true,"gain_db":-8.0}
],"master":{"target_lufs":-14.0,"true_peak_db":-1.5,"lra":11.0}
},"subtitles":{"path":"12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass","box_bg":false}}
```
