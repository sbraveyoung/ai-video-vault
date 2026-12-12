# Script 69 — Silicon Lithography Optical Limits / 硅片光刻的光学物理极限

> **Genre**: AI, Compute & Semiconductor Mid-Video Explainer (`16:9` · `124.0s` · `12` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_07_bilibili_16x9_1080p60.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_18_hardcore_tech_principle_teardown.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_24_三棱镜彩虹光线色散_PrismRainbowDispersion_16x9.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — brand-agnostic semiconductor optics, cleanroom sets, data charts, `[VO_SLOT]` cues.

## 1. Premise & Arc / 科普大纲与结构

- **ZH**：为什么晶体管越做越小，光刻机却越造越重？十二个宽银幕镜头从瑞利衍射公式出发，拆解深紫外透射镜头碰壁后，人类为何不得不改用十三点五纳米极紫外真空反射镜组、液态锡等离子光源与高数值孔径拼接曝光，把芯片制造背后的光学物理一次讲透。
- **EN**: Why do lithography machines grow room-sized as transistors shrink to atomic scales? Twelve brand-agnostic widescreen explainer shots unpack Rayleigh diffraction limits, why glass absorbs 13.5 nm extreme-ultraviolet light, how multilayer Bragg mirrors replace lenses inside vacuum chambers, and why high-NA optics demand stitched exposures.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_37_横屏九十秒三幕科技硬件评测_TechHardware3ActReview_90s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` (`0.68`); Chamber S06–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_90_钛合金科幻冷钢金属影调_TitaniumSciFiSteel.cube` (`0.70`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` (`0.14`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_28_科技极客终端等宽_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json` (`116 BPM` / `D`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav` (`-26 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`5%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_05_极简硅晶钟琴琶音_MinimalSiliconBellArpeggio.wav` @ `118.2s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`12` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe | Score (`40_`) & Foley | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `broll_43` Cleanroom holo grid | `camcurve_07_cinematic_slow_push_in` · `hook_18` + `l3rd_alpha_22` (`LITHOGRAPHY · OPTICS`) | `intro_hook` + `foley_71` @ `0.6s` | `[VO_SLOT_01]` `00:00.8–00:09.2` (Crisp tech narrator): "要在指甲盖大的硅片上刻出数百亿枚晶体管，限制人类工艺速度的从来不是机械刀头，而是光本身的波动衍射。" |
| **S02** | `00:10.0–00:20.0` (`10.0s`) | `insert_22` Optical prism beam | `camcurve_09_macro_focus_drift_float` · `box_alpha_10` (`R = k1 · λ / NA`) | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:10.6–00:19.2`: "瑞利准则只由三个变量决定最小线宽：工艺系数、光源波长，以及物镜捕获光锥的数值孔径。" |
| **S03** | `00:20.0–00:31.0` (`11.0s`) | `vset_08` Clean tech white wall | `camcurve_19_micro_breathing_interview_lock` · `info_01` rising bar scale | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:20.6–00:30.2`: "过去三十年，深紫外光源波长卡在 193 纳米，工程师靠浸润式水膜折射和多重曝光硬生生把线宽压进个位数纳米。" |
| **S04** | `00:31.0–00:42.0` (`11.0s`) | `era_04` Brass clockmaker bench | `camcurve_23_smooth_kenburns_diag_tl_br` · Precision tolerance scale comparison; wipe `alpha_trans_16` | `tension_build` | `[VO_SLOT_04]` `00:31.6–00:41.2`: "如果把传统精密钟表齿轮比作毫米级艺术，先进芯片光刻要求在百米级高速移动下把套刻误差锁在几个硅原子宽。" |
| **S05** | `00:42.0–00:52.0` (`10.0s`) | `broll_89` Blue-gold data hub | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_16` cyber hex + `hud_18` laser grid | `tension_build` + `foley_73` @ `43.0s` | `[VO_SLOT_05]` `00:42.6–00:51.2`: "为了直接缩短波长，下一代极紫外光刻把波长压缩到 13.5 纳米——能量直逼软 X 射线边缘。" |
| **S06** | `00:52.0–01:03.0` (`11.0s`) | `broll_180` Research optics lab | `camcurve_01_docu_handheld_breathe` · `lut_90` steel contrast + `box_alpha_16` (`VACUUM · BRAGG · TIN`) | `tension_build` | `[VO_SLOT_06]` `00:52.6–01:02.2`: "麻烦随之而来：空气和普通光学玻璃都会把 13.5 纳米光几乎完全吸收，所有透镜一瞬间全部失效。" |
| **S07** | `01:03.0–01:14.0` (`11.0s`) | `mbg_52` Frosted prism shimmer | `camcurve_09_macro_focus_drift_float` · Explaining 40-layer Mo/Si Bragg mirror stacks | `tension_build` + `riser_19` @ `70.0s` | `[VO_SLOT_07]` `01:03.6–01:13.2`: "工程解极其狂野：整台光腔抽成超高真空，用几十层钼硅交替镀膜的布拉格反射镜，像打水漂一样把光折射七成送往晶圆。" |
| **S08** | `01:14.0–01:25.0` (`11.0s`) | `broll_107` Data hub arc scan | `camcurve_14_crash_zoom_punch_in` · Wipe out `alpha_trans_26` cyan louver | `climax_drop` (`full D-major drive`) | `[VO_SLOT_08]` `01:14.6–01:24.2` (Peak): "光源更是微型核爆级脉冲：每秒五万颗微米液态锡滴下落，高能激光双次精准轰击蒸发成等离子体发光。" |
| **S09** | `01:25.0–01:35.0` (`10.0s`) | `info_62` Dual speed gauge alpha | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_26` + high-NA trade-off metrics | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:25.6–01:34.2`: "迈向高数值孔径后，反射镜口径越大、焦深越浅，单次曝光视场被迫减半，大芯片还得靠精准光场拼接完成。" |
| **S10** | `01:35.0–01:45.0` (`10.0s`) | `vset_04` Holo science rings | `camcurve_12_drone_orbital_glide` · `info_66` 3-step chevron process | `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:35.6–01:44.2`: "这也解释了为何先进制程的成本曲线越来越陡——每缩一纳米，都在同时逼近光学、真空与材料的热力学极限。" |
| **S11** | `01:45.0–01:55.0` (`10.0s`) | `broll_147` Tech desk cyan pulse | `camcurve_08_cinematic_slow_pull_out` · `preset_28` closing physics thesis | `outro_resolve` (`drums muted`) | `[VO_SLOT_11]` `01:45.6–01:54.2`: "芯片缩小从不是纸面绘图，而是把一束极紫外光子驯服在原子尺度的工程奇迹。" |
| **S12** | `01:55.0–02:04.0` (`9.0s`) | `bumper_21` Cyber dual endcard | Mid-video dual endcard · `NEXT · UNIFIED MEMORY BANDWIDTH` | `outro_resolve` + `mnemonic_05` @ `118.2s` | `[VO_SLOT_12]` `01:55.8–02:02.6`: "下期我们拆解算力芯片更大的瓶颈：统一内存带宽与内存墙。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_18_ai_compute_semiconductor_explainer.json` (`episode_id: "script_69"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_69",
  "title_zh": "硅片光刻的光学物理极限",
  "title_en": "Silicon Lithography Optical Limits",
  "genre": "ai_compute_semiconductor_explainer",
  "canvas": {"width": 1920, "height": 1080, "fps": 30, "aspect_ratio": "16:9"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.35, "fade_out": 0.8},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube", "intensity": 0.68, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_43_纯白未来实验室全息网格_16x9_6s.mp4", "duration": 10.0, "loop": true},
    {"id": "S02", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png", "duration": 10.0, "ken_burns": "zoom_in", "zoom_amount": 0.1},
    {"id": "S03", "path": "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_08_极简科技白棚冷光呼吸墙_CleanTechWhiteWall_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S04", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_04_antique_brass_clockmaker_workshop_16x9.png", "duration": 11.0, "ken_burns": "pan_right", "zoom_amount": 0.08, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_16_赛博霓虹碳纤维六角蜂巢_CyberCarbonHexWipe_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S05", "path": "08_broll_videos_动态自然空镜视频/broll_89_全息蓝金未来数据中枢_16x9_6s.mp4", "duration": 10.0, "loop": true},
    {"id": "S06", "path": "08_broll_videos_动态自然空镜视频/broll_180_现代科研化学实验室空镜_16x9_6s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_90_钛合金科幻冷钢金属影调_TitaniumSciFiSteel.cube", "intensity": 0.7, "stage": "pre_overlays"}},
    {"id": "S07", "path": "09_motion_backgrounds_动态循环背景视频/mbg_52_虹彩磨砂玻璃棱镜焦散循环_FrostedPrismShimmer_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S08", "path": "08_broll_videos_动态自然空镜视频/broll_107_数据中枢故障扫描电弧_16x9_6s.mp4", "duration": 11.0, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_26_磨砂青蓝玻璃百叶遮幕_FrostedCyanGlassLouver_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S09", "path": "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_09_暗夜蓝紫LED矩阵演播墙_LEDMatrixBlueViolet_16x9_6s.mp4", "duration": 10.0, "loop": true},
    {"id": "S10", "path": "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4", "duration": 10.0, "loop": true},
    {"id": "S11", "path": "08_broll_videos_动态自然空镜视频/broll_147_俯拍暗哑科技桌垫青光脉冲扫掠_16x9_6s.mp4", "duration": 10.0, "loop": true},
    {"id": "S12", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_21_横屏赛博霓虹双推荐窗片尾_DualEndcardCyber_16x9_4s.mp4", "duration": 9.0, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_18_全息立方体矩阵聚能脉冲_HoloCubePulse_16x9_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.8, "opacity": 0.5},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_22_科学蓝图网格标注条_BlueprintGridRibbon_16x9.webm", "mode": "auto", "start": 1.2, "duration": 7.5, "opacity": 0.9},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_10_赛博全息信息面板展开_CyberHologramUnfold_16x9.webm", "mode": "auto", "start": 11.0, "duration": 7.5, "opacity": 0.9},
    {"path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_62_双仪表盘速度表刻度盘_AlphaDualSpeedGauge_16x9_4s.webm", "mode": "auto", "start": 86.0, "duration": 7.5, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_harmony_pad.wav", "loop": true, "gain_db": -18.5, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_10_tech_keynote_innovation_116bpm_D_drums.wav", "loop": true, "gain_db": -17.0, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav", "loop": true, "gain_db": -26.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_71_全息界面玻璃开机铃音_HolographicUIGlassPowerUp.wav", "at": 0.6, "align_peak": true, "gain_db": -11.5},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_19_科幻跃迁充能截断_SciFiWarpChargeCutoff_120bpm_4s.wav", "at": 70.0, "align_peak": true, "gain_db": -10.5},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_05_极简硅晶钟琴琶音_MinimalSiliconBellArpeggio.wav", "at": 118.2, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_28_科技极客终端等宽_16x9.ass", "box_bg": false}
}
```
