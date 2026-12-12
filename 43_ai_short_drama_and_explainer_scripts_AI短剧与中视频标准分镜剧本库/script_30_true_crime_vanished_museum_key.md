# Script 30 — The Vanished Museum Key / 失踪的博物院铜钥

> **Genre / 题材**: True-Crime & Investigative Case Study (`16:9` Widescreen Museum Heist Reconstruction)  
> **Runtime / 总时长**: `116.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — original fictionalized museum security case study built strictly from empty marble rotundas, minimalist gallery halls, antique padlocks, laser depth HUDs, and `[VO_SLOT]` investigative voiceover tracks.

---

## 1. Premise & Structural Arc / 调查档案大纲与结构

- **ZH 档案简述**：闭馆后的新古典大理石博物院，红外警戒幕帘与重量展台全年零误报，却在修缮交接周少了一把开启恒温库房的黄铜主钥——奇妙的是，展厅里没有丢失任何一件展品。复盘小组用激光扫描网格重建了展柜玻璃的微米级反射角，才发现窃贼偷走铜钥并非为了当晚下手，而是为了给七天后的馆藏调包演练“静音开门窗口”。
- **EN Case Study Thesis**: After hours inside a marble museum rotunda, infrared curtains never tripped and no artifact vanished—yet the brass master key to the climate vault disappeared during restoration handoff. Using optical depth grids and gallery floorplans, investigators uncover why a missing key with zero stolen art is the deadliest red flag in museum security.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与纪实质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_119_新古典美术馆石雕灰调_NeoclassicalMuseumStone.cube` | Intensity `0.78`, architectural limestone cool-neutral gallery tone |
| Night Security LUT (Shots 05–08) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube` | Intensity `0.72` |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_06_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_16x9_4s.mp4` | `overlay_blend`, opacity `0.18` |
| Optical Laser Scan HUD | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_18_赛博光学深度激光扫描网_OpticalDepthLaserGrid_16x9_4s.mp4` | `screen_blend`, opacity `0.42` for exhibition hall spatial reconstruction |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` | Sleek museum-dossier captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json` (`100 BPM` / `F#m`)
- **Ambience & Space**:
  - Museum Rotunda Silence (`-23 dB`, signature bed): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav`
  - Steel Climate Vault (`-24 dB`, Shots 07–08): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_18_bank_vault_steel_door_30s.wav`
  - Rotunda Convolution IR (`[VO_SLOT]` security walkthrough): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav` (`9%` subtle architectural sheen).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.0` (`9.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_21_museum_marble_rotunda_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Slow ascent through silent neoclassical rotunda dome | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_22_胶片场记闪光快门定格_FilmShutterSnap_16x9_3s.mp4` (`0.0–2.4s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_14_黑色纪录片石板竖标_NoirDocSlateStrip_16x9.webm` (`2.2–8.2s`, text: `CASE 042 · THE MISSING MASTER KEY`) | `intro_hook` (`bundle_09`) + `scape_21` vast marble hush | `[VO_SLOT_01]` `00:00.9–00:08.3` (Poised security-case narrator): "周二清晨清点展厅，所有珍贵展品一件不少，监控录像也没有一帧异常——唯独恒温藏品库的那把古铜主钥，从值班室铁盒里消失了。" |
| **S02** | `00:09.0–00:19.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_62_极简美术馆白墙胶片质感_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop quiet minimalist exhibition gallery corridor | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_18_赛博光学深度激光扫描网_OpticalDepthLaserGrid_16x9_4s.mp4` (`screen_blend`, `0.42`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:09.8–00:18.2`: "起初馆方以为只是修缮期间不慎遗失，准备三天后直接更换全套锁芯。但安保顾问叫停了换锁——因为没丢展品，恰恰是最反常的信号。" |
| **S03** | `00:19.0–00:29.0` (`10.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_28_antique_brass_padlock_chain_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro inspection of antique brass padlock shackle & keyway | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_02_动态目标框引线标注_TargetBracketCallout_16x9.webm` (`alpha_over`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_01_黑色侦探脉冲_NoirDetective_90bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:19.8–00:28.2`: "专业文物盗窃很少在偷钥匙当晚行动：偷走铜钥只需要配出蜡模复制品，但真正昂贵的情报，是测试馆方发现钥匙失踪后需要几小时才触发二级封锁。" |
| **S04** | `00:29.0–00:39.0` (`10.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_18_bank_vault_steel_door_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Cold steel basement vault door guarding climate archive | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_22_机械金库密码轮解密环_VaultDecryptionWheel_16x9_4s.mp4` (`screen_blend`, `0.45`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:29.8–00:38.2`: "复核地下恒温库房的温湿度曲线，调查员发现了第一条隐蔽线索：周日凌晨一点十二分，库内相对湿度突然下跌了零点六个百分点。" |
| **S05** | `00:39.0–00:49.0` (`10.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_07_青金K线波动趋势动画_CandlestickPulse_16x9_5s.mp4` | Environmental telemetry dip visualization (`loop`) over dark museum monitoring room | Apply `lut_03`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_06_突发新闻绯红强调条_BreakingCrimsonRibbon_16x9.webm` (`39.5–48.0s`, text: `HVAC DELTA · -0.6% RH · 01:12 AM`) | Hold `tension_build` | `[VO_SLOT_05]` `00:39.8–00:48.2`: "空调系统并未报警，因为零点六的波动仍在自动补偿阈值内——然而密闭库房想要跌掉这点湿度，门缝必须至少被推开过二十二秒。" |
| **S06** | `00:49.0–00:59.0` (`10.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_10_locked_antique_iron_chest_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Canted focus on sealed storage crate inside climate vault | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_02_刑侦红线线索节点网_DetectiveRedThreadWeb_16x9_4s.mp4` (`screen_blend`, `0.48`) | `dialogue_voice_pocket` + swap bed -> `scape_18` steel vault hush | `[VO_SLOT_06]` `00:49.8–00:58.2`: "二十二秒不足以搬走任何大型器物，却刚好足够用高精度手持结构光扫完三号展柜里那件未投保的借展瓷器，以便一周内做出一比一赝品。" |
| **S07** | `00:59.0–01:09.0` (`10.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Light beam symbolizing laser-curtain mirror-deflection trick | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_02_对角利刃分屏滑入_DiagonalRazorSplitSlide_16x9_4s.mp4` (`59.0–63.0s`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_02_金属弓弦刮擦攀升_MetallicBowScrapeSwell_2s.wav` @ `67.0s` | `[VO_SLOT_07]` `00:59.8–01:08.2`: "那红外光幕为何毫无反应？答案出奇简单：修缮期间走廊临时架起了反光防尘塑料布，挡住了三号传感器原本该照向门框的斜角光路。" |
| **S08** | `01:09.0–01:19.0` (`10.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_28_courthouse_marble_hallway_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_10_cctv_micro_jitter_lock.json` · Security camera replay perspective of quiet marble passage | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_16_复古VHS水平追踪扫描飘移_VHSTrackingShimmer_16x9_4s.mp4` (`screen_blend`, `0.24`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_11_极速悬念截断爬升_SuspenseRazorCutoffRiser_120bpm_4s.wav` (`75.0–79.0s`) | `[VO_SLOT_08]` `01:09.8–01:18.2`: "安保团队将计就计，对外宣布‘延迟一周换锁’，同时在防尘布后方悄然布设了独立的微震光纤与隐藏气压计。" |
| **S09** | `01:19.0–01:30.0` (`11.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_21_museum_marble_rotunda_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Dramatic return to illuminated rotunda as hidden trap closes | Restore `lut_119`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_06_突发新闻绯红强调条_BreakingCrimsonRibbon_16x9.webm` (`79.5–88.5s`, text: `DAY 07 · SILENT INTERCEPT`) | `climax_drop` (`bundle_09` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_28_金属巨门轰鸣撞击_MetallicTitanBoom_3p5s.wav` @ `79.0s` | `[VO_SLOT_09]` `01:19.8–01:29.2` (Crisp investigative climax): "第七天深夜一点零八分，那把配好的黄铜复制钥匙刚插进锁孔，全馆四道自动防火钢闸同时无声落锁。" |
| **S10** | `01:30.0–01:40.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_62_极简美术馆白墙胶片质感_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Peaceful gallery wall illuminated in daylight after audit upgrade | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_04_历史时间轴脉冲标尺_TimelineScrubberRuler_16x9_4s.mp4` (`screen_blend`) | `dialogue_voice_pocket` (reflective security takeaway) | `[VO_SLOT_10]` `01:30.8–01:39.2`: "这起未遂调包案成了博物馆安防教材里的经典案例：真正脆弱的从不是防盗门厚度，而是修缮施工期被忽略的临时盲区。" |
| **S11** | `01:40.0–01:49.0` (`9.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_21_museum_marble_rotunda_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Slow pull-out framing serene neoclassical skylight | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` closing note | `outro_resolve` (`drums` muted; poised F#m pad decay) | `[VO_SLOT_11]` `01:40.8–01:48.2`: "有时候，零点六的湿度波动，比一百支高清摄像头更早看穿了暗处的脚步。" |
| **S12** | `01:49.0–01:56.0` (`7.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4` | Dual investigative recommendation card (`+2.0s` tail) | Left: `追踪墨迹与纸本线索链` · Right: `来自1974年的短波信号` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_12]` `01:49.8–01:54.8`: "下期档案，我们从放大镜下的纸张纤维与墨水氧化层，拆解一份伪造契约的破绽。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Visual Contrast**: Use crisp architectural daylight neutrality (`lut_119`) for gallery overview shots and cold thriller contrast (`lut_03`) for basement vault & HVAC telemetry analysis (`S05–S08`).
- **Compiler Pack Binding**: Packaged in `script_pack_08_true_crime_investigation.json` (`episode_id: "script_30"`).
