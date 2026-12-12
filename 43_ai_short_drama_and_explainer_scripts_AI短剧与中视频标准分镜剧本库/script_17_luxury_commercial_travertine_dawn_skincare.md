# Script 17 — Travertine Dawn Skincare Film / 洞石晨曦高奢护肤短片

> **Genre / 题材**: Luxury E-Commerce & Commercial Storytelling (`9:16` Vertical Prestige Skincare Film)  
> **Runtime / 总时长**: `38.0s` (`9` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — brand-agnostic botanical skincare commercial built from travertine water-ripple podiums, morning glasshouses, dewdrop macro nature B-roll, silk vanity plates, and external `[VO_SLOT]` voice cues.

---

## 1. Premise & Structural Arc / 创意概念与节奏结构

- **ZH 创意简述**：无需任何人物出镜或喧嚣口号，以清晨六点半的第一缕柔光为主角，将植物精萃护肤的“水润修护”具象为天然洞石上的细密水纹、温室晨露、白玉大理石树影与奶油弧墙微光。全片采用 `120 BPM` 高奢极简电子节拍，预留清晰瓶身视觉居中安全区，可直接叠加任意客户产品透明抠图（Alpha PNG / 3D 渲染）直出院线级 TCV 竖屏广告。
- **EN Creative Concept**: A serene, zero-model prestige skincare commercial structured around 06:30 AM light. Dewdrops on emerald leaves, sunlit botanical glasshouses, white-marble foliage shadows, and warm travertine water-ripple podiums embody cellular hydration—leaving generous central composition zones ready for any bottle key-visual composite.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_03_高奢黑金122BPM商业带货节奏_Luxury122PromoSnap_15s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_10_高奢商业广告成套配乐包_LuxuryCommercialKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_123_五星酒店洞石温润暖调_FiveStarTravertineWarmth.cube` | Intensity `0.78`, creamy warm travertine & golden daylight highlights |
| Botanical Glow LUT (Shots 02–03) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_15_高调清新奶油治愈风_CreamyBrightClean.cube` | Intensity `0.65`, luminous translucent morning mist |
| Subtle Film Polish | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` | `overlay_blend`, opacity `0.14` (editorial silk softness) |
| Liquid Transition | `03_transitions_视频转场/trans_109_同心水波涟漪扩散遮罩_ConcentricWaterRipple_LumaMatte_9x16.mp4` | Connects botanical dew to travertine hero podium |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_09_极简磨砂白条_9x16.ass` | Clean editorial typography centered at `Y=1520` |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_08_luxury_fashion_house.json` (`120 BPM` / `Cm` / `30.0s` loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_lead_melody.wav`
- **Ambience & Space**:
  - Morning Glasshouse & Stone Spa (`-25 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_23_botanical_glasshouse_morning_30s.wav` (Shots 01–04) -> `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_32_luxury_stone_spa_pool_30s.wav` (Shots 05–09).
  - Airy Spa Reverb IR for whispered `[VO_SLOT]` brand manifesto: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_14_stone_spa_cavern_3.40s.wav` (`9%` subtle silk tail).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.0` (`4.0s`) | `08_broll_videos_动态自然空镜视频/broll_58_清晨粉色朝霞云海微风_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Soft blush sunrise rolling over silent cloud sea | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_25_极简包豪斯动态几何裂变_BauhausSplitReveal_9x16_3s.mp4` (`screen_blend`, `0.0–2.4s`, `0.60` opacity) | `intro_hook` (`bundle_08`) + `scape_23` soft dawn air | `[VO_SLOT_01]` `00:00.7–00:03.6` (Airy, velvet manifesto tone): "清晨六点三十分，第一缕柔光落在还未苏醒的肌肤纹理之上。" |
| **S02** | `00:04.0–00:08.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_92_清晨露珠翠叶超微距晨光_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Ultra-macro crystalline dewdrop trembling on fresh botanical leaf | Apply `lut_15_高调清新奶油治愈风_CreamyBrightClean.cube`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_19_暖调生活奶油圆角标_WarmCreamRoundedBadge_9x16.webm` (`4.5–8.0s`, text: `冷萃植萃 · 晨露精纯`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:04.5–00:08.0`: "每一滴冷萃植物精华，都源自海拔两千米的清晨微露。" |
| **S03** | `00:08.5–00:13.0` (`4.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_23_botanical_glasshouse_morning_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Sunbeams streaming through empty glasshouse arches | `03_transitions_视频转场/trans_109_同心水波涟漪扩散遮罩_ConcentricWaterRipple_LumaMatte_9x16.mp4` @ `8.5s` | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `11.0s` | `[VO_SLOT_03]` `00:09.1–00:12.5`: "不靠厚重封闭，只用微分子渗透，唤醒底层水循环。" |
| **S04** | `00:13.0–00:17.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_95_白玉大理石树影光斑展台_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Dappled sunlight swaying across white marble showcase plinth | Restore `lut_123`; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_09_极简磨砂白条_9x16.ass` minimal spec callout (`72H BARRIER LOCK`) | `tension_build` (`drums 0dB`, `bass 0dB`) + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_15_抖音时尚走秀_DouyinCatwalk_120bpm_high_tick_hat.wav` | `[VO_SLOT_04]` `00:13.5–00:17.0`: "七十二小时长效锁水，让光泽像晨风掠过白玉般自然通透。" |
| **S05** | `00:17.5–00:22.0` (`4.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_13_竖屏奶油弧墙晨光柔动_CreamArchLight_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Gentle architectural shadow drift across cream plaster arch | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_21_正弦液态波浪分屏遮罩_SinusoidalLiquidDivider_9x16_4s.mp4` (`17.5–21.0s`) | Hold `tension_build` + swap bed to `scape_32` calm mineral spa water | `[VO_SLOT_05]` `00:18.0–00:21.4`: "零香精、零硅感负担，给敏感脆弱期一场安静的深呼吸。" |
| **S06** | `00:22.0–00:26.5` (`4.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/plate_27_overhead_silk_cosmetic_vanity_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Overhead flat-lay glide above ivory silk vanity folds (product composite zone) | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_17_高奢香槟微光蓄势_LuxuryShimmerBuildCutoff_120bpm_4s.wav` (`22.5–26.5s`, clean shimmer cutoff) | Hold `tension_build` -> brief airy drop @ `26.5s` | `[VO_SLOT_06]` `00:22.5–00:25.9`: "当仪式感回归极简，触感本身就是最奢华的注脚。" |
| **S07** | `00:26.5–00:31.5` (`5.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/pro_podium_01_travertine_water_ripple_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_15_elastic_pop_bounce_in.json` · Hero reveal onto warm travertine stone podium framed by gentle water ripples | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`27.0–31.0s`, text: `TRAVERTINE DAWN · ESSENCE SERUM`) | `climax_drop` (`bundle_08` full 4 stems @ `0dB`, chic runway groove) | `[VO_SLOT_07]` `00:27.1–00:31.0` (Hero tagline): "洞石晨曦凝萃精华——把第一道晨光，留在皮肤里。" |
| **S08** | `00:31.5–00:34.5` (`3.0s`) | `08_broll_videos_动态自然空镜视频/broll_57_奶油石膏极简弧墙柔光_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Serene pull-out over sunlit warm cream stone curves | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_25_四星半竖屏口碑点亮评分_StarRatingVert_9x16_4s.mp4` (`screen_blend`, `31.8–34.3s`) | `outro_resolve` (`drums` muted; airy chord shimmer) | `[VO_SLOT_08]` `00:31.9–00:34.2`: "全渠道新品首发，尊享礼盒装。" |
| **S09** | `00:34.5–00:38.0` (`3.5s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_12_柔和光晕治愈收尾底卡_HealingGlowOutro_9x16_4.5s.mp4` | Trim `3.5s` warm light outro packshot card | Packshot placeholder zone `[LOGO_SLOT]` + `preset_09` CTA | `outro_resolve` fade-out `1.0s` | `[VO_SLOT_09]` `00:35.0–00:37.5`: "点击探索清晨修护仪式。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Product Composite Anchor**: On S06 (`plate_27`) and S07 (`pro_podium_01`), keep the central `[270, 560, 540, 720]` px stage unobstructed by subtitles so an RGBA product cutout drops directly onto the travertine ledge.
- **Compiler Pack Binding**: Packaged in `script_pack_05_luxury_commercial.json` (`episode_id: "script_17"`).
