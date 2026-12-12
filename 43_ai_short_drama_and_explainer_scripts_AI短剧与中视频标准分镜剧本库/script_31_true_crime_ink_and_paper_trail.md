# Script 31 — Following the Ink & Paper Trail / 追踪墨迹与纸本线索链

> **Genre / 题材**: True-Crime & Investigative Case Study (`16:9` Widescreen Document Forensics Documentary)  
> **Runtime / 总时长**: `128.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely forensic document labs, walnut apothecary & archive rooms, marble bank halls, brass compasses on parchment, spectral ink-analysis HUDs, and `[VO_SLOT]` document-forensics narration.

---

## 1. Premise & Structural Arc / 调查档案大纲与结构

- **ZH 档案简述**：一份声称签立于一九五八年的旧契约突然现身遗产公证处，纸张泛黄、火漆完整、笔迹流畅到连老鉴证师都险些点头。但当文件被送入文检实验室的紫外多光谱台，三个肉眼看不见的物理细节依次崩塌：纸浆荧光增白剂年份、蓝黑墨水氯化铁扩散晕圈，以及压在签字下方的钢印凹凸层序——揭开一场精心做旧的高智商纸本伪造案。
- **EN Case Study Thesis**: An estate deed dated 1958 surfaces looking impeccably aged—yellowed fibers, crisp wax, and confident calligraphy. Yet beneath multispectral forensic light, three microscopic tests—optical brighteners in modern pulp, iron-gall ink migration halos, and overlapping pen-versus-seal stroke order—unravel a meticulous archival forgery.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与纪实质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_126_传统本草药房怀旧褐调_TraditionalApothecarySepia.cube` | Intensity `0.74`, warm archival parchment & walnut study hue |
| Forensic Lab LUT (Shots 04, 06, 08) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` | Intensity `0.72`, ultraviolet document-inspection contrast |
| 16mm Gritty Archive Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_08_16mm粗犷黑白纪实银盐颗粒_16mmGrittyMono_16x9_4s.mp4` | `overlay_blend`, opacity `0.18` on historical 1958 flashback plates |
| Dual-Bracket Compare HUD | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_14_双画面对比十字分屏框_DualComparisonBrackets_16x9.webm` | `alpha_over` for genuine vs forged paper/ink comparison |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_17_影评黑底金框章节卡_16x9.ass` | Editorial investigative serif captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json` (`100 BPM` / `F#m`)
- **Ambience & Space**:
  - Walnut Archive Room (`-25 dB`, Shots 01–03, 09–11): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav`
  - Forensic Chemistry Lab (`-24 dB`, Shots 04–08): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav`
  - Wooden Study IR (`[VO_SLOT]` archival voiceover): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav` (`7%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_16_victorian_apothecary_room_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop quiet walnut archival cabinet shelves in warm sepia light | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_22_胶片场记闪光快门定格_FilmShutterSnap_16x9_3s.mp4` (`0.0–2.4s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_14_黑色纪录片石板竖标_NoirDocSlateStrip_16x9.webm` (`2.2–9.0s`, text: `FORENSIC FILE 043 · 1958 ARCHIVE DEED`) | `intro_hook` (`bundle_09`) + `scape_14` aged paper & wood quiet | `[VO_SLOT_01]` `00:00.9–00:09.2` (Methodical forensic narrator): "造假者可以用浓茶把新纸染黄，可以用低温烤箱加速折痕老化，却几乎永远骗不过紫外光谱下的三种微观物证。" |
| **S02** | `00:10.0–00:21.0` (`11.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_12_brass_compass_blank_parchment_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro sweep over aged cream parchment fibers & crisp watermark edges | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_11_章节片头卡片PART01_ChapterPart01_16x9_4s.mp4` (`10.0–13.5s`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:10.8–00:20.2`: "这份标明签于一九五八年的地产让渡契约，纸边自然卷曲、骑缝编号齐全，甚至刻意模仿了当年的蓝黑铁胆墨水配方。" |
| **S03** | `00:21.0–00:32.0` (`11.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_19_vintage_marble_bank_hall_brass_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Vintage bank hall flashback illustrating original 1958 registry context | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_04_16mm圆角投影片门遮幅_16mmRoundedGate_16x9.png` (`alpha_over`) + `film_08` subtle mono texture | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:21.8–00:31.2`: "如果仅凭肉眼比对公证馆旧档，纸面色差和版式几乎可以乱真——直到文检实验室关掉白炽灯，打开三百六十五纳米长波紫外光。" |
| **S04** | `00:32.0–00:43.0` (`11.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_12_chemistry_research_lab_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Cold UV forensic bench push-in | Switch to `lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube`; `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_18_赛博光学深度激光扫描网_OpticalDepthLaserGrid_16x9_4s.mp4` (`screen_blend`, `0.45`) | `tension_build` (`drums 0dB`, `bass 0dB`) + swap bed -> `scape_12` | `[VO_SLOT_04]` `00:32.8–00:42.2`: "第一道破绽瞬间发光：真正的五十年代手工木浆纸在紫外线下呈暗沉哑光，而这份契约背面却隐约泛出微弱的冷蓝色荧光——那是上世纪七十年代后才广泛加入纸浆的化学增白剂。" |
| **S05** | `00:43.0–00:54.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_03_双色对比分组柱状图_GroupedBarChart_16x9_5s.mp4` | Spectral reflectance comparison chart (`1958 Authentic Pulp` vs `Post-1974 Brightener Pulp`) | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_14_双画面对比十字分屏框_DualComparisonBrackets_16x9.webm` + `l3rd_alpha_06_突发新闻绯红强调条_BreakingCrimsonRibbon_16x9.webm` (`TEST 01 · OBA FLUORESCENCE FAIL`) | Hold `tension_build` | `[VO_SLOT_05]` `00:43.8–00:53.2`: "造假者为了规避纸张检查，专门撕下了旧书扉页作底纸，却误用了七十年代再版印刷的同款旧籍。" |
| **S06** | `00:54.0–01:05.0` (`11.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Infrared/spectral beam metaphor modeling ink chromatography | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_14_分子双螺旋遥测线框网格_HelixTelemetryGrid_16x9_4s.mp4` (`screen_blend`, `0.36`) | `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_03_黑色侦探脉冲_NoirDetective_90bpm_high_tick_hat.wav` | `[VO_SLOT_06]` `00:54.8–01:04.2`: "第二道检验指向墨水溶剂。刚写下的蓝黑墨水在四到六年里会不断挥发有机溶剂并向纤维深处氧化渗透，形成一道微米级氯离子扩散晕圈。" |
| **S07** | `01:05.0–01:16.0` (`11.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_13_横屏暗夜磨砂玻璃章节卡_DarkGlassChapter_16x9_4s.mp4` | `4.0s` chapter break -> `7.0s` `vset_04` forensic spectroscopy readout (`19_.../vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_05_翡翠绿牛市突破折线图_BullBreakoutCurve_16x9_5s.mp4` (`screen_blend`, solvent evaporation decay curve) | Hold `dialogue_voice_pocket` | `[VO_SLOT_07]` `01:06.0–01:15.2`: "气相色谱提取微量笔划样本后发现，溶剂挥发曲线还处在活跃爬坡期——也就是说，这行落款写于不到八个月之前。" |
| **S08** | `01:16.0–01:27.0` (`11.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_10_locked_antique_iron_chest_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Macro oblique raking-light inspection of stamp-vs-ink intersection | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_02_刑侦红线线索节点网_DetectiveRedThreadWeb_16x9_4s.mp4` (`screen_blend`, `0.48`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav` (`83.0–87.0s`) | `tension_build` crescendo -> hard silence @ `87.0s` | `[VO_SLOT_08]` `01:16.8–01:26.2`: "最致命的第三刀叫‘朱墨时序’：在五十倍立体显微镜下，本该先签字、后盖公章的交叉点，红印泥竟然压在了黑墨线的下面。" |
| **S09** | `01:27.0–01:39.0` (`12.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_03_grand_courtroom_empty_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Decisive gavel-weight reveal inside grand empty courtroom | Restore `lut_126`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_06_突发新闻绯红强调条_BreakingCrimsonRibbon_16x9.webm` (`87.5–97.5s`, text: `VERDICT · STAMP PRECEDED SIGNATURE`) | `climax_drop` (`bundle_09` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav` @ `87.0s` | `[VO_SLOT_09]` `01:27.8–01:38.2` (Powerful forensic verdict): "这意味着有人先从空白旧公文上裁下了真公章，再把整段伪造契约精准打印并描摹到了印泥之上——整份文件在十秒内彻底失效。" |
| **S10** | `01:39.0–01:50.0` (`11.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_21_victorian_walnut_apothecary_room_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Calm return to walnut archival room highlighting physical evidence discipline | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_04_历史时间轴脉冲标尺_TimelineScrubberRuler_16x9_4s.mp4` (`screen_blend`) | `dialogue_voice_pocket` (educational wrap) | `[VO_SLOT_10]` `01:39.8–01:49.2`: "从纸浆化学年代、溶剂氧化速度到笔划叠压顺序，现代文书司法鉴定就像一台物理时间机器，把每一张纸的真实诞生时刻刻得清清楚楚。" |
| **S11** | `01:50.0–02:01.0` (`11.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_16_victorian_apothecary_room_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back as dust settles gently across archive volumes | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_17_影评黑底金框章节卡_16x9.ass` closing maxim | `outro_resolve` (`drums` muted; poised F#m cadence) | `[VO_SLOT_11]` `01:50.8–02:00.0`: "墨迹或许会褪色，但留存在纤维里的物理时间，从不替任何人撒谎。" |
| **S12** | `02:01.0–02:08.0` (`7.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4` | Dual investigative endcard (`+2.0s` hold) | Left: `来自1974年的短波信号` · Right: `悬案时间线解剖档案` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_12]` `02:01.8–02:06.8`: "下期档案，我们调频至一九七四年的模拟广播间，追踪一段神秘的短波数字电台。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Visual Contrast**: Use sepia walnut tones (`lut_126`) for historical/archive framing and clinical cyan UV tones (`lut_111`) for lab inspection shots (`S04–S08`) so the audience immediately distinguishes narrative history from forensic testing.
- **Compiler Pack Binding**: Packaged in `script_pack_08_true_crime_investigation.json` (`episode_id: "script_31"`).
