# VO-20 奇案三幕式调查播讲 / Three-Act Mystery Case Investigation Narration

> **画幅** 16:9 · **时长** 300s（5 分钟）· **整体语速** 230–260 CPM / 135–150 WPM · **声线** 低沉、克制、有叙事掌控力的中音讲述者；像深夜电台里讲故事的人，悬念靠信息顺序而非音量
> **适用**：纪实风格的悬疑调查中视频。本模板示例为**完全虚构**的"灯塔守望者失踪案"；若改编公开真实案件，必须严格依据公开权威信息、隐去当事人可识别信息、尊重受害者与家属，不得猎奇、不得臆测定罪。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 245 CPM；悬念段 210 CPM | `rate="-2%"` / `-16%` |
| 音高 | −1.5 半音，幕间转换处 +0.5st 重置 | `pitch="-1.5st"` |
| 叙事人称 | 第三人称 + 偶尔"我们"带入 | 第二幕起使用"我们来看" |
| 信息控制 | 线索先给，解释后给；反转前收紧语速 | `[CLUE_DROP]` |
| 情绪 | 冷静 → 疑惑 → 紧张 → 释然/余寒 | 第三幕 `[DROP_TO_WHISPER_PACE]` |

**标记**：`[CLUE_DROP]` 线索名词后 500ms 停顿，画面插入线索特写；`[ACT_BREAK]` 幕间 1500ms + 章节卡；`[TIMELINE_READ]` 时间线逐条念，条间 300ms；`[REVERSAL_HUSH]` 反转前 1000ms 静默；`[PAUSE_xxxMS]`。

---

## 2. 三幕语速预算 / Three-Act Speed Budget

| 幕 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 序 | 0–25s | 240 | 98–100 | 结局或谜面先行 |
| 第一幕 事件 | 25–100s | 250 | 305–312 | 人物、地点、失踪经过 |
| 第二幕 调查 | 100–210s | 245 | 440–449 | 三条线索 + 两次误判 |
| 第三幕 真相 | 210–280s | 225 | 255–262 | 反转与解释 |
| 尾声 | 280–300s | 200 | 64–66 | 余韵与留问 |
| **合计** | 300s | 均 240 | **1162–1189** | 停顿 ≈ 22s |

---

## 3. 章节节拍结构 / Act Beat Map

| # | 时间码 | 幕.拍 | 原创占位台词骨架 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 序 | 一座灯塔，亮了整整三十年，在某个晴朗的夜里熄灭了。 | A lighthouse shone for thirty years — then went dark on a clear night. | 平叙 |
| 2 | 00:09 | 序 | 守塔人不见了。门从里面反锁，桌上的茶，还温着。 | The keeper vanished. Door locked inside. Tea still warm. | `[CLUE_DROP]`茶 |
| 3 | 00:25 | 一 | — 章节卡：第一幕 · 熄灭 — | — Act I — | `[ACT_BREAK]` |
| 4 | 00:30 | 一 | 守塔人姓林，是镇上唯一愿意住在岛上的人。 | Keeper Lin, the only one willing to live on the island. | 虚构人物 |
| 5 | 00:55 | 一 | [TIMELINE_READ]二十点，补给船离岛；二十一点，灯正常；二十三点零五分，灯灭。 | 20:00 boat leaves; 21:00 light on; 23:05 dark. | `[TIMELINE_READ]` |
| 6 | 01:40 | 二 | — 章节卡：第二幕 · 线索 — | — Act II — | `[ACT_BREAK]` |
| 7 | 01:45 | 二 | 我们来看第一条线索：航海日志，最后一页被撕掉了。 | Clue one: the logbook's last page is torn out. | `[CLUE_DROP]` |
| 8 | 02:10 | 二 | 镇上的人都说，他一定是失足落海。 | Locals said he must have slipped into the sea. | 误判一 |
| 9 | 02:25 | 二 | 可是，那晚风平浪静，潮位只有 [DATA_1] 米。 | But the sea was calm; tide only [DATA_1] m. | `[LOGIC_PIVOT]` |
| 10 | 02:50 | 二 | 第二条线索：灯室的镜片，被人擦得一尘不染。 | Clue two: the lens was wiped spotless. | `[CLUE_DROP]` |
| 11 | 03:15 | 二 | 第三条线索：灯塔的旧发电机，油箱是满的。 | Clue three: the old generator's tank was full. | `[CLUE_DROP]` |
| 12 | 03:30 | 三 | — 章节卡：第三幕 · 回航 — | — Act III — | `[ACT_BREAK]` |
| 13 | 03:40 | 三 | 把三条线索放在一起，答案就只剩一个。 | Put the three together; one answer remains. | `[REVERSAL_HUSH]` 之后 |
| 14 | 03:50 | 三 | 灯不是坏了，是他亲手关掉的——为了让一艘偏航的船，看见另一座更近的光。 | He switched it off himself — so a lost ship would see a nearer light. | `[DROP_TO_WHISPER_PACE]` |
| 15 | 04:40 | 尾 | 第二天清晨，有人在对岸的渔村，看到了一个擦镜片的老人。 | Next dawn, an old man was seen polishing glass across the bay. | `[SLOW_DOWN_85]` |

> 剧情逻辑为虚构示例，替换时须保证"三条线索 → 唯一解"的推理闭环成立。

---

## 4. 句长节奏表 / Sentence Rhythm

| 段落 | 句长 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 序 | 10–22 字 | 长句 + 三个碎句 | 碎句各含一个异常细节 |
| 时间线 | 每条 8–12 字 | 平行罗列 | 条间 300ms，时间逐字 |
| 线索句 | "第 N 条线索：" + 10–14 字 | 平行体 | 三条完全同结构 |
| 误判句 | 12–16 字 | 他人视角 | 后接"可是"反驳 |
| 真相句 | 28–36 字（全片最长） | 破折号分两段 | 破折号后降速 |
| 尾声 | 22–28 字 | 画面句 | 不点破，留余地 |

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 170–210ms | 60 | ≈ 11.4s |
| 句号 | 340–400ms | 45 | ≈ 16.2s（与吸气重叠计） |
| 线索停顿 | 500ms | 4 | 2.0s |
| 幕间 | 1500ms | 3 | 4.5s |
| 反转静默 | 1000ms | 1 | 1.0s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 18 字，两行上限；幕间使用黑底金框章节卡样式，独立显示 2.5s。
2. 时间线以左侧竖向时间轴卡片呈现，口播念到哪一条高亮哪一条。
3. 线索名词（日志、镜片、油箱）首次出现时加金色描边。
4. 英文副字幕 ≤ 42 字符/行，人名使用拼音。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_02_法庭庭审悬疑人声槽混音_CourtroomTensionVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_02_法庭庭审悬疑成套配乐包_CourtroomTensionKit.json`
- **四轨分轨（100 BPM / F#m；第二幕 `tension_build`，真相 `climax_drop`，尾声 `outro_resolve`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json`
- **空间 IR（法院大厅 1.80s，wet 0.07）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_09_courthouse_hall_1.80s.wav`
- **底噪（法院大理石走廊，−32 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_28_courthouse_marble_hallway_30s.wav`
- **字幕 / 章节卡样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_17_影评黑底金框章节卡_16x9.ass`
- **节拍网格（85 BPM 心跳）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_19_悬疑探案85BPM心跳低压节奏_Suspense85Heartbeat_30s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_13_管弦低音铜管悬崖收束_OrchestralLowBrassCliffhangerCadence.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-2%" pitch="-1.5st">守塔人不见了。门从里面反锁，桌上的茶，<break time="200ms"/>还温着。</prosody>
<break time="1000ms"/><prosody rate="-20%" pitch="-2st" volume="-4dB">灯不是坏了，是他亲手关掉的——
<break time="300ms"/>为了让一艘偏航的船，看见另一座更近的光。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 推理闭环成立；三条线索结构平行
- [ ] 真实案件改编时：信息来源可查、无可识别隐私、无猎奇描写
- [ ] 人声 −15 LUFS，BGM duck 11 dB
- [ ] 幕间章节卡与 1500ms 停顿帧级对齐
