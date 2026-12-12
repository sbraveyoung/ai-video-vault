# Script 103 — Late-Night Pharmacy Ledger Intrigue / 深夜老药房账簿暗局：缺页配方与冷柜微光

> **Genre**: Vertical Atmospheric Mystery Short Drama (`9:16` · `52.0s` · `9` Shots · `30 fps` · `1080×1920`)  
> **Paired Executable Pack (`43_`)**: `43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_pack_26_noir_mystery_horology_vertical.json` (`episode_id: "script_103"`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_20_three_act_mystery_case_investigation.md`  
> **Vector Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_21_旋转双螺旋分子几何波_DoubleHelixMolecularWave_9x16.svg` · `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_13_毛玻璃卡片滑入_GlassCardSlideIn.json`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — empty apothecary cabinets, clinical hallway, parchment ledger, antique brass key; all narration remains strictly inside external `[VO_SLOT]` cues.

---

## 1. Premise & External-vs-Vault Track Separation / 剧情大纲与外置/库内轨分离

- **ZH**：凌晨两点还亮着绿玻璃灯的百年老药房里，处方登记册被人撕掉了编号四十九号那一页。九个冷暖交替的竖屏空镜沿着百子药柜、深夜医院冷光走廊、空白羊皮纸与滴泪红烛层层剥笋，最终发现消失的那剂处方并非违禁毒剂，而是一份替整条街区悄悄垫付了十年的匿名救命账单。
- **EN**: Inside an old-quarter apothecary glowing at 2 a.m., page 49 is cleanly torn from the compounding ledger. Nine teal-and-amber vertical shots glide past apothecary drawers, quiet hospital corridors, fountain-pen parchment, and an antique brass key—revealing not a forbidden compound, but a ten-year ledger of anonymous life-saving prescriptions paid out of pocket.
- **External vs. Vault Track Contract**:
  - **External Tracks (Not Stored in Vault)**: `[VO_SLOT_01..09]` warm-to-poignant investigative voiceover (convolved through `ir_08_hospital_corridor_1.45s.wav` at 11% wet) + optional `[EXT_AROLL_SLOT_A]` (`S07` dawn window narration breather).
  - **On-Disk Vault Tracks (`01_`–`50_`)**: Verified zero-people apothecary & ward visuals (`01_` + `08_`), `27_` pen/key inserts, `44_` origami parchment & frosted glass wipes, `40_` emotional piano-strings 4-stem score, `41_` glass flask & drawer foley.

---

## 2. Look, Color & 4-Stem Audio Bus / 调色、胶片与四轨声场

- **LUTs (`06_`)**: Global `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_101_医院无菌冷青剧场调_HospitalSterileTeal.cube` (`0.72`); Warm Twist S07–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_113_复古图书馆明暗对照调_VintageLibraryChiaroscuro.cube` (`0.75`).
- **Grain & Subs (`34_` / `12_`)**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` (`0.14`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_19_悬疑打字机解密_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM / C`); Pacing `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_25_四十五秒短剧悬念绝杀_ShortDramaCliffhanger_45s_9x16.json`.
- **Ambience, IR & Sonic Logo (`36_` / `45_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav` (`-25 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_08_hospital_corridor_1.45s.wav`, Logo `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_18_暮色大提琴暖垫苦甜尾声_TwilightCelloPadBittersweetCoda.wav` @ `48.2s`.

---

## 3. Shot-by-Shot Production Breakdown / 逐镜头分镜表 (`9` Shots · `52.0s`)

| Shot | Timecode | Verified Vault Visual Path | Curve (`32_`) & Graphics/Wipe (`35_`/`37_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | External `[VO_SLOT]` Cue |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:06.0` (`6.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_30_traditional_apothecary_hall_9x16.png` (`zoom_in 0.11`) | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_13_黑色纪录片石板竖标_NoirDocSlateStrip_9x16.webm` | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_11_木质书桌抽屉拉开_WoodenDeskDrawerSlideOpen.wav` @ `0.8s` | `[VO_SLOT_01]` `00:00.7–00:05.3`: "凌晨两点的老街药房，四十九号药屉的铜环上，还留着刚合上的温度。" |
| **S02** | `00:06.0–00:12.0` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_166_深夜医院冷光走廊空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_05_剪报荧光笔划亮摘录框_NewspaperHighlighterSweep_9x16.webm` | `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_39_玻璃烧瓶轻碰脆响_GlassLabFlaskClink.wav` @ `6.7s` | `[VO_SLOT_02]` `00:06.6–00:11.3`: "盘点员对完冷藏柜库存才惊觉，最昂贵的稳定针剂连续三年每月凭空少两支。" |
| **S03** | `00:12.0–00:18.0` (`6.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_24_fountain_pen_blank_parchment_9x16.png` (`zoom_in 0.12`) | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Fountain pen poised beside torn ledger margin | `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_05_钢笔尖纸面刮擦书写_FountainPenNibScratch.wav` @ `13.0s` | `[VO_SLOT_03]` `00:12.6–00:17.3`: "处方总账的第四十九页被人整张裁去，只留下钢笔墨水渗进下一页的压痕。" |
| **S04** | `00:18.0–00:24.0` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_190_暗夜滴泪红蜡烛光特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Wipe out `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_21_折纸米白羊皮纸菱形闭合_OrigamiParchmentFold_9x16.webm` | `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_03_厚重典籍翻页_HeavyBookPageTurn.wav` @ `18.8s` | `[VO_SLOT_04]` `00:18.6–00:23.3`: "斜光打在压痕上，一串重复了整整十年的旧门牌号，慢慢浮出纸面。" |
| **S05** | `00:24.0–00:30.0` (`6.0s`) | `08_broll_videos_动态自然空镜视频/broll_189_雨窗青瓷热茶袅袅特写_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_13_分子双螺旋遥测线框网格_HelixTelemetryGrid_9x16_4s.mp4` | `tension_build` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_21_热茶注入青瓷杯_HotTeaPourCeladonCup.wav` @ `25.0s` | `[VO_SLOT_05]` `00:24.6–00:29.3`: "那些消失的药并没有流进黑市，而是每个雨夜，都被准确送到了老巷尽头。" |
| **S06** | `00:30.0–00:35.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_16_golden_antique_skeleton_key_9x16.png` (`zoom_in 0.13`) | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Brass key unlocking back-room drawer | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav` @ `32.8s` | `[VO_SLOT_06]` `00:30.6–00:34.8`: "用备用铜匙撬开账台暗格，里面没有赃款，只有一叠按月贴好的汇款回执。" |
| **S07** | `00:35.5–00:42.0` (`6.5s`) | `08_broll_videos_动态自然空镜视频/broll_165_VIP高端病房清晨空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · `lut_113` warm shift + wipe `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_25_磨砂青蓝玻璃百叶遮幕_FrostedCyanGlassLouver_9x16.webm` | `climax_drop` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_07_古董铁钥匙插入转动_AntiqueIronKeyInsertTurn.wav` @ `36.0s` | `[VO_SLOT_07]` `00:36.2–00:41.2`: "原来每一支亏空的药费，早在开单前一天，就被老掌柜用自己的退休金悄悄补齐！" |
| **S08** | `00:42.0–00:48.5` (`6.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_24_vintage_bookstore_aisle_9x16.png` (`zoom_out 0.09`) | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · `lut_113` warm dawn hush + `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_11_鎏金编辑分割线金句显影_GoldEditorialDividerReveal_9x16.webm` | `outro_resolve` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_12_木质抽屉用力推合_WoodenDrawerSlam.wav` @ `43.0s` | `[VO_SLOT_08]` `00:42.6–00:47.8`: "撕掉第四十九页不是为了隐瞒亏空，而是怕受助的人看见账单，再也不肯推门进来。" |
| **S09** | `00:48.5–00:52.0` (`3.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_11_法庭冷峻悬念转场定版卡_CourtroomTensionCard_9x16_3.5s.mp4` | Minimal slate · `preset_19` `LEDGER PAGE 49 · CLOSED` | `outro_resolve` + `mnemonic_18` @ `48.2s` | `[VO_SLOT_09]` `00:48.9–00:51.6`: "真正的善意，从不在账本上留名。" |

---

## 4. Machine-Executable Binding / 自动化渲染引擎对接

Complete `timeline_edit_ready` (`26_` schema v1.0) is bundled in `43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_pack_26_noir_mystery_horology_vertical.json` (`episodes[2]`, `recipe_id: "cat43_script_103"`), validated via `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py --dry-run`.
