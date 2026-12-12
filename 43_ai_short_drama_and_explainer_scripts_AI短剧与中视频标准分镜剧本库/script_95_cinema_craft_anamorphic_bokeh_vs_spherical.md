# Script 95 — Anamorphic Bokeh vs Spherical Optics / 变形宽银幕散景与球面镜头光学

> **Genre**: Cinema Craft, Color Science & Sound Design Breakdown (`16:9` · `124.0s` · `12` Shots · `30 fps` · `1920×1080`)  
> **Publish (`50_`)**: `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_13_cinema_master_239_16x9.json`  
> **VO Guide (`48_`)**: `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_template_18_hardcore_tech_principle_teardown.md`  
> **Vector Diagram Ref (`49_`)**: `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_24_三棱镜彩虹光线色散_PrismRainbowDispersion_16x9.svg` + `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_12_分屏滑动分割线_SplitScreenSlidingDivider.json`  
> **Compliance**: `contains_people: false`, `contains_vocals: false` — optical glass prisms, Siemens star resolution charts, anamorphic streak flares, clockmaker brass lenses, `[VO_SLOT]` cues.

## 1. Premise & Arc / 镜头光学对比大纲

- **ZH**：同样裁成二点三九比一宽银幕黑边，为什么真正用柱面变形镜头拍摄的画面，一眼就带着球面裁切模仿不出的“史诗纵深”？十二个宽银幕光学拆解镜头通过棱镜折射、西门子星分辨率测试卡、水平眩光拉丝与呼吸效应演示，系统比较变形镜头的二倍水平挤压、纵向椭圆散景与边缘焦外旋涡背后的几何光学。
- **EN**: Even when cropped to the exact same 2.39:1 matte, true cylindrical anamorphic glass carries an unmistakable spatial pull spherical crops cannot fake. Twelve widescreen optics shots compare resolution stars, prism refraction, oval vertical bokeh, horizontal streak flares, and focus breathing to demystify anamorphic cinema grammar.
- **Pacing**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_11_横屏120BPM宽银幕电影节奏_Cinema120Widescreen_30s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_10_高奢商业广告成套配乐包_LuxuryCommercialKit.json`.

## 2. Look, Color & Audio Bus / 调色、配乐与声场

- **LUTs**: Primary `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_01_都市短剧青橙电影感_TealAndOrange.cube` (`0.70`); Classic Optical S07–S09 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_99_香槟鎏金高奢柔和光泽调_ChampagneLuxuryGlow.cube` (`0.68`).
- **Scope Matte & Subs**: `20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库/matte_04_235变形宽银幕电影遮幅_Anamorphic235_1920x1080.png`; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_25_奢品极简衬线大片_16x9.ass`.
- **4-Stem Score (`40_`)**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_08_luxury_fashion_house.json` (`120 BPM` / `Cm`).
- **Ambience & IR (`36_`)**: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_25_grand_hotel_lobby_30s.wav` (`-25 dB`), IR `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_12_crystal_banquet_ballroom_2.70s.wav` (`7%` wet).
- **Sonic Logo (`45_`)**: `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_01_晶透泛音微光和弦_GlassyHarmonicShimmerChord.wav` @ `117.2s`.

## 3. Shot-by-Shot Breakdown / 逐镜头分镜 (`12` Shots)

| Shot | Timecode | Visual Asset (See Sec. 4 Paths) | Curve (`32_`) & Graphics/Wipe (`20_`/`23_`/`32_`/`42_`/`44_`/`46_`) | Score (`40_`) & Foley (`41_`) | `[VO_SLOT]` Direction & Line |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `broll_108` Salt lake anamorphic flare | `camcurve_07_cinematic_slow_push_in` · `l3rd_alpha_16` (`CINEMA OPTICS · 2x ANAMORPHIC`) + `matte_04` 2.35 scope | `intro_hook` + `foley_61` shutter click @ `0.5s` | `[VO_SLOT_01]` `00:00.8–00:09.2` (Crisp analytical): "上下加上两条黑边，就能拥有院线宽银幕电影感吗？把同样构图放进光学实验室，差别在一秒内就会原形毕露。" |
| **S02** | `00:10.0–00:20.5` (`10.5s`) | `turn_44` Optical prism 360 rotation | `camcurve_09_macro_focus_drift_float` · `46_/box_alpha_10` (`SPHERICAL 1:1 vs CYLINDRICAL 2:1`) | `dialogue_voice_pocket` | `[VO_SLOT_02]` `00:10.6–00:19.7`: "传统球面镜头横竖焦距完全相同，像对称玻璃碗一样把世界等比投进画面；而变形镜头前组多嵌了一片柱面镜。" |
| **S03** | `00:20.5–00:31.0` (`10.5s`) | `27_/insert_22` Prism rainbow beam | `camcurve_19_micro_breathing_interview_lock` · Horizontal 2x squeeze onto 4:3 gate then optical desqueeze | `dialogue_voice_pocket` + `foley_71` optical chime @ `21.6s` | `[VO_SLOT_03]` `00:21.1–00:30.2`: "这片柱面镜只在水平方向把视野横向压缩两倍塞进胶片，放映或后期再横向拉回二点三九比一，换取更高像素利用率。" |
| **S04** | `00:31.0–00:41.5` (`10.5s`) | `20_/cal_04` Siemens star resolution chart | `camcurve_07_cinematic_slow_push_in` · Center sharpness vs edge astigmatism; wipe `alpha_trans_28` tactical iris | `tension_build` | `[VO_SLOT_04]` `00:31.6–00:40.7`: "正因为横竖倍率不同，所有处于焦外的圆形点光源在被拉回宽屏时，都会变成标志性的瘦长竖椭圆散景。" |
| **S05** | `00:41.5–00:52.0` (`10.5s`) | `broll_19` Night sea bridge neon trails | `camcurve_12_drone_orbital_glide` · Post-wipe `alpha_trans_28`; `fg_anim_16` golden anamorphic bokeh drift | `tension_build` | `[VO_SLOT_05]` `00:42.1–00:51.2`: "这种纵向拉伸的散景把背景杂乱灯光梳理成柔顺油画笔触，让前景主体像浮雕一样从都市霓虹里剥离出来。" |
| **S06** | `00:52.0–01:02.5` (`10.5s`) | `broll_227` Crystal chandelier hall | `camcurve_01_docu_handheld_breathe` · `camfx_02` amber horizontal anamorphic streak flare across specular highs | `tension_build` + `foley_62` burst shutter @ `53.2s` | `[VO_SLOT_06]` `00:52.6–01:01.7`: "当强光斜射进前组柱面镜镀膜，光线沿着水平柱轴反复内反射，拉出一道横贯整幅银幕的冰蓝或琥珀眩光带。" |
| **S07** | `01:02.5–01:13.0` (`10.5s`) | `broll_183` Grand hotel atrium lobby | `camcurve_07_cinematic_slow_push_in` · `lut_99` champagne glow + `fg_anim_09` cinema rack-focus ring pull | `climax_drop` (`sleek Cm rhythmic crest`) | `[VO_SLOT_07]` `01:03.1–01:12.2` (Signature craft): "最容易被忽视的还有“呼吸效应”：球面镜拉焦时视野几乎不动，而变形镜近远切换时边缘会发生弹性收缩。" |
| **S08** | `01:13.0–01:23.5` (`10.5s`) | `38_/era_04` Brass clockmaker workshop | `camcurve_09_macro_focus_drift_float` · `lut_99` fine mechanical lens helicoids & shallow depth plane | `climax_drop` + `foley_15` precision click @ `74.4s` | `[VO_SLOT_08]` `01:13.6–01:22.7`: "此外，同等视角下变形镜头能使用更长焦距，既保留广角级的环境史诗感，又享有中长焦般的浅景深剥离。" |
| **S09** | `01:23.5–01:34.0` (`10.5s`) | `broll_120` 2.35 gilded candle palace | `camcurve_23_smooth_kenburns_diag_tl_br` · `lut_99` + `info_23` VS compare (`SPHERICAL PRECISION vs ANAMORPHIC DRAMA`) | `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:24.1–01:33.2`: "不过球面镜头绝非逊色——需要极低畸变、严谨建筑直线与客观纪实质感时，球面光学依然是不可替代的黄金基准。" |
| **S10** | `01:34.0–01:44.5` (`10.5s`) | `broll_108` Wide horizon golden lens sweep | `camcurve_12_drone_orbital_glide` · Choosing lens grammar by story emotion; wipe `alpha_trans_24` champagne marble | `dialogue_voice_pocket` | `[VO_SLOT_10]` `01:34.6–01:43.7`: "真正成熟的导演从不盲目追捧某支镜头：球面负责冷静如实记录，变形负责把梦境与史诗轻轻拉宽。" |
| **S11** | `01:44.5–01:55.5` (`11.0s`) | `broll_19` Calm bridge horizon scope | `camcurve_08_cinematic_slow_pull_out` · Post-wipe `alpha_trans_24`; `preset_25` closing optical note | `outro_resolve` (`drums muted`) | `[VO_SLOT_11]` `01:45.1–01:54.7`: "当你看懂光斑形状与焦外跌落，每一块镜头玻璃都不再是参数表，而是你替故事挑好的叙事口音。" |
| **S12** | `01:55.5–02:04.0` (`8.5s`) | `bumper_14` Epic gold widescreen card | Cinema craft slate · `NEXT · FOUR-BUS LOUDNESS & ROOM-IR MIXING` | `outro_resolve` + `mnemonic_01` @ `117.2s` | `[VO_SLOT_12]` `01:56.2–02:02.8`: "下一集走进终混棚，拆解四总线响度母带与真实空间脉冲响应如何让声音长出三维纵深。" |

## 4. `timeline_edit_ready` (`v1.0` Disk-Verified Compiler Block)

Bound to `script_pack_24_cinema_craft_color_sound_design.json` (`episode_id: "script_95"`).

```json
{
  "schema_version": "1.0",
  "recipe_id": "cat43_script_95",
  "title_zh": "变形宽银幕散景与球面镜头光学",
  "title_en": "Anamorphic Bokeh vs Spherical Optics",
  "genre": "cinema_craft_color_sound_design",
  "canvas": {"width": 1920, "height": 1080, "fps": 30, "aspect_ratio": "16:9"},
  "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.4, "fade_out": 0.9},
  "global_lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_01_都市短剧青橙电影感_TealAndOrange.cube", "intensity": 0.7, "stage": "pre_overlays"},
  "shots": [
    {"id": "S01", "path": "08_broll_videos_动态自然空镜视频/broll_108_高原盐湖变形炫光横扫_16x9_6s.mp4", "duration": 10.0, "loop": true},
    {"id": "S02", "path": "13_3d_turntables_3D模型动态旋转视频/turn_44_三棱光学分光棱镜360旋转_16x9_1920x1080.mp4", "duration": 10.5, "loop": true},
    {"id": "S03", "path": "27_story_clue_inserts_短剧关键线索道具特写/insert_22_optical_prism_rainbow_beam_16x9.png", "duration": 10.5, "ken_burns": "zoom_in", "zoom_amount": 0.08},
    {"id": "S04", "path": "20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库/cal_04_镜头锐度西门子星与分辨率测试图_ResolutionChart_1920x1080.png", "duration": 10.5, "ken_burns": "zoom_in", "zoom_amount": 0.06, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_28_战术哑光板岩镜头光圈叶片_TacticalIrisAperture_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S05", "path": "08_broll_videos_动态自然空镜视频/broll_19_深夜跨海大桥霓虹车轨_16x9_6s.mp4", "duration": 10.5, "loop": true},
    {"id": "S06", "path": "08_broll_videos_动态自然空镜视频/broll_227_璀璨水晶吊灯宴会大厅空镜_16x9_6s.mp4", "duration": 10.5, "loop": true},
    {"id": "S07", "path": "08_broll_videos_动态自然空镜视频/broll_183_奢华星级大酒店挑高大堂_16x9_6s.mp4", "duration": 10.5, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_99_香槟鎏金高奢柔和光泽调_ChampagneLuxuryGlow.cube", "intensity": 0.68, "stage": "pre_overlays"}},
    {"id": "S08", "path": "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_04_antique_brass_clockmaker_workshop_16x9.png", "duration": 10.5, "ken_burns": "pan_right", "zoom_amount": 0.08, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_99_香槟鎏金高奢柔和光泽调_ChampagneLuxuryGlow.cube", "intensity": 0.68, "stage": "pre_overlays"}},
    {"id": "S09", "path": "08_broll_videos_动态自然空镜视频/broll_120_宽银幕235皇宫鎏金烛海史诗_16x9_6s.mp4", "duration": 10.5, "loop": true, "lut": {"path": "06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_99_香槟鎏金高奢柔和光泽调_ChampagneLuxuryGlow.cube", "intensity": 0.68, "stage": "pre_overlays"}},
    {"id": "S10", "path": "08_broll_videos_动态自然空镜视频/broll_108_高原盐湖变形炫光横扫_16x9_6s.mp4", "duration": 10.5, "loop": true, "transition_out": {"type": "auto", "path": "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_24_奢华香槟大理石斜切合拢_ChampagneMarblePanels_16x9.webm", "micro_xfade": 0.0, "use_audio": false}},
    {"id": "S11", "path": "08_broll_videos_动态自然空镜视频/broll_19_深夜跨海大桥霓虹车轨_16x9_6s.mp4", "duration": 11.0, "loop": true},
    {"id": "S12", "path": "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_14_横屏宽银幕史诗黑金片头卡_EpicGoldChapter_16x9_4.5s.mp4", "duration": 8.5, "loop": true}
  ],
  "overlays": [
    {"path": "20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库/matte_04_235变形宽银幕电影遮幅_Anamorphic235_1920x1080.png", "mode": "auto", "start": 0.0, "duration": 115.5, "opacity": 0.96},
    {"path": "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_16_奢华香槟金细线底板_LuxuryChampagnePlate_16x9.webm", "mode": "auto", "start": 0.9, "duration": 7.0, "opacity": 0.9},
    {"path": "46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_10_赛博全息信息面板展开_CyberHologramUnfold_16x9.webm", "mode": "auto", "start": 11.0, "duration": 7.5, "opacity": 0.9},
    {"path": "23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_16_暖金六角变形散景漂移_GoldenHexAnamorphicBokeh_16x9_4s.webm", "mode": "auto", "start": 42.0, "duration": 9.5, "opacity": 0.78},
    {"path": "32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_02_变形镜头琥珀暖光横扫_AnamorphicAmberFlare_16x9.mp4", "mode": "auto", "start": 52.5, "duration": 9.5, "opacity": 0.45},
    {"path": "23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_09_电影对焦环呼吸拉焦光学层_CinemaRackFocus_16x9_4s.webm", "mode": "auto", "start": 63.0, "duration": 9.5, "opacity": 0.8},
    {"path": "22_infographic_and_data_videos_数据图表与科普动效视频/info_23_红蓝VS双条实力对比槽_DualBarVS_16x9_4s.webm", "mode": "auto", "start": 84.5, "duration": 8.0, "opacity": 0.9}
  ],
  "audio": {
    "bgm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_harmony_pad.wav", "loop": true, "gain_db": -18.5, "fade_in": 0.4, "fade_out": 1.2},
    "rhythm": {"path": "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_drums.wav", "loop": true, "gain_db": -18.0, "fade_in": 0.4, "fade_out": 1.0},
    "ambience": {"path": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_25_grand_hotel_lobby_30s.wav", "loop": true, "gain_db": -25.0, "fade_in": 0.5, "fade_out": 1.0},
    "sfx": [
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_61_单反相机快门清脆单拍_DSLRCameraShutterSnap.wav", "at": 0.5, "align_peak": true, "gain_db": -11.5},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_71_全息界面玻璃开机铃音_HolographicUIGlassPowerUp.wav", "at": 21.6, "align_peak": true, "gain_db": -12.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_62_连拍马达五连快门_MotorDrive5FrameShutterBurst.wav", "at": 53.2, "align_peak": true, "gain_db": -12.0},
      {"path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_15_机械腕表上链咔哒_MechanicalWristwatchWindTick.wav", "at": 74.4, "align_peak": true, "gain_db": -12.0},
      {"path": "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_01_晶透泛音微光和弦_GlassyHarmonicShimmerChord.wav", "at": 117.2, "align_peak": true, "gain_db": -8.0}
    ],
    "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}
  },
  "subtitles": {"path": "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_25_奢品极简衬线大片_16x9.ass", "box_bg": false}
}
```
