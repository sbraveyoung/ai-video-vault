# VO-07 刑侦卷宗冷静陈述 / Case-File Calm Forensic Statement

> **画幅** 9:16 · **时长** 50s · **整体语速** 230–255 CPM / 135–150 WPM · **声线** 中性偏低、毫无情绪渲染的"书记员"口吻，每个事实只陈述一次；冷静本身就是张力
> **适用**：虚构刑侦短剧案情回顾、卷宗式悬疑推理竖屏、"物证会说话"系列。所有案件、人物、地点均为虚构；不得改编真实案件，不得描写血腥细节。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 242 CPM，全片波动 ≤ ±6% | `rate="+0%"`（基准 242） |
| 音高 | −1 半音，句内平直，句尾不下沉过度 | `pitch="-1st"`，`range="x-low"` |
| 重音 | 只落在时间、编号、物证名 | `[EVIDENCE_TAG]` = 名词前后各 120ms |
| 情绪 | 零渲染；禁止叹气、惊讶语气 | 关闭 TTS 情感风格 |
| 气息 | 吸气极轻，段间可听 | −30 dB |

**标记**：`[EVIDENCE_TAG]` 物证名词两侧微停顿；`[TIMESTAMP_READ]` 时间逐字念（"二十三点 四十一分"中间 100ms）；`[REDACT_BEEP_400MS]` 涂黑处理处留 400ms 静音（后期可放极轻提示音或保持静音）；`[PAUSE_xxxMS]`。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 卷宗编号 | 0–4s | 230 | 15–16 | 案卷抬头 |
| 现场 | 4–17s | 245 | 52–54 | 时间、地点、发现人 |
| 物证 | 17–33s | 240 | 62–64 | 三件物证逐一陈述 |
| 矛盾 | 33–43s | 250 | 40–42 | 证词与物证冲突 |
| 待查 | 43–50s | 220 | 24–26 | 留下未结论点 |
| **合计** | 50s | 均 238 | **193–202** | 停顿 ≈ 4.5s |

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 抬头 | 卷宗编号，零四一七。状态：未结。 | File 0417. Status: open. | 编号逐字 |
| 2 | 00:03.8 | 停 | — | — | `[PAUSE_350MS]` |
| 3 | 00:04.2 | 现场 1 | 十月九日，二十三点四十一分，报案电话接通。 | Oct 9, 23:41, a call came in. | `[TIMESTAMP_READ]` |
| 4 | 00:09.0 | 现场 2 | 地点：旧城区一栋停用的钟楼。 | Location: a disused clock tower, old district. | 冒号 200ms |
| 5 | 00:12.6 | 现场 3 | 报案人称，听到钟响了十三下。 | The caller reported thirteen chimes. | `[EMPHASIS_DOWN]`十三下 |
| 6 | 00:17.0 | 物证 1 | 物证一，[EVIDENCE_TAG]一枚黄铜钥匙，齿纹被锉平。 | Exhibit 1: a brass key, teeth filed flat. | `[EVIDENCE_TAG]` |
| 7 | 00:22.4 | 物证 2 | 物证二，[EVIDENCE_TAG]一张车票，日期为三年前。 | Exhibit 2: a ticket dated three years ago. | `[EVIDENCE_TAG]` |
| 8 | 00:27.6 | 物证 3 | 物证三，[EVIDENCE_TAG]钟楼机芯，第十三个齿轮是新换的。 | Exhibit 3: the 13th gear in the mechanism is new. | 句后 `[PAUSE_600MS]` |
| 9 | 00:33.0 | 矛盾 1 | 管理员证词：钟楼已断电五年。 | Caretaker: no power for five years. | 冒号 200ms |
| 10 | 00:36.6 | 矛盾 2 | 但齿轮上的润滑油，不超过四十八小时。 | Yet the gear oil is under 48 hours old. | `[EMPHASIS_UP]`四十八小时 |
| 11 | 00:40.8 | 涂黑 | 更换者签名处，[REDACT_BEEP_400MS]被人为涂黑。 | The signature line — redacted. | `[REDACT_BEEP_400MS]` |
| 12 | 00:43.6 | 待查 | 待查事项：第十三下钟声，是谁敲的。 | Pending: who struck the thirteenth chime. | `[SLOW_DOWN_85]` |
| 13 | 00:48.4 | 尾标 | — | — | 弱音钢琴脉冲 |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 结构 | 字数 | 规则 |
| :--- | :--- | :--- | :--- |
| 抬头句 | 编号 + 状态 | 6 + 4 | 两短句，像盖章 |
| 时间句 | 日期 + 时刻 + 事件 | 16–20 | 时间逐字，事件正常速 |
| 键值句 | "地点：/证词：" + 内容 | 10–14 | 冒号统一 200ms |
| 物证句 | "物证 N，" + 名词 + 特征 | 14–20 | 三句结构完全一致（平行体） |
| 待查句 | "待查事项：" + 问题 | 14–16 | 唯一降速句 |

平行体物证句是本模板的核心：三句**同结构、同速、同停顿**，让观众注意力集中在变化的名词上。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 160–200ms | 11 | ≈ 2.0s |
| 句号 | 320–380ms | 9 | ≈ 3.1s |
| 冒号 | 200ms | 5 | 1.0s |
| 涂黑静音 | 400ms | 1 | 0.4s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 12 字，纪实罪案涂黑高亮样式；物证名词用黄色荧光底。
2. 编号/时间使用等宽数字："0417""23:41"，与念法（中文）并存。
3. 涂黑处字幕显示黑块"█████"，与静音同步 400ms。
4. 英文副字幕使用报告体："Exhibit 1:"开头，≤ 38 字符/行。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_12_悬疑探案推理人声槽混音_MysteryInvestigationVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`
- **四轨分轨（100 BPM / F#m，全程 `dialogue_voice_pocket`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json`
- **空间 IR（木质录音间 0.50s，wet 0.06，书记员干声）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **底噪（暗调审讯室，−30 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_04_noir_interrogation_room_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_22_纪实罪案涂黑高亮_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_23_半拍悬疑陷阱重坠_HalftimeTrap140to70_30s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_33_深度调查弱音钢琴脉冲_InvestigativeDocumentaryMutedPianoPulse.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody pitch="-1st" range="x-low">卷宗编号，<say-as interpret-as="digits">0417</say-as>。状态：未结。
<break time="350ms"/>物证一，<break time="120ms"/>一枚黄铜钥匙，<break time="120ms"/>齿纹被锉平。
更换者签名处，<break time="400ms"/>被人为涂黑。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 三个物证句时长差 ≤ 150ms，语速波动 ≤ ±6%
- [ ] 无血腥、暴力细节描写；无真实案件影射
- [ ] 人声 −15 LUFS，BGM duck 10 dB，lead_melody 静音
- [ ] 涂黑静音段与字幕黑块帧级对齐（±1 帧）
