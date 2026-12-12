# Script 101 — Noir Antique-Shop Counterfeit-Clue Thriller / 古玩店赝品暗纹悬疑短剧：青釉假印

> **Genre**: Vertical Noir Object-Mystery Short Drama (`9:16` · `52.0s` · `9` Shots · `30 fps` · `1080×1920`)  
> **Paired Executable Pack (`43_`)**: `43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_pack_26_noir_mystery_horology_vertical.json` (`episode_id: "script_101"`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_37_forensic_clue_micro_pause_grid.md`  
> **Vector Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_27_历史时间轴里程碑脉冲_TimelineMilestonePulse_9x16.svg` · `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_05_动态勾选印章_AnimatedCheckmarkSeal.json`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — strictly object-driven vault visuals; all spoken lines & optional narrator cuts live exclusively in external `[VO_SLOT]` / `[EXT_AROLL_SLOT]` placeholders.

---

## 1. Premise & External-vs-Vault Track Separation / 剧情大纲与外置/库内轨分离

- **ZH**：打烊后的百年古玩老店只留一盏青铜油灯，委托单上标价千万的金缮青瓷瓶被封在朱红火漆箱内。九个高密度竖屏空镜逐层放大瓷面补金走线、朱砂玉印缺角与蜡印边缘的现代硅胶气泡，在零点三秒真空急刹后揭露真相——真正被掉包的不是青瓷，而是那枚盖了三十年的鉴定馆火漆印。
- **EN**: After closing in a century-old antique shop lit by one bronze oil lamp, a gold-repaired celadon vase sits sealed under crimson wax. Nine vertical object-driven shots tighten on kintsugi seams, chipped cinnabar jade, and micro-bubbles in fresh wax—revealing after a 0.3s vacuum drop that the counterfeit is the appraiser's own seal.
- **External vs. Vault Track Contract**:
  - **External Tracks (Not Stored in Vault)**: `[VO_SLOT_01..09]` dry Mandarin/English TTS or studio narrator WAV (routed through `36_` IR at 12% wet) + optional `[EXT_AROLL_SLOT_A]` (`S04` 1.5s external macro hand-free appraiser slate if needed).
  - **On-Disk Vault Tracks (`01_`–`50_`)**: 100% zero-people B-roll, `27_` macro inserts, `44_` VP9 wipes, `37_`/`42_`/`46_` alpha graphics, `40_` 4-stem score, `36_` ambience/IR, `33_`/`41_` foley, `45_` sonic logo.

---

## 2. Look, Color & 4-Stem Audio Bus / 调色、胶片与四轨声场

- **LUTs (`06_`)**: Global `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_113_复古图书馆明暗对照调_VintageLibraryChiaroscuro.cube` (`0.76`); Twist Reveal S06–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_38_哥特暗黑冷青低光_GothicDarkColdCyan.cube` (`0.72`).
- **Grain & Subs (`34_` / `12_`)**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` (`0.16`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_33_刑侦卷宗打字高亮_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json` (`100 BPM / F#m`); Pacing `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_25_四十五秒短剧悬念绝杀_ShortDramaCliffhanger_45s_9x16.json`.
- **Ambience, IR & Sonic Logo (`36_` / `45_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_24_vintage_bookstore_aisle_30s.wav` (`-24 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav`, Logo `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_12_黑色电影颤音琴悬念刺音_NoirVibraphoneSuspenseSting.wav` @ `47.8s`.

---

## 3. Shot-by-Shot Production Breakdown / 逐镜头分镜表 (`9` Shots · `52.0s`)

| Shot | Timecode | Verified Vault Visual Path | Curve (`32_`) & Graphics/Wipe (`35_`/`37_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | External `[VO_SLOT]` Cue |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:06.0` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_55_古风藏书阁烛光老胶片_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_07_绯红丝绸帷幕剧场拉开_CrimsonSilkCurtain_9x16_3s.mp4` + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_13_黑色纪录片石板竖标_NoirDocSlateStrip_9x16.webm` | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_66_落地摆钟深沉单响报时_GrandfatherClockDeepChime.wav` @ `0.6s` | `[VO_SLOT_01]` `00:00.7–00:05.3`: "打烊后的老古玩店，最怕听见两种声音：一是子夜摆钟，二是买主退货。" |
| **S02** | `00:06.0–00:12.0` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_230_金缮修复青瓷古瓶微距特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_07_卷宗物证框印章定格动效_CaseFileStampFrame_9x16.webm` | `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_22_青花瓷茶杯轻落杯碟_PorcelainTeacupOnSaucer.wav` @ `6.8s` | `[VO_SLOT_02]` `00:06.6–00:11.3`: "这只金缮青瓷瓶上个月刚过真伪复检，釉面开片和老金漆丝毫挑不出毛病。" |
| **S03** | `00:12.0–00:17.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_31_jade_imperial_seal_cinnabar_9x16.png` (`zoom_in 0.12`) | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Macro zoom onto seal rim | `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_19_瓷印章重按落印_PorcelainSealStampPress.wav` @ `13.0s` | `[VO_SLOT_03]` `00:12.6–00:16.9`: "偏偏拍行退回的检测单上，只用红笔圈住了底座旁那枚朱砂印泥。" |
| **S04** | `00:17.5–00:23.5` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_186_绯红火漆密信封特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Wipe out `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_19_复古35mm黑底胶片片头条_Vintage35mmFilmLeader_9x16.webm` | `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav` @ `18.3s` | `[VO_SLOT_04]` `00:18.1–00:22.8`: "火漆封口看似完整，可斜光一照，边缘却浮着一圈极细的硅胶脱模气泡。" |
| **S05** | `00:23.5–00:29.5` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_229_古老青铜油灯摇曳微光特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_01_刑侦红线线索节点网_DetectiveRedThreadWeb_9x16_4s.mp4` | `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_28_木质火柴划燃起火_WoodenMatchStrikeIgnite.wav` @ `24.2s` | `[VO_SLOT_05]` `00:24.1–00:28.8`: "老蜡遇热熔点偏高，只有低温灌注的现代仿蜡，才会在冷空气里留下气孔。" |
| **S06** | `00:29.5–00:35.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_02_crimson_wax_sealed_envelope_9x16.png` (`zoom_in 0.13`) | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · `lut_38` shift + `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_alpha_07_微距对焦峰值四角取景框_MacroFocusPeakingBrackets_9x16.webm` | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_11_极速悬念截断爬升_SuspenseRazorCutoffRiser_120bpm_4s.wav` @ `32.8s` | `[VO_SLOT_06]` `00:30.1–00:34.3`: "顺着档案柜往前翻三年，所有标着特级保真的封签——全有同一颗缺角气泡。" |
| **S07** | `00:35.0–00:41.0` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_187_微光碧玉珍宝匣特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · `lut_38` + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm`; wipe `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_35_极速动感黑曜石竖条扫屏_MotionBlurObsidianBars_9x16.webm` | `climax_drop` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav` @ `35.3s` | `[VO_SLOT_07]` `00:35.6–00:40.3`: "真相倒转了：这只青瓷瓶从头到尾都是真品，真正被掉包的，是鉴定馆那枚镇馆印章！" |
| **S08** | `00:41.0–00:47.5` (`6.5s`) | `08_broll_videos_动态自然空镜视频/broll_171_红木豪宅书房图书馆空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · `lut_38` slow retreat from archive shelf | `outro_resolve` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_04_精装硬壳书猛合_HardcoverSlamShut.wav` @ `42.0s` | `[VO_SLOT_08]` `00:41.6–00:46.8`: "当假印盖在真器上，真货成了赝品，而真正的赝品，早已借着真印流出海外。" |
| **S09** | `00:47.5–00:52.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_04_暗金宿命反转定格边框_GoldTwistCliffhanger_9x16_4.5s.mp4` | Locked cliffhanger frame · `preset_33` `CASE 101 · SEAL FORENSICS` | `outro_resolve` + `mnemonic_12` @ `47.8s` | `[VO_SLOT_09]` `00:48.1–00:51.2`: "下一集，打开那只编号零七的暗屉。" |

---

## 4. Machine-Executable Binding / 自动化渲染引擎对接

Complete `timeline_edit_ready` (`26_` schema v1.0) is compiled inside `43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_pack_26_noir_mystery_horology_vertical.json` (`episodes[0]`, `recipe_id: "cat43_script_101"`). Run `--dry-run` via `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py` before full H.264 BT.709 / `-14 LUFS` mastering.
