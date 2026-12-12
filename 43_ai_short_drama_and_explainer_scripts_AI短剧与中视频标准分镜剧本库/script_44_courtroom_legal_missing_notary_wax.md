# Script 44 — The Missing Notary Wax / 消失的公证火漆

> **Genre / 题材**: Courtroom & Corporate Legal Thriller (`9:16` Vertical Short Drama)  
> **Runtime / 总时长**: `52.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely empty mahogany probate library sets, wax-candle/seal/key macro inserts, 35mm leader wipes, and `[VO_SLOT]` tracks.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：百年红木遗产书房里，一份决定信托归属的遗嘱附页静静摊在台灯下。签名笔迹与见证日期毫无破绽，但按公证条例必须压盖在折缝处的朱红火漆却不翼而飞。镜头顺着未熄红烛、古董铜钥匙与朱砂印章推进，还原出一场半小时前刚在书桌旁发生的偷梁换柱。
- **EN Logline**: Inside a candlelit mahogany estate library, a contested trust codicil bears flawless calligraphy and witness dates—yet the mandatory crimson notary wax across its fold is gone. Tracing dripping red candle wax, an antique skeleton key, and a cinnabar seal exposes a sleight-of-hand swap executed minutes earlier.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_26_四十五秒古风权谋反转_PalaceDramaTwist_45s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_113_复古图书馆明暗对照调_VintageLibraryChiaroscuro.cube` | Intensity `0.78`, `pre_overlays`, chiaroscuro candle-warm mahogany depth |
| Proof LUT (Shots 07–10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_129_微距悬疑烛光暗暖调_MacroMysteryCandlelight.cube` | Intensity `0.74`, heightens crimson wax specular glint |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` | `overlay_blend`, opacity `0.22`, loop |
| Gate Frame | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_07_中画幅6x7胶片黑边画框_MediumFormat6x7Rebate_9x16.png` | `alpha_over`, archival estate dossier feel on S04–S07 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass` | Crisp serif-typewriter clue cadence |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` (`96 BPM` / `Dm`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_lead_melody.wav`
- **Ambience & Roomtone (`-24 dB`)**:
  - Full Piece: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav`
- **Voice IR & Closing Sonic Logo**:
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav` (`9%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_12_黑色电影颤音琴悬念刺音_NoirVibraphoneSuspenseSting.wav` @ `48.2s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_171_红木豪宅书房图书馆空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Gliding toward lamp-lit mahogany probate desk | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_21_胶片场记闪光快门定格_FilmShutterSnap_9x16_3s.mp4` (`screen_blend`, `0.0–2.4s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_13_黑色纪录片石板竖标_NoirDocSlateStrip_9x16.webm` (`1.0–4.4s`, `PROBATE FILE #044`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_03_厚重典籍翻页_HeavyBookPageTurn.wav` @ `0.6s` | `[VO_SLOT_01]` `00:00.7–00:04.4` (Calm investigative tone): "这份信托遗嘱附页字迹工整、日期完备，却少了一枚最致命的东西。" |
| **S02** | `00:05.0–00:10.0` (`5.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_02_crimson_wax_sealed_envelope_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro focus rack over envelope seam where wax belongs | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_07_卷宗物证框印章定格动效_CaseFileStampFrame_9x16.webm` (`5.5–9.5s`, `NOTARY SEAL · MISSING`) | Switch -> `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_02_羊皮纸信件展开_ParchmentLetterUnfold.wav` @ `5.8s` | `[VO_SLOT_02]` `00:05.5–00:09.5`: "公证处归档骑缝上本该压着火漆封蜡，现在只剩一圈被刮平的浅痕。" |
| **S03** | `00:10.0–00:15.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_190_暗夜滴泪红蜡烛光特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Breathing macro beside warm dripping red sealing candle | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_11_暖金烛火散景微光摇曳_CandleBokehFlicker_9x16_4s.webm` (`10.4–15.0s`, `0.55` opacity) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_30_烛火气流轻扑熄灭_CandleFlameAirPuffExtinguish.wav` @ `13.2s` | `[VO_SLOT_03]` `00:10.6–00:14.9`: "书桌右上角的红蜡烛刚熄不久，烛泪边缘竟然还带着微温。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_16_golden_antique_skeleton_key_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Creeping zoom across brass key resting near blotter | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_19_复古35mm黑底胶片片头条_Vintage35mmFilmLeader_9x16.webm` (`visual_cut_peak_sec` @ `15.5s`) | `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_11_木质书桌抽屉拉开_WoodenDeskDrawerSlideOpen.wav` @ `16.4s` | `[VO_SLOT_04]` `00:16.2–00:20.4`: "书房暗格抽屉虚掩着半寸，那把公证盒黄铜钥匙被放反了方向。" |
| **S05** | `00:21.0–00:26.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_01_antique_pocket_watch_velvet_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Double pulse over velvet lining next to engraved fob | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_01_刑侦红线线索节点网_DetectiveRedThreadWeb_9x16_4s.mp4` (`screen_blend`, `0.42`) | Hold `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_18_黄铜天平砝码轻碰_BrassBalanceScaleClink.wav` @ `22.2s` | `[VO_SLOT_05]` `00:21.6–00:25.9`: "绒布盒内侧粘着两粒极细的朱砂蜡屑，和遗嘱原件封蜡完全同源。" |
| **S06** | `00:26.5–00:32.0` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_192_朱砂印泥传国玉玺印章特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Tight punch onto carved seal face coated in fresh vermilion | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_03_双气泡极简对话连弹框_UnbrandedDualChatPop_9x16.webm` (`27.0–31.0s`, timestamp contradiction) | Hold `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_19_瓷印章重按落印_PorcelainSealStampPress.wav` @ `27.8s` | `[VO_SLOT_06]` `00:27.1–00:31.4`: "有人试图用假印章重新融蜡补封，却在半途被走廊脚步声打断。" |
| **S07** | `00:32.0–00:37.5` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_14_mahogany_study_library_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Switch to `lut_129`; canted library shelves looming dark | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav` (`33.5–37.5s`) | Hold `tension_build` -> razor silence @ `37.4s` | `[VO_SLOT_07]` `00:32.6–00:36.9`: "所以这份遗嘱根本不是三天前签的，而是二十分钟前刚被掉包的赝品。" |
| **S08** | `00:37.5–00:43.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_24_fountain_pen_blank_parchment_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Hard impact onto hidden watermark page | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_21_折纸米白羊皮纸菱形闭合_OrigamiParchmentFold_9x16.webm` (`visual_cut_peak_sec` @ `37.5s`) | `climax_drop` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_04_精装硬壳书猛合_HardcoverSlamShut.wav` @ `38.0s` | `[VO_SLOT_08]` `00:38.2–00:42.4` (Sharp): "而真正盖着公证火漆的那一份，此刻就压在书柜第三层精装典籍里。" |
| **S09** | `00:43.0–00:48.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_55_古风藏书阁烛光老胶片_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Candlelit archival stacks receding into quiet shadow | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm` (`43.6–47.4s`, `CODICIL INVALIDATED`) | Hold `climax_drop` -> smooth fade @ `47.8s` | `[VO_SLOT_09]` `00:43.6–00:47.4`: "公证官明天一早就会到场，伪造者的指纹还留在那枚火漆勺上。" |
| **S10** | `00:48.0–00:52.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_01_暗夜磨砂玻璃章节开场卡_DarkGlassChapter_9x16_4s.mp4` | Clean dark frosted glass closing slate | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass`: `CASE CLOSED · TRUST RESTORED` | `outro_resolve` + `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_12_黑色电影颤音琴悬念刺音_NoirVibraphoneSuspenseSting.wav` @ `48.2s` | `[VO_SLOT_10]` `00:48.6–00:51.4` (Quiet): "缺了那枚火漆，千亿继承权当场作废。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Tactile Paper & Wax Sound Design**: Layers `foley_03`, `foley_02`, `foley_30`, `foley_11`, `foley_18`, `foley_19`, and `foley_04` inside `scape_14` wood-study roomtone for tactile ASMR suspense.
- **Compiler Pack Binding**: Packaged in `script_pack_11_courtroom_legal_thriller.json` (`episode_id: "script_44"`).
