# Script 26 — Acoustics of Ancient Stone Halls / 古石穹顶建筑声学密码

> **Genre / 题材**: Science, Architecture & History Documentary (`16:9` Widescreen Architectural Acoustics Docu)  
> **Runtime / 总时长**: `136.0s` (`12` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely vaulted Gothic stone naves, marble museum rotundas, gilded opera halls, sunken stone temples, sonar spectrum overlays, and real convolution reverb IR demonstrations!

---

## 1. Premise & Structural Arc / 纪录片主线与章节结构

- **ZH 专题简述**：在没有麦克风与数字功放的年代，古代建筑师如何让一声轻叩在百米石殿中清晰传到最后排，却又不沦为混沌回声？本片直接联动素材库 `36_` 实测卷积脉冲响应（IR：`ir_13` `3.10s`、`ir_14` `3.40s`、`ir_16` `4.20s`），结合 `22_` 32 段均衡频谱与 `37_` 声呐扫频，让观众既用眼睛“看见”声波反射路径，又用耳朵亲历不同穹顶几何的混响时间（RT60）。
- **EN Documentary Arc**: Long before electronic amplification, how did ancient stone builders carry a whisper across a hundred-meter nave without drowning it in mud? Pairing candlelit stone naves, marble rotundas, and gilded theaters with live spectral HUDs and real `36_` convolution impulse responses (`3.10s` to `4.20s` RT60), this 136-second film turns architecture into a playable musical instrument.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_119_新古典美术馆石雕灰调_NeoclassicalMuseumStone.cube` | Intensity `0.76`, carved limestone clarity & warm candle luminance |
| Cathedral Candle LUT (Shots 01 & 06) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_129_微距悬疑烛光暗暖调_MacroMysteryCandlelight.cube` | Intensity `0.62`, golden stone vault glow |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` | `overlay_blend`, opacity `0.16` |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` | Minimalist architectural serif bilingual captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json` (`104 BPM` / `F`)
- **Live Acoustic Space Showcase (`36_` Roomtones + Real Convolution IRs)**:
  - Marble Rotunda (`-24 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav` + IR `ir_13_museum_marble_rotunda_3.10s.wav`
  - Stone Cavern (`-24 dB`, Shot 05): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_32_luxury_stone_spa_pool_30s.wav` + IR `ir_14_stone_spa_cavern_3.40s.wav`
  - Grand Cathedral Vault IR (`[VO_SLOT]` A/B acoustic demo on Shot 06): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav` (`22%` wet during demo sentence!).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_12_candlelit_gothic_cathedral_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Loop rising tilt up ribbed stone arches lit by warm tapers | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_08_绯红丝绸帷幕剧场拉开_CrimsonSilkCurtain_16x9_3s.mp4` (`screen_blend`, `0.0–2.5s`, `0.45`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_14_黑色纪录片石板竖标_NoirDocSlateStrip_16x9.webm` (`2.2–9.0s`, text: `ACOUSTIC ARCHITECTURE · 石殿声学密码`) | `intro_hook` (`bundle_11`) + `scape_21` deep stone hush | `[VO_SLOT_01]` `00:01.0–00:09.2` (Reverent documentary narrator): "踏入一座建于八百年前的石砌大殿，你甚至不必抬头看穹顶——只要轻轻迈出一步，空间就会用回声向你报出自己的精确尺度。" |
| **S02** | `00:10.0–00:21.0` (`11.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_21_museum_marble_rotunda_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Symmetrical push toward neoclassical circular dome | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_11_章节片头卡片PART01_ChapterPart01_16x9_4s.mp4` + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_16_地震声呐双通道频谱扫频_SeismicSonarSpectrum_16x9_4s.mp4` (`screen_blend`, `0.42`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:10.8–00:20.2`: "声音在空气里以每秒三百四十米奔跑。当它撞上致密光滑的大理石弧壁，超过百分之九十七的能量不会被吸收，而是像台球一样被弹向对面。" |
| **S03** | `00:21.0–00:32.0` (`11.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_30_32段青紫均衡器频谱柱_EqualizerSpectrum_16x9_5s.mp4` | Loop 32-band frequency decay visualization over dark architectural slate | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_02_极简白金双栏字幕条_EditorialWhiteGold_16x9.webm` (`21.5–31.0s`, text: `RT60 · 混响衰减六十十分贝耗时`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:21.8–00:31.2`: "声学家用一个核心指标衡量空间的回响性格——RT60，也就是声源骤停后，声压级衰减六十分贝所需的时间。" |
| **S04** | `00:32.0–00:44.0` (`12.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_32_luxury_stone_spa_pool_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Calm stone-cavern pool demonstrating specular water & stone early reflections | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_30_同心涟漪光环扩散遮罩_ConcentricRippleRingMask_16x9_4s.mp4` (`32.0–36.5s`) | Hold `dialogue_voice_pocket` + swap bed to `scape_32` | `[VO_SLOT_04]` `00:32.8–00:43.2`: "在封闭石窟与圆顶水池里，声波沿着弧形拱顶贴壁滑行，形成奇妙的‘回音壁效应’——站在直径三十米外的对面，竟能听清细如游丝的低语。" |
| **S05** | `00:44.0–00:56.0` (`12.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_08_candlelit_gothic_cathedral_nave_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Tall vertical perspective down stone colonnade | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_alpha_06_双声道VU音频电平轨_DualStereoVuMeter_16x9.webm` (`alpha_over`, showing long reverb tail) | `tension_build` (`drums 0dB`, `bass 0dB`); convolve `[VO_SLOT_05]` via `ir_16_grand_cathedral_canyon_4.20s.wav` (`22%` wet!) | `[VO_SLOT_05]` `00:44.8–00:55.2` (Live acoustic IR demo): "听听你此刻耳边的空间变化——长达四点二秒的石穹混响，让单声部吟唱自动叠成恢弘和声，却也会让快速语速瞬间糊成一团。" |
| **S06** | `00:56.0–01:08.0` (`12.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_15_mossy_sunken_stone_temple_ruins_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_21_reveal_crane_descend.json` · Descend across ancient carved stone reliefs & recessed niches | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_16_青光折线目标指引标注_CalloutPointerCyan_16x9_4s.mp4` (`screen_blend`, pointing to fluted column carvings) | Return dry `[VO_SLOT]`; `dialogue_voice_pocket` | `[VO_SLOT_06]` `00:56.8–01:07.2`: "为了驯服刺耳的颤动回声，古代石匠想出了一套惊人的物理办法：他们把整面墙雕成深浅错落的壁龛、柱槽与莲花藻井，用来打散高频声束。" |
| **S07** | `01:08.0–01:20.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_62_极简美术馆白墙胶片质感_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Loop crisp architectural geometry modeling modern acoustic diffusers | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_14_横屏宽银幕史诗黑金片头卡_EpicGoldChapter_16x9_4.5s.mp4` (`68.0–72.0s`, text: `PART 02 · 共鸣陶罐与剧场演化`) | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_04_现代科技科普_TechExplainer_100bpm_low_subkick.wav` | `[VO_SLOT_07]` `01:09.2–01:19.2`: "更巧妙的是隐藏在墙体内部的空心陶瓮——也就是两千年前就已经投入实战的亥姆霍兹共振器，专门精准吃掉容易轰鸣的低频驻波。" |
| **S08** | `01:20.0–01:32.0` (`12.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_14_gilded_vintage_opera_theater_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop sweeping view of horseshoe gilded opera balconies & velvet boxes | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_14_黑色纪录片石板竖标_NoirDocSlateStrip_16x9.webm` (`80.5–91.0s`, text: `黄金平衡 · RT60 = 1.6s–2.0s`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_08]` `01:20.8–01:31.2`: "当建筑演化到近代音乐厅与歌剧院，马蹄形包厢、木质贴面与织物座椅把混响精确收敛到一点六至两秒——兼顾弦乐的丰满光泽与对白的字字清晰。" |
| **S09** | `01:32.0–01:44.0` (`12.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop impulse-response acoustic ray-tracing sphere | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_16_地震声呐双通道频谱扫频_SeismicSonarSpectrum_16x9_4s.mp4` (`screen_blend`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `102.0s` | Hold `tension_build` crescendo | `[VO_SLOT_09]` `01:32.8–01:43.2`: "今天，工程师只需在古迹中央录制一声短短的脉冲响应，就能用卷积数学，把整座千年石殿的声学指纹永远保存进数字音频引擎里。" |
| **S10** | `01:44.0–01:56.0` (`12.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_21_museum_marble_rotunda_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Monumental ascent into sunlit skylight oculus | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_12_横屏胶片漏光琥珀烧灼套件_CinemaLightLeakBurn_16x9_60fps.mp4` @ `104.0s` | `climax_drop` (`bundle_11` full warm orchestral horizon @ `0dB`) | `[VO_SLOT_10]` `01:44.8–01:55.2` (Grand reflection): "石块看似沉默凝固，可一旦光影与声波穿梭其间，每一座伟大的古建筑，都是一件等待被敲响的巨型乐器。" |
| **S11** | `01:56.0–02:08.0` (`12.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_12_candlelit_gothic_cathedral_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back down candlelit aisle as silence settles | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` closing epigram | `outro_resolve` (`drums` muted; lingering strings + natural stone decay) | `[VO_SLOT_11]` `01:56.8–02:07.2`: "下一次走进古老的石殿或礼堂，不妨停下脚步听三秒——你会听见数百年前工匠写进石头里的和声。" |
| **S12** | `02:08.0–02:16.0` (`8.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_24_横屏终章宿命宏大落幕底卡_SeasonFinaleOutro_16x9_5s.mp4` | Documentary finale card (`+3.0s` hold) | Next episode card: `唐代斗拱的抗震力学奇迹` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_12]` `02:08.8–02:14.8`: "下期我们转向东方木构建筑，拆解千年唐风斗拱如何化解强震冲击。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Acoustic Signature**: Shot 05 (`00:44.8–00:55.2`) is specifically scripted for a live `afir` FFmpeg convolution demo using `36_.../ir_16_grand_cathedral_canyon_4.20s.wav` on the creator's `[VO_SLOT_05]` track so viewers literally hear the cathedral's `4.20s` RT60 tail!
- **Compiler Pack Binding**: Packaged in `script_pack_07_science_arch_history_docu.json` (`episode_id: "script_26"`).
