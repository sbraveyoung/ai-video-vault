# Script 57 — Minimalist Acoustic Studio Setup / 极简声学桌面与录音棚进化

> **Genre / 题材**: High-Retention E-Commerce & Product Manifesto (`9:16` Vertical Brand-Agnostic Commercial)  
> **Runtime / 总时长**: `42.0s` (`9` Shots · `30 fps` · `1080×1920`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — 100% clean product podiums, sunlit plaster & obsidian creator studios, kinetic checklists, and `[VO_SLOT]` manifesto tracks (zero brand trademarks or human models).

---

## 1. Premise & Structural Arc / 商业宣言片大纲与转化节奏

- **ZH 梗概**：一支面向桌面美学、声学吸音板、桌面监听音箱或模块化支架的高留存竖屏宣言片。前两秒以奶油极简与杂乱回声痛点抓停，随后经由水磨石台面、百叶窗落日暖影与黑曜石镜面展台逐层升级，用九个高质感竖屏空镜替任何桌面硬件搭出旗舰级种草转化舞台。
- **EN Logline**: A 42-second high-retention vertical product manifesto tailored for brand-agnostic acoustic panels, studio monitors, or modular creator desk gear. Opening with a crisp two-second tactile hook and moving through cream plaster, warm terrazzo, sunset louvers, and an obsidian hero stage ready for drop-in product renders.
- **Pacing Anchor / 节奏基准**: `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_03_高奢黑金122BPM商业带货节奏_Luxury122PromoSnap_15s_9x16.json` + `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_10_高奢商业广告成套配乐包_LuxuryCommercialKit.json`.

---

## 2. Look, Color & Visual System Spec / 调色与视觉规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_105_日光温馨公寓奶油调_SunlitCozyApartmentCream.cube` | Intensity `0.68`, `pre_overlays`, clean Scandinavian studio warmth |
| Hero Showcase LUT (Shots 07–09) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_130_超清商业广告Rec709增强调_HyperCrispCommercialRec709Boost.cube` | Intensity `0.64`, crisp tactile commercial polish |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` | `overlay_blend`, opacity `0.14`, loop |
| Spectrum Accent | `22_infographic_and_data_videos_数据图表与科普动效视频/info_32_鎏金对称均衡器波形柱_MirrorSpectrumBars_9x16_4s.mp4` | `screen_blend`, opacity `0.45` on S04 acoustic proof |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_09_极简磨砂白条_9x16.ass` | Clean frosted studio captions |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_08_luxury_fashion_house.json` (`120 BPM` / `Cm`)
  - Drums: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_drums.wav`
  - Bass: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_bass.wav`
  - Harmony Pad: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_harmony_pad.wav`
  - Lead Melody: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_lead_melody.wav`
- **Ambience & Voice IR**:
  - Clean Loft Air (`-27 dB`): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_31_sunlit_art_loft_studio_30s.wav`
  - External `[VO_SLOT]` Reverb: `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav` (`4%` wet, ultra-tight broadcast booth polish)
  - Closing Sonic Logo (`45_`): `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_49_明快开箱流行木琴欢庆提示_BrightUnboxingPopMarimbaCelebratoryCue.wav` @ `38.2s` (`-8.0 dB`).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition (`42_`/`44_`/`46_`) | Audio State (`40_`) & Foley/Riser (`33_`/`41_`/`45_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:04.5` (`4.5s`) | `08_broll_videos_动态自然空镜视频/broll_150_竖屏磨砂亚克力摄影灯箱柔光展台_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_15_elastic_pop_bounce_in.json` · Thumb-stop frosted studio lightbox reveal | `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/hook_25_极简包豪斯动态几何裂变_BauhausSplitReveal_9x16_3s.mp4` (`screen_blend`, `0.0–2.4s`) + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_09_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_9x16.webm` (`0.8–4.0s`, `STUDIO ACOUSTICS · 1 SQM UPGRADE`) | `intro_hook` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_70_鼠标清脆微动双击_MouseDoubleClickCrisp.wav` @ `0.4s` | `[VO_SLOT_01]` `00:00.6–00:04.1` (Crisp modern creator voice): "为什么同样的麦克风，别人录出来像录音棚，你录出来却全是空洞回声？" |
| **S02** | `00:04.5–00:09.5` (`5.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_13_竖屏奶油弧墙晨光柔动_CreamArchLight_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Calm cream plaster studio arch shifting in morning light | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_15_三要点极简清单展板_ThreePointChecklistReveal_9x16.webm` (`5.0–9.0s`, `ZERO ECHO · HIDDEN CABLES · WARM LIGHT`) | Switch -> `dialogue_voice_pocket` + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_69_机械键盘疾速敲击簇_MechanicalKeyboardRapidTyping.wav` @ `5.5s` | `[VO_SLOT_02]` `00:05.0–00:09.0`: "答案不在昂贵声卡，而在桌面前方那两平米空白墙面的早期反射声。" |
| **S03** | `00:09.5–00:14.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_153_竖屏北欧水磨石俯拍台面暖阳移光_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Overhead terrazzo desk zone for modular hardware flatlay | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_01_数字步骤徽章01弹窗_StepBadge01_9x16_3s.webm` (`10.0–13.0s`) | Hold `dialogue_voice_pocket` | `[VO_SLOT_03]` `00:10.0–00:14.0`: "第一步，把凌乱线材全收进隐藏式理线槽，只留下真正服务创作的声学核心。" |
| **S04** | `00:14.5–00:19.5` (`5.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_12_竖屏落日百叶窗光影微动_SunsetLoftSway_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Warm architectural slat shadows showcasing acoustic diffusion | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_23_奢华香槟大理石斜切合拢_ChampagneMarblePanels_9x16.webm` (`visual_cut_peak_sec` @ `14.5s`) + `22_infographic_and_data_videos_数据图表与科普动效视频/info_32_鎏金对称均衡器波形柱_MirrorSpectrumBars_9x16_4s.mp4` (`screen_blend`, `0.45`) | `tension_build` (`drums` & sleek bass groove) + `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_74_黑胶唱机落针噼啪起声_VinylTurntableNeedleDrop.wav` @ `15.4s` | `[VO_SLOT_04]` `00:15.1–00:19.0`: "第二步，胡桃木格栅复合高密度声学毡，瞬间吃掉中高频驻波，人声清晰度立刻跃升一档。" |
| **S05** | `00:19.5–00:24.5` (`5.0s`) | `08_broll_videos_动态自然空镜视频/broll_222_轻奢高端直播间虚拟棚缓推空镜_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Refined creator desk sanctuary in balanced indirect lighting | `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_03_数字步骤徽章03弹窗_StepBadge03_9x16_3s.webm` (`20.0–23.0s`) | Hold `tension_build` + `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_20_电商倒计时爆点急刹_EcommerceDropBuildCutoff_120bpm_4s.wav` (`20.5–24.5s`) | `[VO_SLOT_05]` `00:20.0–00:24.0`: "第三步，桌面减震脚垫配合零频闪洗墙灯带，连眼神光和收音底噪一次到位。" |
| **S06** | `00:24.5–00:29.5` (`5.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_14_竖屏黑曜石奢华金光舞台_ObsidianGoldStage_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_14_crash_zoom_punch_in.json` · Hero obsidian product podium (center open for hero hardware composite) | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_15_奢华香槟金细线底板_LuxuryChampagnePlate_9x16.webm` (`25.0–29.0s`, `MODULAR DESK · STUDIO GRADE`) | `climax_drop` (`bundle_08` crisp fashion-tech beat drop) | `[VO_SLOT_06]` `00:25.1–00:29.0` (Manifesto punch): "不需要十平米独立棚，只要一米二桌面，你就能随时一键开录。" |
| **S07** | `00:29.5–00:34.0` (`4.5s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_15_竖屏艺术画廊射灯微尘光_GallerySpotDust_9x16_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Switch to `lut_130`; gallery spotlight elevating craftsmanship | `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_01_毛玻璃金句弹入卡片_GlassmorphicQuotePop_9x16.webm` (`30.0–33.6s`, `LESS NOISE · MORE FOCUS`) | Hold `climax_drop` | `[VO_SLOT_07]` `00:30.0–00:33.5`: "少一分视觉干扰，多十分创作心流——好工具从不抢镜，只放大你的声音。" |
| **S08** | `00:34.0–00:38.0` (`4.0s`) | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/plate_18_奶油杏色微弧极简石膏墙景_CreamPlasterArch_9x16.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Clean architectural pull-out framing product lockup | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_09_极简磨砂白条_9x16.ass` | `outro_resolve` (`drums` muted, sleek Cm chord) | `[VO_SLOT_08]` `00:34.5–00:37.5`: "把桌前变成你最喜欢的录音室。" |
| **S09** | `00:38.0–00:42.0` (`4.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_10_抖音高能关注引导暗金片尾_DouyinGoldFollowOutro_9x16_4s.mp4` | High-conversion CTA gold endcard | `EXPLORE THE MODULAR STUDIO COLLECTION` | `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_49_明快开箱流行木琴欢庆提示_BrightUnboxingPopMarimbaCelebratoryCue.wav` @ `38.2s` | `[VO_SLOT_09]` `00:38.6–00:41.5`: "点击下方清单，解锁你的极简声学桌面方案。" |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Drop-In Product Composite Slot**: S03 (`broll_153`) and S06 (`vset_14`) preserve clean center negative space specifically for compositing transparent PNG/3D product renders without clashing with text overlays.
- **Compiler Pack Binding**: Packaged in `script_pack_15_ecommerce_product_manifesto.json` (`episode_id: "script_57"`).
