# Script 84 — Rooftop Helipad Extraction Countdown / 暮色停机坪撤离倒计时

> **Genre**: Heist & Vault Security Thriller (`9:16` · `52.0s` · `10` Shots · `30 fps` · `1080×1920`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_09_youtube_shorts_9x16.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_16_cinematic_trailer_suspense_cut.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_02_三二一几何爆点徽章_CountdownBurstBadge.json` + `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_29_全息战术雷达扫描_HolographicRadarSweep_9x16.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — rooftop helipads, skyscraper curtain walls, twilight storms, radar locks, vintage pocket watches, `[VO_SLOT]` cues.

## 1. Premise & Arc / 梗概与结构

- **ZH**：暴雨雷云压向五十八层摩天楼顶，停机坪红色信标灯在狂风中亮起最后六十秒撤离窗口。十个肾上腺素飙升的竖屏镜头交替剪辑黄昏转暗夜的玻璃幕墙、高速电梯顶层闸机、暴雨高空俯拍与停机坪无线电频谱，直到倒计时归零那一秒，起飞的却是一架空舱诱饵机。
- **EN**: Storm cells bear down on a fifty-eighth-floor helipad as perimeter beacons flash the final sixty-second extraction window. Ten kinetic vertical shots intercut dusk-to-storm curtain walls, rooftop wind shear, orbital radar locks, and ticking chronometers—until zero hour reveals the ascending aircraft is an unmanned decoy.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_24_渐快节拍调制高潮_Accelerando90to140Climax_30s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_16_史诗大片预告成套配乐包_EpicTrailerKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_118_暮色天台品红靛蓝调_TwilightRooftopMagentaIndigo.cube` (`0.78`); Storm S07–S09 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_106_雨夜午夜青琥珀霓虹调_RainyMidnightCyanAmber.cube` (`0.74`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` (`0.18`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_07_悬疑惊悚红黑冲击标题_9x16.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` (`96 BPM` / `Dm`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_20_rooftop_helipad_twilight_30s.wav` (`-23 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` (`6%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_13_管弦低音铜管悬崖收束_OrchestralLowBrassCliffhangerCadence.wav` @ `48.2s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`10` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`35_`/`37_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.0` (`5.0s`) | `broll_182` Rooftop helipad twilight | `camcurve_12_drone_orbital_glide` · `hook_alpha_01` 3-2-1 neon countdown + `l3rd_alpha_05` (`T-MINUS 00:52 · PAD H1`) | `intro_hook` + `foley_60` rooftop wind gust @ `0.4s` | `[VO_SLOT_01]` `00:00.6–00:04.5` (Urgent low brass): "五十八层天台信标灯闪烁红光，雷暴前沿只留给这架撤离机不到一分钟起飞窗口。" |
| **S02** | `00:05.0–00:10.0` (`5.0s`) | `set_20` Helipad twilight wide plate | `camcurve_02_suspense_dolly_zoom_vertigo` · `hud_09` orbital GPS crosshair lock | `dialogue_voice_pocket` + `foley_72` radar ping @ `6.0s` | `[VO_SLOT_02]` `00:05.6–00:09.5`: "地库出口已被全部封锁，所有追踪频道都把坐标死死钉在了这块直径二十米的混凝土停机坪。" |
| **S03** | `00:10.0–00:15.5` (`5.5s`) | `broll_135` Skyscraper dusk to cyber night | `camcurve_20_dramatic_reveal_tilt_up` · Curtain wall shifting to neon storm; wipe `alpha_trans_35` obsidian bars | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:10.6–00:14.9`: "暮色在十秒内被铅灰积雨云吞没，高速客梯的数字却停在五十五层再没跳动。" |
| **S04** | `00:15.5–00:21.0` (`5.5s`) | `broll_85` Executive penthouse night glass | `camcurve_01_docu_handheld_breathe` · Post-wipe `alpha_trans_35`; `46_/box_alpha_17` toast (`ROTOR RPM · 94%`) | `tension_build` + `foley_47` latch click @ `16.8s` | `[VO_SLOT_04]` `00:16.1–00:20.4`: "顶层落地窗外暴雨如注，自动航电系统已按预设时标点火，旋翼气流卷起满地积水。" |
| **S05** | `00:21.0–00:26.5` (`5.5s`) | `turn_37` Vintage pocket watch 360 | `camcurve_06_heartbeat_double_pulse_zoom` · `hud_alpha_15` top compass heading tape | `tension_build` + `foley_15` mechanical wind tick @ `22.2s` | `[VO_SLOT_05]` `00:21.6–00:25.9`: "还剩二十五秒，防爆楼梯间的铁闸门被推开半掌，冷风裹着金属回声灌进走廊。" |
| **S06** | `00:26.5–00:32.0` (`5.5s`) | `broll_41` Storm rain skyline aerial | `camcurve_13_dutch_angle_tension_tilt` · `riser_14` siren critical cutoff @ `29.6s` | `tension_build` + `riser_14` siren cutoff @ `29.6s` | `[VO_SLOT_06]` `00:27.1–00:31.4`: "城市高空电闪雷鸣，探照灯齐刷刷锁定起飞航线，指挥台下令全频段拦截！" |
| **S07** | `00:32.0–00:37.5` (`5.5s`) | `broll_100` Cyber neon rain light pillars | `camcurve_14_crash_zoom_punch_in` · `lut_106` cyan-amber rain + `hud_alpha_17` warning frame; wipe `alpha_trans_11` | `climax_drop` + `riser_27` braaam impact @ `32.3s` | `[VO_SLOT_07]` `00:32.6–00:36.9` (Climactic twist): "零秒！机身离地冲进雨幕——可热成像镜头扫过驾驶舱，舱内空无一人，全程自动巡航！" |
| **S08** | `00:37.5–00:42.5` (`5.0s`) | `38_/era_01` Rainy old tram street night | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_11` obsidian tiles; street-level quiet rain | `climax_drop` + `foley_77` car door thud @ `38.6s` | `[VO_SLOT_08]` `00:38.1–00:41.9`: "就在全部防线抬头盯紧天空时，老电车街角的普通黑色轿车轻轻合上车门，汇入夜雨。" |
| **S09** | `00:42.5–00:47.5` (`5.0s`) | `broll_87` Foggy underground parking deck | `camcurve_08_cinematic_slow_pull_out` · `lut_106` empty parking stall echoes | `outro_resolve` + `foley_53` concrete echo @ `43.8s` | `[VO_SLOT_09]` `00:43.1–00:46.9`: "价值百万的停机坪倒计时，从头到尾只是替地面那三分钟红绿灯买的门票。" |
| **S10** | `00:47.5–00:52.0` (`4.5s`) | `bumper_09` Vertical next episode outro | Locked slate · `preset_07` `HEIST ARCHIVE COMPLETE` | `outro_resolve` + `mnemonic_13` @ `48.2s` | `[VO_SLOT_10]` `00:48.1–00:51.2`: "抬起头看戏的人，永远追不上往楼下走的人。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_21_heist_vault_security_thrillers.json` (`episode_id: "script_84"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_84",
  "title_zh": "暮色停机坪撤离倒计时",
  "title_en": "Rooftop Helipad Extraction Countdown",
  "genre": "heist_vault_security_thrillers",
  "canvas": {"width": 1080, "height": 1920, "fps": 30, "aspect_ratio": "9:16"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.25, "fade_out": 0.75},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_118_暮色天台品红靛蓝调_TwilightRooftopMagentaIndigo.cube", "intensity": 0.78, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_182_暮色摩天楼顶直升机停机坪_16x9_6s.mp4", "duration": 5.0, "loop": true},
    {"id": "S02", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_20_rooftop_helipad_twilight_16x9.png", "duration": 5.0, "ken_burns": "zoom_in", "zoom_amount": 0.1},
    {"id": "S03", "path": "08_broll_videos_动态自然空镜视频/broll_135_同机位延时摩天楼黄昏转赛博雨夜_9x16_6s.mp4", "duration": 5.5, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_35_极速动感黑曜石竖条扫屏_MotionBlurObsidianBars_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "08_broll_videos_动态自然空镜视频/broll_85_摩天顶层总裁落地窗夜景_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S05", "path": "13_3d_turntables_3D模型动态旋转视频/turn_37_复古怀表360旋转_9x16_1080x1920.mp4", "duration": 5.5, "loop": true},
    {"id": "S06", "path": "08_broll_videos_动态自然空镜视频/broll_41_暗夜暴雨城市俯瞰雨丝_9x16_6s.mp4", "duration": 5.5, "loop": true},
    {"id": "S07", "path": "08_broll_videos_动态自然空镜视频/broll_100_赛博霓虹暗巷矩阵光柱雨_9x16_6s.mp4", "duration": 5.5, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_106_雨夜午夜青琥珀霓虹调_RainyMidnightCyanAmber.cube", "intensity": 0.74, "stage": "pre_overlays"}, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_11_黑曜石板岩几何瓷砖瀑布_ObsidianSlateTileCascade_9x16.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S08", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_01_1930s_shanghai_rainy_tram_street_9x16.png", "duration": 5.0, "ken_burns": "zoom_in", "zoom_amount": 0.09, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_106_雨夜午夜青琥珀霓虹调_RainyMidnightCyanAmber.cube", "intensity": 0.74, "stage": "pre_overlays"}},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_87_悬疑雾夜暗黑地下车库_9x16_6s.mp4", "duration": 5.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_106_雨夜午夜青琥珀霓虹调_RainyMidnightCyanAmber.cube", "intensity": 0.74, "stage": "pre_overlays"}},
    {"id": "S10", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_09_抖音竖屏下集预告双框片尾_DouyinNextEpOutro_9x16_4s.mp4", "duration": 4.5, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_alpha_01_霓虹321圆形倒计时环_NeonCountdown321_9x16.webm", "mode": "auto", "start": 0.0, "duration": 3.0, "opacity": 0.85},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_05_突发新闻绯红强调条_BreakingCrimsonRibbon_9x16.webm", "mode": "auto", "start": 0.7, "duration": 3.8, "opacity": 0.9},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_09_卫星轨道坐标锁定扫描_OrbitalGpsCrosshairSweep_9x16_4s.mp4", "mode": "auto", "start": 5.4, "duration": 4.2, "opacity": 0.5},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_17_暖调通知浮窗下滑提示条_WarmNotificationToast_9x16.webm", "mode": "auto", "start": 16.0, "duration": 4.2, "opacity": 0.9},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_15_顶部航向罗盘标尺条_CompassHeadingTapeHud_9x16.webm", "mode": "auto", "start": 21.5, "duration": 4.4, "opacity": 0.85},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_17_战术警示脉冲边框_TacticalWarningFrame_9x16.webm", "mode": "auto", "start": 32.2, "duration": 4.6, "opacity": 0.85}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_harmony_pad.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.3, "fade_out": 1.0},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_drums.wav", "loop": true, "gain_db": -16.0, "fade_in": 0.3, "fade_out": 0.9},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_20_rooftop_helipad_twilight_30s.wav", "loop": true, "gain_db": -23.0, "fade_in": 0.4, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_60_寒风呼啸掠过木檐_WindHowlingGustWoodenEaves.wav", "at": 0.4, "align_peak": true, "gain_db": -11.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_72_雷达声呐单次脉冲滴声_RadarSonarSinglePing.wav", "at": 6.0, "align_peak": true, "gain_db": -11.0},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_14_警报合成器临界截断_SirenSynthCriticalCutoff_120bpm_4s.wav", "at": 29.6, "align_peak": true, "gain_db": -10.5},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav", "at": 32.3, "align_peak": true, "gain_db": -9.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_77_轿车钢门扎实闷响关闭_SteelCarDoorSolidThudShut.wav", "at": 38.6, "align_peak": true, "gain_db": -11.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_13_管弦低音铜管悬崖收束_OrchestralLowBrassCliffhangerCadence.wav", "at": 48.2, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_07_悬疑惊悚红黑冲击标题_9x16.ass", "box_bg": false}
}
```
