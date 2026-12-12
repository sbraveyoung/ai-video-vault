# VO-22 供应链与地缘商业分析框架 / Supply-Chain & Geo-Business Analysis Narration

> **画幅** 16:9 · **时长** 240s · **整体语速** 245–275 CPM / 145–160 WPM · **声线** 冷静、精确、信息密度高的分析师中音；像在战略会议上用地图讲推演，语气客观、不站队
> **适用**：产业链迁移、原材料价格、物流通道、贸易规则变化等商业分析中视频。国家/地区以"A 地区""B 港口"等占位，**涉及真实地缘议题时须保持客观中立、引用权威公开数据、避免立场化表述**；不构成投资建议。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 260 CPM | `rate="+4%"` |
| 音高 | −1 半音，平稳 | `pitch="-1st"` |
| 地图语气 | 讲路线时用"从……经过……到达……"空间顺序 | `[MAP_TRACE]` |
| 链式推演 | "如果—那么—进而"三级推演，每级降速 3% | `[CHAIN_STEP]` |
| 立场 | 中立：观点前必加主语（"有分析认为"） | 禁止第一人称判断 |

**标记**：`[MAP_TRACE]` 路线描述，地名后 250ms 让地图动画跟上；`[CHAIN_STEP]` 推演层级停顿 300ms；`[NODE_PIN]` 关键节点名词重读并停顿 400ms；`[PAUSE_xxxMS]`。

---

## 2. 章节语速预算 / Chapter Speed Budget

| 章 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 0 引子 | 0–20s | 265 | 86–89 | 一个日常商品的价格变化 |
| 1 链条 | 20–75s | 255 | 230–235 | 从原料到货架的五个环节 |
| 2 节点 | 75–130s | 260 | 235–240 | 一个瓶颈节点 |
| 3 推演 | 130–190s | 250 | 245–250 | 三级连锁反应 |
| 4 应对 | 190–225s | 265 | 152–156 | 企业的三种策略 |
| 5 结论 | 225–240s | 230 | 56–58 | 一个可观察指标 |
| **合计** | 240s | 均 255 | **1004–1028** | 停顿 ≈ 16s |

---

## 3. 章节节拍结构 / Chapter Beat Map

| # | 时间码 | 章.拍 | 原创占位台词骨架 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 0 | 一杯咖啡涨了两块钱，原因可能在一万公里外的一条运河上。 | A coffee costs ¥2 more — the cause may be a canal 10,000 km away. | `[EMPHASIS_UP]`一万公里 |
| 2 | 00:10 | 0 | 今天我们顺着这杯咖啡，把整条链子摸一遍。 | Let's trace the whole chain behind that cup. | 预告 |
| 3 | 00:20 | 1 | 第一环，[MAP_TRACE]A 地区的种植园。 | Link one: plantations in Region A. | `[MAP_TRACE]` |
| 4 | 00:30 | 1 | 第二环，从 B 港口装船，[MAP_TRACE]经过 C 海峡。 | Link two: shipped from Port B via Strait C. | `[MAP_TRACE]` ×2 |
| 5 | 00:45 | 1 | 第三到第五环：烘焙厂、分销商、门店。 | Links three to five: roaster, distributor, store. | 顿号 150ms |
| 6 | 01:15 | 2 | 而整条链上最脆弱的，是这里——[NODE_PIN]C 海峡。 | The weakest point: Strait C. | `[NODE_PIN]` |
| 7 | 01:30 | 2 | 全球约 [DATA_1] 的同类货物，都要从这条窄窄的水道通过。 | About [DATA_1] of such cargo passes this narrow lane. | `[DATA_READ]` |
| 8 | 02:10 | 3 | 如果这里通行受阻，[CHAIN_STEP]那么船只绕行，航程增加 [DATA_2] 天； | If blocked, ships detour, adding [DATA_2] days; | `[CHAIN_STEP]` |
| 9 | 02:25 | 3 | [CHAIN_STEP]进而运费上涨，保险费上涨； | then freight and insurance rise; | `[CHAIN_STEP]` |
| 10 | 02:38 | 3 | [CHAIN_STEP]最终，这些成本被摊进了你手里的那杯咖啡。 | finally, it's in your cup. | `[CHAIN_STEP]` + 降速 |
| 11 | 03:10 | 4 | 企业通常有三种做法：多备库存、换条路线、换个产地。 | Firms respond three ways: stockpile, reroute, resource. | 三连等长 |
| 12 | 03:30 | 4 | 每一种，都意味着新的成本和新的风险。 | Each carries new costs and risks. | `[PAUSE_600MS]` |
| 13 | 03:45 | 5 | 如果你想提前感知变化，可以关注一个指标：[INDICATOR]。 | One indicator to watch: [INDICATOR]. | `[SLOW_DOWN_85]` |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 结构 | 规则 |
| :--- | :--- | :--- | :--- |
| 引子句 | 24–28 | 近（日常）→ 远（全球） | 尺度反差 |
| 环节句 | "第 N 环，" + 8–16 | 地理顺序 | 与地图动画同步 |
| 节点句 | 14–20 + 破折号 | 悬停揭示 | 破折号 300ms |
| 推演句 | 三级分号连接 | 如果—进而—最终 | 每级降速 3% |
| 策略句 | 4 字 × 3 | 等长三连 | 项间 200ms |
| 指标句 | 18–22 | 可执行建议 | 只给一个指标 |

中立表达模板："有观点认为……也有分析指出……目前公开数据显示……"——每个判断都要有主语。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号/顿号 | 140–180ms | 52 | ≈ 8.3s |
| 句号/分号 | 280–340ms | 38 | ≈ 11.4s（与吸气重叠） |
| 地图跟随 | 250ms | 6 | 1.5s |
| 推演层级 | 300ms | 3 | 0.9s |
| 节点悬停 | 400ms | 2 | 0.8s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 18 字，商业财经数据高亮标尺样式；地名与节点名用统一强调色。
2. 地图路线动画与 `[MAP_TRACE]` 地名同帧点亮。
3. 推演三级以阶梯箭头图示，口播每进一级点亮一级。
4. 英文副字幕 ≤ 42 字符/行；地区名保持占位（Region A / Port B）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_12_悬疑探案推理人声槽混音_MysteryInvestigationVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`
- **四轨分轨（112 BPM / Gm；推演段 `tension_build`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json`
- **空间 IR（木质书房 0.95s，wet 0.06）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav`
- **底噪（高管会议室，−34 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_31_商业财经数据高亮标尺_16x9.ass`
- **节拍网格（90s 三幕深度科普，循环）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_36_微信中视频九十秒三幕深度科普_WeChatMidVideo3ActExplainer_90s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_36_数据看板疾速钟音汇总_DataDashboardRapidChimeSummaryCue.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+4%" pitch="-1st">而整条链上最脆弱的，是这里——<break time="300ms"/>
<emphasis>C 海峡</emphasis>。</prosody><break time="400ms"/>
如果这里通行受阻，<break time="300ms"/><prosody rate="+1%">那么船只绕行；</prosody>
<break time="300ms"/><prosody rate="-2%">进而运费上涨；</prosody><break time="300ms"/>
<prosody rate="-5%">最终，这些成本被摊进了你手里的那杯咖啡。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 所有判断带主语，无立场化措辞
- [ ] 数据来源可查、时间口径明确
- [ ] 人声 −15 LUFS，BGM duck 11 dB
- [ ] 地图动画与地名口播偏差 ≤ 100ms
