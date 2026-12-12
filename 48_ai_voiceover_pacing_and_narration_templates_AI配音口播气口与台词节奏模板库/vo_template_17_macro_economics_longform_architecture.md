# VO-17 宏观经济深度长文口播架构 / Macro-Economics Long-Form Narration Architecture

> **画幅** 16:9 · **时长** 240s（4 分钟）· **整体语速** 235–265 CPM / 140–155 WPM · **声线** 沉稳、理性、有讲课感的中音；像一位耐心的经济学讲师在白板前推演，而非新闻快讯
> **适用**：利率、通胀、汇率、就业等宏观议题的中视频深度解读。数据以 `[DATA_x]` 占位，**发布前须以官方统计口径核实**；内容为科普解读，不构成投资建议。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 250 CPM（长时长需"耐听"） | `rate="+0%"` |
| 音高 | −0.5 半音，章节首句 +0.5st 提神 | 章节首句单独设定 |
| 推理语气 | 因果链"因为—所以—但是"中，转折词重读 | `[LOGIC_PIVOT]` |
| 疲劳管理 | 每 45–60s 一次语速/音高微变化 | 章节交替 ±5% |
| 气息 | 正常吸气，章节间深吸气 | `[BREATH_DEEP]` 400ms |

**标记**：`[LOGIC_PIVOT]` 转折词（但是/然而/换句话说）前 250ms 停顿 + 重读；`[CHAPTER_BREAK]` 章节间 1200ms，配章节木琴音；`[ANALOGY_WARM]` 类比段语速 −8%、音色更口语；`[DATA_READ]` 数据段降速 10%；`[PAUSE_xxxMS]`。

---

## 2. 章节语速预算 / Chapter Speed Budget

| 章 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 0 冷开 | 0–20s | 260 | 82–86 | 一个反直觉现象 |
| 1 现象 | 20–65s | 250 | 180–186 | 数据呈现 |
| 2 机制 | 65–125s | 240 | 230–238 | 传导链条 + 类比 |
| 3 分歧 | 125–180s | 255 | 225–232 | 两派观点对比 |
| 4 影响 | 180–220s | 250 | 160–165 | 对普通人的意义 |
| 5 收束 | 220–240s | 225 | 70–74 | 三点总结 |
| **合计** | 240s | 均 247 | **947–981** | 停顿 ≈ 18s（7.5%） |

> 长文口播铁律：**每 60 秒必须出现一次"画面锚点"**（图表、类比画面或章节卡），口播在此处配合降速。

---

## 3. 章节节拍结构 / Chapter Beat Map

| # | 时间码 | 章节.拍 | 原创占位台词骨架 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 0.钩 | 工资涨了，可为什么大家觉得钱更不经花了？ | Wages rose, so why does money feel thinner? | 问句 |
| 2 | 00:06 | 0.承 | 今天我们用四个问题，把这件事拆开讲清楚。 | Four questions to unpack it. | 预告结构 |
| 3 | 00:20 | 1.数据 | 先看一组数字：过去一年，名义工资增长 [DATA_1]，物价上涨 [DATA_2]。 | Nominal wages +[DATA_1], prices +[DATA_2]. | `[DATA_READ]` |
| 4 | 00:34 | 1.定义 | 两者相减，就是我们真正关心的"实际购买力"。 | The difference: real purchasing power. | 引号词重读 |
| 5 | 00:48 | 1.锚点 | — 画面：双折线图 — | — chart — | `[PAUSE_600MS]` |
| 6 | 01:05 | 2.链条 | 物价为什么涨？我们沿着一条链子往回找。 | Why do prices rise? Follow the chain back. | `[CHAPTER_BREAK]` 之后 |
| 7 | 01:20 | 2.类比 | 打个比方：经济像一个水池，货币是进水管…… | Think of the economy as a pool... | `[ANALOGY_WARM]` |
| 8 | 01:48 | 2.转折 | 但是，进水多了，水位不一定马上涨。 | But more inflow doesn't mean instant rise. | `[LOGIC_PIVOT]` |
| 9 | 02:05 | 3.甲方 | 一种观点认为，[VIEW_A]。 | One view holds [VIEW_A]. | 平叙 |
| 10 | 02:30 | 3.乙方 | 另一种观点则提醒，[VIEW_B]。 | Another warns [VIEW_B]. | `[LOGIC_PIVOT]`"则" |
| 11 | 02:52 | 3.平衡 | 两边都有道理，关键在于 [KEY_VAR] 这个变量。 | Both have merit; the key is [KEY_VAR]. | `[PAUSE_600MS]` |
| 12 | 03:00 | 4.个人 | 那对你我来说，意味着什么？ | What does it mean for us? | 第二人称切换 |
| 13 | 03:40 | 5.总结 | 最后用三句话总结：第一……第二……第三…… | Three takeaways. | 序号 150ms |
| 14 | 03:56 | 5.尾 | 经济不是天气预报，但看懂它，能少淋点雨。 | Economics isn't a forecast — but it helps you stay dry. | `[SLOW_DOWN_85]` |

---

## 4. 句长节奏表 / Sentence Rhythm

| 段落类型 | 平均句长 | 长短配比 | 规则 |
| :--- | :--- | :--- | :--- |
| 冷开 | 16 字 | 2 短 : 1 长 | 问句起 |
| 数据段 | 20–28 字 | 1 长句 + 1 解释短句 | 一句最多 2 个数字 |
| 机制段 | 18–24 字 | 长—长—短 | 每 3 句插一个短句总结 |
| 类比段 | 12–16 字 | 短句串 | 口语化，可用"你看" |
| 对比段 | 22–26 字 | 平行结构 | 甲乙两段字数差 ≤ 10% |
| 总结段 | 10–14 字 | 三连 | 序号起头 |

长文防疲劳规则：**连续 4 个长句（≥ 22 字）必须插入一个 ≤ 8 字的短句**（如"问题就在这。""这很关键。"）。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 160–200ms | 55 | ≈ 9.9s |
| 句号 | 320–380ms | 40 | ≈ 14s（与吸气重叠计 50%） |
| 逻辑转折 | 250ms | 8 | 2.0s |
| 章节间隔 | 1200ms | 5 | 6.0s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 16:9 单行 ≤ 18 字，最多两行；财经蓝金高亮样式，数据词蓝金色。
2. 每章开始显示章节卡（"01 现象"），持续 2s，不与口播字幕重叠。
3. 专业术语首次出现时，屏幕右上角出 3s 名词解释卡。
4. 英文副字幕 ≤ 42 字符/行，术语使用标准英文（CPI, real wage）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（60s 循环，章节间交叉淡化 2s）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_07_财经深度科普人声槽混音_FinanceExplainerVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`
- **四轨分轨（112 BPM / Gm；口播段 `dialogue_voice_pocket`，章节卡 `intro_hook`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json`
- **空间 IR（木质书房 0.95s，wet 0.08）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav`
- **底噪（红木书房，−34 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_11_财经蓝金高亮_16x9.ass`
- **节拍网格（105 BPM 数据时钟）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_18_财经科普105BPM精密数据时钟_Finance105ClockGrid_60s_16x9.json`
- **章节分隔音**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_37_播报章节木琴三音分隔_BroadcastChapterDividerWoodenMarimbaTriad.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody pitch="+0.5st">工资涨了，可为什么大家觉得钱更不经花了？</prosody>
<break time="1200ms"/><prosody rate="-10%">先看一组数字：过去一年，名义工资增长 [DATA_1]，物价上涨 [DATA_2]。</prosody>
<break time="250ms"/><emphasis>但是</emphasis>，进水多了，水位不一定马上涨。</speak>
```

## 9. 验收清单 / QA

- [ ] 每 60s 至少一个画面锚点 + 对应降速
- [ ] 连续长句 ≤ 4 句；两派观点篇幅均衡
- [ ] 人声 −15 LUFS（长视频略轻防疲劳），BGM duck 12 dB
- [ ] 数据均标注来源与时间口径
