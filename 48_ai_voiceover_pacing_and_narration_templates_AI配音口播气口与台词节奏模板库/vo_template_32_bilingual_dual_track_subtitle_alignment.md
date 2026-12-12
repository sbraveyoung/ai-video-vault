# VO-32 中英双语双轨字幕口播对齐规范 / Chinese–English Dual-Track Subtitle & Voiceover Alignment Spec

> **画幅** 16:9 · **时长** 180s · **整体语速** 中文轨 230–255 CPM / 英文轨 140–155 WPM · **声线** 两条独立配音轨：中文轨（主）与英文轨（副，可切换），均为中性清晰的讲解声线；**不得克隆任何真实人物声音**
> **适用**：面向海内外双语观众的科普、文旅、企业介绍中视频；同一画面需输出"中文配音 + 中英字幕"与"英文配音 + 中英字幕"两个版本。本模板解决**中英语速差、时长对齐、字幕分行、停顿映射**四个工程问题。

---

## 1. 双轨韵律 DNA / Dual-Track Prosody DNA

| 维度 | 中文轨 | 英文轨 |
| :--- | :--- | :--- |
| 基础语速 | 242 CPM | 148 WPM |
| 信息密度换算 | 1 个汉字 ≈ 0.62 个英文单词（经验值，需按文本实测） | — |
| SSML 速率 | `rate="+0%"`（基准 242 CPM） | `rate="+0%"`（基准 148 WPM） |
| 音高 | −0.5 半音 | 原调 |
| 句尾 | 陈述句降调 | 陈述句降调，列举末项降调 |
| 停顿单位 | 逗号 180ms / 句号 340ms | comma 160ms / period 320ms |

**标记**：`[ALIGN_ANCHOR]` 中英两轨必须同帧对齐的锚点（章节起点、画面切点、数字揭示）；`[FLEX_ZONE]` 允许 ±600ms 弹性的叙述段；`[EN_COMPRESS]` 英文译稿超时时的压缩提示（删修饰语而非提速）；`[TERM_LOCK]` 术语中英对照锁定；`[PAUSE_xxxMS]`。

---

## 2. 时长对齐预算 / Duration-Alignment Budget

| 段 | 时间窗 | 中文字数 | 英文词数 | 锚点数 | 功能 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| 开场 | 0–20s | 72–76 | 44–47 | 2 | 主题 + 问题 |
| 段一 | 20–70s | 190–196 | 116–121 | 3 | 背景 |
| 段二 | 70–120s | 190–196 | 116–121 | 3 | 核心解释 |
| 段三 | 120–160s | 150–155 | 92–96 | 2 | 案例 |
| 收尾 | 160–180s | 70–74 | 43–46 | 1 | 总结 |
| **合计** | 180s | **672–697** | **411–431** | **11** | 停顿 ≈ 14s / 轨 |

> 对齐铁律：**锚点处偏差 ≤ 80ms，弹性区偏差 ≤ 600ms**。英文译稿若超出时长，优先 `[EN_COMPRESS]` 删减，其次把停顿缩短到下限，**禁止把英文 TTS 提速超过 +8%**。

---

## 3. 双轨节拍结构 / Dual-Track Beat Map

| # | 时间码 | 类型 | 中文轨（原创占位） | English track | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 锚点 | 一座城市的味道，往往藏在清晨的街角。 | A city's flavor often hides on its morning street corners. | `[ALIGN_ANCHOR]` |
| 2 | 00:05.0 | 弹性 | 今天，我们沿着一条老街，从早餐摊走到夜市。 | Today we walk one old street, from breakfast stalls to the night market. | `[FLEX_ZONE]` |
| 3 | 00:20.0 | 锚点 | 第一站：清晨六点的豆浆铺。 | First stop: a soy-milk shop at 6 a.m. | `[ALIGN_ANCHOR]` 画面切点 |
| 4 | 00:24.0 | 弹性 | 石磨转了几十年，豆子要提前泡足八个小时。 | The stone mill has turned for decades; beans soak a full eight hours. | `[FLEX_ZONE]` |
| 5 | 00:31.0 | 术语 | 这种做法叫 [TERM_LOCK]"现磨"。 | It's called [TERM_LOCK] "fresh-ground". | `[TERM_LOCK]` |
| 6 | 00:45.0 | 弹性 | 老板说，机器磨得快，但石磨磨出来的，更香。 | The owner says machines are faster, but stone-ground tastes richer. | `[EN_COMPRESS]` 备选：Machines are faster; stone tastes better. |
| 7 | 01:10.0 | 锚点 | 第二站：午后的手工面馆。 | Second stop: an afternoon noodle house. | `[ALIGN_ANCHOR]` |
| 8 | 01:30.0 | 数字 | 一碗面，要拉 [DATA_1] 次。 | Each bowl takes [DATA_1] pulls. | `[ALIGN_ANCHOR]` 数字揭示 |
| 9 | 02:00.0 | 锚点 | 第三站：夜市。 | Third stop: the night market. | `[ALIGN_ANCHOR]` |
| 10 | 02:40.0 | 锚点 | 一条街，三个时段，三种味道。 | One street, three times of day, three flavors. | `[ALIGN_ANCHOR]` 收尾 |
| 11 | 02:48.0 | 弹性 | 下次路过一座城市，不妨早起一次。 | Next time you visit a city, try waking up early. | `[FLEX_ZONE]` |

---

## 4. 句长映射表 / Sentence-Length Mapping

| 中文句长 | 对应英文词数 | 中文时长 | 英文时长 | 处理 |
| :--- | :--- | ---: | ---: | :--- |
| 8 字 | 5–6 词 | 2.0s | 2.2s | 直接对齐 |
| 14 字 | 9–10 词 | 3.5s | 3.9s | 英文停顿 −80ms |
| 20 字 | 12–14 词 | 5.0s | 5.4s | 弹性区吸收 |
| 28 字 | 17–19 词 | 6.9s | 7.6s | `[EN_COMPRESS]` 删 2–3 词 |
| > 30 字 | — | — | — | 中文先拆句，再翻译 |

翻译适配原则：**意译优先、句序可调、数字与专名不可动**；中文四字格（"石磨现磨"）英文用一个短语即可，不逐字翻。

---

## 5. 停顿映射 / Pause Mapping

| 中文标点 | 中文停顿 | 英文对应 | 英文停顿 |
| :--- | ---: | :--- | ---: |
| ， | 180ms | , | 160ms |
| 、 | 120ms | , / and | 120ms |
| 。 | 340ms | . | 320ms |
| ： | 220ms | : | 200ms |
| —— | 300ms | — | 280ms |
| 段落 | 700ms | paragraph | 700ms（锚点处必须一致） |

---

## 6. 双语字幕切分规则 / Bilingual Subtitle Rules

1. 双行布局：中文在上（≤ 18 字），英文在下（≤ 42 字符），英文字号为中文 75%；使用中英双语双行科普样式。
2. **字幕时间轴以当前配音轨为准**：中文配音版按中文断句出入，英文配音版按英文断句出入，另一语言随之对齐。
3. 中英字幕必须同进同出，单条最短 1.0s、最长 6.0s；英文过长时拆为两条，中文同步拆分。
4. 术语首次出现时英文行保留原词 + 引号，`[TERM_LOCK]` 对照表全片统一。
5. 数字统一阿拉伯数字，单位中英各自本地化（"八个小时" / "8 hours"）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（两版共用）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_09_治愈自然纪录人声槽混音_HealingNatureDocVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`
- **四轨分轨（110 BPM / A；锚点处切换 section state，保证两版音乐结构一致）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_12_lighthearted_pizzicato_explainer.json`
- **空间 IR（两轨同一空间，木质录音间 0.50s，wet 0.06）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **底噪（晨间咖啡烘焙坊，−36 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_27_coffee_roastery_morning_30s.wav`
- **双语字幕样式（主）**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass`
- **双语字幕样式（电影感备选）**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass`
- **节拍网格（90s 三幕，循环两遍作为锚点参考）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_36_微信中视频九十秒三幕深度科普_WeChatMidVideo3ActExplainer_90s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_02_量子晶体三音清鸣_QuantumCrystallineTriNotePing.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<!-- 中文轨 -->
<speak><prosody pitch="-0.5st">第一站：<break time="220ms"/>清晨六点的豆浆铺。</prosody></speak>
<!-- English track -->
<speak xml:lang="en-US">First stop:<break time="200ms"/> a soy-milk shop at 6 a.m.</speak>
```

## 9. 验收清单 / QA

- [ ] 11 个锚点两轨偏差 ≤ 80ms（强制对齐工具测量）
- [ ] 英文 TTS 提速 ≤ +8%；超时内容已 `[EN_COMPRESS]`
- [ ] 两版人声均 −15 LUFS，响度差 ≤ 0.5 LU
- [ ] 术语对照表全片统一；字幕中英同进同出
