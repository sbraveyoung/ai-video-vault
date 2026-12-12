# Script 58 — Botanical Glasshouse Elixir Story / 植物温室凝露精华宣言

> **Genre / 题材**: High-Retention E-Commerce & Product Manifesto (`9:16` Vertical Botanical Beauty Film)  
> **Runtime / 总时长**: `45.0s` (`10` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% sunlit botanical conservatories, morning leaf dewdrop macros, moss & travertine luxury podiums, and `[VO_SLOT]` manifesto tracks (zero brand trademarks or human models).

---

## 1. Premise & Structural Arc / 商业宣言片大纲与转化节奏

- **ZH 梗概**：一支零商标绑定的纯净植萃精华/香氛竖屏宣言短片。以清晨植物玻璃花房里的露珠与丁达尔光束破题，过渡至冷压萃取概念、翡翠苔藓河石台与洞石水波展台，最后在香槟丝绸与水晶折射光斑中完成高端视觉转化——无需真人出镜即可拉满纯净感与溢价力。
- **EN Logline**: A 45-second brand-agnostic botanical skincare or fragrance manifesto crafted for 9:16 mobile retention. Opening inside a dew-drenched morning glasshouse before transitioning onto emerald moss riverstone, rippling travertine, white marble dappled shadows, and champagne silk podiums ready for hero bottle compositing.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_29_六八拍高奢棱镜时尚秀_Compound68LuxuryPrism_45s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_10_高奢商业广告成套配乐包_LuxuryCommercialKit.json`.

---

## 2. Look, Color & Visual System Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_121_植物温室祖母绿通透调_BotanicalConservatoryEmerald.cube` | Intensity `0.74`, `pre_overlays`, crystalline botanical emerald clarity |
| Silk & Marble Finale LUT (Shots 06–10) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_60_商业护肤通透柔白质感_CommercialSkincareLuminous.cube` | Intensity `0.68`, luminous glass-skin clean luxury finish |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` | `overlay_blend`, opacity `0.12`, loop |
| Crystalline Rim Shimmer | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_19_晶透棱镜边缘呼吸光晕_CrystallinePrismShimmerAlpha_9x16_4s.webm` | `alpha_over`, radiant optical refraction on S05 & S08 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_23_治愈系柔光弹入_9x16.ass` | Airy editorial skincare typography |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_08_luxury_fashion_house.json` (`120 BPM` / `Cm`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_lead_melody.wav`
- **Ambience & Voice IR**:
  - Conservatory Mist (`-25 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_23_botanical_glasshouse_morning_30s.wav`
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav` (`5%` wet)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_42_精品香氛空灵竖琴丝光_BoutiquePerfumeAiryHarpSilkShimmer.wav` @ `41.0s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_225_晨雾阳光植物园玻璃花房空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Sunlit mist drifting through arched botanical glasshouse | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_01_棱镜碎裂传送门爆发_GlassPrismBurst_9x16_3s.mp4` (`screen_blend`, `0.0–2.4s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_01_极简白金双栏字幕条_EditorialWhiteGold_9x16.webm` (`0.8–4.0s`, `06:00 AM · COLD-PRESSED BOTANICALS`) | `intro_hook` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` @ `0.8s` | `[VO_SLOT_01]` `00:00.6–00:04.0` (Silky clean-luxury voice): "清晨六点，第一缕光穿透玻璃花房，每一滴植物凝露都处于活性巅峰。" |
| **S02** | `00:04.5–00:09.0` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_92_清晨露珠翠叶超微距晨光_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Ultra-macro focus drift over trembling emerald dewdrop | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_23_治愈系柔光弹入_9x16.ass` | Switch -> `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_33_水滴回响坠入石潭_WaterDropletsEchoStonePool.wav` @ `5.4s` | `[VO_SLOT_02]` `00:05.0–00:08.6`: "我们拒绝高温精馏破坏分子结构，只采摘日出前两小时的鲜活嫩叶。" |
| **S03** | `00:09.0–00:13.5` (`4.5s`) | `01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_23_botanical_glasshouse_morning_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Breathing architectural stillness down misty conservatory aisle | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_11_鎏金编辑分割线金句显影_GoldEditorialDividerReveal_9x16.webm` (`9.5–13.0s`, `4°C CRYO-EXTRACTION`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:09.5–00:13.0`: "全程四度低温慢萃四十八小时，把天然多酚与修护精萃完整封存。" |
| **S04** | `00:13.5–00:18.5` (`5.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/pro_podium_05_emerald_moss_riverstone_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Moss & riverstone hero podium (center reserved for bottle render) | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_29_翡翠金丝绸流波扫屏_EmeraldGoldSilkWave_9x16.webm` (`visual_cut_peak_sec` @ `13.5s`) | `tension_build` (`bass` & shimmering pulse lift) | `[VO_SLOT_04]` `00:14.1–00:17.9`: "零人工香精、零多余填充，每一滴都像晨露触肤般瞬间沁透。" |
| **S05** | `00:18.5–00:23.0` (`4.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/pro_podium_01_travertine_water_ripple_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Travertine plinth over glistening shallow water ripples | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_19_晶透棱镜边缘呼吸光晕_CrystallinePrismShimmerAlpha_9x16_4s.webm` (`18.8–22.8s`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_17_高奢香槟微光蓄势_LuxuryShimmerBuildCutoff_120bpm_4s.wav` (`19.0–23.0s`) | `[VO_SLOT_05]` `00:19.0–00:22.4`: "水润轻盈不黏腻，把温室里的清冽呼吸直接带回梳妆台。" |
| **S06** | `00:23.0–00:28.0` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_219_柔光丝绸美妆梳妆台缓推滑轨_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_15_elastic_pop_bounce_in.json` · Switch to `lut_60`; luminous silk vanity slider reveal | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`23.5–27.5s`, `BOTANICAL ELIXIR · PURE ACTIVES`) | `climax_drop` (`bundle_08` full couture bloom) + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_37_丝绸桌布拂动展开_SilkTableclothRustleSweep.wav` @ `23.4s` | `[VO_SLOT_06]` `00:23.6–00:27.4` (Radiant): "一瓶极简配方，兼顾早晚修护与长效保湿，让好状态自己发光。" |
| **S07** | `00:28.0–00:32.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_95_白玉大理石树影光斑展台_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Sun-dappled white marble pedestal with soft leaf shadows | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_15_三要点极简清单展板_ThreePointChecklistReveal_9x16.webm` (`28.4–32.0s`, `98% NATURAL · VEGAN · GLASS BOTTLE`) | Hold `climax_drop` | `[VO_SLOT_07]` `00:28.5–00:32.0`: "可回收厚壁玻璃瓶身，隔绝紫外氧化，守护最后半滴活性如初。" |
| **S08** | `00:32.5–00:37.0` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_94_水晶棱镜彩虹折射展台_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Crystal prism rainbow dispersion across clean plinth | `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_19_晶透棱镜边缘呼吸光晕_CrystallinePrismShimmerAlpha_9x16_4s.webm` (`32.8–36.8s`) | Switch -> `dialogue_voice_pocket` | `[VO_SLOT_08]` `00:33.0–00:36.4`: "把繁复步骤减到最少，只留自然原本的清澈力量。" |
| **S09** | `00:37.0–00:41.0` (`4.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/pro_podium_04_champagne_gold_silk_drape_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Champagne silk drape final product hero frame | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_23_奢华香槟大理石斜切合拢_ChampagneMarblePanels_9x16.webm` (`visual_cut_peak_sec` @ `37.0s`) | `outro_resolve` (`drums` muted, luminous Cm shimmer) | `[VO_SLOT_09]` `00:37.5–00:40.5`: "清晨凝露，唤醒肌肤原初光采。" |
| **S10** | `00:41.0–00:45.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_02_黑金流光高奢章节卡_BlackGoldChapter_9x16_4s.mp4` | Luxury campaign closing slate | `BOTANICAL GLASSHOUSE COLLECTION · DISCOVER` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_42_精品香氛空灵竖琴丝光_BoutiquePerfumeAiryHarpSilkShimmer.wav` @ `41.0s` | `[VO_SLOT_10]` `00:41.6–00:44.4`: "植萃凝露系列，今日上市。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Three Dedicated Hero Podiums**: S04 (`pro_podium_05`), S05 (`pro_podium_01`), and S09 (`pro_podium_04`) provide zero-distraction luxury surfaces ready for drop-in glass bottle alphas.
- **Compiler Pack Binding**: Packaged in `script_pack_15_ecommerce_product_manifesto.json` (`episode_id: "script_58"`).
