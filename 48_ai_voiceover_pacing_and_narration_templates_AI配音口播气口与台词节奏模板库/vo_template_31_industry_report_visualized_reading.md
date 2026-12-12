# VO-31 行业研报可视化解读节奏表 / Industry Research Report Visualized Reading Rhythm

> **画幅** 16:9 · **时长** 240s · **整体语速** 240–270 CPM（图表段 215 CPM）/ 140–155 WPM · **声线** 专业、清晰、像资深分析师在路演中翻 PPT；每张图表"先说结论，再指位置，最后给含义"
> **适用**：行业研究报告、市场规模分析、用户调研结果的可视化解读中视频。所有数据以 `[DATA_x]` 占位，**引用研报须注明来源机构与发布时间，数据须与原文一致**；内容不构成投资建议。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 255 CPM；读图 215 CPM | `rate="+2%"` / `-14%` |
| 音高 | 原调，结论句末字 −1st 落定 | `pitch="+0st"` |
| 读图三步 | 结论 → 指位 → 含义 | `[CHART_3STEP]` |
| 指位语 | "看左边这根柱子""注意右上角" | `[POINTER_CUE]` 与高亮动画同步 |
| 情绪 | 客观、有条理 | 禁用"惊人""疯狂"等夸张词 |

**标记**：`[CHART_IN]` 图表入场，口播延后 500ms 开始（让观众先扫一眼）；`[POINTER_CUE]` 指位词，画面同步高亮；`[TAKEAWAY]` 每图的一句话含义，降速 10%；`[SOURCE_NOTE]` 来源念读，−3 dB、+10% 速；`[PAUSE_xxxMS]`。

---

## 2. 图表节奏预算 / Chart-Pacing Budget

| 段 | 时间窗 | 图表数 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| 0 核心结论 | 0–20s | 0 | 265 | 86–89 | 一句话总结整份报告 |
| 1 市场规模 | 20–70s | 2 | 225 | 185–190 | 柱状图 + 增速折线 |
| 2 结构变化 | 70–125s | 2 | 220 | 198–203 | 饼图 + 堆叠条 |
| 3 用户画像 | 125–175s | 2 | 230 | 188–192 | 分布图 + 雷达图 |
| 4 趋势判断 | 175–220s | 1 | 255 | 186–190 | 三个趋势 |
| 5 来源与提示 | 220–240s | 0 | 270 | 88–90 | 来源 + 风险提示 |
| **合计** | 240s | **7** | 均 237 | **931–954** | 停顿 ≈ 20s |

> 节奏标尺：**一张图表 ≈ 25 秒**（入场 0.5s + 结论 6s + 指位 8s + 含义 6s + 过渡 4s）。超过 30 秒观众注意力明显下滑。

---

## 3. 图表节拍结构 / Chart Beat Map

| # | 时间码 | 段.图 | 原创占位台词骨架 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 0 | 一句话总结这份报告：[INDUSTRY] 正在从"拼规模"转向"拼效率"。 | In one line: [INDUSTRY] is shifting from scale to efficiency. | 冒号 250ms |
| 2 | 00:10 | 0 | 接下来七张图，我们一张一张看。 | Seven charts, one at a time. | 预告 |
| 3 | 00:20 | 1.图1 | — 柱状图入场 — | — | `[CHART_IN]` |
| 4 | 00:20.5 | 1.图1 | 先说结论：市场规模五年翻了一倍，达到 [DATA_1]。 | Bottom line: market doubled in five years to [DATA_1]. | `[CHART_3STEP]` 结论 |
| 5 | 00:28 | 1.图1 | [POINTER_CUE]看最右边这根柱子，是今年的预估值。 | Note the far-right bar: this year's estimate. | `[POINTER_CUE]` |
| 6 | 00:36 | 1.图1 | 也就是说，增长还在，但每年多出来的部分在变小。 | Growth continues, but increments shrink. | `[TAKEAWAY]` |
| 7 | 00:45 | 1.图2 | — 增速折线入场 — 增速从 [DATA_2] 降到 [DATA_3]。 | Growth rate fell from [DATA_2] to [DATA_3]. | `[CHART_IN]` |
| 8 | 01:10 | 2.图3 | 再看结构：[POINTER_CUE]这块深色部分，是线上渠道，占比首次过半。 | Structure: the dark slice, online, now over half. | `[POINTER_CUE]` |
| 9 | 02:05 | 3.图5 | 用户画像里，[POINTER_CUE]注意这个峰值：[AGE_RANGE] 岁人群最集中。 | User profile: note the peak at [AGE_RANGE]. | `[POINTER_CUE]` |
| 10 | 02:55 | 4.图7 | 基于以上数据，报告给出三个趋势判断。 | From this, three trend calls. | 序号预告 |
| 11 | 03:05 | 4 | 第一，[TREND_1]；第二，[TREND_2]；第三，[TREND_3]。 | One… two… three… | 分号 300ms |
| 12 | 03:40 | 5 | 数据来源：[SOURCE_ORG]，[PUBLISH_DATE] 发布。 | Source: [SOURCE_ORG], [PUBLISH_DATE]. | `[SOURCE_NOTE]` |
| 13 | 03:50 | 5 | 以上为研报信息解读，不构成任何投资建议。 | For information only; not investment advice. | `[SOURCE_NOTE]` |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 总结句 | 22–28 | 冒号 + 对比 | 全片唯一"一句话总结" |
| 结论句 | 16–24 | "先说结论：" | 每图第一句 |
| 指位句 | 14–20 | 方位词 + 对象 | 方位词与高亮同帧 |
| 含义句 | 16–22 | "也就是说" | 每图最后一句，降速 |
| 趋势句 | "第 N，" + 8–14 | 分号并列 | 三项等长 |
| 来源句 | 14–20 | 平读 | 不可省略 |

读图禁忌：**不要念图上已经写着的每一个数字**——只念结论数字与对比数字，其余交给画面。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 图表入场 | 500ms | 7 | 3.5s |
| 逗号 | 160–200ms | 45 | ≈ 8.1s |
| 句号 | 300–360ms | 34 | ≈ 11s（与吸气重叠） |
| 图间过渡 | 600ms | 6 | 3.6s |
| 趋势分号 | 300ms | 2 | 0.6s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 18 字，财经蓝金高亮样式；字幕区避开图表主体（置于画面底部 10% 安全带）。
2. 指位词出现时，图表对应元素同步描边高亮 1.5s。
3. 每张图左下角常驻来源小字（机构 + 年份），与口播 `[SOURCE_NOTE]` 一致。
4. 英文副字幕 ≤ 42 字符/行；单位采用 bn / % / YoY。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_07_财经深度科普人声槽混音_FinanceExplainerVoiceBed_60s.wav`
- **配套清单（图表入场提示音）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`
- **四轨分轨（116 BPM / D；读图段 `dialogue_voice_pocket`，趋势段 `tension_build`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json`
- **空间 IR（现代公寓 0.65s，wet 0.05，路演会议室近场）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav`
- **底噪（红木书房，−36 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_11_财经蓝金高亮_16x9.ass`
- **节拍网格（105 BPM 数据时钟，用于图表入场卡点）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_18_财经科普105BPM精密数据时钟_Finance105ClockGrid_60s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_10_深科超低频绽放微光_DeepTechSubBloomShimmer.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><break time="500ms"/><prosody rate="-14%">先说结论：市场规模五年翻了一倍，达到 [DATA_1]。</prosody>
<prosody rate="-14%">看最右边这根柱子，是今年的预估值。</prosody>
<prosody rate="-22%" pitch="-1st">也就是说，增长还在，但每年多出来的部分在变小。</prosody>
<prosody rate="+12%" volume="-3dB">数据来源：[SOURCE_ORG]，[PUBLISH_DATE] 发布。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 每图遵循"结论—指位—含义"三步，单图 ≤ 30s
- [ ] 数据与研报原文一致，来源与日期完整
- [ ] 人声 −15 LUFS，BGM duck 12 dB
- [ ] 无"惊人/疯狂/暴涨"等夸张措辞
