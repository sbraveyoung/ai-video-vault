# Script 27 — How Tang Timber Brackets Survive Quakes / 唐代斗拱的抗震力学奇迹

> **Genre / 题材**: Science, Architecture & History Documentary (`16:9` Widescreen Oriental Structural Engineering Docu)  
> **Runtime / 总时长**: `144.0s` (`13` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely vermilion Tang palace throne halls, Chinese lattice studios, seismic spectrum HUDs, candlelit palace corridors, and `[VO_SLOT]` architectural engineering narration.

---

## 1. Premise & Structural Arc / 纪录片主线与章节结构

- **ZH 专题简述**：不用一根铁钉，全凭木头相互咬合，为何历经千年强震的唐宋木构大殿依然稳如磐石？本片以“悬挑荷载转移—半刚性榫卯摩擦耗能—斗拱层叠减震弹簧”三大现代结构力学视角，搭配朱红大殿实景、地震频谱扫频、新中式格栅与柱状力学对比，把东方古建筑的“以柔克刚”讲透、拍美。
- **EN Documentary Arc**: Built without a single iron nail, how have monumental Tang-era timber halls survived a millennium of severe earthquakes? Combining vermilion throne-hall plates, seismic sonar overlays, and structural-load charts, this 144-second engineering documentary unpacks cantilevered weight transfer, mortise-and-tenon friction damping, and multi-tiered bracket base-isolation.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_115_朱红丝绸宫廷夜宴调_CrimsonSilkPalaceNight.cube` | Intensity `0.74`, imperial vermilion beams & gilded shadow depth |
| Timber Daylight LUT (Shots 04, 07, 10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_02_古风仙侠温润胶片_GuofengWarmJade.cube` | Intensity `0.70` |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` | `overlay_blend`, opacity `0.16` |
| Ink Chapter Wipe | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_17_横屏古风宣纸朱印转章卡_InkSealChapterWipe_16x9_4.2s.mp4` | Separates historical observation from seismic engineering breakdown |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` | Refined bilingual museum documentary subtitles |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json` (`80 BPM` / `Am` — majestic historic cadence!)
- **Ambience & Space**:
  - Ancient Courtyard Air (`-25 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_16_red_silk_rainy_courtyard_30s.wav`
  - Palace Courtyard IR (`[VO_SLOT]` grand opening & finale): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_15_ancient_palace_courtyard_2.90s.wav` (`10%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:10.0` (`10.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_11_tang_vermilion_throne_hall_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Loop upward tilt showcasing soaring vermilion columns & deep overhanging eaves | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_12_泼墨金箔惊雷画卷展开_InkGoldScrollUnfurl_16x9_3s.mp4` (`screen_blend`, `0.0–2.8s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_08_国风玉翠水墨卷轴标_JadeInkScrollTab_16x9.webm` (`2.4–9.2s`, text: `古建力学 · 唐风斗拱抗震奇迹`) | `intro_hook` (`bundle_02`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_30_古战场巨鼓天地重击_ColossalWarDrumDrop_4s.wav` @ `1.5s` (`-12 dB` dignified boom) | `[VO_SLOT_01]` `00:01.0–00:09.2` (Majestic documentary narrator): "数百吨重的巨型屋顶悬挑出墙外三四米，柱梁之间没有一颗铁钉——可历经上千年烈震风雨，这些唐宋木构大殿为何反而比许多砖石高塔活得更久？" |
| **S02** | `00:10.0–00:21.0` (`11.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_05_tang_dynasty_vermilion_throne_hall_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Architectural center push framing the massive bracket cluster zone | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_16_青光折线目标指引标注_CalloutPointerCyan_16x9_4s.mp4` (`screen_blend`, pinning column-top bracket cluster) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:10.8–00:20.2`: "答案藏在立柱与屋檐交界处那簇层层叠叠的木构花冠里——斗拱。在现代结构工程师眼中，它绝不是华丽装饰，而是一套精密的三维减震系统。" |
| **S03** | `00:21.0–00:32.0` (`11.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_06_新中式雕花格栅禅光流动_ChineseLatticeGlow_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_19_micro_breathing_interview_lock.json` · Loop illuminated lattice studio framing engineering diagram | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_32_解说图表L型侧栏滑入遮罩_LShapedExplainerSidePanel_16x9_4s.mp4` (`21.0–31.0s`) + `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_02_数字步骤徽章02弹窗_StepBadge02_16x9_3s.mp4` | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:21.8–00:31.2`: "方形木块叫‘斗’，弓形承托短梁叫‘拱’。当深远出檐把雨水挡在夯土墙之外，斗拱首先扮演了杠杆支点，把屋顶巨重均匀分散进整圈立柱。" |
| **S04** | `00:32.0–00:43.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_83_皇宫鎏金长廊摇曳烛海_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Loop long colonnade perspective highlighting rhythmic column grid | Apply `lut_02_古风仙侠温润胶片_GuofengWarmJade.cube`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_08_国风玉翠水墨卷轴标_JadeInkScrollTab_16x9.webm` (`32.5–42.0s`, text: `结构核心 · 墙倒屋不塌`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_04]` `00:32.8–00:42.2`: "与西方砌体承重墙不同，东方传统大殿实行‘柱承重、墙围护’。哪怕外围土墙在震动中坍塌，只要木柱框架不断，整座屋盖依然完好无损。" |
| **S05** | `00:43.0–00:54.0` (`11.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_17_横屏古风宣纸朱印转章卡_InkSealChapterWipe_16x9_4.2s.mp4` | `4.2s` ink-seal bumper seamlessly resolving into `vset_04` engineering stage (`6.8s`) | Transition to `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4` (`47.2–54.0s`) + `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_16_地震声呐双通道频谱扫频_SeismicSonarSpectrum_16x9_4s.mp4` (`screen_blend`) | `tension_build` (`drums 0dB`, `bass 0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_22_古风武侠战鼓_WuxiaWarDrums_132bpm_low_subkick.wav` @ `-16 dB` | `[VO_SLOT_05]` `00:44.0–00:53.2`: "那么当七级强震的水平剪切波突然袭来，木结构为什么不会像脆性钢筋水泥那样瞬间折断？" |
| **S06** | `00:54.0–01:05.0` (`11.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_05_tang_dynasty_vermilion_throne_hall_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_05_seismic_impact_trauma_shake.json` · Controlled rhythmic seismic sway visualizing horizontal ground motion | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_16_地震声呐双通道频谱扫频_SeismicSonarSpectrum_16x9_4s.mp4` (`screen_blend`, `0.55`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav` (`-10 dB` seismic pulse @ `54.5s`) | `[VO_SLOT_06]` `00:54.8–01:04.2`: "秘密在于三道接力防线。第一道在柱脚——木柱并不深埋地下，而是直接浮搁在光滑的石柱础上，强震时允许柱脚产生毫米级微滑移，相当于天然隔震支座。" |
| **S07** | `01:05.0–01:17.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_23_红蓝VS双条实力对比槽_DualBarVS_16x9_4s.mp4` | Loop VS load-dissipation chart (`Rigid Bolted Joint` vs `Semi-Rigid Mortise-Tenon`) | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_02_极简白金双栏字幕条_EditorialWhiteGold_16x9.webm` (`65.5–76.0s`, text: `第二道防线 · 半刚性榫卯摩擦耗能`) | `dialogue_voice_pocket` (crisp physics breakdown) | `[VO_SLOT_07]` `01:05.8–01:16.2`: "第二道防线在梁柱节点的榫卯咬合。它不是绝对死板的刚性焊接，而是允许微小转角与挤压变形的‘半刚性连接’，把高达三成的地震动能直接转化为木材摩擦热能。" |
| **S08** | `01:17.0–01:29.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_09_50占比科技环形仪表盘_RingGauge50_16x9_4s.mp4` | Loop damping ratio gauge flanked by `vset_06` Chinese lattice texture | `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/hud_18_赛博光学深度激光扫描网_OpticalDepthLaserGrid_16x9_4s.mp4` (`screen_blend`, `0.36`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_08]` `01:17.8–01:28.2`: "最绝妙的是第三道防线——层叠斗拱本身。当几百个斗与拱随着地震波层层错动滑移，整组斗拱就像汽车底盘的叠片弹簧，瞬间拉长了建筑的自振周期。" |
| **S09** | `01:29.0–01:41.0` (`12.0s`) | `22_infographic_and_data_videos_数据图表与科普动效视频/info_03_双色对比分组柱状图_GroupedBarChart_16x9_5s.mp4` | Loop frequency-shift chart comparing destructive earthquake peak frequency vs lengthened timber-hall natural period | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_04_数字步骤徽章04弹窗_StepBadge04_16x9_3s.mp4` (`screen_blend`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_09]` `01:29.8–01:40.2`: "在结构动力学里，避开共振就等于赢了一半。现代振动台等比例实验证实，加装多层斗拱后，传入屋顶的峰值加速度可削减将近一半。" |
| **S10** | `01:41.0–01:53.0` (`12.0s`) | `08_broll_videos_动态自然空镜视频/broll_120_宽银幕235皇宫鎏金烛海史诗_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop widescreen 2.35:1 golden palace corridor majesty | Restore `lut_115`; `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_24_国风雷霆蓄势高潮_GuofengThunderBuildRiser_120bpm_8s.wav` (tail `109.0–113.0s`) | Hold `tension_build` majestic ramp | `[VO_SLOT_10]` `01:41.8–01:52.2`: "更令人赞叹的是屋顶本身那股沉甸甸的垂向自重：平时压紧每一处榫头，地震晃完之后，重力又像一双稳重的手，把微微错位的木构件自动拉回原位。" |
| **S11** | `01:53.0–02:05.0` (`12.0s`) | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_11_tang_vermilion_throne_hall_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop grand vermilion palace showcase | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_15_横屏史诗黑金星芒爆发套件_EpicGoldStarburst_16x9_60fps.mp4` @ `113.0s` | `climax_drop` (`bundle_02` full majestic imperial orchestra @ `0dB`) | `[VO_SLOT_11]` `01:53.8–02:04.2` (Awe-inspiring architectural synthesis): "西方建筑以绝对坚硬对抗自然之力，而盛唐木构却在千年前就参透了最高级的抗震哲学——用柔韧的形变，把毁灭性的冲击化于无形。" |
| **S12** | `02:05.0–02:16.0` (`11.0s`) | `08_broll_videos_动态自然空镜视频/broll_24_云端群山日出流金光束_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Loop sunrise breaking over misty mountain peaks | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` closing legacy caption | `outro_resolve` (`drums` muted; noble guzheng & strings fade) | `[VO_SLOT_12]` `02:05.8–02:15.2`: "至今，许多现代超高层摩擦摆隔震支座，依然在用钢与橡胶重复着唐代木匠用方斗与弓木写下的古老方程。" |
| **S13** | `02:16.0–02:24.0` (`8.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_24_横屏终章宿命宏大落幕底卡_SeasonFinaleOutro_16x9_5s.mp4` | Grand closing frame (`+3.0s` smooth tail) | Next episode: `丝路绿洲驿站与水利智慧` | `outro_resolve` fade-out `1.5s` | `[VO_SLOT_13]` `02:16.8–02:22.8`: "下期我们西出玉门，探访丝路大漠深处的绿洲驿站与地下水利奇迹。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Seismic Visual Sync**: On S06 (`54.0–65.0s`), run `camcurve_05_seismic_impact_trauma_shake.json` at `0.45x` amplitude over `era_05_tang_dynasty_vermilion_throne_hall_16x9.png` synced with `hud_16` seismic waveform so the structural damping explanation feels tangible without blurring detail.
- **Compiler Pack Binding**: Packaged in `script_pack_07_science_arch_history_docu.json` (`episode_id: "script_27"`).
