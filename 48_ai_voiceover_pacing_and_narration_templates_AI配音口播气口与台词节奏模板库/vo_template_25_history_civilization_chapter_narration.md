# VO-25 历史文明演进章节播讲模板 / History-of-Civilization Chapter Narration Template

> **画幅** 16:9 · **时长** 300s · **整体语速** 225–255 CPM / 130–145 WPM · **声线** 厚重、从容、有历史纵深感的中低音讲述者；像在博物馆长廊里一个展厅接一个展厅地讲
> **适用**：文明史、技术史、城市史、器物史等"按时间推进"的章节式中视频。示例主题"文字的演进"为通用框架；**年代、器物与史实须依据权威考古与史学资料核对**，避免单一来源与争议史观绝对化。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 240 CPM | `rate="-4%"` |
| 音高 | −1 半音；每章首句 "年代宣告" −2st | `[ERA_ANNOUNCE]` |
| 时间感 | 越久远的章节语速越慢（−3% / 章 递进反向） | 第一章最慢，末章最快 |
| 连接 | 章与章之间用"一个问题"过渡 | `[BRIDGE_QUESTION]` |
| 情绪 | 敬畏 → 好奇 → 联结当下 | 结尾回到"你" |

**标记**：`[ERA_ANNOUNCE]` 年代句，年代词后 400ms；`[BRIDGE_QUESTION]` 章末设问，问号后 900ms；`[ARTIFACT_FOCUS]` 器物名词重读 + 300ms，画面切文物特写；`[CHAPTER_BREAK]` 1500ms + 章节卡；`[PAUSE_xxxMS]`。

---

## 2. 章节语速预算 / Chapter Speed Budget

| 章 | 时间窗 | CPM | 字数 | 内容 |
| :--- | :--- | ---: | ---: | :--- |
| 序 | 0–25s | 240 | 96–100 | 一个当下的日常动作 |
| 一 · 刻画 | 25–85s | 225 | 218–225 | 最早的符号 |
| 二 · 书写 | 85–145s | 235 | 228–235 | 载体与工具变化 |
| 三 · 规范 | 145–205s | 245 | 238–245 | 统一与传播 |
| 四 · 复制 | 205–265s | 255 | 248–255 | 印刷与普及 |
| 尾 | 265–300s | 220 | 124–128 | 回到屏幕上的字 |
| **合计** | 300s | 均 238 | **1152–1188** | 停顿 ≈ 22s |

章节语速阶梯：225 → 235 → 245 → 255，**用语速暗示"历史在加速"**。

---

## 3. 章节节拍结构 / Chapter Beat Map

| # | 时间码 | 章.拍 | 原创占位台词骨架 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 序 | 你今天打出的第一个字，背后站着几千年的接力。 | The first character you typed today stands on millennia of relay. | 平叙 |
| 2 | 00:10 | 序 | 今天，我们沿着四个展厅，看文字是怎么一步步走到你指尖的。 | Four halls, one journey to your fingertips. | 预告 |
| 3 | 00:25 | 一 | — 章节卡：一 · 刻画 — | — Hall I — | `[CHAPTER_BREAK]` |
| 4 | 00:28 | 一 | [ERA_ANNOUNCE]数千年前，人们在骨头和陶器上，刻下第一批符号。 | Millennia ago, the first marks on bone and clay. | `[ERA_ANNOUNCE]` |
| 5 | 00:45 | 一 | 它们还不是完整的文字，更像是"记号"。 | Not yet writing — more like tallies. | 引号词 |
| 6 | 01:15 | 一 | 那么问题来了：只会刻的符号，怎么才能写得更快？ | So: how do carved marks get faster? | `[BRIDGE_QUESTION]` |
| 7 | 01:25 | 二 | — 章节卡：二 · 书写 — | — Hall II — | `[CHAPTER_BREAK]` |
| 8 | 01:30 | 二 | 答案是换一种材料：[ARTIFACT_FOCUS]竹简。 | Change the material: bamboo slips. | `[ARTIFACT_FOCUS]` |
| 9 | 01:55 | 二 | 毛笔一蘸，一片竹子能写二三十个字。 | One slip, twenty or thirty characters. | 数字前 150ms |
| 10 | 02:25 | 三 | — 章节卡：三 · 规范 — | — Hall III — | `[CHAPTER_BREAK]` |
| 11 | 02:30 | 三 | 写的人多了，问题也来了：同一个字，各地写法不一样。 | More writers, more variants of one character. | `[LOGIC_PIVOT]` |
| 12 | 03:25 | 四 | — 章节卡：四 · 复制 — | — Hall IV — | `[CHAPTER_BREAK]` |
| 13 | 03:30 | 四 | 真正让文字走进千家万户的，是 [ARTIFACT_FOCUS]印刷。 | What brought writing to every home: printing. | `[ARTIFACT_FOCUS]` |
| 14 | 04:25 | 尾 | 从刻在骨头上，到亮在屏幕上，变的是载体，不变的是想被记住的心。 | From bone to screen: the medium changed; the wish to be remembered didn't. | `[SLOW_DOWN_85]` |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 年代宣告句 | 18–26 | 年代 + 场景 | 年代词后 400ms |
| 器物句 | 10–16 | 名词收尾 | 器物名 = 句尾焦点 |
| 解释句 | 14–22 | 平叙 | 每 3 句插一个短句 |
| 过渡设问 | 16–22 | "那么……？" | 每章末尾一次 |
| 联结句 | 28–34 | 对仗 "变的是……不变的是……" | 全片仅一次 |

历史叙事三忌：**忌堆年代**（一句最多一个年代）、**忌堆人名**（全片 ≤ 3 个且需核实）、**忌绝对化**（用"目前已知最早的……"而非"世界上第一个……"）。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 170–210ms | 58 | ≈ 11s |
| 句号 | 340–400ms | 44 | ≈ 16s（与吸气重叠） |
| 年代宣告 | 400ms | 4 | 1.6s |
| 过渡设问 | 900ms | 3 | 2.7s |
| 章节间 | 1500ms | 4 | 6.0s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 18 字；章节卡使用黑底金框样式独立显示 2.5s。
2. 年代以"约公元前 X 世纪"格式在左下角时间轴显示，口播不必逐字念出精确年份。
3. 器物名首次出现时附文物说明小卡（名称 + 年代 + 材质）。
4. 英文副字幕 ≤ 42 字符/行；专有名词附拼音。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_04_古风宫廷权谋人声槽混音_AncientPalaceVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_04_古风宫廷权谋成套配乐包_AncientPalaceKit.json`
- **四轨分轨（80 BPM / Am 五声；章节卡 `intro_hook`，讲述 `dialogue_voice_pocket`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json`
- **空间 IR（博物馆大理石穹顶 3.10s，wet 0.06）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav`
- **底噪（传统药铺厅堂，−32 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_30_traditional_apothecary_hall_30s.wav`
- **章节卡样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_17_影评黑底金框章节卡_16x9.ass`
- **节拍网格（92 BPM 水墨章节）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_17_东方古风92BPM水墨章节韵律_Guofeng92InkCadence_60s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_30_古亭暮色弦韵尾声_ClassicalPavilionTwilightChordCoda.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-10%" pitch="-2st">数千年前，<break time="400ms"/>人们在骨头和陶器上，刻下第一批符号。</prosody>
<prosody rate="-4%" pitch="-1st">那么问题来了：只会刻的符号，怎么才能写得更快？</prosody><break time="900ms"/>
<prosody rate="-4%">答案是换一种材料：<break time="300ms"/><emphasis>竹简</emphasis>。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 史实经两份以上权威资料核对，无"世界第一"类绝对化
- [ ] 章节语速呈 225→255 递增
- [ ] 人声 −15 LUFS，BGM duck 11 dB
- [ ] 每章末尾均有过渡设问
