# Script 92 — Tectonic Seismic Wave Propagation / 地壳板块构造与地震纵横波传播

> **Genre**: Climate, Oceanography & Earth-Science Explainer (`16:9` · `138.0s` · `12` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_08_bilibili_16x9_4k60.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_18_hardcore_tech_principle_teardown.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_12_心跳地震示波脉冲_OscilloscopePulseTrace_16x9.svg` + `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_28_历史时间轴里程碑脉冲_TimelineMilestonePulse_16x9.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — volcanic fissures, red-rock sedimentary canyons, seismic sonar HUDs, scientific virtual sets, `[VO_SLOT]` cues.

## 1. Premise & Arc / 科普纪录大纲与结构

- **ZH**：人类至今钻探最深的地井也不过十二公里，连地球半径的千分之二都不到，那我们凭什么确认地核外层是液态铁镍？十二个硬核宽银幕地质镜头穿越熔岩裂隙、红岩沉积层理、地震双频示波器与台网拓扑，讲清 P 波纵波、S 波横波的液态盲区，以及地震预警系统为何能抢在破坏波抵达前发出几十秒倒计时。
- **EN**: Humanity's deepest borehole reaches just 12 km—less than 0.2% of Earth's radius—yet geophysicists map the molten outer core with precision. Twelve widescreen geology shots move across volcanic rifts, stratified red canyons, dual-channel seismic oscilloscopes, and sensor topologies to show how P-waves, S-wave shadow zones, and early-warning networks read our planet's interior.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_18_财经科普105BPM精密数据时钟_Finance105ClockGrid_60s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_83_撒哈拉琥珀沙尘炙热电影调_SaharaAmberDust.cube` (`0.72`); Deep Core S06–S09 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube` (`0.70`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` (`0.16`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_38_纪录片双语底条规范_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json` (`112 BPM` / `Gm`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_18_bank_vault_steel_door_30s.wav` (`-25 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_11_subway_tunnel_2.40s.wav` (`8%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_40_权威新闻室低鼓与钟声标识_AuthorityNewsroomLowTomBellSignature.wav` @ `130.8s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`12` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`22_`/`35_`/`37_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`33_`/`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:11.5` (`11.5s`) | `broll_23` Volcanic lava crust cracks | `camcurve_05_seismic_impact_trauma_shake` · `hook_28` Volcanic surge + `l3rd_alpha_22` (`SEISMOLOGY · EARTH X-RAY`) | `intro_hook` + `foley_56` stone slab grind @ `0.6s` | `[VO_SLOT_01]` `00:00.8–00:10.7` (Grounded tectonic weight): "我们脚下六千三百公里深处无法用肉眼看见，但每一次地壳断层错动，都会替地球拍下一张穿透星球的声波断层片。" |
| **S02** | `00:11.5–00:23.0` (`11.5s`) | `broll_32` Red rock canyon sunlit strata | `camcurve_12_drone_orbital_glide` · Tectonic uplift exposed across sedimentary cliffs | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:12.1–00:22.2`: "岩石圈并非铁板一块，而是由七大板块与数十块微板块拼合，地幔对流以每年几厘米的速度默默推挤着它们。" |
| **S03** | `00:23.0–00:34.5` (`11.5s`) | `nat_55` Canyon stratified rock plate | `camcurve_23_smooth_kenburns_diag_tl_br` · Elastic rebound energy storage; wipe `alpha_trans_34` terracotta bronze wall | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:23.6–00:33.7`: "断层带岩石相互咬死几十年甚至数百年，弹性应变能像被反复拉满的钢弓，直到摩擦力再也撑不住的那一瞬间。" |
| **S04** | `00:34.5–00:46.5` (`12.0s`) | `broll_93` Glowing magma fissure veins | `camcurve_05_seismic_impact_trauma_shake` · Post-wipe `alpha_trans_34`; `46_/box_alpha_16` (`P-WAVE · S-WAVE · SURFACE`) | `tension_build` + `riser_28` titan boom @ `35.0s` | `[VO_SLOT_04]` `00:35.2–00:45.7`: "断层瞬间错动释放出两股性格迥异的体波：率先冲出的是压缩拉伸的 P 纵波，每秒可奔袭六到八公里。" |
| **S05** | `00:46.5–00:58.5` (`12.0s`) | `broll_112` Bridge monochrome seismic trace | `camcurve_07_cinematic_slow_push_in` · `hud_16` dual-channel seismic sonar spectrum overlay | `tension_build` + `foley_73` telemetry beep @ `47.5s` | `[VO_SLOT_05]` `00:47.1–00:57.7`: "紧随其后的 S 横波速度几乎慢了一半，但它上下左右剧烈剪切摇晃，恰恰是建筑结构最难承受的破坏主力。" |
| **S06** | `00:58.5–01:10.5` (`12.0s`) | `mbg_42` Topographic contour wave map | `camcurve_19_micro_breathing_interview_lock` · `lut_116` cold steel; P vs S arrival time gap calculation | `tension_build` | `[VO_SLOT_06]` `00:59.1–01:09.7`: "正是这几秒到几十秒的时差，造就了现代地震预警：震中台站一旦抓住无害的 P 波，无线电光速通知外围城市提前避险。" |
| **S07** | `01:10.5–01:22.5` (`12.0s`) | `vset_04` Holo science ring studio | `camcurve_07_cinematic_slow_push_in` · `lut_116` + `info_66` 3-chevron flow (`CRUST · MANTLE · LIQUID OUTER CORE`) | `climax_drop` (`full Gm rhythmic drive`) | `[VO_SLOT_07]` `01:11.1–01:21.7` (Core discovery): "更奇妙的线索出现在地球背面一百零五度之外的地震台：所有 S 横波竟神秘消失，只剩折射后的 P 波穿过地心！" |
| **S08** | `01:22.5–01:34.5` (`12.0s`) | `info_19` Global node topology network | `camcurve_02_suspense_dolly_zoom_vertigo` · `lut_116` S-wave shadow zone proving molten iron-nickel outer core | `climax_drop` + `riser_26` sub drop @ `83.2s` | `[VO_SLOT_08]` `01:23.1–01:33.7`: "因为液体无法传递剪切力，横波一旦撞上液态铁镍外核就会彻底归零——人类靠这片“横波阴影带”，隔空摸清了地心结构。" |
| **S09** | `01:34.5–01:46.0` (`11.5s`) | `38_/era_15` Ancient stone ruins | `camcurve_01_docu_handheld_breathe` · `lut_116` surface Love & Rayleigh waves; wipe `alpha_trans_12` obsidian tiles | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:35.1–01:45.2`: "随着体波抵达地表转化为滚波面波，古建筑的榫卯与现代高楼的阻尼摆，都在用柔性耗能化解这场大地共振。" |
| **S10** | `01:46.0–01:58.0` (`12.0s`) | `broll_88` Orbital Earth blue crust | `camcurve_12_drone_orbital_glide` · Post-wipe `alpha_trans_12`; planetary plate-tectonic heat engine | `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:46.6–01:57.2`: "同一套驱动地震的板块循环，也替地球维持了液态外核磁场与碳硅温控，才让大气层与海洋得以留存数十亿年。" |
| **S11** | `01:58.0–02:09.0` (`11.0s`) | `broll_32` Quiet canyon morning light | `camcurve_08_cinematic_slow_pull_out` · `preset_38` concluding reflection on living planetary geology | `outro_resolve` (`drums muted`) | `[VO_SLOT_11]` `01:58.6–02:08.2`: "听懂岩层里穿行的每一记脉冲，人类便不再盲目畏惧震动，而是学会与这颗活跃的星球并肩而居。" |
| **S12** | `02:09.0–02:18.0` (`9.0s`) | `bumper_19` Dual recommendation endcard | Earth-science finale slate · `EARTH SCIENCE SERIES COMPLETE` | `outro_resolve` + `mnemonic_40` @ `130.8s` | `[VO_SLOT_12]` `02:09.7–02:16.8`: "深海、长空、极冰与地心，这就是仍在呼吸的地球系统。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_23_climate_oceanography_earth_science.json` (`episode_id: "script_92"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_92",
  "title_zh": "地壳板块构造与地震纵横波传播",
  "title_en": "Tectonic Seismic Wave Propagation",
  "genre": "climate_oceanography_earth_science",
  "canvas": {"width": 1920, "height": 1080, "fps": 30, "aspect_ratio": "16:9"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.4, "fade_out": 0.9},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_83_撒哈拉琥珀沙尘炙热电影调_SaharaAmberDust.cube", "intensity": 0.72, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_23_火山熔岩裂纹飞舞火星_16x9_6s.mp4", "duration": 11.5, "loop": true},
    {"id": "S02", "path": "08_broll_videos_动态自然空镜视频/broll_32_红岩大峡谷晨光金色光晕_16x9_6s.mp4", "duration": 11.5, "loop": true},
    {"id": "S03", "path": "01_images_图片素材/nature_scenery_自然风光与通用空镜/nat_55_红岩大峡谷晨光立体层理_16x9.png", "duration": 11.5, "ken_burns": "pan_right", "zoom_amount": 0.08, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_34_古陶青铜几何浮雕砖墙_TerracottaBronzeWall_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "08_broll_videos_动态自然空镜视频/broll_93_炽热火山熔岩金脉火星_16x9_6s.mp4", "duration": 12.0, "loop": true},
    {"id": "S05", "path": "08_broll_videos_动态自然空镜视频/broll_112_跨海大桥银盐黑白心电波_16x9_6s.mp4", "duration": 12.0, "loop": true},
    {"id": "S06", "path": "09_motion_backgrounds_动态循环背景视频/mbg_42_微光等高线地形波纹循环_TopographicContours_16x9_6s.mp4", "duration": 12.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube", "intensity": 0.7, "stage": "pre_overlays"}},
    {"id": "S07", "path": "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4", "duration": 12.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube", "intensity": 0.7, "stage": "pre_overlays"}},
    {"id": "S08", "path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_19_星空节点拓扑网络图_NodeNetworkGraph_16x9_5s.mp4", "duration": 12.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube", "intensity": 0.7, "stage": "pre_overlays"}},
    {"id": "S09", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_15_mossy_sunken_stone_temple_ruins_16x9.png", "duration": 11.5, "ken_burns": "zoom_in", "zoom_amount": 0.08, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube", "intensity": 0.7, "stage": "pre_overlays"}, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_12_黑曜石板岩几何瓷砖瀑布_ObsidianSlateTileCascade_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S10", "path": "08_broll_videos_动态自然空镜视频/broll_88_太空空间站舷窗蔚蓝地球_16x9_6s.mp4", "duration": 12.0, "loop": true},
    {"id": "S11", "path": "08_broll_videos_动态自然空镜视频/broll_32_红岩大峡谷晨光金色光晕_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S12", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4", "duration": 9.0, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_28_熔岩火星火山爆燃冲锋_VolcanicEmberSurge_16x9_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.6, "opacity": 0.45},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_22_科学蓝图网格标注条_BlueprintGridRibbon_16x9.webm", "mode": "auto", "start": 0.9, "duration": 7.5, "opacity": 0.9},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_16_三要点极简清单展板_ThreePointChecklistReveal_16x9.webm", "mode": "auto", "start": 35.5, "duration": 8.0, "opacity": 0.9},
    {"path": "37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_16_地震声呐双通道频谱扫频_SeismicSonarSpectrum_16x9_4s.mp4", "mode": "auto", "start": 47.0, "duration": 9.0, "opacity": 0.5},
    {"path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_66_极简三节点箭头流程图_AlphaProcessChevron3_16x9_4s.webm", "mode": "auto", "start": 71.5, "duration": 8.0, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_harmony_pad.wav", "loop": true, "gain_db": -18.5, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_drums.wav", "loop": true, "gain_db": -17.0, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_18_bank_vault_steel_door_30s.wav", "loop": true, "gain_db": -25.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_56_石祭坛巨板沉重摩擦_StoneAltarSlabScrapeGrind.wav", "at": 0.6, "align_peak": true, "gain_db": -11.5},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_28_金属巨门轰鸣撞击_MetallicTitanBoom_3p5s.wav", "at": 35.0, "align_peak": true, "gain_db": -10.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_73_数字遥测数据流蜂鸣簇_DigitalTelemetryBeepCluster.wav", "at": 47.5, "align_peak": true, "gain_db": -12.0},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav", "at": 83.2, "align_peak": true, "gain_db": -10.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_40_权威新闻室低鼓与钟声标识_AuthorityNewsroomLowTomBellSignature.wav", "at": 130.8, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_38_纪录片双语底条规范_16x9.ass", "box_bg": false}
}
```
