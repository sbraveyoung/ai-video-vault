# Script 71 — Photonic Interconnect Architecture / 硅光互连架构如何打破铜缆瓶颈

> **Genre**: AI, Compute & Semiconductor Mid-Video Explainer (`16:9` · `136.0s` · `13` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_07_bilibili_16x9_1080p60.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_18_hardcore_tech_principle_teardown.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_24_三棱镜彩虹光线色散_PrismRainbowDispersion_16x9.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — brand-agnostic silicon photonics, fiber optics, network graphs, `[VO_SLOT]` cues.

## 1. Premise & Arc / 科普大纲与结构

- **ZH**：当万卡集群迈向单通道两百吉比特，铜缆在高频下因趋肤效应与发热迅速触及“两米墙”。十三个宽银幕分镜拆解共封装硅光引擎如何把激光调制直接搬到计算芯片旁，以波分复用让单根光纤并行跑起数十条高速光通道，把整个数据中心连成一台巨型光学计算机。
- **EN**: Above 200 Gbps per lane, copper traces hit skin-effect attenuation and thermal walls within two meters. Thirteen brand-agnostic widescreen shots explain how co-packaged silicon photonics moves laser modulators right beside compute dies and uses wavelength-division multiplexing to unify massive data-center clusters with light.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_13_科技发布126BPM全息科普节拍_TechKeynote126Grid_30s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` (`0.70`); Photonics S07–S09 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_07_赛博夜景霓虹增强_CyberNeonNight.cube` (`0.62`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` (`0.14`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_28_科技极客终端等宽_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_03_cyberpunk_neon_drive.json` (`120 BPM` / `Fm`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav` (`-26 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`5%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_02_量子晶体三音清鸣_QuantumCrystallineTriNotePing.wav` @ `130.5s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`13` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe | Score (`40_`) & Foley | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `mbg_03` Cyber grid optical tunnel | `camcurve_12_drone_orbital_glide` · `hook_06` + `l3rd_alpha_04` (`PHOTONIC INTERCONNECT`) | `intro_hook` + `foley_71` @ `0.5s` | `[VO_SLOT_01]` `00:00.8–00:09.2` (Visionary tech tone): "在超大规模算力集群里，芯片之间相隔不到两米，电信号却已经开始精疲力竭。" |
| **S02** | `00:10.0–00:21.0` (`11.0s`) | `broll_107` Data hub arc scan | `camcurve_07_cinematic_slow_push_in` · `box_alpha_10` (`COPPER LIMIT · 200G / 2M`) | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:10.6–00:20.2`: "信号频率飙升后，电子因趋肤效应被挤向铜线表皮，电阻与串扰暴增，机柜背面塞满粗重散热铜缆依然难以为继。" |
| **S03** | `00:21.0–00:31.0` (`10.0s`) | `info_19` Node network topology | `camcurve_19_micro_breathing_interview_lock` · Visualizing all-to-all cluster traffic | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:21.6–00:30.2`: "过去工程师把可插拔光模块挂在机箱面板上，可从计算芯片走到面板这十几厘米电路板，本身就要吞掉可观功耗。" |
| **S04** | `00:31.0–00:42.0` (`11.0s`) | `era_08` Gothic stained-glass nave | `camcurve_23_smooth_kenburns_diag_tl_br` · Light refraction heritage; wipe `alpha_trans_16` | `tension_build` | `[VO_SLOT_04]` `00:31.6–00:41.2`: "于是硅光子学提出颠覆方案：既然光子几乎没有电阻热损耗，为何不直接在硅片封装边缘就把电变成光？" |
| **S05** | `00:42.0–00:53.0` (`11.0s`) | `insert_22` Optical prism rainbow | `camcurve_09_macro_focus_drift_float` · Post-wipe `alpha_trans_16` cyber hex + WDM wavelengths | `tension_build` + `foley_72` @ `43.2s` | `[VO_SLOT_05]` `00:42.6–00:52.2`: "借助微环谐振器与波分复用，不同波长的多束红外激光可以在同一根细如发丝的玻璃波导里并肩疾驰，互不干扰。" |
| **S06** | `00:53.0–01:04.0` (`11.0s`) | `broll_89` Blue-gold future hub | `camcurve_07_cinematic_slow_push_in` · Explaining co-packaged optics (CPO) substrate layout | `tension_build` | `[VO_SLOT_06]` `00:53.6–01:03.2`: "这就是共封装光学：光引擎紧贴交换芯片与算力裸片，把高损耗电走线从几十厘米缩短到寥寥几毫米。" |
| **S07** | `01:04.0–01:15.0` (`11.0s`) | `mbg_52` Frosted prism shimmer | `camcurve_01_docu_handheld_breathe` · `lut_07` neon photonics + external laser thermal isolation | `tension_build` + `riser_19` @ `71.0s` | `[VO_SLOT_07]` `01:04.6–01:14.2`: "为了让怕热的激光器避开滚烫芯片，系统甚至把连续光源留在面板外，只把纯净稳频光束送进硅光调制器编码。" |
| **S08** | `01:15.0–01:26.0` (`11.0s`) | `broll_63` Dark cyan holo radar | `camcurve_14_crash_zoom_punch_in` · Wipe out `alpha_trans_30` emerald silk wave | `climax_drop` (`full Fm pulse`) | `[VO_SLOT_08]` `01:15.6–01:25.2` (Peak): "结果是颠覆性的：每比特传输能耗可压低一半以上，跨机柜百米通信的带宽密度却跃升数倍。" |
| **S09** | `01:26.0–01:36.0` (`10.0s`) | `info_50` Exponential J-curve | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_30` + `box_alpha_02` (`PICOJOULES / BIT`) | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:26.6–01:35.2`: "当每比特能耗跌进几个皮焦量级，万卡乃至十万卡集群就能以近乎零拥塞的姿态共享全局梯度。" |
| **S10** | `01:36.0–01:46.0` (`10.0s`) | `vset_09` LED matrix studio wall | `camcurve_09_macro_focus_drift_float` · Discussing fiber coupling alignment & yield hurdles | `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:36.6–01:45.2`: "当然工程难关仍在眼前：亚微米光纤耦合对准、可维修模块替换与高良率测试，都是量产前必须翻越的大山。" |
| **S11** | `01:46.0–01:56.0` (`10.0s`) | `broll_142` Lab white to cyber | `camcurve_07_cinematic_slow_push_in` · Optical circuit switches reshaping cluster topology | `dialogue_voice_pocket` | `[VO_SLOT_11]` `01:46.6–01:55.2`: "更远一步，全光交换机还能用微镜阵列直接重构光路，连光电转换本身都省去一半。" |
| **S12** | `01:56.0–02:07.0` (`11.0s`) | `broll_88` Orbital blue planet | `camcurve_08_cinematic_slow_pull_out` · `preset_28` closing photonics thesis | `outro_resolve` (`drums muted`) | `[VO_SLOT_12]` `01:56.6–02:06.2`: "二十世纪属于电子在硅中奔跑，而下一个十年，属于光子把整座城市级算力织成一张无缝大脑。" |
| **S13** | `02:07.0–02:16.0` (`9.0s`) | `bumper_21` Cyber dual endcard | Mid-video endcard · `NEXT · NEURAL QUANTIZATION` | `outro_resolve` + `mnemonic_02` @ `130.5s` | `[VO_SLOT_13]` `02:07.8–02:14.8`: "下期进入算法侧：四比特推理量化如何在精度与吞吐间走钢丝？" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_18_ai_compute_semiconductor_explainer.json` (`episode_id: "script_71"`).

```json
{"schema_version":"1.0","recipe_id":"cat43_script_71","title_zh":"硅光互连架构如何打破铜缆瓶颈","title_en":"Photonic Interconnect Architecture","genre":"ai_compute_semiconductor_explainer","canvas":{"width":1920,"height":1080,"fps":30,"aspect_ratio":"16:9"},"video_master":{"crf":18,"preset":"medium","fade_in":0.35,"fade_out":0.8},"global_lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube","intensity":0.7,"stage":"pre_overlays"},
"shots":[
{"id":"S01","path":"09_motion_backgrounds_动态循环背景视频/mbg_03_赛博朋克霓虹网格隧道_CyberGridTunnel_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S02","path":"08_broll_videos_动态自然空镜视频/broll_107_数据中枢故障扫描电弧_16x9_6s.mp4","duration":11.0,"loop":true},
{"id":"S03","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_19_星空节点拓扑网络图_NodeNetworkGraph_16x9_5s.mp4","duration":10.0,"loop":true},
{"id":"S04","path":"38_era_period_drama_sets_年代剧与民国古风实景空镜/era_08_candlelit_gothic_cathedral_nave_16x9.png","duration":11.0,"ken_burns":"zoom_in","zoom_amount":0.08,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_16_赛博霓虹碳纤维六角蜂巢_CyberCarbonHexWipe_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S05","path":"27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png","duration":11.0,"ken_burns":"zoom_in","zoom_amount":0.1},
{"id":"S06","path":"08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4","duration":11.0,"loop":true},
{"id":"S07","path":"09_motion_backgrounds_动态循环背景视频/mbg_52_虹彩磨砂玻璃棱镜焦散循环_FrostedPrismShimmer_16x9_6s.mp4","duration":11.0,"loop":true,"lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_07_赛博夜景霓虹增强_CyberNeonNight.cube","intensity":0.62,"stage":"pre_overlays"}},
{"id":"S08","path":"08_broll_videos_动态自然空镜视频/broll_63_暗青科技磨砂全息雷达_16x9_6s.mp4","duration":11.0,"loop":true,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_30_翡翠金丝绸流波扫屏_EmeraldGoldSilkWave_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S09","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_50_复利指数J曲线突破图_ExponentialJCurve_16x9_4s.mp4","duration":10.0,"loop":true},
{"id":"S10","path":"19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_09_暗夜蓝紫LED矩阵演播墙_LEDMatrixBlueViolet_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S11","path":"08_broll_videos_动态自然空镜视频/broll_142_同机位延时纯白未来实验室转赛博警戒_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S12","path":"08_broll_videos_动态自然空镜视频/broll_88_太空空间站舷窗蔚蓝地球_16x9_6s.mp4","duration":11.0,"loop":true},
{"id":"S13","path":"30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_21_横屏赛博霓虹双推荐窗片尾_DualEndcardCyber_16x9_4s.mp4","duration":9.0,"loop":true}
],"overlays":[
{"path":"35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_06_赛博霓虹矩阵光速隧道_CyberMatrixTunnel_16x9_3s.mp4","mode":"auto","start":0.0,"duration":2.6,"opacity":0.48},
{"path":"42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_04_赛博青霓虹切角HUD条_CyberNeonHudStrip_16x9.webm","mode":"auto","start":1.0,"duration":7.5,"opacity":0.9},
{"path":"46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_10_赛博全息信息面板展开_CyberHologramUnfold_16x9.webm","mode":"auto","start":11.0,"duration":8.0,"opacity":0.9},
{"path":"46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_02_毛玻璃金句弹入卡片_GlassmorphicQuotePop_16x9.webm","mode":"auto","start":87.0,"duration":7.5,"opacity":0.9}
],"audio":{
"bgm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_03_cyberpunk_neon_drive_120bpm_Fm_harmony_pad.wav","loop":true,"gain_db":-18.5,"fade_in":0.4,"fade_out":1.2},
"rhythm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_03_cyberpunk_neon_drive_120bpm_Fm_drums.wav","loop":true,"gain_db":-17.0,"fade_in":0.4,"fade_out":1.0},
"ambience":{"path":"36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav","loop":true,"gain_db":-26.0,"fade_in":0.5,"fade_out":1.0},
"sfx":[
{"path":"41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_71_全息界面玻璃开机铃音_HolographicUIGlassPowerUp.wav","at":0.5,"align_peak":true,"gain_db":-11.5},
{"path":"33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_19_科幻跃迁充能截断_SciFiWarpChargeCutoff_120bpm_4s.wav","at":71.0,"align_peak":true,"gain_db":-10.5},
{"path":"45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_02_量子晶体三音清鸣_QuantumCrystallineTriNotePing.wav","at":130.5,"align_peak":true,"gain_db":-8.0}
],"master":{"target_lufs":-14.0,"true_peak_db":-1.5,"lra":11.0}
},"subtitles":{"path":"12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_28_科技极客终端等宽_16x9.ass","box_bg":false}}
```
