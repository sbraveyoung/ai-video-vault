# Script 32 — Radio Signal From 1974 / 来自1974年的短波电台信号

> **Genre / 题材**: True-Crime & Investigative Case Study (`16:9` Widescreen Analog Mystery Documentary)  
> **Runtime / 总时长**: `134.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely 1970s analog radio broadcast booths, spinning reel-to-reel & vinyl turntables, ocean wave storms, dual-channel VU meters, sonar spectrum HUDs, and `[VO_SLOT]` investigative audio-history narration.

---

## 1. Premise & Structural Arc / 调查档案大纲与结构

- **ZH 档案简述**：一九七四年秋夜，北海沿岸三座气象监听站同时在 `4,625 kHz` 短波频段截获了一段奇怪的四音符电子蜂鸣，每晚零点准时持续四十二秒，却从未注册在任何国际频率表上。半个世纪后，无线电爱好者将当年留存的磁带送入现代频谱瀑布图，才发现那些看似随机的失真杂音，其实是用老式模拟调幅编码的远洋航标防撞坐标。
- **EN Case Study Thesis**: In autumn 1974, three coastal weather monitors simultaneously logged an unregistered four-tone shortwave tone at `4,625 kHz` repeating for 42 seconds every midnight. Five decades later, modern waterfall spectrogram analysis decodes the rhythmic buzz—revealing an analog maritime ice-drift telemetry beacon lost in declassified archives.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与模拟质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube` | Intensity `0.78`, rich 1970s analog broadcast booth amber & shadow teal |
| Spectral Analysis LUT (Shots 05, 07–08) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube` | Intensity `0.72` |
| Analog Tape & Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_16_复古VHS水平追踪扫描飘移_VHSTrackingShimmer_16x9_4s.mp4` | `screen_blend`, opacity `0.22` during 1974 tape playback cuts |
| 16mm Gate Overlay | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_04_16mm圆角投影片门遮幅_16mmRoundedGate_16x9.png` | `alpha_over` on historical 1974 shots (`S01`, `S03`, `S06`) |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` | Crisp archival monospace-compatible bilingual lines |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json` (`100 BPM` / `F#m`)
- **Ambience & Space**:
  - Wood Broadcast Booth Roomtone (`-24 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav`
  - External `[VO_SLOT]` Radio Booth IR: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`9%` wet, plus brief bandpass `400 Hz – 2.8 kHz` for 1974 tape log excerpts).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_11_1970s_analog_radio_broadcast_booth_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Slow push across glowing orange VU needles & magnetic tape console of 1974 booth | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_06_双声道VU音频电平轨_DualStereoVuMeter_16x9.webm` (`alpha_over`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_14_黑色纪录片石板竖标_NoirDocSlateStrip_16x9.webm` (`1.8–9.2s`, text: `1974.10.14 · 4625 kHz SHORTWAVE LOG`) | `intro_hook` (`bundle_09`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_10_黑胶加速旋起膨胀_VinylSpinUpSwell_2s.wav` @ `1.5s` | `[VO_SLOT_01]` `00:00.9–00:09.2` (Atmospheric mystery-doc narrator): "一九七四年十月十四日午夜，三座相隔四百公里的沿海监听站，同时在同一条空白短波频段上，录到了四十二秒来历不明的机械蜂鸣。" |
| **S02** | `00:10.0–00:21.0` (`11.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_15_vinyl_turntable_needle_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro sweep over spinning analog platter symbolizing magnetic tape transport | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_16_地震声呐双通道频谱扫频_SeismicSonarSpectrum_16x9_4s.mp4` (`screen_blend`, `0.45`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:10.8–00:20.2`: "没有呼号，没有语音播报，只有四个循环跳动的音阶，在电离层反射下穿过风暴夜空，整整播送了十一个冬天后突然彻底消失。" |
| **S03** | `00:21.0–00:32.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_73_雷暴乌云闪电怒海狂涛_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_17_ship_deck_ocean_sway.json` · Loop stormy North Sea clouds & flashing ionospheric horizon | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_04_16mm圆角投影片门遮幅_16mmRoundedGate_16x9.png` + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_04_脉冲GPS地图路径标点_PulsingGpsRoutePin_16x9.webm` | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_01_黑色侦探脉冲_NoirDetective_90bpm_low_subkick.wav` | `[VO_SLOT_03]` `00:21.8–00:31.2`: "几十年来，无线电论坛流传着各种猜想：有人说它是加密数字电台，有人怀疑那是迷航船只的自动求救信标，但三座测向站交叉定位的焦点，竟落在一片空无一岛的深海冰区。" |
| **S04** | `00:32.0–00:43.0` (`11.0s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_23_vintage_35mm_film_reel_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Slow pressure push onto archival metal reel preserved since 1974 | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_13_横屏暗夜磨砂玻璃章节卡_DarkGlassChapter_16x9_4s.mp4` (`32.0–35.5s`, text: `PART 02 · 五十年后的数字频谱解码`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:33.2–00:42.2`: "转机发生在半个世纪之后。一盒贴着气象局铅封的原始四分之一英寸盘式磁带，被数字化上传到了开源声学研究库。" |
| **S05** | `00:43.0–00:54.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_30_32段青紫均衡器频谱柱_EqualizerSpectrum_16x9_5s.mp4` | Loop 32-band harmonic analyzer unveiling hidden upper sideband carriers | Switch to `lut_03`; `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_16_地震声呐双通道频谱扫频_SeismicSonarSpectrum_16x9_4s.mp4` (`screen_blend`, `0.50`) | Hold `tension_build` | `[VO_SLOT_05]` `00:43.8–00:53.2`: "过去老式示波器只看得到主音阶，可现代傅里叶瀑布图把频率拉高十倍后，在人耳听不见的微弱副载波里，竟然浮现出规整得惊人的十六位脉冲矩阵。" |
| **S06** | `00:54.0–01:05.0` (`11.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_11_1970s_analog_radio_broadcast_booth_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_13_dutch_angle_tension_tilt.json` · Canted replay of glowing analog dial frequency needle | `film_16_复古VHS水平追踪扫描飘移_VHSTrackingShimmer_16x9_4s.mp4` + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_06_突发新闻绯红强调条_BreakingCrimsonRibbon_16x9.webm` (`SUBCARRIER FOUND · FSK 45.45 BAUD`) | `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_03_黑色侦探脉冲_NoirDetective_90bpm_high_tick_hat.wav` | `[VO_SLOT_06]` `00:54.8–01:04.2`: "这正是七十年代早期自动化气象电传机采用的四十五点四五波特频移键控——主音阶只是用来校准接收机漂移的导频，真正的信息藏在抖动边缘。" |
| **S07** | `01:05.0–01:17.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_21_全球经纬雷达网格扫描_GlobalLatLonRadar_16x9_5s.mp4` | Loop polar maritime triangulation grid plotting floating drift tracks | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_10_卫星轨道坐标锁定扫描_OrbitalGpsCrosshairSweep_16x9_4s.mp4` (`screen_blend`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_07]` `01:05.8–01:16.2`: "研究团队把连续十二个夜晚的解码数字连成一条折线，令人震惊的画面出现了：发射源根本不在陆地，而是在以每天六海里的速度向西南缓慢漂移。" |
| **S08** | `01:17.0–01:29.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_67_挪威峡湾极地暴风急雪_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Loop polar fjord blizzard & drifting ice expanse | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_04_历史时间轴脉冲标尺_TimelineScrubberRuler_16x9_4s.mp4` (`screen_blend`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_14_警报合成器临界截断_SirenSynthCriticalCutoff_120bpm_4s.wav` (`85.0–89.0s`) | Hold `tension_build` ramp -> razor silence @ `89.0s` | `[VO_SLOT_08]` `01:17.8–01:28.2`: "对照当年解密的极地科考年鉴，谜底终于浮出水面——那是一座被锚定在巨型冰山上的无人自动气象浮标，在断缆漂流后独自向南发送了十一年冰情坐标。" |
| **S09** | `01:29.0–01:41.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_51_碧蓝冰湖松林极地寒霜_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Serene polar glacial dawn reveal as 50-year mystery resolves | Restore `lut_09`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_02_极简白金双栏字幕条_EditorialWhiteGold_16x9.webm` (`89.5–100.0s`, text: `CASE CLOSED · DRIFTING ARCTIC BEACON #74`) | `climax_drop` (`bundle_09` full resonant release @ `0dB`) | `[VO_SLOT_09]` `01:29.8–01:40.2` (Poignant documentary payoff): "直到一九八五年春暖融冰，这座无人看守的小铁盒沉入深海，那段陪伴无数夜班报务员的四音符蜂鸣，才终于归于寂静。" |
| **S10** | `01:41.0–01:53.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_90_复古黑胶爵士酒吧暖光_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Warm analog glow honoring human archival preservation | `03_transitions_视频转场/trans_116_胶片灼烧毛边斜向擦除遮罩_FilmBurnRaggedStrip_LumaMatte_16x9.mp4` @ `101.0s` | `dialogue_voice_pocket` (warm reflection) | `[VO_SLOT_10]` `01:41.8–01:52.2`: "当年没人想到，这盒保存完好的旧磁带，不仅解开了一段无线电都市传说，还为现代气候学家补上了北极海冰漂移的珍贵十年实测数据。" |
| **S11** | `01:53.0–02:06.0` (`13.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_11_1970s_analog_radio_broadcast_booth_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Slow pull-out leaving the 1974 radio booth warmly lit in memory | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` closing line | `outro_resolve` (`drums` muted; lingering nostalgic chords) | `[VO_SLOT_11]` `01:53.8–02:04.8`: "有些信号发出去的时候无人听懂，可只要磁带还在转动，总会在另一个时代等到它的解码者。" |
| **S12** | `02:06.0–02:14.0` (`8.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4` | Dual investigative endcard (`+3.0s` smooth tail) | Left: `悬案时间线解剖档案` · Right: `失踪的博物院铜钥` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_12]` `02:06.8–02:12.8`: "感谢收看纪实调查档案系列，点击屏幕推荐回顾更多深度复盘。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Audio Authenticity**: When the creator drops external voiceover into `[VO_SLOT_01]` and `[VO_SLOT_06]`, layering a gentle `-28 dB` narrowband static hiss behind `hud_alpha_06` VU needle bounces creates instant 1974 broadcast realism.
- **Compiler Pack Binding**: Packaged in `script_pack_08_true_crime_investigation.json` (`episode_id: "script_32"`).
