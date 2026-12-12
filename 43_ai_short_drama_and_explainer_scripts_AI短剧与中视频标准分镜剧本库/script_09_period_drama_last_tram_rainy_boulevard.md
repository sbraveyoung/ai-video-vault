# Script 09 — Last Tram on the Rainy Boulevard / 雨夜林荫道的末班电车

> **Genre / 题材**: Republic & Period Drama (`9:16` Vertical 1930s Period Noir Short)  
> **Runtime / 总时长**: `54.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely rain-slicked 1930s tram boulevards, stained-glass gramophone salons, turntable needles, brass rotary phones, and `[VO_SLOT]` voiceover windows.

---

## 1. Premise & Structural Arc / 故事梗概与三幕结构

- **ZH 梗概**：一九三七年的秋雨打湿了梧桐大道的铁轨，十一点四十分的末班有轨电车从未在第三站停靠——可彩绘玻璃沙龙里的老留声机却准点放完了那首三分钟的华尔兹。顺着唱片纹路尽头的细微刻痕、老式拨盘电话与锁在书房抽屉里的旧车票，一场隔着雨幕的隐秘告别缓缓显影。
- **EN Logline**: Autumn rain glazes the tram rails of a 1930s boulevard as the 23:40 last tram rolls past Stop Three without braking. Inside an empty stained-glass salon, a gramophone needle reaches the run-out groove—where a tiny etched notch, a brass telephone, and an unpunched ticket unveil a coded midnight departure.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_14_复古港风霓虹成套配乐包_RetroHongKongKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与胶片质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube` | Intensity `0.80`, warm amber streetlamps + deep petrol-green shadows |
| Salon Chiaroscuro LUT (Shots 04–07) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_113_复古图书馆明暗对照调_VintageLibraryChiaroscuro.cube` | Intensity `0.72` |
| Analog Dust & Gate | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_13_超8毫米放映机尘埃划痕_Super8DustScratches_9x16_4s.mp4` | `screen_blend`, opacity `0.24`, loop |
| Rounded Film Frame | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_03_16mm圆角投影片门遮幅_16mmRoundedGate_9x16.png` | `alpha_over`, vintage projected framing |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass` | Warm sepia-gold serif captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM` / `C` / `30.0s` loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_04_emotional_piano_strings_75bpm_C_lead_melody.wav`
- **Ambience & Space**:
  - Rainy Street & Window (`-22 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_07_rainy_night_bedroom_30s.wav`
  - Wooden Salon Interior (`-24 dB`, Shots 03–07): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav`
  - Reverb IR for external `[VO_SLOT]` nostalgic voiceover: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav` (`12%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:05.5` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Slow push down rain-drenched tram tracks under amber streetlamps | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_21_胶片场记闪光快门定格_FilmShutterSnap_9x16_3s.mp4` (`0.0–2.4s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`1.4–5.0s`, text: `1937 · 霞飞路第三站`) | `intro_hook` (`bundle_04`) + `scape_07` wet street rain | `[VO_SLOT_01]` `00:00.8–00:04.9` (Warm, nostalgic narrator): "那年深秋每逢暴雨，十一点四十分的末班电车总会在梧桐路口慢半拍。" |
| **S02** | `00:05.5–00:11.0` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_01_1930s_shanghai_rainy_tram_street_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_18_train_rail_cadence_bob.json` · Subtle rhythmic rail-cadence bounce across gleaming iron tracks | `03_transitions_视频转场/trans_115_胶片灼烧毛边斜向擦除遮罩_FilmBurnRaggedStrip_LumaMatte_9x16.mp4` @ `5.5s` | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:06.1–00:10.4`: "乘客们以为是积水打滑，只有街角二楼的灯影知道，那是留给一个暗号的十五秒。" |
| **S03** | `00:11.0–00:16.5` (`5.5s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_04_1920s_gramophone_salon_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Warm stained-glass glow swaying over silent gramophone parlor | Apply `lut_113_复古图书馆明暗对照调_VintageLibraryChiaroscuro.cube` | Hold `dialogue_voice_pocket` + `scape_14` clock tick + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_10_黑胶加速旋起膨胀_VinylSpinUpSwell_2s.wav` @ `14.5s` | `[VO_SLOT_03]` `00:11.6–00:15.9`: "只要窗台上的铜留声机唱到第三段副歌，电车铃声就会连响两下，不停站直接驶往码头。" |
| **S04** | `00:16.5–00:22.0` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_15_vinyl_turntable_needle_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Vertical crop hovering above brass stylus skating on black shellac | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_15_复古拱门钥匙孔虹膜揭幕遮罩_AntiqueKeyholeArchIris_9x16_4s.mp4` (`16.5–20.0s`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_04]` `00:17.1–00:21.4`: "直到十一月十二日夜里，唱针落进了空白纹路，整条林荫道却再也没响起那两声清铃。" |
| **S05** | `00:22.0–00:27.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_06_brass_rotary_phone_noir_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Tight vertical push on silent brass telephone handset off its cradle | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass` highlights silent line | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_01_反向镲片微光抽吸_ReverseCymbalShimmerSuckback_2s.wav` @ `25.5s` | `[VO_SLOT_05]` `00:22.6–00:26.9`: "电话听筒斜搁在紫檀桌上，线路另一头早已被总机掐断。" |
| **S06** | `00:27.5–00:33.0` (`5.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_14_mahogany_study_library_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Slow uneasy push across tall mahogany bookshelves | `03_transitions_视频转场/trans_121_柯达绯红胶片烧灼闪白_KodakCrimsonFilmBurn_9x16.mp4` @ `27.5s` | `dialogue_voice_pocket` (sudden tender quiet) | `[VO_SLOT_06]` `00:28.1–00:32.4`: "所有人都以为联络站失守了，却没人注意书架最底层压着一只老式八音盒。" |
| **S07** | `00:33.0–00:38.5` (`5.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_32_brass_music_box_cylinder_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Macro sweep along golden brass pins on music-box cylinder | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`33.5–37.8s`, text: `密码滚筒 · 十三号码头`) | `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `36.5s` | `[VO_SLOT_07]` `00:33.6–00:37.9`: "滚筒上缺掉的七枚铜针，拼出的并不是曲谱，而是新一班轮渡的起航经纬。" |
| **S08** | `00:38.5–00:44.5` (`6.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_07_1920s_stained_glass_gramophone_salon_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Rising camera lifting toward rain-streaked stained glass catching dawn blue | Restore `lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube`; `film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` (`0.26`) | `climax_drop` (`bundle_04` full emotional piano & swelling strings @ `0dB`) | `[VO_SLOT_08]` `00:39.2–00:44.0` (Bittersweet triumph): "末班电车没有晚点——它把最后一份底片安全送出了封锁线，而空沙龙成了最温柔的盾牌。" |
| **S09** | `00:44.5–00:49.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_08_暗夜暴雨霓虹细雨淅沥_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Receding rain streaks dissolving golden streetlamps | Soft `0.6s` film burn dissolve | `outro_resolve` (`drums` muted; solo piano + warm cello decay) | `[VO_SLOT_09]` `00:45.1–00:49.0`: "许多年后铁轨被柏油覆盖，可每逢秋雨，仍像能听见那两声越过夜色的电车铃。" |
| **S10** | `00:49.5–00:54.0` (`4.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_04_暗金宿命反转定格边框_GoldTwistCliffhanger_9x16_4.5s.mp4` | Locked gold period-drama outro card | Endcard caption: `民国旧档 · 第二卷 十三号码头` | `outro_resolve` fade-out `1.2s` into rain hush | `[VO_SLOT_10]` `00:50.2–00:53.2`: "下集，追踪那张未打孔的车票。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Gate Alignment**: Keep `gate_03_16mm圆角投影片门遮幅_16mmRoundedGate_9x16.png` active across S01–S09 (`alpha_over`) and drop it cleanly at `49.5s` so the final gold bumper breaks out full-bleed.
- **Compiler Pack Binding**: Packaged in `script_pack_03_period_drama.json` (`episode_id: "script_09"`).
