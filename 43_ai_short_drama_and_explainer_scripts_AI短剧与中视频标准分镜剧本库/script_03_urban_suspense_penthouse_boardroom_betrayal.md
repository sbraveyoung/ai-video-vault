# Script 03 — Penthouse Boardroom Betrayal / 顶层董事会的背叛

> **Genre / 题材**: Modern Urban Suspense & Mystery (`9:16` Vertical Corporate Thriller)  
> **Runtime / 总时长**: `58.0s` (`11` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — built strictly from empty skyline boardrooms, broken crystal glassware, chess endgames, elevator lobbies, and external `[VO_SLOT]` voice tracks.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：暴雨夜八十八层落地窗后，并购投票倒计时只剩最后七分钟。宽阔的红木会议室空无一人，只有大理石台面上摔碎的高脚杯、停在绝杀一步的残局棋盘，以及电梯厅不断闪烁的直达顶层指示灯。镜头在金蓝冷光与雨夜霓虹间高速切镜，通过三件留在桌面上的微小证物，还原一场提前三周就已完成交割的资本反杀。
- **EN Logline**: Seven minutes before an 88th-floor merger vote, the penthouse boardroom sits eerily empty—save for a shattered wineglass on marble, a wooden chess endgame frozen one move from mate, and a private elevator climbing non-stop. Three inanimate clues expose a betrayal orchestrated three weeks earlier.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_04_都市悬疑112BPM短剧反转阶梯_UrbanSuspense112Stair_30s_9x16.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_104_摩天总裁蓝金商战调_SkyscraperCEOBlueGold.cube` | Intensity `0.80`, deep steel-blue shadows + specular amber highlights |
| Rain Exterior LUT (Shots 06 & 09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_106_雨夜午夜青琥珀霓虹调_RainyMidnightCyanAmber.cube` | Intensity `0.72` |
| Anamorphic Flare | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_01_变形镜头青蓝光斑横扫_AnamorphicCyanStreak_9x16.mp4` | `screen_blend`, opacity `0.38` on Shot 04 & Shot 09 |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` | `overlay_blend`, opacity `0.18` (ultra-clean prestige thriller finish) |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_01_抖音高能爆款黄白粗体描边_9x16.ass` | Gold emphasis on monetary stakes & timestamps |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` (`96 BPM` / `Dm`)
- **Ambience Layers**:
  - High-Altitude Boardroom Air (`-24 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav`
  - Private Elevator Lobby (`-24 dB`, Shots 05 & 08): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_29_modern_elevator_lobby_30s.wav`
  - Acoustic Convolution for `[VO_SLOT]` flashbacks: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_12_crystal_banquet_ballroom_2.70s.wav` (`10%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_85_摩天顶层总裁落地窗夜景_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Tilt upward across 88th-floor skyline glass | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_03_黑金机械虹膜金库解锁_GoldenVaultIris_9x16_3s.mp4` (`screen_blend`, `0.0–2.6s`) | `intro_hook` (`bundle_01`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_08_铜管合成号角澎湃_BrassySynthHornSwell_2s.wav` @ `2.4s` | `[VO_SLOT_01]` `00:00.8–00:04.1` (Crisp executive thriller tone): "晚上八点五十三分，距离百亿股权投票只剩最后七分钟。" |
| **S02** | `00:04.5–00:10.0` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_05_executive_boardroom_skyline_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · `9:16` center-pan gliding down long empty conference table | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_11_财经深蓝鎏金行情板_FinanceNavyGoldPlate_9x16.webm` (`5.0–9.2s`, text: `FLOOR 88 · VOTE QUORUM 0/9`) | Switch -> `dialogue_voice_pocket` + `scape_05` high-rise HVAC hum | `[VO_SLOT_02]` `00:05.0–00:09.5`: "九张董事席位空无一人，但大屏上的股权转让书却显示全票通过。" |
| **S03** | `00:10.0–00:15.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_03_shattered_wineglass_marble_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Snap-in onto dark red spill across white vein marble | `03_transitions_视频转场/trans_103_碎裂玻璃晶格遮罩_VoronoiGlassShard_LumaMatte_9x16.mp4` @ `10.0s` | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav` peak @ `10.0s`; stay `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:10.7–00:15.0`: "庆功酒杯在投票前十分钟就摔碎了，洒出的液体却已经开始风干。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_08_wooden_chess_endgame_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Slow orbit drift over toppled king and knight | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_01_变形镜头青蓝光斑横扫_AnamorphicCyanStreak_9x16.mp4` + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_07_量化金融盘口动量网格_QuantOrderbookWaveGrid_9x16_4s.mp4` (`0.30` screen) | `tension_build` (`drums 0dB`, `bass 0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_07_商业动能推进_CorporateMomentum_110bpm_low_subkick.wav` | `[VO_SLOT_04]` `00:16.1–00:20.4`: "这盘棋根本不是今晚下的——三周前境外离岸账户就已经悄悄吃进了百分之十二的流通股。" |
| **S05** | `00:21.0–00:26.0` (`5.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_29_modern_elevator_lobby_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Vertigo pull along reflective marble elevator lobby | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_alpha_03_五秒黄金留存倒计时条_RetentionTimer5s_9x16.webm` (`21.5–26.0s`) | Hold `tension_build`; swap bed to `scape_29` | `[VO_SLOT_05]` `00:21.6–00:25.5`: "此刻，直达总裁专梯的楼层数字正从地下二层一路跳过所有停靠层。" |
| **S06** | `00:26.0–00:31.5` (`5.5s`) | `08_broll_videos_动态自然空镜视频/broll_124_奢华商务黑金落地窗星芒_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_03_whip_pan_right_snap.json` · Whip-snap across dark gold architectural reflections | `03_transitions_视频转场/trans_08_极速水平甩镜模糊光流_WhipPanBlur_1080p60.mp4` @ `26.0s` | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_07_真空呼啸抽吸反转_WhooshVacuumSuckback_2s.wav` peak @ `26.0s` | `[VO_SLOT_06]` `00:26.7–00:31.0`: "有人以为自己锁死了表决代理权，却不知道副手早把备用公章带进了顶层停机坪。" |
| **S07** | `00:31.5–00:37.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_29_crystal_amber_decanter_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Canted macro push past amber crystal decanter & untouched glass | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_01_对角利刃分屏滑入_DiagonalRazorSplitSlide_9x16_4s.mp4` (`31.5–35.0s`) | `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_09_商业动能推进_CorporateMomentum_110bpm_high_tick_hat.wav` | `[VO_SLOT_07]` `00:32.0–00:36.5`: "酒柜里只倒了一杯威士忌——因为真正的买家，从来就没打算请原董事长坐下谈。" |
| **S08** | `00:37.0–00:42.5` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_20_rooftop_helipad_twilight_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Vertical crop sweeping across twilight helipad lights | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_09_卫星轨道坐标锁定扫描_OrbitalGpsCrosshairSweep_9x16_4s.mp4` (`screen_blend`, `0.45`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav` (`38.5–42.5s`) | `[VO_SLOT_08]` `00:37.6–00:41.9`: "九点整，电子签章生效前的最后十秒，第二份对赌协议突然跳出屏幕。" |
| **S09** | `00:42.5–00:48.5` (`6.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_02_crimson_wax_sealed_envelope_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Hard zoom shock onto counter-clause sealed envelope | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm` (`43.0–47.5s`, text: `CLAUSE 14 · TRIGGERED`) | `climax_drop` (`bundle_01` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_28_金属巨门轰鸣撞击_MetallicTitanBoom_3p5s.wav` @ `42.5s` | `[VO_SLOT_09]` `00:43.2–00:48.0` (Triumphant chill): "背叛者以为赢下了投票，却忘了三年前自己亲手签下的毒丸回购条款。" |
| **S10** | `00:48.5–00:53.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_08_暗夜暴雨霓虹细雨淅沥_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back as rain blurs skyline towers into cold bokeh | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_01_极速光刃闪白冲击套件_LaserBladeFlash_9x16_60fps.mp4` @ `48.5s` | `outro_resolve` (`drums` muted, moody bass + lead tail) | `[VO_SLOT_10]` `00:49.1–00:53.0`: "电梯门打开的瞬间，原本准备宣读胜利的名单，已经换成了新的大股东。" |
| **S11** | `00:53.5–00:58.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_04_暗金宿命反转定格边框_GoldTwistCliffhanger_9x16_4.5s.mp4` | Locked gold twist cliffhanger frame | Endcard caption: `CHAPTER 02 · THE POISON PILL` (`preset_01_抖音高能爆款黄白粗体描边_9x16.ass`) | `outro_resolve` fade-out `1.2s` + final low piano resonance | `[VO_SLOT_11]` `00:54.2–00:57.1`: "下一场董事会，真正的好戏才刚刚开场。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Aspect Handling**: `set_05`, `set_20`, `insert_03`, `insert_08`, `insert_29` are `16:9` high-res plates; apply center-weighted `scale=-2:1920,crop=1080:1920` with `32_` camera curve offsets so vertical framing stays razor sharp with zero stretching.
- **Compiler Pack Binding**: Packaged in `script_pack_01_urban_suspense.json` (`episode_id: "script_03"`).
