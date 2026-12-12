# VO-03 民国年代戏低沉叙事 / Republican-Era Low-Register Storytelling

> **画幅** 9:16 · **时长** 55s · **整体语速** 215–240 CPM / 125–140 WPM · **声线** 低沉、略带颗粒感的中老年叙述者，像翻旧报纸时的回忆口吻；避免模仿任何真实播音员或影视角色
> **适用**：年代剧前情、老城旧事、"一张老照片背后的故事"类竖屏叙事。台词为原创占位，地名人名均为虚构。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 228 CPM | `rate="-8%"` |
| 音高 | −2 半音，胸腔共鸣 | `pitch="-2st"`；EQ 180 Hz +1.5 dB |
| 咬字 | 轻微"京腔式"儿化可选，但不刻意 | 保持普通话标准为主 |
| 句尾 | 缓降并带气声尾巴 | `[BREATH_OUT_TAIL]`（尾字后 120ms 气声） |
| 情绪 | 怀旧、惋惜，不煽情 | 每段至多一次 `[EMPHASIS_DOWN]` |

**黑胶质感**：TTS 干声后加 `highpass=f=90, lowpass=f=9500`，再叠底噪 −32 dB，模拟旧录音带宽，但不得加失真。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 引子 | 0–6s | 220 | 20–22 | 年份 + 地点 + 一个物件 |
| 往事 | 6–24s | 235 | 68–72 | 人物与事件起点 |
| 转折 | 24–38s | 240 | 54–56 | 时代变故 |
| 回望 | 38–49s | 205 | 36–38 | 叙述者情绪浮现 |
| 尾声 | 49–55s | 180 | 15–17 | 一句感叹 + 竖琴 |
| **合计** | 55s | 均 222 | **193–205** | 停顿 ≈ 5.0s |

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 引子 | 民国二十三年，梧桐巷口有一家钟表铺。 | Year 23 of the Republic. A watch shop on Wutong Lane. | 年份后 `[PAUSE_350MS]` |
| 2 | 00:05.8 | 停 | — | — | `[PAUSE_350MS]` |
| 3 | 00:06.2 | 物件 | 铺子里所有的钟，都慢七分钟。 | Every clock inside ran seven minutes slow. | `[EMPHASIS_DOWN]`七分钟 |
| 4 | 00:10.4 | 往事 | 老板说，这是给赶不上船的人，留的一点余地。 | The owner said it gave latecomers a little grace. | 逗号 240ms |
| 5 | 00:16.6 | 往事 | 那年秋天，有位年轻人每天来对一次表。 | That autumn, a young man came daily to set his watch. | `[BREATH_IN]` |
| 6 | 00:21.4 | 停 | — | — | `[PAUSE_600MS]` |
| 7 | 00:24.0 | 转折 | 直到某天，码头最后一班船提前开了。 | Until the last ferry left early one day. | `[SLOW_DOWN_85]` |
| 8 | 00:28.8 | 转折 | 那七分钟，让他留在了岸上。 | Those seven minutes kept him ashore. | `[PAUSE_600MS]` |
| 9 | 00:33.0 | 转折 | 而船上的人，再也没有回来。 | And those aboard never returned. | `[DROP_TO_WHISPER_PACE]` |
| 10 | 00:37.4 | 留白 | — | — | `[PAUSE_900MS]` |
| 11 | 00:38.3 | 回望 | 后来铺子关了，钟也拆了。 | Later the shop closed. The clocks came down. | 每句后 400ms |
| 12 | 00:42.6 | 回望 | 只有那块表，一直慢着七分钟。 | Only that one watch stayed seven minutes slow. | `[HOLD_VOWEL]`钟 |
| 13 | 00:49.0 | 尾声 | 慢一点，有时候，就是一辈子。 | Being slow, sometimes, is a whole life. | 句后竖琴标识 |

---

## 4. 句长节奏表 / Sentence Rhythm

| 段落 | 平均句长 | 节奏模式 | 说明 |
| :--- | :--- | :--- | :--- |
| 引子 | 16 字 | 长句定场 | 一口气说完，像翻开报纸头版 |
| 往事 | 13–18 字 | 长—中—长 | 叙事流动，逗号偏多 |
| 转折 | 10–13 字 | 中—短—短 | 句子缩短 = 命运收紧 |
| 回望 | 8–12 字 | 短句并列 | "关了，拆了"二连 |
| 尾声 | 3+4+4 字 | 碎句 | 每个逗号 300ms |

关键手法：**数字母题重复**（"七分钟"出现 4 次），每次重复语速递减 5%，第 4 次落在全片最慢处。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 200–260ms | 11 | ≈ 2.5s |
| 句号 | 380–450ms | 10 | ≈ 4.1s |
| 段落 | 600ms | 2 | 1.2s |
| 留白 | 900ms | 1 | 0.9s |

三拍华尔兹网格：句号停顿落在每小节第 1 拍前，形成"摇椅式"回忆律动。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 11 字，使用竖屏旧报铅字样式，字幕底部留出 "民国二十三年" 角标区。
2. 数字统一中文大写（"二十三年"、"七分钟"），与旁白念法一致。
3. 转折段每句独占一屏，停留不少于 1.6s；尾声三碎句合为一屏逐段显影。
4. 英文副字幕置于中文下方，字号 70%，斜体可选。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（复古质感）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_14_复古港风霓虹人声槽混音_RetroHongKongVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_14_复古港风霓虹成套配乐包_RetroHongKongKit.json`
- **四轨分轨（75 BPM / C，回望段切 `outro_resolve`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json`
- **空间 IR（木质书房 0.95s，wet 0.15）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav`
- **底噪（旧书店，−30 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_24_vintage_bookstore_aisle_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_27_民国旧报复古铅字_9x16.ass`
- **节拍网格（3/4）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_21_三拍华尔兹复古漫摇_Waltz34CinematicSway_30s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_38_历史档案暖黑胶竖琴收束_HistoricalArchiveWarmVinylHarpCadence.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-8%" pitch="-2st">民国二十三年，<break time="350ms"/>梧桐巷口有一家钟表铺。
<break time="350ms"/>铺子里所有的钟，都慢<emphasis level="moderate">七分钟</emphasis>。</prosody>
<break time="900ms"/><prosody rate="-22%">慢一点，<break time="300ms"/>有时候，<break time="300ms"/>就是一辈子。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] "七分钟"四次复现语速逐次递减，可用强制对齐工具测量
- [ ] 带宽限制后 3 kHz 处可懂度主观评分 ≥ 4/5
- [ ] 人声 −15.5 LUFS，底噪不高于人声 −16 dB
- [ ] 不出现真实历史人物、真实商号或真实事件
