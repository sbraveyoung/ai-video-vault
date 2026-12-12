# Script 89 — Deep-Ocean Bioluminescence Optics / 深海生物荧光与海洋光学密码

> **Genre**: Climate, Oceanography & Earth-Science Explainer (`16:9` · `116.0s` · `11` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_07_bilibili_16x9_1080p60.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_28_natural_science_optical_phenomena_doc.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_24_三棱镜彩虹光线色散_PrismRainbowDispersion_16x9.svg` + `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_22_旋转双螺旋分子几何波_DoubleHelixMolecularWave_16x9.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — underwater sunlit caustics, abyssal bioluminescent fluids, optical prisms, chemistry labs, `[VO_SLOT]` cues.

## 1. Premise & Arc / 科普纪录大纲与结构

- **ZH**：潜入海面两百米以下，太阳的红光与橙光早已全部被水分子吞噬，唯有四百七十纳米左右的蓝绿波段能穿透深渊。十一个宽银幕海洋光学镜头层层下潜，从表层焦散波光、三棱镜色散实验、水下遗迹暗带到化学发光酶催化机制，拆解深海生态为何集体选择“冷蓝微光”作为通信、伪装与求生语言。
- **EN**: Two hundred meters beneath the waves, seawater absorbs every red and amber photon, leaving only a narrow blue-green window near 470 nm. Eleven widescreen ocean-optics shots descend from sunlit caustics through prism dispersion, sunken stone twilight zones, and luciferin chemistry to explain why abyssal ecosystems speak almost exclusively in cold blue light.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_36_微信中视频九十秒三幕深度科普_WeChatMidVideo3ActExplainer_90s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_13_星际宇宙科幻成套配乐包_CosmicSciFiKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_43_水下蓝绿通透校正_UnderwaterAquaClarity.cube` (`0.72`); Abyssal S06–S09 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_93_深海幽蓝潜渊冷峻影调_DeepOceanAbyss.cube` (`0.76`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4` (`0.14`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json` (`104 BPM` / `F`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_32_luxury_stone_spa_pool_30s.wav` (`-25 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_14_stone_spa_cavern_3.40s.wav` (`10%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_34_科学频道晶透泛音音阶_ScienceChannelCrystallineHarmonicLadder.wav` @ `109.2s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`11` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`22_`/`35_`/`37_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `broll_64` Deep sea blue-gold rays | `camcurve_07_cinematic_slow_push_in` · `hook_02` Prism burst + `l3rd_alpha_22` (`ABYSSAL OPTICS · 470 nm`) | `intro_hook` + `foley_33` echo water drop @ `0.6s` | `[VO_SLOT_01]` `00:00.8–00:09.2` (Wonder & precision): "地球上超过七成栖息空间常年见不到太阳，但在漆黑的海底两千米深处，却上演着星球最盛大的冷蓝光秀。" |
| **S02** | `00:10.0–00:21.0` (`11.0s`) | `broll_13` Coral reef sunbeam refraction | `camcurve_12_drone_orbital_glide` · Photopic zone scattering; `46_/box_alpha_10` hologram (`0–200m · EUPHOTIC`) | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:10.6–00:20.2`: "要读懂深海荧光，得先看水分子如何过滤阳光：表层十米内，长波红光几乎被彻底吸收，色彩迅速坍缩。" |
| **S03** | `00:21.0–00:32.0` (`11.0s`) | `27_/insert_22` Optical prism rainbow beam | `camcurve_09_macro_focus_drift_float` · Wavelength cutoff demo; wipe `alpha_trans_26` frosted cyan glass louver | `dialogue_voice_pocket` + `foley_71` UI optical tone @ `22.2s` | `[VO_SLOT_03]` `00:21.6–00:31.2`: "三棱镜展开的七色光谱里，只有波长集中在四百七十纳米的蓝绿光子能量适中、衰减最慢，成了深海唯一的光学通道。" |
| **S04** | `00:32.0–00:43.0` (`11.0s`) | `mbg_14` Deep sea blue-green caustics | `camcurve_23_smooth_kenburns_diag_tl_br` · Post-wipe `alpha_trans_26`; `info_70` vertical depth thermometer gauge | `tension_build` | `[VO_SLOT_04]` `00:32.6–00:42.2`: "下潜到两百至一千米暮光带，日光微弱到不足表层万分之一，任何多余的色彩都会失去意义，生物开始自己造光。" |
| **S05** | `00:43.0–00:54.0` (`11.0s`) | `broll_180` Chemistry research lab | `camcurve_19_micro_breathing_interview_lock` · `hud_14` molecular helix telemetry grid over glassware | `tension_build` + `foley_39` lab flask clink @ `44.5s` | `[VO_SLOT_05]` `00:43.6–00:53.2`: "与灯泡靠高温发热不同，荧光素在荧光素酶与氧气催化下直接释放光子，能量转化率超过九成，几乎零产热。" |
| **S06** | `00:54.0–01:05.0` (`11.0s`) | `mbg_46` Sapphire bioluminescent flow | `camcurve_07_cinematic_slow_push_in` · `lut_93` abyssal blue; cold-light plankton waves pulsing | `tension_build` + `foley_40` subtle bubbles @ `55.6s` | `[VO_SLOT_06]` `00:54.6–01:04.2`: "这种冷光精准对齐四百七十纳米穿透窗，既能在浑浊海水中传出数十米远，又恰好契合深海视觉色素的最敏感峰值。" |
| **S07** | `01:05.0–01:16.0` (`11.0s`) | `broll_109` Deep ocean pressure rings | `camcurve_02_suspense_dolly_zoom_vertigo` · `lut_93` + `info_66` 3-chevron flow (`CAMOUFLAGE · LURE · ALARM`) | `climax_drop` (`lush F-major orchestral lift`) | `[VO_SLOT_07]` `01:05.6–01:15.2` (Key revelation): "更令人惊叹的是“反照明隐身术”：许多中层海洋生物把腹部点亮成与上方海面完全相同的亮度，从下方仰视直接消失。" |
| **S08** | `01:16.0–01:27.0` (`11.0s`) | `38_/era_15` Sunken stone ruins | `camcurve_01_docu_handheld_breathe` · `lut_93` dark seabed absorption vs rare red-light bioluminescent niches | `climax_drop` + `riser_05` crystalline lift @ `84.0s` | `[VO_SLOT_08]` `01:16.6–01:26.2`: "只有极少数深渊捕食者演化出罕见的红光发射器——相当于自带夜视仪，照亮猎物却不被对方察觉。" |
| **S09** | `01:27.0–01:38.0` (`11.0s`) | `broll_127` Rising clear ocean bubbles | `camcurve_20_dramatic_reveal_tilt_up` · `lut_93` ascending acoustic & optical telemetry corridor | `dialogue_voice_pocket` + `foley_72` sonar ping @ `88.2s` | `[VO_SLOT_09]` `01:27.6–01:37.2`: "如今海洋光学传感器正模仿这种超高效冷发光机制，用来监测洋流扰动、海温异常与深海微塑料迁移。" |
| **S10** | `01:38.0–01:48.0` (`10.0s`) | `broll_96` Deep ocean blue-gold silk | `camcurve_08_cinematic_slow_pull_out` · `preset_26` closing synthesis of planetary light chemistry | `outro_resolve` (`drums out`) | `[VO_SLOT_10]` `01:38.6–01:47.2`: "当太阳光芒止步于两百米水层，生命用一套分子级光学方程，亲手点亮了地球最深沉的暗夜。" |
| **S11** | `01:48.0–01:56.0` (`8.0s`) | `bumper_19` Dual recommendation endcard | Science slate · `NEXT · ATMOSPHERIC JET-STREAM MECHANICS` | `outro_resolve` + `mnemonic_34` @ `109.2s` | `[VO_SLOT_11]` `01:48.7–01:54.8`: "下一集跃出深海直上万米平流层，看高空急流如何改写全球四季气候。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_23_climate_oceanography_earth_science.json` (`episode_id: "script_89"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_89",
  "title_zh": "深海生物荧光与海洋光学密码",
  "title_en": "Deep-Ocean Bioluminescence Optics",
  "genre": "climate_oceanography_earth_science",
  "canvas": {"width": 1920, "height": 1080, "fps": 30, "aspect_ratio": "16:9"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.4, "fade_out": 0.9},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_43_水下蓝绿通透校正_UnderwaterAquaClarity.cube", "intensity": 0.72, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_64_深海蓝金光线水下焦散_16x9_6s.mp4", "duration": 10.0, "loop": true},
    {"id": "S02", "path": "08_broll_videos_动态自然空镜视频/broll_13_海底珊瑚阳光折射深潜_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S03", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png", "duration": 11.0, "ken_burns": "zoom_in", "zoom_amount": 0.1, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_26_磨砂青蓝玻璃百叶遮幕_FrostedCyanGlassLouver_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "09_motion_backgrounds_动态循环背景视频/mbg_14_深海蓝绿焦散波光_DeepSeaCaustics_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S05", "path": "08_broll_videos_动态自然空镜视频/broll_180_现代科研化学实验室空镜_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S06", "path": "09_motion_backgrounds_动态循环背景视频/mbg_46_深海蓝宝荧光浮游流光循环_SapphireBiolumFlow_16x9_6s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_93_深海幽蓝潜渊冷峻影调_DeepOceanAbyss.cube", "intensity": 0.76, "stage": "pre_overlays"}},
    {"id": "S07", "path": "08_broll_videos_动态自然空镜视频/broll_109_深海珊瑚潜艇高压电环_16x9_6s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_93_深海幽蓝潜渊冷峻影调_DeepOceanAbyss.cube", "intensity": 0.76, "stage": "pre_overlays"}},
    {"id": "S08", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_15_mossy_sunken_stone_temple_ruins_16x9.png", "duration": 11.0, "ken_burns": "pan_right", "zoom_amount": 0.08, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_93_深海幽蓝潜渊冷峻影调_DeepOceanAbyss.cube", "intensity": 0.76, "stage": "pre_overlays"}},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_127_深海水下通透上升气泡奇观_16x9_6s.mp4", "duration": 11.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_93_深海幽蓝潜渊冷峻影调_DeepOceanAbyss.cube", "intensity": 0.76, "stage": "pre_overlays"}},
    {"id": "S10", "path": "08_broll_videos_动态自然空镜视频/broll_96_深海蓝金流体丝绸微粒_16x9_6s.mp4", "duration": 10.0, "loop": true},
    {"id": "S11", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4", "duration": 8.0, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_02_棱镜碎裂传送门爆发_GlassPrismBurst_16x9_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.6, "opacity": 0.45},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_22_科学蓝图网格标注条_BlueprintGridRibbon_16x9.webm", "mode": "auto", "start": 0.8, "duration": 7.0, "opacity": 0.9},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_10_赛博全息信息面板展开_CyberHologramUnfold_16x9.webm", "mode": "auto", "start": 11.2, "duration": 7.5, "opacity": 0.9},
    {"path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_70_竖向温度计里程碑计量槽_AlphaThermoMilestone_16x9_4s.webm", "mode": "auto", "start": 33.5, "duration": 7.5, "opacity": 0.88},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_14_分子双螺旋遥测线框网格_HelixTelemetryGrid_16x9_4s.mp4", "mode": "auto", "start": 44.0, "duration": 8.0, "opacity": 0.48},
    {"path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_66_极简三节点箭头流程图_AlphaProcessChevron3_16x9_4s.webm", "mode": "auto", "start": 66.2, "duration": 8.0, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_harmony_pad.wav", "loop": true, "gain_db": -18.5, "fade_in": 0.45, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_11_cinematic_travel_horizon_104bpm_F_drums.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.45, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_32_luxury_stone_spa_pool_30s.wav", "loop": true, "gain_db": -25.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_33_水滴回响坠入石潭_WaterDropletsEchoStonePool.wav", "at": 0.6, "align_peak": true, "gain_db": -12.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_71_全息界面玻璃开机铃音_HolographicUIGlassPowerUp.wav", "at": 22.2, "align_peak": true, "gain_db": -12.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_39_玻璃烧瓶轻碰脆响_GlassLabFlaskClink.wav", "at": 44.5, "align_peak": true, "gain_db": -12.5},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav", "at": 84.0, "align_peak": true, "gain_db": -11.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_72_雷达声呐单次脉冲滴声_RadarSonarSinglePing.wav", "at": 88.2, "align_peak": true, "gain_db": -11.5},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_34_科学频道晶透泛音音阶_ScienceChannelCrystallineHarmonicLadder.wav", "at": 109.2, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass", "box_bg": false}
}
```
