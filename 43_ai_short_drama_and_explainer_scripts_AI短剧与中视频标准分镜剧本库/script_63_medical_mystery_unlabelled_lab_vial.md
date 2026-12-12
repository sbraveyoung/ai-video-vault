# Script 63 — The Unlabelled Lab Vial / 无标签检测试剂瓶

> **Genre**: Medical & Hospital Night-Shift Mystery (`9:16` · `58.0s` · `11` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_03_wechat_channels_9x16.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_20_three_act_mystery_case_investigation.md`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — pathology labs, microscope reticles, hourglass timers, glass assays, `[VO_SLOT]` cues.

## 1. Premise & Arc / 梗概与结构

- **ZH**：凌晨三点半，临床病理实验室低温离心机自行停转，舱内仅剩一支撕去条码的无标签试剂瓶。未漏尽的计时沙漏、分光棱镜下的异常蛋白浑浊度与暗房背胶紫外字迹，十一镜在清晨盲审封样前揪出偷换临床三期对照样本的幕后黑手。
- **EN**: At 03:30 AM inside a silent pathology lab, a refrigerated centrifuge finishes an unlogged cycle, leaving one stripped borosilicate vial beside a half-run hourglass. Eleven clinical vertical shots link prism refraction, microscope reticles, and firmware logs to stop a covert clinical-trial sample swap before sunrise audit.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_23_半拍悬疑陷阱重坠_HalftimeTrap140to70_30s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` (`0.72`); Forensic S08–S09 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_76_冷峻刑侦法医临床低饱和调_ColdForensicClinical.cube` (`0.76`).
- **Subs & Optics**: `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_16_科技全息青色扫描_9x16.ass`; `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_alpha_04_实验室显微镜圆形准星遮罩_MicroscopeOpticalReticle_9x16.webm`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json` (`100 BPM` / `F#m`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav` (`-24 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav` (`6%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_15_幽秘玻璃琴悬疑和弦_HauntingGlassHarmonicaMysteryChord.wav` @ `54.0s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`11` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`35_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `broll_180` Modern chemistry lab | `camcurve_07_cinematic_slow_push_in` · `hook_17` + `l3rd_alpha_03` (`PATHOLOGY · 03:30`) | `intro_hook` + `foley_39` lab flask clink @ `0.5s` | `[VO_SLOT_01]` `00:00.6–00:04.5` (Cool analytical): "凌晨三点半，病理实验室的离心机提示音响了，可今晚根本没有排班检测。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `set_12` Chemistry research lab bench | `camcurve_19_micro_breathing_interview_lock` · `box_alpha_09` (`CENTRIFUGE #0 · UNLOGGED`) | `dialogue_voice_pocket` + `foley_40` liquid bubbles @ `6.8s` | `[VO_SLOT_02]` `00:05.5–00:10.0`: "掀开舱盖，架上只剩一支撕掉条形码的试剂瓶，瓶身冷霜才刚刚化到一半。" |
| **S03** | `00:10.5–00:16.0` (`5.5s`) | `broll_191` Crystal hourglass macro | `camcurve_09_macro_focus_drift_float` · `37_/hud_23` chronometer; wipe `alpha_trans_27` | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:11.0–00:15.4`: "操作台角落的简易计时沙漏还剩三分之一，说明操作者离开不超过八分钟。" |
| **S04** | `00:16.0–00:21.5` (`5.5s`) | `27_/insert_22` Optical prism rainbow | `camcurve_02_suspense_dolly_zoom_vertigo` · Post-wipe `alpha_trans_27` tactical iris | `tension_build` + `foley_71` UI glass chime @ `17.4s` | `[VO_SLOT_04]` `00:16.7–00:21.0`: "把试剂置于分光棱镜下，折射出的悬浮折射率并非生理盐水，而是免疫对照液。" |
| **S05** | `00:21.5–00:27.0` (`5.5s`) | `38_/era_23` Red safelight darkroom | `camcurve_06_heartbeat_double_pulse_zoom` · `camfx_alpha_04` microscope reticle | `tension_build` + `stem_04` subkick | `[VO_SLOT_05]` `00:22.1–00:26.5`: "移进暗房滤光台对照背胶残痕，紫外线照出被擦淡的旧编号：三期对照组 14 号。" |
| **S06** | `00:27.0–00:32.5` (`5.5s`) | `broll_186` Crimson wax seal packet | `camcurve_09_macro_focus_drift_float` · `box_alpha_07` (`BLIND AUDIT · RE-MELTED`) | `tension_build` + `foley_01` wax crack @ `29.0s` | `[VO_SLOT_06]` `00:27.6–00:32.0`: "再翻看明早要封存送审的盲检交接袋，封口边缘竟有二次热熔的细微气泡。" |
| **S07** | `00:32.5–00:38.0` (`5.5s`) | `27_/insert_03` Shattered glass shards | `camcurve_14_crash_zoom_punch_in` · Wipe out `alpha_trans_15` cyber hex | `tension_build` + `foley_24` glass shards @ `33.2s` | `[VO_SLOT_07]` `00:33.1–00:37.5`: "废液槽底还躺着几片摔碎的原始管壁，有人把异常样本掉包成了稀释安全液。" |
| **S08** | `00:38.0–00:43.5` (`5.5s`) | `broll_142` White lab to alert timelapse | `camcurve_05_seismic_impact_trauma_shake` · `lut_76` clinical lockdown contrast | `climax_drop` + `riser_26` sub drop @ `38.1s` | `[VO_SLOT_08]` `00:38.7–00:43.0` (Shock): "一旦这批伪造样本通过八点钟的评审签字，存在副作用的新药就会获批上市。" |
| **S09** | `00:43.5–00:48.5` (`5.0s`) | `broll_166` Night hospital corridor | `camcurve_13_dutch_angle_tension_tilt` · `37_/hud_alpha_09` AI scan reticle | `climax_drop` + `foley_73` telemetry beep @ `44.5s` | `[VO_SLOT_09]` `00:44.1–00:48.0`: "好在低温离心机固件日志自动绑定刷卡密钥，连转速与开盖毫秒都无法抹除。" |
| **S10** | `00:48.5–00:53.5` (`5.0s`) | `set_29` Modern elevator lobby | `camcurve_08_cinematic_slow_pull_out` · `l3rd_alpha_09` (`AUDIT LOCKED · 04:02`) | `outro_resolve` + `foley_67` elevator chime @ `50.2s` | `[VO_SLOT_10]` `00:49.0–00:53.0`: "封存日志已同步上传伦理委员会——至于是谁刷开了门，电梯门正缓缓打开。" |
| **S11** | `00:53.5–00:58.0` (`4.5s`) | `bumper_01` Dark glass chapter card | Locked slate · `preset_16` title `FINAL SHIFT · DAWN BEYOND CURTAINS` | `outro_resolve` + `mnemonic_15` @ `54.0s` | `[VO_SLOT_11]` `00:54.1–00:57.2`: "无标签的试剂瓶，终究还是替沉默的病人说了真话。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_16_medical_night_shift_mystery.json` (`episode_id: "script_63"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_63",
  "title_zh": "无标签检测试剂瓶",
  "title_en": "The Unlabelled Lab Vial",
  "genre": "medical_night_shift_mystery",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.35, "fade_out": 0.8},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube", "intensity": 0.72, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_180_现代科研化学实验室空镜_16x9_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S02", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_12_chemistry_research_lab_16x9.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.09},
    {"id": "S03", "path": "08_broll_videos_动态自然空镜视频/broll_191_水晶沙漏流沙微距特写_9x16_6s.mp4", "duration": 5.5, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_27_战术哑光板岩镜头光圈叶片_TacticalIrisAperture_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.1},
    {"id": "S05", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_23_vintage_red_safelight_darkroom_9x16.png", "duration": 5.5, "ken_burns": "pan_right", "zoom_amount": 0.08},
    {"id": "S06", "path": "08_broll_videos_动态自然空镜视频/broll_186_绯红火漆密信封特写_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S07", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_03_shattered_wineglass_marble_16x9.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.12, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_15_赛博霓虹碳纤维六角蜂巢_CyberCarbonHexWipe_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S08", "path": "08_broll_videos_动态自然空镜视频/broll_142_同机位延时纯白未来实验室转赛博警戒_16x9_6s.mp4", "duration": 5.5, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_76_冷峻刑侦法医临床低饱和调_ColdForensicClinical.cube", "intensity": 0.76, "stage": "pre_overlays"}},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_166_深夜医院冷光走廊空镜_9x16_6s.mp4", "duration": 5.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_76_冷峻刑侦法医临床低饱和调_ColdForensicClinical.cube", "intensity": 0.76, "stage": "pre_overlays"}},
    {"id": "S10", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_29_modern_elevator_lobby_9x16.png", "duration": 5.0, "ken_burns": "zoom_out", "zoom_amount": 0.08},
    {"id": "S11", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_01_暗夜磨砂玻璃章节开场卡_DarkGlassChapter_9x16_4s.mp4", "duration": 4.5, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_17_全息立方体矩阵聚能脉冲_HoloCubePulse_9x16_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.4, "opacity": 0.5},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_09_赛博全息信息面板展开_CyberHologramUnfold_9x16.webm", "mode": "auto", "start": 5.6, "duration": 4.2, "opacity": 0.9},
    {"path": "32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_alpha_04_实验室显微镜圆形准星遮罩_MicroscopeOpticalReticle_9x16.webm", "mode": "auto", "start": 21.8, "duration": 5.0, "opacity": 0.85},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_07_卷宗物证框印章定格动效_CaseFileStampFrame_9x16.webm", "mode": "auto", "start": 27.6, "duration": 4.2, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_harmony_pad.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_drums.wav", "loop": true, "gain_db": -16.5, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav", "loop": true, "gain_db": -24.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_39_玻璃烧瓶轻碰脆响_GlassLabFlaskClink.wav", "at": 0.5, "align_peak": true, "gain_db": -11.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav", "at": 29.0, "align_peak": true, "gain_db": -11.0},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav", "at": 38.1, "align_peak": true, "gain_db": -10.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_15_幽秘玻璃琴悬疑和弦_HauntingGlassHarmonicaMysteryChord.wav", "at": 54.0, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_16_科技全息青色扫描_9x16.ass", "box_bg": false}
}
```
