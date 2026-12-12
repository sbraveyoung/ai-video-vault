# Script 83 — The Decoy Velvet Case / 天鹅绒替身珍宝匣

> **Genre**: Heist & Vault Security Thriller (`9:16` · `58.0s` · `11` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_03_wechat_channels_9x16.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_07_case_file_calm_forensic_statement.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_25_动态天平平衡振荡_BalanceScaleEquilibrium_9x16.svg` + `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_05_机械擒纵齿轮组_ClockworkEscapementGears_9x16.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — velvet jewelry trays, auction halls, emerald macro props, antique pocket watches, scale physics, `[VO_SLOT]` cues.

## 1. Premise & Arc / 梗概与结构

- **ZH**：拍卖前夜的贵宾鉴赏室里，两只外观丝毫不差的祖母绿绒面珠宝匣并排摆在重力传感展台上——差重超过零点五克就会立刻锁死玻璃穹罩。十一个精致冷峻的竖屏镜头顺着天平砝码、老式酒店大堂押运箱、微距丝绸裂痕与怀表秒针，拆穿一场把真品藏进“假匣底衬”的灯下黑调包计。
- **EN**: On auction eve, two identical emerald-velvet jewelry cases sit side by side on a 0.5-gram pressure plinth. Eleven velvet-and-gold vertical shots trace balance-scale weights, grand hotel corridors, loose pearl clasps, and a ticking pocket watch to expose a sleight-of-weight swap hiding the real gem inside the decoy lining.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_25_四十五秒短剧悬念绝杀_ShortDramaCliffhanger_45s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_50_黑金高奢珠宝高光_LuxuryBlackGoldJewelry.cube` (`0.76`); Forensic Reveal S08–S10 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_85_丝绒勃艮第戏剧深红质感调_VelvetBurgundyDrama.cube` (`0.70`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` (`0.16`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_35_极简奢品白金字幕_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json` (`100 BPM` / `F#m`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_25_grand_hotel_lobby_30s.wav` (`-25 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_12_crystal_banquet_ballroom_2.70s.wav` (`7%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_12_黑色电影颤音琴悬念刺音_NoirVibraphoneSuspenseSting.wav` @ `53.8s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`11` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`35_`/`37_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `broll_152` Emerald velvet flatlay | `camcurve_07_cinematic_slow_push_in` · `hook_13` Obsidian spotlight + `l3rd_alpha_15` (`LOT 19 · 142.8g`) | `intro_hook` + `foley_16` leather clasp @ `0.6s` | `[VO_SLOT_01]` `00:00.7–00:04.5` (Velvety suspense): "两只外观完全相同的祖母绿绒匣，押运车只带走其中一只——可真正昂贵的，偏偏留在了桌上。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `plate_17` Emerald velvet flatlay still | `camcurve_09_macro_focus_drift_float` · Pressure plinth tolerance readout `±0.50g` | `dialogue_voice_pocket` + `foley_18` balance scale clink @ `6.4s` | `[VO_SLOT_02]` `00:05.6–00:09.9`: "压电传感展台的报警阈值精确到零点五克，普通沙袋替代法在第一秒就会触发红色锁死。" |
| **S03** | `00:10.5–00:16.0` (`5.5s`) | `broll_187` Glowing jade treasure box | `camcurve_06_heartbeat_double_pulse_zoom` · `46_/box_alpha_11` gold divider reveal; wipe `alpha_trans_05` crimson velvet | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:11.1–00:15.4`: "于是窃贼提前七天定制了一枚配重完全一致的替身匣，连黄铜搭扣的氧化色泽都一模一样。" |
| **S04** | `00:16.0–00:21.5` (`5.5s`) | `set_25` Grand hotel lobby evening | `camcurve_23_smooth_kenburns_diag_tl_br` · Post-wipe `alpha_trans_05` crimson curtains; silent marble transit | `tension_build` + `foley_49` marble steps @ `17.4s` | `[VO_SLOT_04]` `00:16.6–00:20.9`: "晚宴铃响前四分钟，两辆一模一样的镀金推车在酒店大堂转角错身而过，停顿不到两秒。" |
| **S05** | `00:21.5–00:27.0` (`5.5s`) | `broll_54` Crystal chandelier banquet hall | `camcurve_12_drone_orbital_glide` · Chandelier glare masks cabinet switch | `tension_build` | `[VO_SLOT_05]` `00:22.1–00:26.4`: "安保队护送那只贴满火漆封条的“真匣”进了装甲车，甚至还当场复核了电子秤上的克数。" |
| **S06** | `00:27.0–00:32.5` (`5.5s`) | `38_/era_07` 1920s stained-glass salon | `camcurve_01_docu_handheld_breathe` · Archive comparison room; `hud_alpha_01` target bracket on velvet seam | `tension_build` + `foley_37` silk rustle @ `28.2s` | `[VO_SLOT_06]` `00:27.6–00:31.9`: "可他们忽略了一个细节：真正被留在鉴赏室里的“空样品匣”，丝绒衬垫比原厂厚了两毫米。" |
| **S07** | `00:32.5–00:38.0` (`5.5s`) | `broll_185` Pocket watch on velvet | `camcurve_02_suspense_dolly_zoom_vertigo` · `riser_18` truth reveal cutoff @ `35.8s` | `tension_build` + `riser_18` reveal riser @ `35.8s` | `[VO_SLOT_07]` `00:33.1–00:37.3`: "就在装甲车驶出街口的同一刻，鉴赏室的清点员随手掀开了样品匣内层绒布——" |
| **S08** | `00:38.0–00:43.5` (`5.5s`) | `27_/insert_04` Glowing jade box macro | `camcurve_14_crash_zoom_punch_in` · `lut_85` burgundy drama + `l3rd_alpha_05` (`HIDDEN LINING · VERIFIED`); wipe `alpha_trans_09` | `climax_drop` + `foley_17` antique chest creak @ `38.5s` | `[VO_SLOT_08]` `00:38.6–00:42.9` (Reveal peak): "底板夹层里静静躺着真正的压轴藏品，而押运车拉走的只是三块配重铅片！" |
| **S09** | `00:43.5–00:48.5` (`5.0s`) | `27_/insert_18` Spilled pearls on silk | `camcurve_13_dutch_angle_tension_tilt` · Post-wipe `alpha_trans_09` liquid gold ribbon; broken clasp clue | `climax_drop` + `foley_38` pearl bounce @ `44.2s` | `[VO_SLOT_09]` `00:44.1–00:47.9`: "根本没人打算在重兵把守的路上动手——只要等天亮把“样品空匣”当作废箱清出酒店就行。" |
| **S10** | `00:48.5–00:53.5` (`5.0s`) | `set_17` Luxury vault walk-in closet | `camcurve_08_cinematic_slow_pull_out` · `lut_85` darkened showcase lights click off one by one | `outro_resolve` + `foley_14` brass lid snap @ `49.6s` | `[VO_SLOT_10]` `00:49.1–00:52.8`: "可惜装卸清单上多写了一行零点三克的毛重误差，把这场天衣无缝的戏拦在了门前。" |
| **S11** | `00:53.5–00:58.0` (`4.5s`) | `bumper_04` Gold twist cliffhanger | Locked slate · `preset_35` `FINALE · ROOFTOP EXTRACTION` | `outro_resolve` + `mnemonic_12` @ `53.8s` | `[VO_SLOT_11]` `00:54.1–00:57.2`: "下个镜头，去顶楼停机坪截住真正的收件人。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_21_heist_vault_security_thrillers.json` (`episode_id: "script_83"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_83",
  "title_zh": "天鹅绒替身珍宝匣",
  "title_en": "The Decoy Velvet Case",
  "genre": "heist_vault_security_thrillers",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.3, "fade_out": 0.8},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_50_黑金高奢珠宝高光_LuxuryBlackGoldJewelry.cube", "intensity": 0.76, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_152_竖屏高定祖母绿绒面珠宝俯拍扫光_9x16_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S02", "path": "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/plate_17_高定暗绿绒面珠宝俯拍展盘_EmeraldVelvetFlatlay_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.08},
    {"id": "S03", "path": "08_broll_videos_动态自然空镜视频/broll_187_微光碧玉珍宝匣特写_9x16_6s.mp4", "duration": 5.5, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_05_深红丝绒剧院幕布_CrimsonVelvetCurtains_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_25_grand_hotel_lobby_16x9.png", "duration": 5.5, "ken_burns": "pan_right", "zoom_amount": 0.08},
    {"id": "S05", "path": "08_broll_videos_动态自然空镜视频/broll_54_豪门水晶灯宴会金箔庆典_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S06", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_07_1920s_stained_glass_gramophone_salon_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.09},
    {"id": "S07", "path": "08_broll_videos_动态自然空镜视频/broll_185_天鹅绒古董怀表特写_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S08", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_04_glowing_jade_treasure_box_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.14, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_85_丝绒勃艮第戏剧深红质感调_VelvetBurgundyDrama.cube", "intensity": 0.7, "stage": "pre_overlays"}, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_09_液态拉丝鎏金缎带_LiquidGoldRibbonSweep_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S09", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_18_spilled_pearl_necklace_silk_9x16.png", "duration": 5.0, "ken_burns": "pan_left", "zoom_amount": 0.1, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_85_丝绒勃艮第戏剧深红质感调_VelvetBurgundyDrama.cube", "intensity": 0.7, "stage": "pre_overlays"}},
    {"id": "S10", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_17_luxury_walkin_closet_9x16.png", "duration": 5.0, "ken_burns": "zoom_out", "zoom_amount": 0.08, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_85_丝绒勃艮第戏剧深红质感调_VelvetBurgundyDrama.cube", "intensity": 0.7, "stage": "pre_overlays"}},
    {"id": "S11", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_04_暗金宿命反转定格边框_GoldTwistCliffhanger_9x16_4.5s.mp4", "duration": 4.5, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_13_黑曜石聚光灯高奢升台_ObsidianSpotlightPodium_9x16_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.5, "opacity": 0.48},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm", "mode": "auto", "start": 0.8, "duration": 3.8, "opacity": 0.9},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_11_鎏金编辑分割线金句显影_GoldEditorialDividerReveal_9x16.webm", "mode": "auto", "start": 11.2, "duration": 4.2, "opacity": 0.9},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_01_动态目标框引线标注_TargetBracketCallout_9x16.webm", "mode": "auto", "start": 27.6, "duration": 4.2, "opacity": 0.85},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm", "mode": "auto", "start": 38.5, "duration": 4.2, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_harmony_pad.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.35, "fade_out": 1.1},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_09_true_crime_investigation_100bpm_Fsharpm_drums.wav", "loop": true, "gain_db": -17.0, "fade_in": 0.35, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_25_grand_hotel_lobby_30s.wav", "loop": true, "gain_db": -25.0, "fade_in": 0.4, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_16_真皮公文包黄铜扣合_LeatherBriefcaseBrassClasps.wav", "at": 0.6, "align_peak": true, "gain_db": -11.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_18_黄铜天平砝码轻碰_BrassBalanceScaleClink.wav", "at": 6.4, "align_peak": true, "gain_db": -11.5},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav", "at": 35.8, "align_peak": true, "gain_db": -10.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_17_古董木箱吱呀开启_AntiqueChestCreakOpen.wav", "at": 38.5, "align_peak": true, "gain_db": -10.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_38_珍珠项链崩断弹落木面_PearlNecklaceSnapBounceWood.wav", "at": 44.2, "align_peak": true, "gain_db": -11.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_12_黑色电影颤音琴悬念刺音_NoirVibraphoneSuspenseSting.wav", "at": 53.8, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_35_极简奢品白金字幕_9x16.ass", "box_bg": false}
}
```
