# Script 68 — Cinnabar & Mutton-Fat Jade / 朱砂印泥与羊脂白玉玺

> **Genre**: Antique Appraisal & Treasure Provenance (`9:16` · `56.0s` · `11` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_02_palace_intrigue_cold_narration.md`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — imperial jade seals, treasure boxes, vermilion palace halls, `[VO_SLOT]` cues.

## 1. Premise & Arc / 梗概与结构

- **ZH**：两方雕工几乎一模一样的羊脂白玉印玺同时现身特展定级桌，都宣称出自同一宗传世旧藏。借斜射透光观油润絮状结构、对比印文沟槽里渗透百年的矿物朱砂微沁与现代超声波工痕，十一镜用肉眼可辨的物理细节一锤定音，辨出真品传世玉玺。
- **EN**: Two nearly identical mutton-fat jade seals arrive at a curatorial desk claiming the same heirloom lineage. Comparing raking translucency, century-deep cinnabar mineral seepage in chisel grooves, and archival wax-sealed letters, eleven vertical shots separate authentic hand-cut nephrite from an ultrasonic replica.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_26_四十五秒古风权谋反转_PalaceDramaTwist_45s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_04_古风宫廷权谋成套配乐包_AncientPalaceKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_89_翡翠碧玉武侠国风影调_EmeraldJadeWuxia.cube` (`0.72`); Palace S07–S09 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_115_朱红丝绸宫廷夜宴调_CrimsonSilkPalaceNight.cube` (`0.70`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` (`overlay_blend`, `0.16`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json` (`80 BPM` / `Am`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav` (`-25 dB`), `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav`, IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_15_ancient_palace_courtyard_2.90s.wav` (`7%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_25_水墨卷轴醒木与竖琴_InkScrollWarmWoodenClapperHarp.wav` @ `51.8s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`11` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`35_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `broll_192` Jade seal & cinnabar paste | `camcurve_09_macro_focus_drift_float` · `hook_11` + `l3rd_alpha_07` (`DUAL JADE SEALS · VERDICT`) | `intro_hook` + `foley_19` seal stamp @ `0.5s` | `[VO_SLOT_01]` `00:00.6–00:04.5` (Commanding): "两方雕工尺寸分毫不差的羊脂白玉印玺同时上桌，其中一方，却连百年前的朱砂都没沾过。" |
| **S02** | `00:05.0–00:10.0` (`5.0s`) | `broll_187` Glowing jade treasure box | `camcurve_07_cinematic_slow_push_in` · Opening velvet-lined treasure case under warm beam | `dialogue_voice_pocket` + `foley_17` chest creak @ `5.8s` | `[VO_SLOT_02]` `00:05.5–00:09.5`: "初看之下，两方印钮圆润洁白，连锦盒里的丝绒凹槽都严丝合缝。" |
| **S03** | `00:10.0–00:15.5` (`5.5s`) | `insert_31` Jade seal & cinnabar macro | `camcurve_02_suspense_dolly_zoom_vertigo` · `camfx_alpha_07` peaking; wipe `alpha_trans_01` | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:10.5–00:15.0`: "但把印面翻过来用四十倍放大镜斜照，真假两字立刻写在篆文沟底。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `broll_171` Mahogany study library | `camcurve_23_smooth_kenburns_diag_tl_br` · Post-wipe `alpha_trans_01` carved palace doors | `tension_build` + `foley_03` archive book turn @ `16.8s` | `[VO_SLOT_04]` `00:16.2–00:20.5`: "古法坨具碾磨出的篆文转角带着手工提按的细微弧度，而右侧那方边棱锋利得像模具冲压。" |
| **S05** | `00:21.0–00:26.0` (`5.0s`) | `insert_04` Glowing jade box macro | `camcurve_09_macro_focus_drift_float` · `box_alpha_19` (`CINNABAR SEEPAGE TEST`) | `tension_build` | `[VO_SLOT_05]` `00:21.5–00:25.5`: "更致命的是印泥沁色：老印常年蘸天然艾绒朱砂，油脂早已顺着玉质微孔渗进肌理。" |
| **S06** | `00:26.0–00:31.5` (`5.5s`) | `broll_186` Crimson wax archival envelope | `camcurve_06_heartbeat_double_pulse_zoom` · Comparing old vermilion tone with archival letter seal | `tension_build` + `foley_01` wax seal crack @ `27.2s` | `[VO_SLOT_06]` `00:26.6–00:31.0`: "而新仿品表面虽然涂了做旧铁红，用酒精棉轻拭凹槽，浮色立刻脱落露出惨白新工痕。" |
| **S07** | `00:31.5–00:37.0` (`5.5s`) | `38_/era_broll_11` Tang vermilion hall | `camcurve_12_drone_orbital_glide` · `lut_115` crimson palace provenance flashback | `climax_drop` + `riser_16` drum cutoff @ `31.6s` | `[VO_SLOT_07]` `00:32.1–00:36.5` (Reveal): "调出馆藏清代原钤印谱重合比对，左侧白玉玺那道微小崩边竟与百年朱印完全吻合。" |
| **S08** | `00:37.0–00:42.0` (`5.0s`) | `broll_228` Classical museum dome | `camcurve_07_cinematic_slow_push_in` · `l3rd_alpha_15` (`VERDICT · AUTHENTIC HEIRLOOM`) | `climax_drop` | `[VO_SLOT_08]` `00:37.6–00:41.5`: "机器可以复刻玉料的雪白，却模仿不了数百年书画钤印留下的温润包浆。" |
| **S09** | `00:42.0–00:47.0` (`5.0s`) | `broll_192` True jade seal slow pan | `camcurve_01_docu_handheld_breathe` · Resting heirloom seal beside cinnabar box | `dialogue_voice_pocket` + `foley_19` final stamp @ `43.2s` | `[VO_SLOT_09]` `00:42.6–00:46.5`: "一印落纸，朱砂沉而不浮，这是时间亲手盖下的防伪签章。" |
| **S10** | `00:47.0–00:51.5` (`4.5s`) | `broll_121` Incense smoke zen hall | `camcurve_08_cinematic_slow_pull_out` · `preset_02` meditative provenance closing | `outro_resolve` (`drums muted`) | `[VO_SLOT_10]` `00:47.5–00:51.0`: "器物无声，懂得细看刀工与岁月痕迹的人，才能听见它的来处。" |
| **S11** | `00:51.5–00:56.0` (`4.5s`) | `bumper_05` Vermilion ink chapter card | Locked appraisal card · `TREASURE PROVENANCE · SEASON FINALE` | `outro_resolve` + `mnemonic_25` @ `51.8s` | `[VO_SLOT_11]` `00:52.2–00:55.1`: "收藏关注，带你用微距镜头看懂每一件传世器物。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_17_antique_appraisal_provenance.json` (`episode_id: "script_68"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_68",
  "title_zh": "朱砂印泥与羊脂白玉玺",
  "title_en": "Cinnabar & Mutton-Fat Jade",
  "genre": "antique_appraisal_provenance",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.35, "fade_out": 0.8},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_89_翡翠碧玉武侠国风影调_EmeraldJadeWuxia.cube", "intensity": 0.72, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_192_朱砂印泥传国玉玺印章特写_9x16_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S02", "path": "08_broll_videos_动态自然空镜视频/broll_187_微光碧玉珍宝匣特写_9x16_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S03", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_31_jade_imperial_seal_cinnabar_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.12, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "08_broll_videos_动态自然空镜视频/broll_171_红木豪宅书房图书馆空镜_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S05", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_04_glowing_jade_treasure_box_9x16.png", "duration": 5.0, "ken_burns": "pan_right", "zoom_amount": 0.08},
    {"id": "S06", "path": "08_broll_videos_动态自然空镜视频/broll_186_绯红火漆密信封特写_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S07", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_11_tang_vermilion_throne_hall_16x9_6s.mp4", "duration": 5.5, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_115_朱红丝绸宫廷夜宴调_CrimsonSilkPalaceNight.cube", "intensity": 0.7, "stage": "pre_overlays"}},
    {"id": "S08", "path": "08_broll_videos_动态自然空镜视频/broll_228_古典大理石博物馆穹顶大厅空镜_16x9_6s.mp4", "duration": 5.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_115_朱红丝绸宫廷夜宴调_CrimsonSilkPalaceNight.cube", "intensity": 0.7, "stage": "pre_overlays"}},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_192_朱砂印泥传国玉玺印章特写_9x16_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S10", "path": "08_broll_videos_动态自然空镜视频/broll_121_古风香炉青烟禅意竹刹_9x16_6s.mp4", "duration": 4.5, "loop": true},
    {"id": "S11", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_05_古风朱印水墨转章卡_InkSealChapterWipe_9x16_4.5s.mp4", "duration": 4.5, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_11_泼墨金箔惊雷画卷展开_InkGoldScrollUnfurl_9x16_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.4, "opacity": 0.48},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_07_国风玉翠水墨卷轴标_JadeInkScrollTab_9x16.webm", "mode": "auto", "start": 0.8, "duration": 3.8, "opacity": 0.9},
    {"path": "32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_alpha_07_微距对焦峰值四角取景框_MacroFocusPeakingBrackets_9x16.webm", "mode": "auto", "start": 10.4, "duration": 4.6, "opacity": 0.85},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_19_古风水墨卷轴字幕展开_AncientInkScrollUnfurl_9x16.webm", "mode": "auto", "start": 21.4, "duration": 4.2, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_harmony_pad.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_drums.wav", "loop": true, "gain_db": -17.0, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav", "loop": true, "gain_db": -25.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_19_瓷印章重按落印_PorcelainSealStampPress.wav", "at": 0.5, "align_peak": true, "gain_db": -11.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav", "at": 27.2, "align_peak": true, "gain_db": -11.0},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_16_古风战鼓滚奏急刹_WuxiaWarDrumRollCutoff_120bpm_4s.wav", "at": 31.6, "align_peak": true, "gain_db": -10.5},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_25_水墨卷轴醒木与竖琴_InkScrollWarmWoodenClapperHarp.wav", "at": 51.8, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass", "box_bg": false}
}
```
