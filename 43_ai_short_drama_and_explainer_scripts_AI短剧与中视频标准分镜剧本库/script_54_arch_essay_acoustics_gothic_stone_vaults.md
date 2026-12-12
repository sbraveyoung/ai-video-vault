# Script 54 — Acoustics of Gothic Stone Vaults / 哥特石拱穹顶的空间声学

> **Genre / 题材**: Architectural & Urban Space Essay (`16:9` Widescreen Architectural Acoustics)  
> **Runtime / 总时长**: `108.0s` (`11` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% candlelit stone naves, marble museum rotundas, sunken stone vaults, acoustic spectrum HUDs, and `[VO_SLOT]` voiceover tracks.

---

## 1. Premise & Structural Arc / 建筑影像散文大纲与结构

- **ZH 梗概**：十二世纪石匠发明尖券与肋架拱顶，原本只为将沉重石屋顶的侧推力导流至飞扶壁、好为彩色玻璃腾出高墙；然而高耸坚硬的石灰岩穹顶却意外造就了长达四秒以上的自然混响空间。十一个宽银幕镜头借真实教堂脉冲响应与光影空镜，揭示石头结构如何反过来重塑了人类复调音乐与空间听觉美学。
- **EN Logline**: Medieval masons invented pointed arches and ribbed stone vaults to channel roof thrust outward to flying buttresses and open walls for light—yet those towering limestone geometries inadvertently built four-second acoustic resonators that reshaped polyphonic music. Eleven widescreen shots trace how carved stone became an instrument.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`.

---

## 2. Look, Color & Visual System Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_119_新古典美术馆石雕灰调_NeoclassicalMuseumStone.cube` | Intensity `0.72`, `pre_overlays`, sculpted limestone shadow clarity |
| Candle Nave LUT (Shots 01–02 & 10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_38_哥特暗黑冷青低光_GothicDarkColdCyan.cube` | Intensity `0.62`, reverent vaulted chiaroscuro |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_06_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_16x9_4s.mp4` | `overlay_blend`, opacity `0.20`, loop |
| Stone Arch Occluder | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_19_欧式古典石拱门柱前景_StoneArchForeground_16x9.png` | `alpha_over`, architectural column depth on S02 & S07 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass` | Reverent warm-white widescreen bilingual subtitles |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM` / `C`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_lead_melody.wav`
- **Ambience & Convolution Acoustics**:
  - Rotunda Stone Air (`-23 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav`
  - Cathedral Convolution IR (`36_`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` (`12%` wet on acoustic demo cues!)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_23_青铜古寺晨钟泛音绽放_BronzeTempleBellHarmonicBloom.wav` @ `103.5s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_12_candlelit_gothic_cathedral_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Tilt upward along ribbed stone piers into vaulted darkness (`lut_38`) | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_14_黑色纪录片石板竖标_NoirDocSlateStrip_16x9.webm` (`1.4–9.0s`, `ARCHITECTURAL ACOUSTICS · RT60 = 4.2S`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_58_古寺铜钟深沉悠鸣_TempleBronzeBellToll.wav` @ `0.6s` | `[VO_SLOT_01]` `00:00.9–00:09.2` (Hushed documentary wonder): "在没有扬声器的中世纪，一座高耸四十米的石砌大殿，究竟如何让轻轻一声钟鸣在空中悬停整整四秒？" |
| **S02** | `00:10.0–00:20.0` (`10.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_08_candlelit_gothic_cathedral_nave_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Slow axial push down symmetrical stone nave | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_19_欧式古典石拱门柱前景_StoneArchForeground_16x9.png` (`alpha_over`) + `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_02_毛玻璃金句弹入卡片_GlassmorphicQuotePop_16x9.webm` (`11.0–18.8s`, `POINTED ARCH · RIBBED VAULT`) | Switch -> `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_49_大理石地面清脆五步_FootstepsPolishedMarble5.wav` @ `11.4s` | `[VO_SLOT_02]` `00:10.6–00:19.2`: "当年石匠改用尖券与交叉肋拱，初衷只是化解石头穹顶向外的侧推力，让墙壁开出更高更亮的采光窗。" |
| **S03** | `00:20.0–00:30.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_228_古典大理石博物馆穹顶大厅空镜_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Sweeping glance across reflective marble & limestone dome | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_16_地震声呐双通道频谱扫频_SeismicSonarSpectrum_16x9_4s.mp4` (`screen_blend`, `0.40`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:20.6–00:29.2`: "但致密的石灰岩几乎不吸收声波。声浪撞上光滑石柱与曲面拱肋，在千百次漫反射里反复叠加，拉出惊人的混响尾音。" |
| **S04** | `00:30.0–00:40.0` (`10.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_21_museum_marble_rotunda_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Classical domed rotunda showing sound-focusing curvature | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_19_聚光圆框追踪指引线_SpotlightPointer_16x9_4s.webm` (`31.0–38.5s`) | Hold `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_33_水滴回响坠入石潭_WaterDropletsEchoStonePool.wav` @ `32.0s` | `[VO_SLOT_04]` `00:30.6–00:39.2`: "若拱顶是完美半球，回声会刺耳地聚焦在圆心；而哥特式尖顶与雕刻柱头恰似巨型声学扩散体，把声音温柔揉散。" |
| **S05** | `00:40.0–00:50.0` (`10.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_15_mossy_sunken_stone_temple_ruins_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Weathered stone arches linking ancient chambers to acoustic craft | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_34_古陶青铜几何浮雕砖墙_TerracottaBronzeWall_16x9.webm` (`visual_cut_peak_sec` @ `40.0s`) | `tension_build` (`harmony_pad` cello & strings swell) | `[VO_SLOT_05]` `00:40.7–00:49.2`: "奇妙的事情发生了：在这座四秒混响的建筑里，急促复杂的音节会糊成一团，唯有舒缓长音与纯五度和声能悬浮发光。" |
| **S06** | `00:50.0–01:00.0` (`10.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_14_gilded_vintage_opera_theater_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Comparing stone reverberance to wooden theater warmth | `22_infographic_and_data_videos_数据图表与科普动效视频/info_30_32段青紫均衡器频谱柱_EqualizerSpectrum_16x9_5s.mp4` (`screen_blend`, `0.45`) | `climax_drop` (resonant orchestral string bloom) | `[VO_SLOT_06]` `00:50.6–00:59.2` (Enlightened): "于是作曲家顺着石墙的物理脾气写曲——先有四秒混响的大殿，才催生出层层交织的复调圣咏与管风琴和声。" |
| **S07** | `01:00.0–01:10.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_81_敦煌大漠石窟圣光微尘_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Sunbeams floating through carved stone cavern acoustics | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_19_欧式古典石拱门柱前景_StoneArchForeground_16x9.png` + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_22_科学蓝图网格标注条_BlueprintGridRibbon_16x9.webm` (`61.0–68.5s`, `IMPULSE RESPONSE · CONVOLUTION`) | Hold `climax_drop` | `[VO_SLOT_07]` `01:00.6–01:09.2`: "今天，声学工程师只需在空荡大殿里录制一声清脆脉冲，就能把整座石拱的空气指纹永久保存成卷积混响文件。" |
| **S08** | `01:10.0–01:20.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_62_极简美术馆白墙胶片质感_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Modern concrete & plaster gallery contrasting dry vs wet halls | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_24_奢华香槟大理石斜切合拢_ChampagneMarblePanels_16x9.webm` (`visual_cut_peak_sec` @ `70.0s`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_08]` `01:10.7–01:19.2`: "从干涩清晰的播客木亭，到两秒浑厚的交响音乐厅，再到四秒空灵的石拱穹顶，空间材质本身就在替人类调音。" |
| **S09** | `01:20.0–01:30.0` (`10.0s`) | `08_broll_videos_动态自然空镜视频/broll_128_高级杂志黑白水墨山河钻石光_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Monochromatic light study framing acoustic geometry | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_12_鎏金编辑分割线金句显影_GoldEditorialDividerReveal_16x9.webm` (`81.0–88.5s`, `FROZEN MUSIC · LIVING RESONANCE`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_09]` `01:20.6–01:29.2`: "人们常说建筑是凝固的音乐；其实反过来同样成立——每一次回声落定，都是石头在空气里重新奏响乐章。" |
| **S10** | `01:30.0–01:39.5` (`9.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_08_candlelit_gothic_cathedral_nave_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back down candlelit nave (`lut_38`) into silence | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass` | `outro_resolve` (`drums` muted, long C-major cello decay) | `[VO_SLOT_10]` `01:30.6–01:38.5`: "下次走进一座古老石殿，不妨停下脚步听一听——墙壁正在把八百年前的空气还给你。" |
| **S11** | `01:39.5–01:48.0` (`8.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_23_横屏悲情留白大提琴定版卡_TragicMinimalCard_16x9_4.5s.mp4` | Minimalist architectural endcard (`loop` 8.5s) | `NEXT ESSAY · CURTAIN-WALL LIGHT CYCLES` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_23_青铜古寺晨钟泛音绽放_BronzeTempleBellHarmonicBloom.wav` @ `103.5s` | `[VO_SLOT_11]` `01:40.2–01:46.8`: "空间声学漫游到此结束，下期我们抬头仰望摩天楼玻璃幕墙的昼夜光影。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Real Acoustic Convolution**: Send S01 & S10 narrator voice clips (`[VO_SLOT_01]`, `[VO_SLOT_10]`) at `12%` wet through `ir_16_grand_cathedral_canyon_4.20s.wav` while keeping mid-section explanations dry (`5%`) so viewers literally hear the architectural concept.
- **Compiler Pack Binding**: Packaged in `script_pack_14_architecture_urban_space.json` (`episode_id: "script_54"`).
