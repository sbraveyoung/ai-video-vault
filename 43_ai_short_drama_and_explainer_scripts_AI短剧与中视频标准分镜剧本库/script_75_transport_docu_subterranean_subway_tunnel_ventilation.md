# Script 75 — Subterranean Subway Tunnel Ventilation / 地下深埋地铁隧道活塞风与环控工程

> **Genre**: Maritime, Rail & Aviation Engineering Documentary (`16:9` · `108.0s` · `11` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_04_wechat_channels_16x9.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_19_architecture_spatial_aesthetics_doc.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_10_全球供应链传送节点环_SupplyChainConveyorLoop_16x9.svg`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — nocturnal subway platforms, underground vaults, airflow charts, `[VO_SLOT]` cues.

## 1. Premise & Arc / 工程纪录片大纲与结构

- **ZH**：地铁进站前几秒，为什么站台风口总会率先涌出一股温暖强风？十一个宽银幕镜头深入地下三十米，拆解阻塞比近七成的列车如何化身巨型空气活塞，与泄压风亭、全高屏蔽门及可逆射流风机协同，在省下巨额空调电费的同时筑牢隧道防烟逃生通道。
- **EN**: Seconds before subway headlights pierce the dark tunnel, a warm surge sweeps the platform—the piston effect of a train filling 70% of the concrete bore. Eleven documentary shots uncover blast-relief shafts, full-height platform doors, and reversible smoke-control fans that turn metro tunnels into giant subterranean lungs.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_18_财经科普105BPM精密数据时钟_Finance105ClockGrid_60s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_124_午夜地铁钠灯黄绿影调_MidnightSubwaySodiumVapor.cube` (`0.72`); Plant S06–S08 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube` (`0.68`).
- **Grain & Subs**: `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_06_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_16x9_4s.mp4` (`0.18`); `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json` (`112 BPM` / `Gm`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_26_subway_platform_night_30s.wav` (`-24 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_11_subway_tunnel_2.40s.wav` (`8%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_17_戏剧金库重门闭合余震_DramaticVaultSlamResonantResolve.wav` @ `102.4s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`11` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe | Score (`40_`) & Foley | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.5` (`9.5s`) | `broll_174` Empty night subway platform | `camcurve_07_cinematic_slow_push_in` · `hook_04` + `l3rd_alpha_14` (`METRO TUNNELS · PISTON AIR`) | `intro_hook` + `foley_68` pneumatic door @ `0.6s` | `[VO_SLOT_01]` `00:00.8–00:08.8` (Grounded urban doc): "站在地铁站台，还没看见列车大灯，一阵温热强风往往已经先掀动了衣角——那是整条地下隧道在呼吸。" |
| **S02** | `00:09.5–00:19.5` (`10.0s`) | `set_26` Subway platform night still | `camcurve_19_micro_breathing_interview_lock` · `box_alpha_08` (`BLOCKAGE RATIO · ~68%`) | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:10.1–00:18.8`: "单洞盾构隧道横截面紧贴列车轮廓，车身就像针筒里的橡胶塞，向前猛推压缩空气、身后抽入地面新风。" |
| **S03** | `00:19.5–00:29.5` (`10.0s`) | `era_15` Sunken stone subterranean vault | `camcurve_23_smooth_kenburns_diag_tl_br` · Historical underground airflow challenge; wipe `alpha_trans_12` | `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:20.1–00:28.8`: "如果不加引导，列车刹车与牵引电阻散发的热量会困死在地下三十米，几小时就能把隧道烤成闷热桑拿。" |
| **S04** | `00:29.5–00:39.5` (`10.0s`) | `info_48` Pulse throughput network | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_12` obsidian cascade; relief shafts | `tension_build` | `[VO_SLOT_04]` `00:30.1–00:38.8`: "工程师在每座车站两端埋设两口巨大的活塞风井，列车一进站就把热废气挤向地表，离站时再顺势吸进凉爽新风。" |
| **S05** | `00:39.5–00:49.5` (`10.0s`) | `broll_87` Foggy subterranean concrete | `camcurve_01_docu_handheld_breathe` · Street-level exhaust vents hidden inside city plazas | `tension_build` + `foley_53` concrete echo @ `40.8s` | `[VO_SLOT_05]` `00:40.1–00:48.8`: "你在城市绿化带里见到的低矮百叶亭，其实正是整座地下轨交系统的肺泡，借列车的动能免费完成换气。" |
| **S06** | `00:49.5–00:59.5` (`10.0s`) | `set_18` Steel pressure-door vault | `camcurve_09_macro_focus_drift_float` · `lut_116` + full-height platform screen doors energy savings | `tension_build` | `[VO_SLOT_06]` `00:50.1–00:58.8`: "再加上全高安全门把轨道热区与候车冷气区物理隔离，单座换乘大站夏季就能省下三成以上制冷电耗。" |
| **S07** | `00:59.5–01:09.5` (`10.0s`) | `broll_63` Dark cyan telemetry radar | `camcurve_07_cinematic_slow_push_in` · `hud_16` pressure & acoustic sensors | `tension_build` + `riser_03` @ `67.2s` | `[VO_SLOT_07]` `01:00.1–01:08.8`: "轨顶排热风道与轨底补风管像血管一样贴着车厢空调冷凝器走，把最烫的那股尾气就地截胡抽离。" |
| **S08** | `01:09.5–01:19.5` (`10.0s`) | `vset_01` Dark glass control room | `camcurve_14_crash_zoom_punch_in` · Wipe out `alpha_trans_04` steel shutter + `box_alpha_16` | `climax_drop` (`intense Gm drive`) | `[VO_SLOT_08]` `01:10.1–01:18.8` (Safety peak): "而环控系统最硬核的使命藏在极端预案里：一旦隧道发生烟火警情，大功率可逆风机瞬间接管风向。" |
| **S09** | `01:19.5–01:29.5` (`10.0s`) | `info_66` 3-chevron airflow override | `camcurve_07_cinematic_slow_push_in` · Post-wipe `alpha_trans_04` explaining counter-flow evacuation | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:20.1–01:28.8`: "控制中心根据列车停靠位置自动切换送排方向，把浓烟牢牢推向无人区间，让乘客始终逆着新鲜空气安全撤离。" |
| **S10** | `01:29.5–01:39.5` (`10.0s`) | `broll_174` Quiet illuminated platform | `camcurve_08_cinematic_slow_pull_out` · `preset_12` urban engineering tribute | `outro_resolve` (`drums muted`) | `[VO_SLOT_10]` `01:30.1–01:38.8`: "繁华都市的脚下，藏着一座精密运转的流体迷宫，每一阵迎面吹来的风，都是被精确计算过的安全感。" |
| **S11** | `01:39.5–01:48.0` (`8.5s`) | `bumper_13` Dark glass chapter card | Engineering slate · `NEXT · IRON BRIDGE TRUSS MECHANICS` | `outro_resolve` + `mnemonic_17` @ `102.4s` | `[VO_SLOT_11]` `01:40.2–01:46.8`: "下期回到地面江海，拆解百年铁桥桁架与跨海大桥如何对抗万丈狂风。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_19_transport_engineering_documentary.json` (`episode_id: "script_75"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_75",
  "title_zh": "地下深埋地铁隧道活塞风与环控工程",
  "title_en": "Subterranean Subway Tunnel Ventilation",
  "genre": "transport_engineering_documentary",
  "canvas": {"width": 1920, "height": 1080, "fps": 30, "aspect_ratio": "16:9"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.35, "fade_out": 0.8},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_124_午夜地铁钠灯黄绿影调_MidnightSubwaySodiumVapor.cube", "intensity": 0.72, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_174_深夜无人地铁站台空镜_9x16_6s.mp4", "duration": 9.5, "loop": true},
    {"id": "S02", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_26_subway_platform_night_9x16.png", "duration": 10.0, "ken_burns": "zoom_in", "zoom_amount": 0.08},
    {"id": "S03", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_15_mossy_sunken_stone_temple_ruins_16x9.png", "duration": 10.0, "ken_burns": "pan_right", "zoom_amount": 0.08, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_12_黑曜石板岩几何瓷砖瀑布_ObsidianSlateTileCascade_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S04", "path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_48_全球供应链吞吐脉冲网_SupplyChainPulseNet_16x9_4s.mp4", "duration": 10.0, "loop": true},
    {"id": "S05", "path": "08_broll_videos_动态自然空镜视频/broll_87_悬疑雾夜暗黑地下车库_9x16_6s.mp4", "duration": 10.0, "loop": true},
    {"id": "S06", "path": "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_18_bank_vault_steel_door_16x9.png", "duration": 10.0, "ken_burns": "zoom_in", "zoom_amount": 0.09, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube", "intensity": 0.68, "stage": "pre_overlays"}},
    {"id": "S07", "path": "08_broll_videos_动态自然空镜视频/broll_63_暗青科技磨砂全息雷达_16x9_6s.mp4", "duration": 10.0, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_116_银行金库冷钢硬核调_BankVaultColdSteel.cube", "intensity": 0.68, "stage": "pre_overlays"}},
    {"id": "S08", "path": "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_01_深色玻璃新闻演播厅流光_NewsroomGlassLoop_16x9_6s.mp4", "duration": 10.0, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_04_拉丝钢金库机械快门_BrushedSteelVaultShutter_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S09", "path": "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_07_金融财经大屏玻璃网格律动_FinanceGlassGrid_16x9_6s.mp4", "duration": 10.0, "loop": true},
    {"id": "S10", "path": "08_broll_videos_动态自然空镜视频/broll_174_深夜无人地铁站台空镜_9x16_6s.mp4", "duration": 10.0, "loop": true},
    {"id": "S11", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_13_横屏暗夜磨砂玻璃章节卡_DarkGlassChapter_16x9_4s.mp4", "duration": 8.5, "loop": true}
  ],
  "overlays": [
    {"path": "35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_04_黑金机械虹膜金库解锁_GoldenVaultIris_16x9_3s.mp4", "mode": "auto", "start": 0.0, "duration": 2.5, "opacity": 0.45},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_14_黑色纪录片石板竖标_NoirDocSlateStrip_16x9.webm", "mode": "auto", "start": 1.0, "duration": 7.2, "opacity": 0.9},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_08_卷宗物证框印章定格动效_CaseFileStampFrame_16x9.webm", "mode": "auto", "start": 10.5, "duration": 7.5, "opacity": 0.9},
    {"path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_66_极简三节点箭头流程图_AlphaProcessChevron3_16x9_4s.webm", "mode": "auto", "start": 80.5, "duration": 7.5, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_harmony_pad.wav", "loop": true, "gain_db": -18.5, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_drums.wav", "loop": true, "gain_db": -17.0, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_26_subway_platform_night_30s.wav", "loop": true, "gain_db": -24.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_68_地铁车门气动嘶鸣提示_SubwayPneumaticDoorHissChime.wav", "at": 0.6, "align_peak": true, "gain_db": -11.5},
      {"path": "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_03_超低频滑音爬升_SubPitchGlideRiser_2s.wav", "at": 67.2, "align_peak": true, "gain_db": -11.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_17_戏剧金库重门闭合余震_DramaticVaultSlamResonantResolve.wav", "at": 102.4, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass", "box_bg": false}
}
```
