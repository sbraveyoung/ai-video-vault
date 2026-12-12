# Script 72 — Neural Inference Quantization Tradeoffs / 大模型推理量化的精度与吞吐权衡

> **Genre**: AI, Compute & Semiconductor Mid-Video Explainer (`16:9` · `128.0s` · `12` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_04_wechat_channels_16x9.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_26_ai_workflow_tutorial_narration_ruler.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_26_动态天平平衡振荡_BalanceScaleEquilibrium_16x9.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — brand-agnostic neural quantization math, scatter plots, studio plates, `[VO_SLOT]` cues.

## 1. Premise & Arc / 科普大纲与结构

- **ZH**：把十六位浮点权重压到八位整数甚至四位分组量化，显存立刻砍掉四分之三、吐字速度成倍飙升，模型却几乎“没变傻”——这背后的数学魔法是什么？十二个宽银幕镜头讲透量化分桶、激活离群值保护、混合精度回退与长上下文键值缓存压缩的真实权衡边界。
- **EN**: Shrinking neural weights from FP16 to INT8 or 4-bit group quantization cuts memory footprints up to fourfold while preserving most reasoning quality. Twelve widescreen explainer shots demystify bucket rounding, activation outlier preservation, perplexity cliffs, and KV-cache quantization tradeoffs.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_36_微信中视频九十秒三幕深度科普_WeChatMidVideo3ActExplainer_90s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_100_经典广播级精准平衡还原调_ClassicBroadcastBalanced.cube` (`0.64`); Matrix S06–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` (`0.68`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` (`0.14`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_12_lighthearted_pizzicato_explainer.json` (`110 BPM` / `A`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_31_sunlit_art_loft_studio_30s.wav` (`-27 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`5%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_34_科学频道晶透泛音音阶_ScienceChannelCrystallineHarmonicLadder.wav` @ `122.2s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`12` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe | Score (`40_`) & Foley | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `mbg_48` Neural plexus grid | `camcurve_07_cinematic_slow_push_in` · `hook_26` + `l3rd_alpha_22` (`QUANTIZATION · FP16 TO 4-BIT`) | `intro_hook` + `foley_70` @ `0.5s` | `[VO_SLOT_01]` `00:00.8–00:09.2` (Crisp analytical): "把百亿参数大模型压缩到原本四分之一体积，它为何还能流利写代码、做推理，几乎听不出智力滑坡？" |
| **S02** | `00:10.0–00:21.0` (`11.0s`) | `vset_08` Clean tech white wall | `camcurve_19_micro_breathing_interview_lock` · Explaining floating-point storage bit budgets | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:10.6–00:20.2`: "神经网络训练需要十六位浮点记录微小梯度，可推理阶段参数早已冻结，多数权重分布高度集中在零点附近。" |
| **S03** | `00:21.0–00:32.0` (`11.0s`) | `era_19` Vintage marble bank hall | `camcurve_23_smooth_kenburns_diag_tl_br` · Currency rounding analogy; wipe `alpha_trans_18` | `dialogue_voice_pocket` + `foley_18` @ `22.2s` | `[VO_SLOT_03]` `00:21.6–00:31.2`: "量化就像整理一张小数点后六位的账本：把连续数值映射到十六级离散刻度桶里，只要缩放因子选得准，误差就能互相抵消。" |
| **S04** | `00:32.0–00:43.0` (`11.0s`) | `info_56` Scatter regression cluster | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_18` Bauhaus blocks + `box_alpha_14` | `tension_build` | `[VO_SLOT_04]` `00:32.6–00:42.2`: "但一刀切均匀量化很快撞墙——千分之一不到的极端离群激活值，哪怕被轻微截断，也会让整层注意力瞬间崩坏。" |
| **S05** | `00:43.0–00:54.0` (`11.0s`) | `info_44` Heatmap matrix wave | `camcurve_01_docu_handheld_breathe` · Group-wise scaling (32–128 weights per block) | `tension_build` + `foley_73` @ `44.0s` | `[VO_SLOT_05]` `00:43.6–00:53.2`: "现代四比特算法用分组量化化解难题：每三十二到一百二十八个权重独享一把比例尺，把离群通道单独隔离保护。" |
| **S06** | `00:54.0–01:05.0` (`11.0s`) | `vset_04` Holo science rings | `camcurve_09_macro_focus_drift_float` · `lut_111` + `hud_12` neural synapse signal | `tension_build` | `[VO_SLOT_06]` `00:54.6–01:04.2`: "更精妙的激活感知法还会先跑一小批校准语料，找出对输出最敏感的百分之一权重，优先给它们保留高精度位宽。" |
| **S07** | `01:05.0–01:16.0` (`11.0s`) | `info_14` 5-axis radar polygon | `camcurve_07_cinematic_slow_push_in` · Comparing FP16 vs INT8 vs 4-bit vs 2-bit cliffs | `tension_build` + `riser_05` @ `73.5s` | `[VO_SLOT_07]` `01:05.6–01:15.2`: "实测曲线非常诚实：从十六位压到八位几乎无损，四位是消费端黄金甜点，而一旦强压进二位以下，逻辑幻觉立刻断崖抬头。" |
| **S08** | `01:16.0–01:27.0` (`11.0s`) | `broll_89` Blue-gold data hub | `camcurve_15_elastic_pop_bounce_in` · Wipe out `alpha_trans_26` cyan louver + `box_alpha_16` | `climax_drop` (`crisp playful peak`) | `[VO_SLOT_08]` `01:16.6–01:26.2` (Core insight): "真正决定长文本部署成本的还有第二头巨兽——键值缓存。把上下文缓存同步量化到八位，单卡并发就能再翻一倍。" |
| **S09** | `01:27.0–01:38.0` (`11.0s`) | `info_03` Grouped bar speedup | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_26` showing memory bandwidth relief | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:27.6–01:37.2`: "因为带宽墙的存在，四位权重让每次读取的数据量骤降四倍，原本卡在每秒十词的笔记本，立刻流畅跑到四十词以上。" |
| **S10** | `01:38.0–01:49.0` (`11.0s`) | `plate_03` Dark tech desk cyan | `camcurve_09_macro_focus_drift_float` · Practical engineering checklist (QAT vs PTQ) | `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:38.6–01:48.2`: "选型铁律只有三条：优先保留首尾敏感层高精度、严控长文缓存误差，并在真实代码与数学基准上回归核验。" |
| **S11** | `01:49.0–01:59.0` (`10.0s`) | `broll_43` Cleanroom future grid | `camcurve_08_cinematic_slow_pull_out` · `preset_26` closing insight | `outro_resolve` (`drums muted`) | `[VO_SLOT_11]` `01:49.6–01:58.2`: "量化不是偷工减料，而是信息论教给工程界的优雅妥协——只为真正携带信息的比特买单。" |
| **S12** | `01:59.0–02:08.0` (`9.0s`) | `bumper_19` Dual dark endcard | Dual recommendation slate · `SUBSCRIBE · COMPUTE ARCHITECTURE` | `outro_resolve` + `mnemonic_34` @ `122.2s` | `[VO_SLOT_12]` `01:59.8–02:06.8`: "欢迎关注硬核算力专栏，评论区留言你最想拆解的下一项底层工程技术。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_18_ai_compute_semiconductor_explainer.json` (`episode_id: "script_72"`).

```json
{"schema_version":"1.0","recipe_id":"cat43_script_72","title_zh":"大模型推理量化的精度与吞吐权衡","title_en":"Neural Inference Quantization Tradeoffs","genre":"ai_compute_semiconductor_explainer","canvas":{"width":1920,"height":1080,"fps":30,"aspect_ratio":"16:9"},"video_master":{"crf":18,"preset":"medium","fade_in":0.35,"fade_out":0.8},"global_lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_100_经典广播级精准平衡还原调_ClassicBroadcastBalanced.cube","intensity":0.64,"stage":"pre_overlays"},
"shots":[
{"id":"S01","path":"09_motion_backgrounds_动态循环背景视频/mbg_48_神经脉络青靛网格光网循环_NeuralPlexusGrid_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S02","path":"19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_08_极简科技白棚冷光呼吸墙_CleanTechWhiteWall_16x9_6s.mp4","duration":11.0,"loop":true},
{"id":"S03","path":"38_era_period_drama_sets_年代剧与民国古风实景空镜/era_19_vintage_marble_bank_hall_brass_16x9.png","duration":11.0,"ken_burns":"pan_right","zoom_amount":0.08,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_18_包豪斯三原色极简色块_BauhausTriColorBlocks_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S04","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_56_气泡散点集群回归收敛图_ScatterBubbleRegress_16x9_4s.mp4","duration":11.0,"loop":true},
{"id":"S05","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_44_发光相关性热力矩阵图_HeatmapMatrixWave_16x9_4s.mp4","duration":11.0,"loop":true},
{"id":"S06","path":"19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4","duration":11.0,"loop":true,"lut":{"path":"06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube","intensity":0.68,"stage":"pre_overlays"}},
{"id":"S07","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_14_五维青蓝雷达多边形图_RadarPolygon5Axis_16x9_5s.mp4","duration":11.0,"loop":true},
{"id":"S08","path":"08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4","duration":11.0,"loop":true,"transition_out":{"type":"auto","path":"44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_26_磨砂青蓝玻璃百叶遮幕_FrostedCyanGlassLouver_16x9.webm","micro_xfade":0.0,"use_audio":false}},
{"id":"S09","path":"22_infographic_and_data_videos_数据图表与科普动效视频/info_03_双色对比分组柱状图_GroupedBarChart_16x9_5s.mp4","duration":11.0,"loop":true},
{"id":"S10","path":"19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/plate_03_暗哑极客科技桌垫青光轮廓_DarkTechDeskMatCyan_16x9.png","duration":11.0,"ken_burns":"zoom_in","zoom_amount":0.08},
{"id":"S11","path":"08_broll_videos_动态自然空镜视频/broll_43_纯白未来实验室全息网格_16x9_6s.mp4","duration":10.0,"loop":true},
{"id":"S12","path":"30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4","duration":9.0,"loop":true}
],"overlays":[
{"path":"35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_26_极简包豪斯动态几何裂变_BauhausSplitReveal_16x9_3s.mp4","mode":"auto","start":0.0,"duration":2.6,"opacity":0.45},
{"path":"42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_22_科学蓝图网格标注条_BlueprintGridRibbon_16x9.webm","mode":"auto","start":1.0,"duration":7.5,"opacity":0.9},
{"path":"46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_14_财经核心指标滑入卡片_FinancialMetricSlideCard_16x9.webm","mode":"auto","start":33.0,"duration":7.8,"opacity":0.9},
{"path":"46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_16_三要点极简清单展板_ThreePointChecklistReveal_16x9.webm","mode":"auto","start":77.0,"duration":8.0,"opacity":0.9}
],"audio":{
"bgm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_12_lighthearted_pizzicato_explainer_110bpm_A_harmony_pad.wav","loop":true,"gain_db":-18.5,"fade_in":0.4,"fade_out":1.2},
"rhythm":{"path":"40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_12_lighthearted_pizzicato_explainer_110bpm_A_drums.wav","loop":true,"gain_db":-17.0,"fade_in":0.4,"fade_out":1.0},
"ambience":{"path":"36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_31_sunlit_art_loft_studio_30s.wav","loop":true,"gain_db":-27.0,"fade_in":0.5,"fade_out":1.0},
"sfx":[
{"path":"41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_70_鼠标清脆微动双击_MouseDoubleClickCrisp.wav","at":0.5,"align_peak":true,"gain_db":-12.0},
{"path":"33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav","at":73.5,"align_peak":true,"gain_db":-11.0},
{"path":"45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_34_科学频道晶透泛音音阶_ScienceChannelCrystallineHarmonicLadder.wav","at":122.2,"align_peak":true,"gain_db":-8.0}
],"master":{"target_lufs":-14.0,"true_peak_db":-1.5,"lra":11.0}
},"subtitles":{"path":"12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass","box_bg":false}}
```
