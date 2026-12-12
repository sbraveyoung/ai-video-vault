# VO-19 建筑空间与美学纪录片旁白 / Architecture & Spatial Aesthetics Documentary Narration

> **画幅** 16:9 · **时长** 240s · **整体语速** 185–215 CPM / 110–125 WPM · **声线** 安静、细腻、有艺术修养的中音；像在空旷建筑里低声导览，让光影和空间先说话，人声后说
> **适用**：建筑巡礼、室内空间美学、城市更新、园林与光影纪录片。建筑以"这座美术馆""这处庭院"等泛称占位，**不得点名真实建筑师、商业楼盘或品牌空间**。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 200 CPM | `rate="-20%"` |
| 音高 | −0.5 半音，句尾平缓 | `pitch="-0.5st"` |
| 人声占比 | 全片口播时长 ≤ 55%，其余交给空间声 | 大段 `[SPACE_BREATH]` |
| 描写顺序 | 光 → 材料 → 尺度 → 人的感受 | 每章遵循 |
| 情绪 | 沉静、欣赏、克制 | 禁止"震撼""绝美"等形容词 |

**标记**：`[SPACE_BREATH]` 2–4s 无人声，仅环境声 + 画面运镜；`[LIGHT_SLOW]` 描写光线时 170 CPM；`[SCALE_WORD]` 尺寸数字前 200ms 停顿；`[PAUSE_xxxMS]`。

---

## 2. 章节语速预算 / Chapter Speed Budget

| 章 | 时间窗 | 口播时长 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| 0 入口 | 0–30s | 15s | 195 | 48–50 | 从远处走近 |
| 1 光 | 30–85s | 30s | 175 | 86–90 | 光线如何进入 |
| 2 材料 | 85–140s | 32s | 205 | 108–112 | 混凝土/木/石的触感 |
| 3 尺度 | 140–195s | 30s | 210 | 103–107 | 高与低、开与合 |
| 4 人 | 195–240s | 25s | 190 | 78–80 | 人在空间中的感受 |
| **合计** | 240s | **132s（55%）** | 均 196 | **423–439** | `[SPACE_BREATH]` ≈ 60s |

> 建筑纪录片的核心比例：**口播 ≤ 55%**。若字数超出，删形容词，保留动词与名词。

---

## 3. 章节节拍结构 / Chapter Beat Map

| # | 时间码 | 章.拍 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 0 | — 远景推近，鸟鸣与风声 — | — | `[SPACE_BREATH]` 6s |
| 2 | 00:06 | 0 | 这座美术馆没有正门。 | This museum has no front door. | 平叙 |
| 3 | 00:10 | 0 | 你要先穿过一片竹林，才会发现它。 | You find it only after a bamboo grove. | `[PAUSE_600MS]` |
| 4 | 00:30 | 1 | 上午十点，光从一条窄缝里落下来。 | At ten a.m., light falls through a narrow slit. | `[LIGHT_SLOW]` |
| 5 | 00:38 | 1 | 它在墙上慢慢移动，像一根时针。 | It moves slowly across the wall, like a clock hand. | `[SPACE_BREATH]` 3s |
| 6 | 00:55 | 1 | 设计者没有装一盏多余的灯，太阳就是唯一的照明。 | No extra lamps; the sun is the only light. | 逗号 300ms |
| 7 | 01:25 | 2 | 墙是清水混凝土，模板木纹还留在表面。 | Fair-faced concrete, wood grain still imprinted. | `[ZOOM_CUE]` |
| 8 | 01:40 | 2 | 用手摸上去，是凉的，也是粗糙的。 | Touch it: cool, and rough. | `[SPACE_BREATH]` 3s |
| 9 | 02:00 | 2 | 地面却是温润的老木，踩上去会轻轻回应你。 | The floor is old timber; it answers your step. | 拟音脚步 |
| 10 | 02:20 | 3 | 走廊只有 [SCALE_WORD]两米二高，肩膀几乎碰到墙。 | The corridor is only 2.2 m tall. | `[SCALE_WORD]` |
| 11 | 02:35 | 3 | 转过一个弯，天花板突然升到 [SCALE_WORD]十四米。 | Then the ceiling leaps to 14 m. | `[SPACE_BREATH]` 4s |
| 12 | 02:55 | 3 | 先压低，再打开——这是空间在呼吸。 | Compress, then release — the space breathes. | 破折号 300ms |
| 13 | 03:15 | 4 | 很多人走到这里，会不自觉地停下来，抬头。 | Many stop here without meaning to, and look up. | `[LIGHT_SLOW]` |
| 14 | 03:35 | 4 | 好的建筑，不会告诉你该看哪里。它只是让你，愿意多待一会儿。 | Good architecture doesn't tell you where to look. It just makes you stay. | `[SLOW_DOWN_85]` |

---

## 4. 句长节奏表 / Sentence Rhythm

| 段落 | 句长 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 入口 | 8–15 字 | 短陈述 | 引发好奇，不解释 |
| 光 | 14–22 字 | 慢、带比喻 | 比喻取自时间/自然 |
| 材料 | 12–18 字 | 触觉词 | "凉的、粗糙的、温润的" |
| 尺度 | 数字句 10–16 字 | 对比 | 先小后大，数字精确 |
| 人 | 16–28 字 | 长句收束 | 末句可拆为两句 |

每章结构：**描写句 → `[SPACE_BREATH]` → 解释句**。描写在前，解释在后，绝不先讲设计理念。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 260–320ms | 30 | ≈ 8.7s |
| 句号 | 500–600ms | 26 | ≈ 14.3s |
| 空间呼吸 | 2–6s | 14 | ≈ 60s |
| 尺度数字 | 200ms | 2 | 0.4s |

`[SPACE_BREATH]` 期间：人声槽音乐上推 4 dB，环境底噪上推 6 dB，形成"空间接管"。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 18 字，高端纪录片极简底衬样式，字幕位于画面下 12%。
2. `[SPACE_BREATH]` 期间不出现任何字幕，保持画面纯净。
3. 尺寸数字以阿拉伯数字 + 单位显示："2.2 m""14 m"。
4. 英文副字幕 ≤ 42 字符/行，语气保留文学性。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_10_高奢商业广告人声槽混音_LuxuryCommercialVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_10_高奢商业广告成套配乐包_LuxuryCommercialKit.json`
- **四轨分轨（104 BPM / F；口播段 `dialogue_voice_pocket`，空间呼吸段 `intro_hook`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json`
- **空间 IR（水晶宴会厅 2.70s，wet 0.09，尺度章节可升至 0.12）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_12_crystal_banquet_ballroom_2.70s.wav`
- **底噪（博物馆大理石穹顶，−30 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_29_高端纪录片极简底衬_16x9.ass`
- **节拍网格（80 BPM 留白慢剪）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_50_宁静日落暖垫金色和弦_SereneSunsetWarmPadGoldenResolution.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><break time="6000ms"/><prosody rate="-20%" pitch="-0.5st">这座美术馆没有正门。</prosody>
<break time="600ms"/><prosody rate="-28%">上午十点，光从一条窄缝里落下来。</prosody><break time="3000ms"/>
<prosody rate="-20%">走廊只有<break time="200ms"/>两米二高，肩膀几乎碰到墙。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 口播时长占比 ≤ 55%
- [ ] 无"震撼/绝美/大师之作"等空泛形容；无真实建筑师与楼盘
- [ ] 人声 −16 LUFS，空间呼吸段音乐 −22 LUFS
- [ ] IR 湿声下辅音清晰，混响尾不跨入下一句首字
