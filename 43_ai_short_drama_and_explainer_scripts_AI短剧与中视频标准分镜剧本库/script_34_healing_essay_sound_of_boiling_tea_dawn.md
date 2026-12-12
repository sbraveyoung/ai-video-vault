# Script 34 — The Sound of Boiling Tea at Dawn / 拂晓煮茶声

> **Genre / 题材**: Healing Visual Essay & Slow Cinema (`16:9` Widescreen ASMR-Adjacent Slow Essay)  
> **Runtime / 总时长**: `84.0s` (`10` Shots · `30 fps` · `1920×1080`)  
> **Compliance / 合规声明**: `contains_people: false`, `contains_vocals: false` — purely misty mountain tea terraces, wabi-sabi sunlit tea rooms, glowing charcoal embers, lotus dawn ponds, and hushed `[VO_SLOT]` meditative essays.

---

## 1. Premise & Structural Arc / 散文意境与慢电影节奏

- **ZH 意境简述**：城市还未醒来的清晨五点半，一壶山泉在炭炉上经历“蟹眼、鱼眼、松风阵阵”三沸。本片以极致克制的听觉留白与东方侘寂美学，串联高山云雾茶园、竹影清晨茶室与水墨山水倒影，把现代人丢失的“清晨二十分钟专注力”重新还给画面与呼吸。
- **EN Poetic Concept**: At 05:30 AM before the city stirs, spring water moves through the classic three boils over charcoal embers. Weaving high-mountain tea terraces, bamboo-shadowed tatami rooms, and ink-mist river reflections with minimalist acoustic stems, this 84-second visual essay restores quiet morning presence.
- **Pacing Anchor / 节奏基准**: `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`.

---

## 2. Look, Color & Analog Emulation Spec / 调色与慢电影质感规范

| Layer / 图层 | Verified Disk Asset Path / 实盘校验路径 | Settings / 参数建议 |
| :--- | :--- | :--- |
| Primary LUT | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_16_日系富士清新胶片_FujiPro400H.cube` | Intensity `0.74`, translucent jade greens & soft dawn pastels |
| Hearth Warmth LUT (Shots 04 & 07) | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_02_古风仙侠温润胶片_GuofengWarmJade.cube` | Intensity `0.68`, organic bamboo & amber ember balance |
| Film Grain | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_04_35mm日光250D银盐胶片颗粒_35mm250DDaylight_16x9_4s.mp4` | `overlay_blend`, opacity `0.16` |
| 6×7 Photographic Rebate | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_08_中画幅6x7胶片黑边画框_MediumFormat6x7Rebate_16x9.png` | `alpha_over` on intimate still-life Shots 04 & 06 |
| Subtitle Preset | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` | Whisper-light fine serif bilingual subtitles |

---

## 3. Master Audio Bus & 4-Stem Automation / 四轨配乐与声场设计

- **4-Stem Score Suite**: `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_06_cozy_acoustic_healing.json` (`90 BPM` / `G` / `30.0s` loop)
- **Ambience & Space**:
  - Zen Bamboo Tea Room (`-20 dB`, hero tactile roomtone): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav`
  - Tea Pavilion Reverb IR (`[VO_SLOT]` serene narration): `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_07_bamboo_tea_pavilion_1.10s.wav` (`9%` wet).

---

## 4. Shot-by-Shot Director Shooting Breakdown / 逐镜头导演分镜表

| Shot | Timecode (Dur) | Visual Asset Path (Disk-Verified) | Camera Curve (`32_`) & Framing | Graphics / Transition / Subtitles | Audio Stem State (`40_`) & SFX (`33_`) | `[VO_SLOT]` Timing & Direction |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | `00:00.0–00:09.0` (`9.0s`) | `08_broll_videos_动态自然空镜视频/broll_47_高山茶园云雾缭绕晨风_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_12_drone_orbital_glide.json` · Loop mist curling over emerald high-mountain tea terraces at sunrise | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_20_暖调生活奶油圆角标_WarmCreamRoundedBadge_16x9.webm` (`1.8–7.2s`, text: `05:30 AM · 拂晓煮茶声`) | `outro_resolve` (`drums` muted; airy acoustic guitar) + `scape_13` morning hush | `[VO_SLOT_01]` `00:01.6–00:07.8` (Calm, intimate voice): "每天最安静的二十分钟，不是深夜，而是太阳还没完全跃出山脊的拂晓五点半。" |
| **S02** | `00:09.0–00:18.0` (`9.0s`) | `08_broll_videos_动态自然空镜视频/broll_17_侘寂茶室竹影温暖晨光_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Loop pale dawn sunlight swaying through bamboo silhouettes across empty wabi-sabi tea room | Gentle `0.8s` dissolve; `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` | Switch -> `dialogue_voice_pocket` (`_lead_melody` muted) | `[VO_SLOT_02]` `00:10.0–00:16.8`: "手机屏幕还暗着，世界尚未开始催促。此时在竹帘边生起一炉微炭，时间便立刻慢了半拍。" |
| **S03** | `00:18.0–00:26.5` (`8.5s`) | `27_story_clue_inserts_短剧关键线索道具特写/insert_20_glowing_fireplace_embers_16x9.png` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_09_macro_focus_drift_float.json` · Warm orange embers breathing quietly beneath dark iron kettle | Apply `lut_02`; `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_08_中画幅6x7胶片黑边画框_MediumFormat6x7Rebate_16x9.png` (`alpha_over`) | Hold `dialogue_voice_pocket` (`scape_13` raised `-19 dB` for tactile intimacy) | `[VO_SLOT_03]` `00:19.0–00:25.2`: "古人煮水听三沸：一沸如鱼目微动，二沸似连珠涌泉，三沸则是松风入耳的温柔哗响。" |
| **S04** | `00:26.5–00:35.0` (`8.5s`) | `08_broll_videos_动态自然空镜视频/broll_127_深海水下通透上升气泡奇观_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Poetic macro metaphor of crystalline rising bubbles catching morning light | `03_transitions_视频转场/trans_110_同心水波涟漪扩散遮罩_ConcentricWaterRipple_LumaMatte_16x9.mp4` @ `26.5s` | `intro_hook` (delicate melodic guitar harmonics return) | `[VO_SLOT_04]` `00:27.5–00:33.8`: "盯着细小气泡从壶底一颗颗浮起，比任何冥想指南都更容易把杂念安放回原处。" |
| **S05** | `00:35.0–00:43.5` (`8.5s`) | `08_broll_videos_动态自然空镜视频/broll_75_桂林喀斯特山水晨雾倒影_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_01_docu_handheld_breathe.json` · Loop serene mountain mirror reflections bathed in mist | Restore `lut_16`; `03_transitions_视频转场/trans_102_水墨晕染蔓延遮罩_InkBleedBloom_LumaMatte_16x9.mp4` @ `35.0s` | Hold `intro_hook` (`2.5s` pure water/wind contemplation at end) | `[VO_SLOT_05]` `00:36.2–00:41.5`: "滚水冲入素瓷，干卷的茶叶在热气里缓缓舒展成山野原本的模样。" |
| **S06** | `00:43.5–00:52.0` (`8.5s`) | `08_broll_videos_动态自然空镜视频/broll_49_水墨青绿淡雾晕染意境_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_23_smooth_kenburns_diag_tl_br.json` · Loop soft celadon ink mist evoking tea aroma unfolding in cool air | `gate_08_中画幅6x7胶片黑边画框_MediumFormat6x7Rebate_16x9.png` (`alpha_over`) | `dialogue_voice_pocket` | `[VO_SLOT_06]` `00:44.5–00:50.8`: "第一泡去尘，第二泡清香四溢——不必懂得晦涩茶经，只要掌心捧住温热，这一天就已经有了一个稳妥的开头。" |
| **S07** | `00:52.0–01:00.5` (`8.5s`) | `08_broll_videos_动态自然空镜视频/broll_17_侘寂茶室竹影温暖晨光_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_07_cinematic_slow_push_in.json` · Return to brighter sunlit bamboo shadows stretching across floor | Apply `lut_02`; `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_05_晶莹竖琴琶音抬升_CrystallineHarpArpeggioLift_2s.wav` (`-15 dB` soft sunrise swell @ `58.5s`) | `tension_build` (`-4 dB` gentle morning warmth) | `[VO_SLOT_07]` `00:53.0–00:59.2`: "我们总忙着追赶效率，却常常忘记，一壶水急火煮沸反而苦涩，日子也是如此。" |
| **S08** | `01:00.5–01:10.0` (`9.5s`) | `08_broll_videos_动态自然空镜视频/broll_28_梯田云雾日出流云航拍_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_20_dramatic_reveal_tilt_up.json` · Loop golden dawn spilling across cloud-wrapped terraced hills | Restore `lut_16`; full-bleed widescreen expansion | `climax_drop` (`bundle_06` full sunny acoustic healing bloom @ `-1 dB`) | `[VO_SLOT_08]` `01:01.6–01:08.8` (Luminous warm resolve): "在喧闹扑面而来之前，先为自己煮一盏清茶——把心气沉下来，才能接住整日的晴雨。" |
| **S09** | `01:10.0–01:18.0` (`8.0s`) | `08_broll_videos_动态自然空镜视频/broll_26_川西雪山草甸溪流清风_16x9_6s.mp4` | `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camcurve_08_cinematic_slow_pull_out.json` · Loop crisp alpine brook glistening in morning sun | `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass` closing title | `outro_resolve` (`drums` muted; bright fingerpicked guitar fade) | `[VO_SLOT_09]` `01:11.0–01:17.0`: "早安。愿今天的一切，都如这杯晨茶般清澈回甘。" |
| **S10** | `01:18.0–01:24.0` (`6.0s`) | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_23_横屏悲情留白大提琴定版卡_TragicMinimalCard_16x9_4.5s.mp4` | Clean minimalist outro card (`+1.5s` warm fade) | Caption: `慢电影散文集 · 拂晓煮茶声` | `outro_resolve` fade-out `1.8s` | `[VO_SLOT_10]` *(Silent breathing outro)* |

---

## 5. AI Auto-Edit Assembly Notes / 自动剪辑编译提示

- **Audio Restraint**: Never apply aggressive compression to `scape_13_zen_bamboo_tea_room_30s.wav`; keep natural room micro-dynamics intact at `-20 dB` under `bundle_06` (`-22 dB` during voiceover) so the dawn stillness feels spacious and restorative.
- **Compiler Pack Binding**: Packaged in `script_pack_09_healing_slow_cinema.json` (`episode_id: "script_34"`).
