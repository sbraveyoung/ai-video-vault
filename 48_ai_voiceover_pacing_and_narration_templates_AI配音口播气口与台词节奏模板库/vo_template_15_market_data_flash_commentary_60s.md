# VO-15 金融数据快评 60s 速递 / 60-Second Market Data Flash Commentary

> **画幅** 9:16 · **时长** 60s · **整体语速** 300–330 CPM / 170–190 WPM · **声线** 清晰、快速、中立的财经播报中音；数据念得准，观点说得稳，绝不带情绪煽动
> **适用**：每日市场速览、宏观数据发布快评、行业数据周报竖屏。所有数字以 `[DATA_x]` 占位，**发布前必须用当日权威数据替换**；内容仅为信息整理，须附"不构成投资建议"声明。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 315 CPM（数字段 285 CPM） | `rate="+26%"` / 数字段 `+14%` |
| 音高 | 原调，涨跌词不做情绪化升降 | `pitch="+0st"` |
| 数字念法 | 百分比、小数点逐位清晰 | `[DATA_READ]` 数字段降速 10% |
| 重音 | 方向词（上涨/回落）+ 幅度 | `[EMPHASIS_UP]` 仅用于最大变动项 |
| 情绪 | 中立、专业 | 禁用"暴涨""血洗""抄底"等词 |

**标记**：`[DATA_READ]` 数字段降速；`[SECTION_CHIME]` 板块切换 300ms 停顿配提示音；`[DISCLAIMER_FAST]` 声明段 340 CPM、−3 dB；`[PAUSE_xxxMS]`。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 头条 | 0–5s | 310 | 25–26 | 今日最大变动 |
| 指数 | 5–17s | 290 | 56–58 | 三个主要指数 |
| 板块 | 17–31s | 315 | 72–74 | 领涨/领跌板块 |
| 宏观 | 31–45s | 310 | 70–72 | 一条数据 + 解读 |
| 明日关注 | 45–55s | 300 | 48–50 | 两个日程 |
| 声明 | 55–60s | 340 | 26–28 | 风险提示 |
| **合计** | 60s | 均 305 | **297–308** | 停顿 ≈ 2.6s |

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 头条 | 今天最大的变化，来自 [SECTOR_A] 板块，单日变动 [DATA_1]。 | Today's biggest move: [SECTOR_A], [DATA_1] in a day. | `[EMPHASIS_UP]`[DATA_1] |
| 2 | 00:05.0 | 切换 | — | — | `[SECTION_CHIME]` |
| 3 | 00:05.3 | 指数 1 | 先看指数。[INDEX_1] 收于 [DATA_2] 点，[DIR] [DATA_3]。 | Indices first. [INDEX_1] closed at [DATA_2], [DIR] [DATA_3]. | `[DATA_READ]` |
| 4 | 00:09.6 | 指数 2 | [INDEX_2] [DIR] [DATA_4]，[INDEX_3] 基本持平。 | [INDEX_2] [DIR] [DATA_4]; [INDEX_3] flat. | `[DATA_READ]` |
| 5 | 00:13.4 | 成交 | 全市场成交额 [DATA_5]，较昨日 [DIR] [DATA_6]。 | Turnover [DATA_5], [DIR] [DATA_6] vs. yesterday. | 逗号 120ms |
| 6 | 00:17.0 | 切换 | — | — | `[SECTION_CHIME]` |
| 7 | 00:17.3 | 板块 | 板块方面，领涨的是 [SECTOR_A] 和 [SECTOR_B]。 | Leaders: [SECTOR_A] and [SECTOR_B]. | — |
| 8 | 00:21.4 | 板块 | 主要原因是 [REASON_1]，市场在提前反应。 | Mainly [REASON_1], priced in early. | `[BREATH_IN]` |
| 9 | 00:26.0 | 板块 | 领跌的是 [SECTOR_C]，跌幅 [DATA_7]，属于获利回吐。 | Laggard: [SECTOR_C], down [DATA_7] on profit-taking. | `[DATA_READ]` |
| 10 | 00:31.0 | 宏观 | 宏观数据上，今天公布的 [MACRO_1] 为 [DATA_8]，高于预期的 [DATA_9]。 | Macro: [MACRO_1] came in at [DATA_8], above [DATA_9] expected. | `[SECTION_CHIME]` 句前 |
| 11 | 00:38.0 | 解读 | 简单说，[PLAIN_EXPLAIN]。 | Simply put: [PLAIN_EXPLAIN]. | 冒号 200ms |
| 12 | 00:45.0 | 明日 | 明天关注两件事：一是 [EVENT_1]，二是 [EVENT_2]。 | Tomorrow: [EVENT_1] and [EVENT_2]. | "一是/二是"后 120ms |
| 13 | 00:52.0 | 停 | — | — | `[PAUSE_600MS]` |
| 14 | 00:55.0 | 声明 | 以上内容仅为信息整理，不构成任何投资建议，市场有风险。 | For information only; not investment advice. | `[DISCLAIMER_FAST]` |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 结构 | 字数 | 规则 |
| :--- | :--- | :--- | :--- |
| 头条句 | 主体 + 数据 | 22–26 | 只说一件事 |
| 指数句 | 名称 + 点位 + 方向 + 幅度 | 14–20 | 固定顺序，不得调换 |
| 原因句 | "主要原因是……" | 14–18 | 只给一个主因 |
| 数据对比句 | 实际值 vs 预期值 | 22–26 | "高于/低于预期"必须明确 |
| 白话解读 | "简单说，……" | 16–24 | 不使用专业术语 |
| 声明句 | 固定文案 | 26–28 | 每期一致，不可删 |

数字念读规范：`3.25%` 念"百分之三点二五"；`1.2万亿` 念"一点二万亿"；负数统一念"下跌"而非"负"。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 100–130ms | 12 | ≈ 1.4s |
| 句号 | 200–240ms | 10 | ≈ 2.2s |
| 板块切换 | 300ms | 3 | 0.9s |
| 声明前 | 600ms | 1 | 0.6s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 13 字，极简磨砂白条；数字用等宽字体，上涨/下跌颜色按发布平台惯例设定并全片统一。
2. 指数行采用"名称｜点位｜幅度"三栏数据条，独立于口播字幕。
3. 风险声明字幕全程以 60% 不透明度小字常驻底部，最后 5s 放大显示。
4. 英文副字幕 ≤ 42 字符/行，单位使用 pts / % / bn。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_07_财经深度科普人声槽混音_FinanceExplainerVoiceBed_60s.wav`
- **配套清单（板块切换提示音）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`
- **四轨分轨（112 BPM / Gm，全程 `dialogue_voice_pocket`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json`
- **空间 IR（木质录音间 0.50s，wet 0.04，播报干声）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_09_极简磨砂白条_9x16.ass`
- **数据条参考（横屏财经蓝金，可裁切为竖屏角标）**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_11_财经蓝金高亮_16x9.json`
- **节拍网格（90s 竖屏财经叙事，取前 60s）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_28_九十秒竖屏财经调查叙事_VerticalFinanceStory_90s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_32_金融开市钟与暖电钢和弦_FinancialMarketBellWarmRhodesChord.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+26%">今天最大的变化，来自 [SECTOR_A] 板块，单日变动 [DATA_1]。</prosody>
<break time="300ms"/><prosody rate="+14%">先看指数。[INDEX_1] 收于 [DATA_2] 点，[DIR] [DATA_3]。</prosody>
<break time="600ms"/><prosody rate="+30%" volume="-3dB">以上内容仅为信息整理，不构成任何投资建议，市场有风险。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 所有 `[DATA_x]` 已用当日权威数据替换并二次核对
- [ ] 无"暴涨/血洗/抄底/必涨"等煽动或荐股用语
- [ ] 风险声明完整念出且字幕常驻
- [ ] 人声 −14 LUFS，BGM duck 10 dB
