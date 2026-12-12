# VO-06 都市商战快节奏复盘 / Urban Business-War Rapid Recap

> **画幅** 9:16 · **时长** 60s · **整体语速** 285–315 CPM / 165–185 WPM · **声线** 干脆利落的中音，语气笃定，像在给老板做 1 分钟复盘汇报；不夸张、不嘶吼
> **适用**：商战短剧剧情复盘、"一家公司是怎么被反杀的"类虚构商业故事、职场爽剧高光串讲。公司名一律用"甲公司/乙集团"或虚构名，禁止真实企业与人物。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 300 CPM | `rate="+20%"` |
| 音高 | 原调，陈述句末字 −1st 落地 | `pitch="+0st"` |
| 重音 | 落在数字与动词上（"砸""抽""反咬"） | `[EMPHASIS_UP]` 每 10s ≤ 1 次 |
| 呼吸 | 段落间一次快吸气 | `[BREATH_IN]` 160ms |
| 情绪 | 冷静—加速—冷静（"手术刀"弧线） | 第三幕 `[SPEED_UP_115]` |

**标记**：`[COUNT_BEAT]` 序号词后 150ms 停顿并与鼓点对齐；`[STAB]` 一字一顿强调（字间 80ms）；`[PAUSE_xxxMS]`。

---

## 2. 语速预算 / Speed Budget

| 幕 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 结局先行 | 0–4s | 290 | 18–19 | 先给结果 |
| 第一幕 局面 | 4–18s | 295 | 66–69 | 双方实力与筹码 |
| 第二幕 出招 | 18–36s | 305 | 88–92 | 三步棋 |
| 第三幕 反杀 | 36–50s | 320 | 72–75 | 加速 |
| 复盘金句 | 50–60s | 240 | 36–40 | 降速总结 |
| **合计** | 60s | 均 290 | **280–295** | 停顿 ≈ 3.8s |

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 结局 | 一家只有三十人的小公司，七天吞掉了行业老二。 | A 30-person startup swallowed the No.2 player in seven days. | `[EMPHASIS_UP]`七天 |
| 2 | 00:04.0 | 停 | — | — | `[PAUSE_350MS]` |
| 3 | 00:04.4 | 局面 | 乙集团手握全市八成渠道，现金流充足。 | Group B held 80% of channels, cash-rich. | 数字前 120ms |
| 4 | 00:09.2 | 局面 | 甲公司只有一个专利，和一个没人看好的创始人。 | Company A had one patent and an underdog founder. | 逗号 160ms |
| 5 | 00:14.2 | 局面 | 所有人都觉得，这是一场没有悬念的收购。 | Everyone called it a sure buyout. | `[BREATH_IN]` |
| 6 | 00:18.0 | 出招 1 | 第一步，[COUNT_BEAT]甲公司主动降价，降到成本线以下。 | Step one: price cut below cost. | `[COUNT_BEAT]` |
| 7 | 00:23.6 | 出招 2 | 第二步，[COUNT_BEAT]把专利免费授权给乙集团的三家供应商。 | Step two: free patent licenses to B's three suppliers. | `[COUNT_BEAT]` |
| 8 | 00:29.6 | 出招 3 | 第三步，[COUNT_BEAT]什么都不做，等。 | Step three: do nothing. Wait. | "等"后 `[PAUSE_600MS]` |
| 9 | 00:36.0 | 反杀 | 第四天，供应商集体要求乙集团提价采购。 | Day four: suppliers demand B pay more. | `[SPEED_UP_115]` |
| 10 | 00:40.4 | 反杀 | 第五天，乙集团的利润表，被撕开一个口子。 | Day five: B's margins tear open. | `[STAB]`撕开 |
| 11 | 00:44.6 | 反杀 | 第七天，签收购协议的人，换成了甲公司。 | Day seven: the buyer's signature belongs to A. | `[EMPHASIS_UP]`甲公司 |
| 12 | 00:49.4 | 留白 | — | — | `[PAUSE_600MS]` |
| 13 | 00:50.0 | 金句 | 复盘一句话：渠道是你的，但规则，可以是我的。 | In short: you own the channels; I set the rules. | `[SLOW_DOWN_85]` |
| 14 | 00:56.0 | 尾标 | — | — | 大九和弦标识 |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 结局句 | 18–22 | 一口气、末字重 | 全片第一句必须含数字 |
| 筹码句 | 14–20 | 主谓宾 + 数据 | 逗号 ≤ 1 个 |
| 步骤句 | "第 N 步" + 12–20 字 | 序号定拍 | 序号永远落在鼓的强拍 |
| 时间推进句 | "第 N 天" + 10–14 字 | 递进加速 | 每句比上句快 3% |
| 金句 | 前半 5 字 + 冒号 + 后半 14 字 | 降速对比 | 冒号 250ms |

"三步棋 + 三个时间点"是本模板的骨架：两组三连结构形成 **3×3 节奏网**，便于剪辑按拍切镜。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 120–160ms | 10 | ≈ 1.4s |
| 句号 | 260–320ms | 9 | ≈ 2.6s |
| 序号拍 | 150ms | 3 | 0.45s |
| 留白 | 600ms | 2 | 1.2s |

112 BPM 下一拍 = 536ms，序号停顿（150ms）+ 序号字发音（≈ 380ms）恰好占满一拍，句子从下一拍起读。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 13 字，黄白粗体描边，数字与时间词（七天、第四天）用黄色高亮。
2. "第一步/第二步/第三步"做成独立弹字卡，0.5s 后接正文字幕。
3. 反杀段每句一屏，字幕切换节奏与 `[SPEED_UP_115]` 一致（≤ 1.6s/屏）。
4. 英文副字幕 ≤ 40 字符/行；公司名统一 "Company A / Group B"。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_07_财经深度科普人声槽混音_FinanceExplainerVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`
- **四轨分轨（112 BPM / Gm；第三幕切 `tension_build`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json`
- **空间 IR（现代公寓 0.65s，wet 0.10，模拟会议室近场）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav`
- **底噪（高管会议室，−30 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_01_抖音高能爆款黄白粗体描边_9x16.ass`
- **节拍网格（112 BPM 与分轨同速）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_04_都市悬疑112BPM短剧反转阶梯_UrbanSuspense112Stair_30s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_35_商业演讲明亮大九和弦_BusinessKeynoteBrightMajor9thResolve.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+20%">一家只有三十人的小公司，<emphasis>七天</emphasis>吞掉了行业老二。</prosody>
<break time="350ms"/><prosody rate="+20%">第一步，<break time="150ms"/>甲公司主动降价，降到成本线以下。</prosody>
<break time="600ms"/><prosody rate="-5%">复盘一句话：<break time="250ms"/>渠道是你的，但规则，可以是我的。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 序号词起点与 beatgrid 强拍偏差 ≤ 40ms
- [ ] 第三幕三句时长递减（加速感可测）
- [ ] 人声 −14 LUFS，BGM duck 8 dB
- [ ] 无真实企业、真实人物、真实财报数据
