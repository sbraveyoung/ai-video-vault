# Script 20 — Espresso Morning Ritual / 晨间意式浓缩仪式

> **Genre / 题材**: Luxury E-Commerce & Commercial Storytelling (`9:16` Vertical Specialty Coffee Lifestyle Spot)  
> **Runtime / 总时长**: `36.0s` (`9` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — brand-agnostic specialty coffee commercial built from warm roastery counters, steaming double-walled espresso glasses, sunlit apartments, marble kitchens, and external `[VO_SLOT]` voiceover windows.

---

## 1. Premise & Structural Arc / 创意概念与节奏结构

- **ZH 创意简述**：一支高转化精品咖啡豆/意式咖啡机竖屏种草短片，用三十六秒完整呈现清晨七点的感官唤醒：从百叶窗落下的琥珀光斑、烘焙吧台原木质感，切入九帕萃取的焦糖油脂微距特写与通透阳光公寓。节奏轻盈明快（`90 BPM` 温暖原声律动），零商标绑定，方便电商客户直接替换自家豆袋或机身主图。
- **EN Creative Concept**: A crisp 36-second vertical lifestyle commercial capturing the 07:00 AM espresso extraction ritual—warm sunlight sweeping across an empty roastery bar, velvety tiger-striped crema steaming in clear glass, and sunlit marble counters—scoring tactile warmth with acoustic groove stems and clean safe-zone callouts.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_15_治愈咖啡馆Vlog成套配乐包_CozyCafeVlogKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_125_精品烘焙咖啡棕暖调_SpecialtyCoffeeRoastBrown.cube` | Intensity `0.82`, rich roasted crema caramel & toasted walnut warmth |
| Sunlit Apartment LUT (Shots 06–07) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_105_日光温馨公寓奶油调_SunlitCozyApartmentCream.cube` | Intensity `0.72` |
| Commercial Crisp Boost (Shot 08) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_130_超清商业广告Rec709增强调_HyperCrispCommercialRec709Boost.cube` | Intensity `0.60`, vibrant packshot contrast |
| Warm Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` | `overlay_blend`, opacity `0.15` |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_06_治愈系奶油柔和微阴影_9x16.ass` | Warm cream rounded lifestyle subtitles |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_06_cozy_acoustic_healing.json` (`90 BPM` / `G` / `30.0s` loop)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_06_cozy_acoustic_healing_90bpm_G_lead_melody.wav`
- **Ambience & Space**:
  - Coffee Roastery Morning (`-21 dB`, hero tactile atmosphere): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_27_coffee_roastery_morning_30s.wav`
  - Marble Kitchen Morning (`-24 dB`, Shots 06–07): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_08_marble_kitchen_30s.wav`
  - Cozy Wood Booth IR for warm `[VO_SLOT]` voiceover: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`8%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.0` (`4.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_12_竖屏落日百叶窗光影微动_SunsetLoftSway_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Warm amber venetian-blind light swaying softly across quiet loft wall | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_25_极简包豪斯动态几何裂变_BauhausSplitReveal_9x16_3s.mp4` (`screen_blend`, `0.0–2.2s`, `0.50` opacity) | `intro_hook` (`bundle_06`) + `scape_27` gentle morning cafe warmth | `[VO_SLOT_01]` `00:00.6–00:03.6` (Warm, inviting lifestyle tone): "真正唤醒清晨的，从不是刺耳闹钟，而是七点钟飘满客厅的现磨烘焙香。" |
| **S02** | `00:04.0–00:08.5` (`4.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_27_coffee_roastery_counter_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Smooth diagonal glide across brass portafilters & walnut roastery bar | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_19_暖调生活奶油圆角标_WarmCreamRoundedBadge_9x16.webm` (`4.5–8.0s`, text: `中深拼配 · 9 Bar 黄金萃取`) | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:04.5–00:08.0`: "精选高海拔水洗与日晒拼配，九帕恒压二十七秒慢萃。" |
| **S03** | `00:08.5–00:13.0` (`4.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_27_steaming_espresso_glass_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Center `9:16` macro drift onto velvety hazelnut crema & rising curl of steam | `03_transitions_视频转场/trans_117_丝滑液态S曲线波浪遮罩_LiquidSCurveWave_LumaMatte_9x16.mp4` @ `8.5s` | Hold `dialogue_voice_pocket` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `11.0s` | `[VO_SLOT_03]` `00:09.0–00:12.5`: "浓密虎斑油脂瞬间铺满杯壁，黑巧、焦糖与烤榛果香气层层绽放。" |
| **S04** | `00:13.0–00:17.0` (`4.0s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_08_luxury_marble_kitchen_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_03_whip_pan_right_snap.json` · Crisp whip-pan across bright marble home island | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_06_治愈系奶油柔和微阴影_9x16.ass` highlights `07:00 HOME BARISTA` | `tension_build` (`drums 0dB`, `bass 0dB`) + swap bed -> `scape_08` bright home morning | `[VO_SLOT_04]` `00:13.4–00:16.6`: "不用排队等咖啡馆开门，在家中岛台也能复刻大师级风味。" |
| **S05** | `00:17.0–00:21.5` (`4.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_06_sunlit_modern_apartment_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Bright morning breeze sweeping through airy minimalist living room | Apply `lut_105_日光温馨公寓奶油调_SunlitCozyApartmentCream.cube`; `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_09_圆角画中画居中扩移角窗遮罩_ExpandingRoundedPiPMorph_9x16_4s.mp4` (`17.0–20.5s`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_20_电商倒计时爆点急刹_EcommerceDropBuildCutoff_120bpm_4s.wav` (`17.5–21.5s`) | `[VO_SLOT_05]` `00:17.5–00:20.9`: "一口浓醇，两分钟静音放空，把匆忙的周一过成慢节奏假期。" |
| **S06** | `00:21.5–00:26.0` (`4.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_27_steaming_espresso_glass_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_15_elastic_pop_bounce_in.json` · Elastic bounce punch-in onto warm backlit espresso glass | Restore `lut_125`; `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_25_四星半竖屏口碑点亮评分_StarRatingVert_9x16_4s.mp4` (`screen_blend`, `22.0–25.5s`) | `climax_drop` (`bundle_06` full sunny acoustic groove @ `0dB`) | `[VO_SLOT_06]` `00:22.1–00:25.5`: "七日内新鲜小锅直烘，锁住每一颗豆子的鲜活甜感。" |
| **S07** | `00:26.0–00:30.0` (`4.0s`) | `08_broll_videos_动态自然空镜视频/broll_95_白玉大理石树影光斑展台_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Sunlit marble podium reserved for product bag/machine hero composite | Apply `lut_130_超清商业广告Rec709增强调_HyperCrispCommercialRec709Boost.cube`; `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_19_暖调生活奶油圆角标_WarmCreamRoundedBadge_9x16.webm` (`26.4–29.6s`, text: `晨间拼配礼盒 · 尝鲜立享`) | Hold `climax_drop` | `[VO_SLOT_07]` `00:26.4–00:29.6`: "晨光手冲与意式双享装，今天把咖啡馆搬回餐桌。" |
| **S08** | `00:30.0–00:33.0` (`3.0s`) | `08_broll_videos_动态自然空镜视频/broll_34_清晨翠叶露珠丁达尔光_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Morning Tyndall sunbeams breathing freshness before CTA | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_26_爱心星星收藏三连无字微标_HeartStarBookmark_9x16_4s.mp4` (`screen_blend`, `30.2–32.8s`) | `outro_resolve` (`drums` muted; bright acoustic guitar cadence) | `[VO_SLOT_08]` `00:30.3–00:32.7`: "收藏这份七点钟的松弛感。" |
| **S09** | `00:33.0–00:36.0` (`3.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_10_抖音高能关注引导暗金片尾_DouyinGoldFollowOutro_9x16_4s.mp4` | Trim `3.0s` warm gold CTA outro card | `[LOGO_SLOT]` · `ESPRESSO MORNING RITUAL` | `outro_resolve` fade-out `0.9s` | `[VO_SLOT_09]` `00:33.4–00:35.6`: "点击下方，锁定本周新鲜烘焙批次。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Short-Form Retention Hook**: Keep total runtime strictly at `36.0s` (`9` crisp `3.0–4.5s` shots) with `riser_20` peaking cleanly into S06 (`21.5s`) to maximize mid-video completion rate on Douyin / Reels / Shorts.
- **Compiler Pack Binding**: Packaged in `script_pack_05_luxury_commercial.json` (`episode_id: "script_20"`).
