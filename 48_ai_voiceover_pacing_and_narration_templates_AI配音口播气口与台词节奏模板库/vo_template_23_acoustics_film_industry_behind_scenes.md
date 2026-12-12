# VO-23 声学与电影工业幕后科普 / Acoustics & Film-Industry Behind-the-Scenes Explainer

> **画幅** 16:9 · **时长** 180s · **整体语速** 240–270 CPM / 140–155 WPM · **声线** 热情、懂行、带"揭秘幕后"兴奋感的中音；讲到声音示范时主动安静下来，让观众"听"
> **适用**：拟音、混响、配乐、声音设计等电影工业幕后科普中视频。本模板最大特点是**口播与声音示范交替**——口播告诉观众听什么，示范段让观众真正听到。不涉及任何真实影片片段、真实从业者或片厂品牌。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 255 CPM | `rate="+2%"` |
| 音高 | +0.5 半音，好奇感 | `pitch="+0.5st"` |
| 示范引导 | "听——"之后完全静默，交给示范音 | `[LISTEN_CUE]` |
| 对比讲解 | A/B 对比示范前后语速放慢 | `[AB_COMPARE]` |
| 情绪 | 兴奋 → 专注 → 恍然 | 示范后 `[AHA_LIFT]` |

**标记**：`[LISTEN_CUE]` "你听"后 300ms 起示范，示范时长另计；`[DEMO_SLOT_xS]` 示范音频插槽，人声完全静默；`[AB_COMPARE]` A/B 示范之间 600ms；`[AHA_LIFT]` +1.5st；`[PAUSE_xxxMS]`。

---

## 2. 章节语速预算 / Chapter Speed Budget

| 章 | 时间窗 | 口播 | 示范 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| 0 钩子 | 0–15s | 11s | 4s | 260 | 46–48 | 一个反常识事实 |
| 1 混响 | 15–70s | 37s | 18s | 250 | 152–156 | 同一句话，三个房间 |
| 2 拟音 | 70–120s | 34s | 16s | 255 | 142–146 | 声音是"造"出来的 |
| 3 配乐 | 120–160s | 30s | 10s | 260 | 128–132 | 音乐如何为人声让路 |
| 4 结论 | 160–180s | 18s | 2s | 240 | 70–72 | 回到观影体验 |
| **合计** | 180s | **130s** | **50s** | 均 253 | **538–554** | 示范占 28% |

---

## 3. 章节节拍结构 / Chapter Beat Map

| # | 时间码 | 章.拍 | 原创占位台词骨架 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 0 | 你在电影里听到的大部分声音，拍摄现场根本没有录到。 | Most sounds you hear in films were never recorded on set. | `[EMPHASIS_UP]`根本没有 |
| 2 | 00:07 | 0 | 不信？你听—— | Don't believe it? Listen— | `[LISTEN_CUE]` `[DEMO_SLOT_4S]` |
| 3 | 00:15 | 1 | 同一句台词，放进三个不同的房间，会变成三种情绪。 | One line, three rooms, three moods. | 预告 |
| 4 | 00:24 | 1 | 第一个，狭小的衣帽间，声音贴着耳朵。 | First, a tight closet: right at your ear. | `[DEMO_SLOT_5S]` A |
| 5 | 00:34 | 1 | 第二个，深夜的医院走廊，尾音拖长、发冷。 | Second, a night hospital corridor: long, cold tail. | `[AB_COMPARE]` `[DEMO_SLOT_5S]` B |
| 6 | 00:45 | 1 | 第三个，巨大的峡谷，一句话要飘好几秒才散。 | Third, a vast canyon: words linger for seconds. | `[DEMO_SLOT_6S]` C |
| 7 | 00:58 | 1 | 混响时间，就是导演调节"孤独感"的旋钮。 | Reverb time is the director's loneliness knob. | `[AHA_LIFT]` |
| 8 | 01:10 | 2 | 再说拟音。电影里的脚步声，几乎都是后期重新踩出来的。 | Foley: film footsteps are almost all re-recorded. | 平叙 |
| 9 | 01:30 | 2 | 雪地的嘎吱声？可能是一袋玉米淀粉。 | Crunching snow? Maybe a bag of cornstarch. | `[LISTEN_CUE]` `[DEMO_SLOT_4S]` |
| 10 | 02:00 | 3 | 那配乐呢？它最重要的本事，是知道什么时候该"让开"。 | And music? Its key skill is knowing when to step aside. | 引号词重读 |
| 11 | 02:15 | 3 | 人声一出现，旋律就退场，只留下和声铺底。 | When dialogue enters, melody exits; only the pad remains. | `[DEMO_SLOT_6S]` |
| 12 | 02:40 | 4 | 下次看电影，试着闭上眼睛听三十秒。 | Next film, close your eyes for thirty seconds. | `[SLOW_DOWN_85]` |
| 13 | 02:50 | 4 | 你会发现，一半的故事，是用耳朵讲完的。 | Half the story is told to your ears. | 句后标识 |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 钩子 | 20–24 | 反常识 | 紧接示范 |
| 引导句 | 3–6 字 + 破折号 | "你听——" | 破折号后绝对静默 |
| 示范说明句 | 14–20 | 场景 + 听感 | 必须在示范之前说 |
| 结论句 | 14–18 | 隐喻（旋钮、让开） | 每章一个 |
| 冷知识句 | 8 + 10 | 问 + 答 | 问句后接示范 |

"先说再听"原则：**示范前告诉观众注意哪个特征**（尾音、贴耳、颗粒），示范后最多用一句话确认，不重复描述。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 150–190ms | 30 | ≈ 5.1s |
| 句号 | 300–360ms | 24 | ≈ 7.9s |
| 示范插槽 | 4–6s | 9 | ≈ 50s |
| A/B 间隔 | 600ms | 2 | 1.2s |

示范插槽期间人声槽 BGM 必须 duck 至 −36 dB 或完全静音，避免干扰听辨。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 18 字，电影宽银幕中英双语暖白样式（中上英下）。
2. 示范期间显示声学参数卡：房间名 + RT60（如 "医院走廊 · 1.45s"）。
3. A/B/C 对比示范在画面左上角显示当前标签。
4. 英文副字幕使用电影行业术语（RT60, foley, ducking）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_14_复古港风霓虹人声槽混音_RetroHongKongVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_14_复古港风霓虹成套配乐包_RetroHongKongKit.json`
- **四轨分轨（第 3 章演示 `dialogue_voice_pocket` 与 `intro_hook` 的切换）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json`
- **示范 A · 衣帽间 0.35s**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_01_tight_closet_0.35s.wav`
- **示范 B · 医院走廊 1.45s**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_08_hospital_corridor_1.45s.wav`
- **示范 C · 大教堂峡谷 4.20s**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav`
- **主讲人声 IR（木质录音间 0.50s，wet 0.05）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_11_横屏120BPM宽银幕电影节奏_Cinema120Widescreen_30s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_20_史诗大片打击乐与钟鸣标识_GrandBlockbusterPercussionChimeLogo.wav`

```bash
# 同一句干声，分别卷积三种空间（示范 A/B/C），wet 统一 0.35 以便听辨
ffmpeg -i line_dry.wav -i ir_08_hospital_corridor_1.45s.wav \
  -filter_complex "[0][1]afir=dry=10:wet=10[w];[0][w]amix=2:weights='0.65 0.35'" demo_B.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+2%" pitch="+0.5st">你在电影里听到的大部分声音，拍摄现场<emphasis>根本没有</emphasis>录到。
不信？你听——</prosody><break time="4300ms"/>
<prosody pitch="+1.5st">混响时间，就是导演调节"孤独感"的旋钮。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 示范插槽占比 25–30%，期间 BGM ≤ −36 dB
- [ ] 每个示范前都有"听什么"的提示
- [ ] 主讲人声 −15 LUFS，示范音 −18 LUFS
- [ ] 无真实影片片段与从业者姓名
