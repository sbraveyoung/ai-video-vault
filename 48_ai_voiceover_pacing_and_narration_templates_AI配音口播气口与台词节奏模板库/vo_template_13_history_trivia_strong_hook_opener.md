# VO-13 历史冷知识强钩子开场 / History Trivia Strong-Hook Opener

> **画幅** 9:16 · **时长** 45s · **整体语速** 260–290 CPM / 150–170 WPM · **声线** 有故事感的中音讲述者，开场带"你肯定不知道"的狡黠，中段沉稳，结尾带余味
> **适用**：历史冷知识、古代生活细节、文物背后的小故事等竖屏科普。**史实必须核对权威资料后再替换**；本模板示例为"古人如何计时"类常识性框架，避免争议史观与真实人物戏说。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 275 CPM | `rate="+10%"` |
| 音高 | 钩子段 +1st；叙述段 −0.5st | 分段设置 |
| 重音 | 数字、朝代时间词、反常识词 | `[EMPHASIS_UP]` ≤ 4 次 |
| 情绪 | 狡黠 → 好奇 → 恍然 → 回味 | 结尾 `[SLOW_DOWN_85]` |
| 气息 | 中段可闻吸气，钩子段无 | −28 dB |

**标记**：`[HOOK_FLIP]` 钩子句反转点前 250ms 停顿；`[ERA_STAMP]` 时代词前后各 150ms；`[REVEAL_RISE]` 揭秘句音高逐字上升 0.1st；`[PAUSE_xxxMS]`。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 强钩子 | 0–4s | 285 | 18–19 | 反常识陈述 |
| 设问 | 4–9s | 270 | 22–23 | 让观众猜 |
| 史料 | 9–24s | 275 | 68–70 | 两个具体细节 |
| 揭秘 | 24–36s | 285 | 56–57 | 核心答案 |
| 回味 | 36–45s | 230 | 33–35 | 古今对照 |
| **合计** | 45s | 均 270 | **197–204** | 停顿 ≈ 3.6s |

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 钩子 | 古人没有钟表，[HOOK_FLIP]却能把一天分成一百份。 | No clocks — yet they split the day into a hundred parts. | `[HOOK_FLIP]` `[EMPHASIS_UP]`一百份 |
| 2 | 00:04.0 | 设问 | 他们靠什么？太阳？还是公鸡？ | How? The sun? The rooster? | 两个问号各上扬 |
| 3 | 00:07.2 | 停 | — | — | `[PAUSE_600MS]` |
| 4 | 00:08.0 | 史料 1 | 答案藏在一只会漏水的铜壶里。 | The answer hides in a leaking bronze pot. | `[BREATH_IN]` |
| 5 | 00:11.6 | 史料 1 | 壶里立着一根刻满刻度的箭，水一滴一滴往下漏。 | A marked rod stands inside as water drips out. | 逗号 160ms |
| 6 | 00:17.0 | 史料 2 | 水位每降一格，就是一"刻"。 | Each notch the water drops is one "ke". | `[ERA_STAMP]`刻 |
| 7 | 00:20.4 | 史料 2 | 一昼夜，刚好一百刻。 | One day and night: exactly one hundred ke. | `[EMPHASIS_UP]`一百刻 |
| 8 | 00:23.4 | 停 | — | — | `[PAUSE_350MS]` |
| 9 | 00:24.0 | 揭秘 | 所以我们今天说的"一刻钟"，[REVEAL_RISE]其实就来自这只铜壶。 | So today's "quarter hour" comes from that pot. | `[REVEAL_RISE]` |
| 10 | 00:29.6 | 揭秘 | 后来为了和十二时辰对齐，一百刻改成了九十六刻。 | Later it became 96 ke to match twelve double-hours. | 数字前 150ms |
| 11 | 00:35.2 | 留白 | — | — | `[PAUSE_600MS]` |
| 12 | 00:36.0 | 回味 | 九十六刻，正好是二十四小时的四倍。 | Ninety-six: exactly four per hour. | `[SLOW_DOWN_85]` |
| 13 | 00:40.4 | 回味 | 你每说一次一刻钟，都在用古人的水滴计时。 | Every "quarter hour" you say counts ancient drops. | 句后晨钟标识 |

> 事实核查提示：百刻制与九十六刻制的演变需以权威史料为准，不同朝代存在百刻、九十六刻、一百零八刻等多种制度，正式发布前请修订措辞。

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 钩子 | 6 + 11 | 前铺后翻 | 反转词在后半句开头 |
| 设问 | 6 + 3 + 4 | 碎问句 | 最多三个问号 |
| 史料句 | 14–22 | 画面感描写 | 名词具体（铜壶、箭、刻度） |
| 数字句 | 8–10 | 短促定锤 | 数字放句尾 |
| 揭秘句 | 18–24 | 古今连接 | 以"所以"起头 |
| 回味句 | 14–20 | 第二人称 | 以"你"收尾回到观众 |

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 140–170ms | 9 | ≈ 1.4s |
| 句号/问号 | 280–330ms | 10 | ≈ 3.0s |
| 钩子翻转 | 250ms | 1 | 0.25s |
| 设问/留白 | 600ms | 2 | 1.2s |

设问后的 600ms 是"让观众在脑中作答"的时间，不可压缩；画面可在此处放铜壶剪影特写。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 12 字，烫金衬线柔光样式；"刻""一刻钟"首次出现加注释小字。
2. 数字采用中文书写（一百刻、九十六刻），并在角标显示阿拉伯数字换算。
3. 设问句每个问号单独一屏，留白期间字幕保留"？"图标。
4. 英文副字幕对专有名词保留拼音（ke, shichen）+ 括号解释。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_16_史诗大片预告人声槽混音_EpicTrailerVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_16_史诗大片预告成套配乐包_EpicTrailerKit.json`
- **四轨分轨（128 BPM / Em 五声；史料段用 `dialogue_voice_pocket`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_07_wuxia_epic_battle.json`
- **空间 IR（博物馆大理石穹顶 3.10s，wet 0.07，预延迟 30ms）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav`
- **底噪（博物馆穹顶，−32 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass`
- **节拍网格（6/8）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_22_六八拍武侠剑锋连斩_Compound68WuxiaClash_30s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_23_青铜古寺晨钟泛音绽放_BronzeTempleBellHarmonicBloom.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+10%" pitch="+1st">古人没有钟表，<break time="250ms"/>却能把一天分成<emphasis>一百份</emphasis>。</prosody>
<prosody pitch="+1.5st">他们靠什么？太阳？还是公鸡？</prosody><break time="600ms"/>
<prosody rate="-5%" pitch="-0.5st">九十六刻，正好是二十四小时的四倍。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 史实经两份以上权威来源核对
- [ ] 钩子在 4s 内完成反转
- [ ] 大空间 IR 不糊字：wet ≤ 0.08，辅音清晰
- [ ] 人声 −14.5 LUFS，BGM duck 9 dB
