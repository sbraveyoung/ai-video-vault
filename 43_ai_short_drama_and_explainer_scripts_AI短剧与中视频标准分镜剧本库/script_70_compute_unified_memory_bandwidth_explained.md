# Script 70 — Unified Memory Bandwidth Explained / 统一内存带宽与算力墙拆解

> **Genre**: AI, Compute & Semiconductor Mid-Video Explainer (`16:9` · `118.0s` · `12` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_04_wechat_channels_16x9.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_26_ai_workflow_tutorial_narration_ruler.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_02_电路板数据包流_CircuitDataPacketFlow_16x9.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — brand-agnostic compute architecture, data flow visuals, `[VO_SLOT]` cues.

## 1. Premise & Arc / 科普大纲与结构

- **ZH**：为什么算力芯片的浮点峰值翻了百倍，大模型逐字生成时核心却经常在空转？十二个宽银幕分镜拆解“内存墙”的底层账本：对比传统分立显存来回拷贝与宽位宽统一内存架构，用屋顶线模型讲清为何带宽每提升一倍，推理吞吐就立刻解放一档。
- **EN**: Why do matrix units sit idle while generating language tokens even as peak FLOPS soar? Twelve brand-agnostic widescreen explainer shots unpack the memory wall—comparing discrete host-to-device copies against wide-bus unified memory pools and stacked HBM channels through visual roofline tradeoffs.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_36_微信中视频九十秒三幕深度科普_WeChatMidVideo3ActExplainer_90s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_100_经典广播级精准平衡还原调_ClassicBroadcastBalanced.cube` (`0.64`); Hardware S06–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_90_钛合金科幻冷钢金属影调_TitaniumSciFiSteel.cube` (`0.68`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` (`0.14`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json` (`116 BPM` / `D`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav` (`-27 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`5%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_06_精密数字点击转暖垫_PrecisionDigitalClickToPadResolve.wav` @ `112.5s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`12` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe | Score (`40_`) & Foley | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.5` (`9.5s`) | `broll_89` Blue-gold compute hub | `camcurve_07_cinematic_slow_push_in` · `hook_26` + `l3rd_alpha_18` (`MEMORY WALL · BANDWIDTH`) | `intro_hook` + `foley_70` @ `0.5s` | `[VO_SLOT_01]` `00:00.7–00:08.8` (Clear explainer): "很多人买算力只看每秒万亿次浮点，却不知道推理大模型时，真正决定速度的其实是内存带宽。" |
| **S02** | `00:09.5–00:19.0` (`9.5s`) | `info_34` Sankey data flow chart | `camcurve_19_micro_breathing_interview_lock` · Visualizing bytes moved vs math executed | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:10.1–00:18.4`: "每生成一个新词元，计算单元都必须把几十亿甚至数百亿参数完整搬进缓存读一遍，算力强十倍也只能干等搬运。" |
| **S03** | `00:19.0–00:29.0` (`10.0s`) | `era_11` 1970s discrete radio booth | `camcurve_23_smooth_kenburns_diag_tl_br` · Historical discrete-bus analogy; wipe `alpha_trans_28` | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:19.6–00:28.3`: "传统分立架构就像两座隔河办公楼：系统内存与加速卡显存各自独立，海量张量全挤在窄窄的总线桥上来回拷贝。" |
| **S04** | `00:29.0–00:39.0` (`10.0s`) | `info_23` Dual bar VS comparison | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_28` iris + `box_alpha_14` (`COPY OVERHEAD`) | `tension_build` + `foley_69` @ `30.0s` | `[VO_SLOT_04]` `00:29.6–00:38.2`: "这不仅浪费双倍容量，更把延迟和功耗耗死在数据迁徙上——搬运一次浮点数的能耗，往往高于做乘法本身百倍。" |
| **S05** | `00:39.0–00:49.0` (`10.0s`) | `vset_04` Holo science rings | `camcurve_01_docu_handheld_breathe` · Explaining zero-copy shared address space | `tension_build` | `[VO_SLOT_05]` `00:39.6–00:48.2`: "统一内存的破局思路极其直接：把中央处理器、图形阵列与神经引擎焊进同一块封装，共享同一个物理地址池。" |
| **S06** | `00:49.0–00:59.0` (`10.0s`) | `broll_147` Dark tech mat cyan scan | `camcurve_09_macro_focus_drift_float` · `lut_90` + `info_64` ascending bandwidth arc | `tension_build` + `foley_73` @ `50.2s` | `[VO_SLOT_06]` `00:49.6–00:58.2`: "指针直接交接、零数据拷贝，同时把位宽从 128 位拉宽到 512 位乃至更宽，把单车道彻底拓成十六车道高速。" |
| **S07** | `00:59.0–01:09.0` (`10.0s`) | `info_44` Heatmap matrix wave | `camcurve_07_cinematic_slow_push_in` · Arithmetic intensity & roofline cliff explained | `tension_build` + `riser_05` @ `66.8s` | `[VO_SLOT_07]` `00:59.6–01:08.2`: "在屋顶线模型里，预填充阶段一次喂进成百上千词元，受算力上限制约；而逐字解码阶段则彻底受内存带宽封顶。" |
| **S08** | `01:09.0–01:19.0` (`10.0s`) | `mbg_48` Neural plexus cyan grid | `camcurve_15_elastic_pop_bounce_in` · Wipe out `alpha_trans_36` obsidian bars + `box_alpha_16` | `climax_drop` (`full innovation groove`) | `[VO_SLOT_08]` `01:09.6–01:18.2` (Core insight): "记住一个估算公式：内存带宽除以量化后模型体积，就是你本地设备每秒输出词元的物理理论天花板。" |
| **S09** | `01:19.0–01:29.0` (`10.0s`) | `info_03` Grouped bar comparison | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_36` comparing HBM vs LPDDR pools | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:19.6–01:28.2`: "云端训练卡靠垂直堆叠高带宽内存换取极致吞吐，桌面端统一内存则靠超大共享池让你单机塞下整套百亿模型。" |
| **S10** | `01:29.0–01:39.0` (`10.0s`) | `vset_08` Clean tech white wall | `camcurve_01_docu_handheld_breathe` · Balancing SRAM cache, unified DRAM, and batch size | `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:29.6–01:38.2`: "未来的架构竞争早已不是单纯堆叠核心数，而是把片上缓存、宽总线与封装互联织成最短的数据通路。" |
| **S11** | `01:39.0–01:49.0` (`10.0s`) | `broll_43` Future cleanroom grid | `camcurve_08_cinematic_slow_pull_out` · `preset_26` bilingual summary statement | `outro_resolve` (`drums muted`) | `[VO_SLOT_11]` `01:39.6–01:48.2`: "算力是发动机，带宽才是供油管——读懂内存墙，才算真正看懂现代 AI 硬件的胜负手。" |
| **S12** | `01:49.0–01:58.0` (`9.0s`) | `bumper_19` Dual dark endcard | Dual recommendation slate · `NEXT · PHOTONIC INTERCONNECTS` | `outro_resolve` + `mnemonic_06` @ `112.5s` | `[VO_SLOT_12]` `01:49.8–01:56.8`: "下一期，当芯片内部已快到极限，硅光互连如何打破机柜铜缆瓶颈？" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_18_ai_compute_semiconductor_explainer.json` (`episode_id: "script_70"`).

```json
{"schema_version":"1.0","recipe_id":"cat43_script_70","title_zh":"统一内存带宽与算力墙拆解","title_en":"Unified Memory Bandwidth Explained","genre":"ai_compute_semiconductor_explainer","canvas":{"width":1920,"height":1080,"fps":30,"aspect_ratio":"16:9"},"video_master":{"crf":18,"preset":"medium","fade_in":0.35,"fade_out":0.8},"global_lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_100_经典广播级精准平衡还原调_ClassicBroadcastBalanced.cube","intensity":0.64,"stage":"pre_overlays"},
"shots":[
{"id":"S01","path":"08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4","duration":9.5,"loop":true},
{"id":"S02","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_34_多流向桑基现金流图_SankeyCashFlow_16x9_4s.mp4","duration":9.5,"loop":true},
{"id":"S03","path":"38_era_period_drama_sets_年代剧与民国古风实景空镜/era_11_1970s_analog_radio_broadcast_booth_16x9.png","duration":10.0,"ken_burns":"pan_right","zoom_amount":0.08,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_28_战术哑光板岩镜头光圈叶片_TacticalIrisAperture_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S04","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_23_红蓝VS双条实力对比槽_DualBarVS_16x9_4s.mp4","duration":10.0,"loop":true},
{"id":"S05","path":"19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S06","path":"08_broll_videos_动态自然空镜视频/broll_147_俯拍暗哑科技桌垫青光脉冲扫掠_16x9_6s.mp4","duration":10.0,"loop":true,"lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_90_钛合金科幻冷钢金属影调_TitaniumSciFiSteel.cube","intensity":0.68,"stage":"pre_overlays"}},
{"id":"S07","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_44_发光相关性热力矩阵图_HeatmapMatrixWave_16x9_4s.mp4","duration":10.0,"loop":true},
{"id":"S08","path":"09_motion_backgrounds_动态循环背景视频/mbg_48_神经脉络青靛网格光网循环_NeuralPlexusGrid_16x9_6s.mp4","duration":10.0,"loop":true,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_36_极速动感黑曜石竖条扫屏_MotionBlurObsidianBars_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S09","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_03_双色对比分组柱状图_GroupedBarChart_16x9_5s.mp4","duration":10.0,"loop":true},
{"id":"S10","path":"19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_08_极简科技白棚冷光呼吸墙_CleanTechWhiteWall_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S11","path":"08_broll_videos_动态自然空镜视频/broll_43_纯白未来实验室全息网格_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S12","path":"30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4","duration":9.0,"loop":true}
],"overlays":[
{"path":"35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_26_极简包豪斯动态几何裂变_BauhausSplitReveal_16x9_3s.mp4","mode":"auto","start":0.0,"duration":2.6,"opacity":0.45},
{"path":"42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_18_科技渐变动态折角标_TechGradientCornerTag_16x9.webm","mode":"auto","start":1.0,"duration":7.2,"opacity":0.9},
{"path":"46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_14_财经核心指标滑入卡片_FinancialMetricSlideCard_16x9.webm","mode":"auto","start":30.0,"duration":7.5,"opacity":0.9},
{"path":"46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_16_三要点极简清单展板_ThreePointChecklistReveal_16x9.webm","mode":"auto","start":70.0,"duration":7.8,"opacity":0.9}
],"audio":{
"bgm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_harmony_pad.wav","loop":true,"gain_db":-18.5,"fade_in":0.4,"fade_out":1.2},
"rhythm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_drums.wav","loop":true,"gain_db":-17.0,"fade_in":0.4,"fade_out":1.0},
"ambience":{"path":"36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav","loop":true,"gain_db":-27.0,"fade_in":0.5,"fade_out":1.0},
"sfx":[
{"path":"41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_70_鼠标清脆微动双击_MouseDoubleClickCrisp.wav","at":0.5,"align_peak":true,"gain_db":-12.0},
{"path":"33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav","at":66.8,"align_peak":true,"gain_db":-11.0},
{"path":"45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_06_精密数字点击转暖垫_PrecisionDigitalClickToPadResolve.wav","at":112.5,"align_peak":true,"gain_db":-8.0}
],"master":{"target_lufs":-14.0,"true_peak_db":-1.5,"lra":11.0}
},"subtitles":{"path":"12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass","box_bg":false}}
```
