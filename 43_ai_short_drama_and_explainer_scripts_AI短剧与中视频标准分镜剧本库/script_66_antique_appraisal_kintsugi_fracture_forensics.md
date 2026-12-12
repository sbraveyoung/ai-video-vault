# Script 66 — Kintsugi Fracture Forensics / 金缮裂纹的断代鉴真

> **Genre**: Antique Appraisal & Treasure Provenance (`9:16` · `55.0s` · `10` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_06_xiaohongshu_9x16.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_10_heritage_food_micro_doc_warm.md`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — kintsugi celadon vases, traditional kiln courtyards, velvet appraisal trays, `[VO_SLOT]` cues.

## 1. Premise & Arc / 梗概与结构

- **ZH**：一件遍布鎏金修补脉络的青瓷长颈瓶现身私人鉴藏会，藏家深信金缮必为传世老修。在强光偏振微距下，胎体冰裂纹与金漆边缘的生漆收缩褶皱逐寸对比，最终给出罕见的“半真半补”断代结论：瓶颈与腹身确为六百年龙泉柴窑老胎，肩部一片残瓷却是三十年前后配的仿胎。
- **EN**: A celadon vase laced with shimmering gold-lacquer kintsugi enters a private gallery appraisal as an heirloom repair. Through micro-focus inspection, kiln courtyard heritage, and museum rotunda light, ten vertical shots split the verdict: the body is six-century wood-kiln porcelain, while one shoulder shard is a modern graft.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_29_六八拍高奢棱镜时尚秀_Compound68LuxuryPrism_45s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_04_古风宫廷权谋成套配乐包_AncientPalaceKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_02_古风仙侠温润胶片_GuofengWarmJade.cube` (`0.72`); Lab Check S06–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_119_新古典美术馆石雕灰调_NeoclassicalMuseumStone.cube` (`0.68`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` (`overlay_blend`, `0.15`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_20_古风金墨卷轴_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM` / `C`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav` (`-25 dB`), `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav`, IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav` (`6%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_22_青瓷编钟与竹风和鸣_CeladonChimeBellBambooWindResolve.wav` @ `50.8s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`10` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`35_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.5` (`5.5s`) | `broll_230` Kintsugi celadon macro | `camcurve_09_macro_focus_drift_float` · `hook_13` + `l3rd_alpha_07` (`KINTSUGI · CELADON VASE`) | `intro_hook` + `foley_22` porcelain tap @ `0.6s` | `[VO_SLOT_01]` `00:00.7–00:04.9` (Poised curator): "行里人常说，带金缮的瓷器多半是老物件——但真正高手，第一眼先看金线下的裂口。" |
| **S02** | `00:05.5–00:11.0` (`5.5s`) | `broll_152` Emerald velvet appraisal tray | `camcurve_07_cinematic_slow_push_in` · Sweeping gallery spotlight across emerald velvet | `dialogue_voice_pocket` + `foley_37` silk cloth @ `6.2s` | `[VO_SLOT_02]` `00:06.0–00:10.5`: "把这件青瓷长颈瓶放上祖母绿绒盘，三道主裂纹蜿蜒如闪电，金粉光泽温润极了。" |
| **S03** | `00:11.0–00:16.5` (`5.5s`) | `insert_21` Kintsugi porcelain vase | `camcurve_02_suspense_dolly_zoom_vertigo` · `camfx_alpha_07` focus peaking; wipe `alpha_trans_09` | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:11.5–00:16.0`: "可斜侧打光后，肩部那块三角形残片却露出破绽：它的釉面开片居然停在了金线外侧。" |
| **S04** | `00:16.5–00:22.0` (`5.5s`) | `38_/era_18` Traditional porcelain kiln | `camcurve_23_smooth_kenburns_diag_tl_br` · Post-wipe `alpha_trans_09` liquid gold ribbon | `tension_build` + `foley_34` kiln embers @ `17.6s` | `[VO_SLOT_04]` `00:17.2–00:21.5`: "传统龙泉柴窑整器冷却收缩，自然冰裂纹必然横贯全器，绝不会在同一条胎壁上突然中断。" |
| **S05** | `00:22.0–00:27.5` (`5.5s`) | `broll_189` Rain-window celadon teacup | `camcurve_09_macro_focus_drift_float` · Comparing natural celadon glaze depth under window light | `tension_build` + `foley_21` tea pour @ `23.2s` | `[VO_SLOT_05]` `00:22.6–00:27.0`: "再看釉底气泡分布：瓶身主体气泡大小错落如晨露，肩部补片却细密均匀，是现代电窑特征。" |
| **S06** | `00:27.5–00:33.5` (`6.0s`) | `set_21` Museum marble rotunda | `camcurve_07_cinematic_slow_push_in` · `lut_119` + `box_alpha_19` (`BODY: 13TH C · SHARD: 1990S`) | `tension_build` + `riser_05` harp lift @ `31.0s` | `[VO_SLOT_06]` `00:28.1–00:32.9`: "进一步检验金漆截面：主缝用的是天然大漆调纯金粉，肩部却掺了现代环氧快干胶。" |
| **S07** | `00:33.5–00:39.5` (`6.0s`) | `broll_228` Classical museum dome | `camcurve_12_drone_orbital_glide` · Architectural verdict framing authenticity vs restoration | `climax_drop` (`full lush strings`) | `[VO_SLOT_07]` `00:34.1–00:38.9` (Insightful twist): "这说明它既不是彻底赝品，也不是完美全器——而是一次用古瓷残身‘借尸配肩’的商业复原。" |
| **S08** | `00:39.5–00:45.0` (`5.5s`) | `broll_230` Kintsugi fracture close-up | `camcurve_01_docu_handheld_breathe` · `l3rd_alpha_15` (`PROVENANCE · RESTORED HEIRLOOM`) | `dialogue_voice_pocket` | `[VO_SLOT_08]` `00:40.1–00:44.5`: "只要档案如实标注补片比例，老窑青瓷本身依然极具研究价值，藏家也避免了数倍溢价。" |
| **S09** | `00:45.0–00:50.5` (`5.5s`) | `broll_170` Zen bamboo tea room | `camcurve_08_cinematic_slow_pull_out` · `preset_20` final antique ethics line | `outro_resolve` (`drums muted`) | `[VO_SLOT_09]` `00:45.6–00:49.9`: "金缮原本是为了诚实面对残缺，绝不该沦为掩盖后补破绽的障眼法。" |
| **S10** | `00:50.5–00:55.0` (`4.5s`) | `bumper_05` Ink seal chapter card | Vermilion seal slate · `NEXT APPRAISAL · BRONZE OIL LAMP` | `outro_resolve` + `mnemonic_22` @ `50.8s` | `[VO_SLOT_10]` `00:51.2–00:54.2`: "下一期，一盏毫无年款却重压千年的无名青铜油灯。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_17_antique_appraisal_provenance.json` (`episode_id: "script_66"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_66",
  "title_zh": "金缮裂纹的断代鉴真",
  "title_en": "Kintsugi Fracture Forensics",
  "genre": "antique_appraisal_provenance",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.35, "fade_out": 0.8},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_02_古风仙侠温润胶片_GuofengWarmJade.cube", "intensity": 0.72, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_230_金缮修复青瓷古瓶微距特写_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S02", "path": "08_broll_videos_动态自然空镜视频/broll_152_竖屏高定祖母绿绒面珠宝俯拍扫光_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S03", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_21_kintsugi_gold_porcelain_vase_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.12, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_09_液态拉丝鎏金缎带_LiquidGoldRibbonSweep_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_18_traditional_porcelain_kiln_courtyard_16x9.png", "duration": 5.5, "ken_burns": "pan_right", "zoom_amount": 0.08},
    {"id": "S05", "path": "08_broll_videos_动态自然空镜视频/broll_189_雨窗青瓷热茶袅袅特写_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S06", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_21_museum_marble_rotunda_16x9.png", "duration": 6.0, "ken_burns": "zoom_in", "zoom_amount": 0.09, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_119_新古典美术馆石雕灰调_NeoclassicalMuseumStone.cube", "intensity": 0.68, "stage": "pre_overlays"}},
    {"id": "S07", "path": "08_broll_videos_动态自然空镜视频/broll_228_古典大理石博物馆穹顶大厅空镜_16x9_6s.mp4", "duration": 6.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_119_新古典美术馆石雕灰调_NeoclassicalMuseumStone.cube", "intensity": 0.68, "stage": "pre_overlays"}},
    {"id": "S08", "path": "08_broll_videos_动态自然空镜视频/broll_230_金缮修复青瓷古瓶微距特写_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_170_禅意竹林中式茶室空镜_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S10", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_05_古风朱印水墨转章卡_InkSealChapterWipe_9x16_4.5s.mp4", "duration": 4.5, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_13_黑曜石聚光灯高奢升台_ObsidianSpotlightPodium_9x16_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.4, "opacity": 0.45},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm", "mode": "auto", "start": 0.8, "duration": 3.8, "opacity": 0.9},
    {"path": "32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_alpha_07_微距对焦峰值四角取景框_MacroFocusPeakingBrackets_9x16.webm", "mode": "auto", "start": 11.4, "duration": 4.6, "opacity": 0.85},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_19_古风水墨卷轴字幕展开_AncientInkScrollUnfurl_9x16.webm", "mode": "auto", "start": 28.0, "duration": 4.8, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_harmony_pad.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_drums.wav", "loop": true, "gain_db": -17.5, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav", "loop": true, "gain_db": -25.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_22_青花瓷茶杯轻落杯碟_PorcelainTeacupOnSaucer.wav", "at": 0.6, "align_peak": true, "gain_db": -11.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_21_热茶注入青瓷杯_HotTeaPourCeladonCup.wav", "at": 23.2, "align_peak": true, "gain_db": -12.0},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav", "at": 31.0, "align_peak": true, "gain_db": -11.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_22_青瓷编钟与竹风和鸣_CeladonChimeBellBambooWindResolve.wav", "at": 50.8, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_20_古风金墨卷轴_9x16.ass", "box_bg": false}
}
```
