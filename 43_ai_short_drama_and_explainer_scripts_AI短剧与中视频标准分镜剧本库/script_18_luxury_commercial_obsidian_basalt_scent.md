# Script 18 — Obsidian Basalt Scent Manifesto / 黑曜玄武岩香氛宣言

> **Genre / 题材**: Luxury E-Commerce & Commercial Storytelling (`9:16` Vertical Haute Parfumerie Film)  
> **Runtime / 总时长**: `40.0s` (`9` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — brand-agnostic haute fragrance campaign built from volcanic basalt podiums, black-sand sea surf, glowing amber crystal decanters, liquid gold silk, and `[VO_SLOT]` voiceover cues.

---

## 1. Premise & Structural Arc / 创意概念与节奏结构

- **ZH 创意简述**：一款木质烟熏海洋调高奢香氛的视觉宣言：将“前调海盐冷雾—中调火山岩矿—尾调琥珀沉香”的三层嗅觉金字塔，完整转译为冰岛玄武岩巨浪、熔岩余烬微粒、黑金流光舞台与琥珀水晶瓶的光影变奏。全程无具体商标与人物，聚焦极致材质张力与高级暗调声画冲击。
- **EN Creative Concept**: A visual olfactive pyramid for an artisanal mineral-woody fragrance: cold volcanic surf embodies the top note, smoldering basalt embers define the heart, and molten gold silk & crystal amber anchor the base—choreographed to a taut `120 BPM` luxury house pulse.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_03_高奢黑金122BPM商业带货节奏_Luxury122PromoSnap_15s_9x16.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_11_黑金奢华商业质感_BlackGoldLuxury.cube` | Intensity `0.82`, obsidian blacks + radiant molten-gold highlights |
| Volcanic Surf LUT (Shots 01–02) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_128_玄武岩温泉石板冷灰调_BasaltThermalSpaSlate.cube` | Intensity `0.78`, damp mineral slate contrast |
| Anamorphic Flare | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_13_镜头镀膜玻璃反光扫掠_GlassReflectionSweep_9x16.mp4` | `screen_blend`, opacity `0.38` across crystal bottle cuts |
| Ember Burst Transition | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_08_炽焰星火旋涡爆发套件_EmberVortexBurst_9x16_60fps.mp4` | Marks olfactory shift from cold ocean top note to warm amber heart (`16.5s`) |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_13_电商红金促销角标_9x16.ass` | Minimal uppercase note tags (`TOP · HEART · BASE`) |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_08_luxury_fashion_house.json` (`120 BPM` / `Cm`)
- **Ambience & Space**:
  - Stone Cavern Resonance (`-24 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_32_luxury_stone_spa_pool_30s.wav`
  - Velvet Cavern IR for low-register `[VO_SLOT]` manifesto: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_14_stone_spa_cavern_3.40s.wav` (`12%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_74_冰岛黑沙滩玄武岩巨浪雾_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Frothing glacial surf smashing against jet-black volcanic basalt | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_13_黑曜石聚光灯高奢升台_ObsidianSpotlightPodium_9x16_3s.mp4` (`screen_blend`, `0.0–2.6s`) | `intro_hook` (`bundle_08`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_03_超低频滑音爬升_SubPitchGlideRiser_2s.wav` @ `2.5s` | `[VO_SLOT_01]` `00:00.8–00:04.1` (Deep, sculptural luxury voice): "有些气味不讨好任何人——它只属于冷却后的火山岩与午夜海风。" |
| **S02** | `00:04.5–00:09.0` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_35_冰岛黑沙滩白浪玄武岩_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Crisp punch-in onto mist rising off dark hexagonal stone | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`5.0–8.5s`, text: `TOP NOTE · 海盐矿石冷雾`) | Switch -> `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_13_抖音时尚走秀_DouyinCatwalk_120bpm_low_subkick.wav` | `[VO_SLOT_02]` `00:05.0–00:08.5`: "前调：凛冽海盐撞碎在黑色玄武岩上，瞬间清冷克制。" |
| **S03** | `00:09.0–00:13.5` (`4.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/pro_podium_02_volcanic_basalt_ember_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_02_suspense_dolly_zoom_vertigo.json` · Slow dramatic approach toward glowing obsidian basalt pedestal | Switch LUT to `lut_11_黑金奢华商业质感_BlackGoldLuxury.cube`; `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_27_熔岩火星火山爆燃冲锋_VolcanicEmberSurge_9x16_3s.mp4` (`screen_blend`, `0.35`) | `tension_build` (`drums 0dB`, `bass 0dB`) | `[VO_SLOT_03]` `00:09.5–00:13.0`: "中调：岩缝深处的余烬缓缓升温，烘出黑胡椒与炙烤雪松的干燥木香。" |
| **S04** | `00:13.5–00:18.0` (`4.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_20_glowing_fireplace_embers_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_06_heartbeat_double_pulse_zoom.json` · Vertical macro crop hovering over breathing crimson-gold charcoal glow | `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/av_trans_08_炽焰星火旋涡爆发套件_EmberVortexBurst_9x16_60fps.mp4` @ `17.5s` | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_17_高奢香槟微光蓄势_LuxuryShimmerBuildCutoff_120bpm_4s.wav` (`14.0–18.0s`) | `[VO_SLOT_04]` `00:14.0–00:17.3`: "冰与火在同一秒平衡，留下极具辨识度的暗夜留白。" |
| **S05** | `00:18.0–00:22.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_33_流金丝绸微距粒子奢华_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Flowing molten-gold silk and suspended micro-sparks | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`18.4–22.0s`, text: `BASE NOTE · 琥珀沉香岩兰草`) | `climax_drop` (`bundle_08` full 4 stems @ `0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav` @ `18.0s` | `[VO_SLOT_05]` `00:18.6–00:22.1`: "尾调：琥珀树脂与岩兰草缠绕成丝绒般的贴肤暖意，余韵绵延十二小时。" |
| **S06** | `00:22.5–00:27.0` (`4.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_29_crystal_amber_decanter_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Center `9:16` sculptural sweep across heavy faceted amber crystal flacon | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_13_镜头镀膜玻璃反光扫掠_GlassReflectionSweep_9x16.mp4` (`screen_blend`, `0.40`) | Hold `climax_drop` | `[VO_SLOT_06]` `00:23.0–00:26.5`: "手工切割重磅水晶瓶身，每一道棱面都折射黑曜岩的冷峻锋芒。" |
| **S07** | `00:27.0–00:31.5` (`4.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_14_竖屏黑曜石奢华金光舞台_ObsidianGoldStage_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Hero architectural gold spotlight sweep over obsidian pedestal | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_17_旋转菱形光圈展开遮罩_RotatingDiamondAperture_9x16_4s.mp4` (`27.0–30.5s`) | `dialogue_voice_pocket` (refined breath before final tagline) | `[VO_SLOT_07]` `00:27.5–00:31.0` (Iconic manifesto close): "黑曜岩本源浓香精——不必喧哗，气场自成疆域。" |
| **S08** | `00:31.5–00:36.0` (`4.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/pro_podium_04_champagne_gold_silk_drape_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Pull back across champagne silk folds for gift-box packshot composite | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_13_电商红金促销角标_9x16.ass` limited edition engraving tag | `outro_resolve` (`drums` muted; warm Cm bass + glassy shimmer) | `[VO_SLOT_08]` `00:32.0–00:35.5`: "随单附赠专属刻字服务与同系列试香礼遇。" |
| **S09** | `00:36.0–00:40.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_02_黑金流光高奢章节卡_BlackGoldChapter_9x16_4s.mp4` | Locked black-gold high-luxury endcard | Packshot `[LOGO_SLOT]` · `OBSIDIAN BASALT · EXTRAIT` | `outro_resolve` fade-out `1.0s` | `[VO_SLOT_09]` `00:36.5–00:39.2`: "即刻开启你的暗夜签名。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Visual Contrast**: Let S01–S02 run cold desaturated mineral slate (`lut_128`) before igniting into rich black-gold (`lut_11`) on S03 (`pro_podium_02`) so viewers immediately experience the transition from "cold ocean spray" to "warm volcanic heart".
- **Compiler Pack Binding**: Packaged in `script_pack_05_luxury_commercial.json` (`episode_id: "script_18"`).
