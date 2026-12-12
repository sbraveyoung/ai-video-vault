# Script 65 — Secret Inside the Music Box Cylinder / 八音盒黄铜滚筒暗码

> **Genre**: Antique Appraisal & Treasure Provenance (`9:16` · `52.0s` · `10` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_06_xiaohongshu_9x16.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_03_republican_era_low_register_story.md`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — brass music-box mechanisms, 1920s period workshops, antique pocket watches, `[VO_SLOT]` cues.

## 1. Premise & Arc / 梗概与结构

- **ZH**：拍卖行预展角角落里一只看似普通的 1920 年代黄铜滚筒八音盒，本只按杂项摆件估价。可在老钟表作坊放大镜下，两枚被刻意锉平的钢梳音齿在特定节拍故意停顿，竟与底座夹层里的旧钢印互为密码，指向一只尘封百年的老银行金库保管箱。
- **EN**: Consigned as an ordinary 1920s parlor curio, a rosewood-and-brass cylinder music box hides a surprise under the clockmaker's loupe: two deliberately filed comb teeth pause on exact intervals, encoding a vault dial combination stamped under the baseplate. Ten vertical shots turn tactile horology clues into a provenance thriller.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_21_三拍华尔兹复古漫摇_Waltz34CinematicSway_30s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_122_古董旧书店琥珀暖影调_AntiqueBookstoreAmber.cube` (`0.74`); Macro S06–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_129_微距悬疑烛光暗暖调_MacroMysteryCandlelight.cube` (`0.72`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` (`overlay_blend`, `0.18`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_27_民国旧报复古铅字_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json` (`80 BPM` / `Am`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_24_vintage_bookstore_aisle_30s.wav` (`-25 dB`), `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_18_bank_vault_steel_door_30s.wav`, IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav` (`7%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_47_温柔八音盒五音安眠收束_GentleMusicBoxLullaby5NoteResolve.wav` @ `47.8s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`10` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`35_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `broll_200` Brass music-box cylinder | `camcurve_09_macro_focus_drift_float` · `hook_03` + `l3rd_alpha_15` (`LOT #1928 · BRASS CYLINDER`) | `intro_hook` + `foley_75` music box pluck @ `0.5s` | `[VO_SLOT_01]` `00:00.6–00:04.5` (Intimate collector tone): "这只差点按杂项清仓的百年八音盒，上满发条后，每次转到第七小节都会漏掉两个音。" |
| **S02** | `00:05.0–00:10.5` (`5.5s`) | `era_broll_04` 1920s gramophone salon | `camcurve_07_cinematic_slow_push_in` · Vintage stained-glass parlor provenance context | `dialogue_voice_pocket` + `foley_15` wind tick @ `6.4s` | `[VO_SLOT_02]` `00:05.5–00:10.0`: "最初送拍人以为只是年久断齿，可把黄铜滚筒拆上台灯，真相立刻反转。" |
| **S03** | `00:10.5–00:16.0` (`5.5s`) | `insert_32` Brass cylinder pins macro | `camcurve_02_suspense_dolly_zoom_vertigo` · `camfx_alpha_07` focus peaking; wipe `alpha_trans_37` | `dialogue_voice_pocket` + `foley_18` brass clink @ `12.1s` | `[VO_SLOT_03]` `00:11.0–00:15.4`: "那两处空拍根本不是自然崩断，而是工匠用极细油石手工锉平的精准休止位。" |
| **S04** | `00:16.0–00:21.5` (`5.5s`) | `era_04` Brass clockmaker workshop | `camcurve_23_smooth_kenburns_diag_tl_br` · Post-wipe `alpha_trans_37` Art Deco gold arch | `tension_build` + `riser_09` clockwork swell @ `19.2s` | `[VO_SLOT_04]` `00:16.6–00:21.0`: "按老钟表匠的校验法把滚筒针点拓印在坐标纸上，休止格恰好组成三组两位数间隔。" |
| **S05** | `00:21.5–00:26.5` (`5.0s`) | `broll_185` Antique pocket watch | `camcurve_09_macro_focus_drift_float` · `box_alpha_11` (`KEY GAP · 14 - 38 - 07`) | `tension_build` + `foley_14` brass lid snap @ `22.8s` | `[VO_SLOT_05]` `00:22.1–00:26.0`: "十四、三十八、零七——这组节拍间距不是曲谱记号，而是旧式机械转盘锁刻度。" |
| **S06** | `00:26.5–00:32.0` (`5.5s`) | `insert_16` Antique skeleton key | `camcurve_06_heartbeat_double_pulse_zoom` · `lut_129` warm candle mystery contrast | `tension_build` + `foley_17` antique chest creak @ `27.8s` | `[VO_SLOT_06]` `00:27.1–00:31.5`: "撬开八音盒胡桃木底板夹层，暗槽里果然卧着一枚蚀刻行号的铜质副钥匙。" |
| **S07** | `00:32.0–00:37.5` (`5.5s`) | `era_19` Vintage marble bank hall | `camcurve_12_drone_orbital_glide` · Center vertical glide across brass bank counters | `climax_drop` + `foley_10` vault wheel latch @ `33.0s` | `[VO_SLOT_07]` `00:32.6–00:37.0` (Awe): "原来一九二八年老行长迁居前，把家族地契存进外滩旧金库，密码就藏在女儿的八音盒里。" |
| **S08** | `00:37.5–00:42.5` (`5.0s`) | `set_18` Heavy steel bank vault door | `camcurve_14_crash_zoom_punch_in` · `box_alpha_05` newspaper archive highlight | `climax_drop` + `foley_79` hydraulic disengage @ `38.6s` | `[VO_SLOT_08]` `00:38.1–00:42.0`: "近百年里没人察觉这两声走音，直到今天鉴宝台重新听懂了这枚滚筒的低语。" |
| **S09** | `00:42.5–00:47.5` (`5.0s`) | `broll_200` Music box warm golden glow | `camcurve_08_cinematic_slow_pull_out` · `preset_27` provenance appraisal verdict | `outro_resolve` (`drums muted`) | `[VO_SLOT_09]` `00:43.0–00:47.0`: "真正的古董价值从不只在材质年份，而在器物替历史保管的那一段秘密。" |
| **S10** | `00:47.5–00:52.0` (`4.5s`) | `bumper_02` Black gold luxury chapter | Locked appraisal slate · `NEXT APPRAISAL · KINTSUGI FORENSICS` | `outro_resolve` + `mnemonic_47` @ `47.8s` | `[VO_SLOT_10]` `00:48.2–00:51.2`: "下一件送鉴器物，是带着金缮裂纹的宋代青瓷瓶。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_17_antique_appraisal_provenance.json` (`episode_id: "script_65"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_65",
  "title_zh": "八音盒黄铜滚筒暗码",
  "title_en": "Secret Inside the Music Box Cylinder",
  "genre": "antique_appraisal_provenance",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.35, "fade_out": 0.8},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_122_古董旧书店琥珀暖影调_AntiqueBookstoreAmber.cube", "intensity": 0.74, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_200_精密黄铜八音盒滚筒机芯特写_16x9_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S02", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_04_1920s_gramophone_salon_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S03", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_32_brass_music_box_cylinder_16x9.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.12, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_37_装饰艺术金蓝同心扇拱闭合_ArtDecoGoldNavyArch_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_04_antique_brass_clockmaker_workshop_16x9.png", "duration": 5.5, "ken_burns": "pan_right", "zoom_amount": 0.08},
    {"id": "S05", "path": "08_broll_videos_动态自然空镜视频/broll_185_天鹅绒古董怀表特写_9x16_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S06", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_16_golden_antique_skeleton_key_9x16.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.12, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_129_微距悬疑烛光暗暖调_MacroMysteryCandlelight.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S07", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_19_vintage_marble_bank_hall_brass_16x9.png", "duration": 5.5, "ken_burns": "zoom_in", "zoom_amount": 0.09, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_129_微距悬疑烛光暗暖调_MacroMysteryCandlelight.cube", "intensity": 0.72, "stage": "pre_overlays"}},
    {"id": "S08", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_18_bank_vault_steel_door_16x9.png", "duration": 5.0, "ken_burns": "zoom_in", "zoom_amount": 0.1},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_200_精密黄铜八音盒滚筒机芯特写_16x9_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S10", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_02_黑金流光高奢章节卡_BlackGoldChapter_9x16_4s.mp4", "duration": 4.5, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_03_黑金机械虹膜金库解锁_GoldenVaultIris_9x16_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.4, "opacity": 0.52},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm", "mode": "auto", "start": 0.8, "duration": 3.8, "opacity": 0.9},
    {"path": "32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_alpha_07_微距对焦峰值四角取景框_MacroFocusPeakingBrackets_9x16.webm", "mode": "auto", "start": 10.8, "duration": 4.8, "opacity": 0.85},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_11_鎏金编辑分割线金句显影_GoldEditorialDividerReveal_9x16.webm", "mode": "auto", "start": 22.0, "duration": 4.2, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_harmony_pad.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_02_historical_palace_drama_80bpm_Am_drums.wav", "loop": true, "gain_db": -17.0, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_24_vintage_bookstore_aisle_30s.wav", "loop": true, "gain_db": -25.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_75_古董八音盒金属拨片乐句_AntiqueMusicBoxPluckPhrase.wav", "at": 0.5, "align_peak": true, "gain_db": -10.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_17_古董木箱吱呀开启_AntiqueChestCreakOpen.wav", "at": 27.8, "align_peak": true, "gain_db": -11.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_10_金库钢轮旋钮卡扣_VaultSteelWheelSpinLatch.wav", "at": 33.0, "align_peak": true, "gain_db": -10.5},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_47_温柔八音盒五音安眠收束_GentleMusicBoxLullaby5NoteResolve.wav", "at": 47.8, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_27_民国旧报复古铅字_9x16.ass", "box_bg": false}
}
```
