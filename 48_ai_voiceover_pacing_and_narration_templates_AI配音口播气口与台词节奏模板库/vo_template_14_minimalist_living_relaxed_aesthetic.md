# VO-14 极简生活美学松弛感旁白 / Minimalist Living Relaxed Aesthetic Narration

> **画幅** 9:16 · **时长** 50s · **整体语速** 170–195 CPM / 100–115 WPM · **声线** 松弛、平和、略带慵懒的中音，像周日早晨边整理房间边自言自语；不说教、不贩卖焦虑
> **适用**：极简生活、断舍离、居家整理、慢生活美学竖屏旁白。文案为原创占位，**不得推荐具体品牌商品**。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 182 CPM | `rate="-26%"` |
| 音高 | 原调，句尾自然下滑，不刻意 | `pitch="+0st"`，`range="low"` |
| 力度 | 比标准口播轻 4 dB，几乎是"说给自己听" | 压缩比 2:1（保留动态） |
| 情绪 | 松弛、笃定、不急 | 禁用 `[EMPHASIS_UP]` |
| 气息 | 吸气 + 偶尔轻叹 | `[SIGH_SOFT]` 全片 ≤ 2 次 |

**标记**：`[LOOSE_TAIL]` 句尾最后一字时长 ×1.3 并降 0.5st；`[SIGH_SOFT]` 300ms 轻呼气（非叹息抱怨）；`[OBJECT_PAUSE]` 物件名词后 500ms，画面停在物件上；`[PAUSE_xxxMS]`。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 起床 | 0–7s | 175 | 19–20 | 一个晨间画面 |
| 减法 | 7–22s | 190 | 45–47 | 丢掉了什么 |
| 留下 | 22–36s | 185 | 41–43 | 留下了什么 |
| 感受 | 36–45s | 175 | 25–26 | 身心变化 |
| 收尾 | 45–50s | 160 | 12–13 | 一句松弛态度 |
| **合计** | 50s | 均 178 | **142–149** | 停顿 ≈ 7.0s（14%） |

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 起床 | 周日，没有闹钟。 | Sunday. No alarm. | `[LOOSE_TAIL]` |
| 2 | 00:02.2 | 停 | — | — | `[PAUSE_600MS]` |
| 3 | 00:02.8 | 起床 | 阳光照到地板上，房间里很安静。 | Sunlight on the floor. The room is quiet. | 逗号 300ms |
| 4 | 00:07.0 | 减法 | 去年，我扔掉了一半的衣服。 | Last year I gave away half my clothes. | `[BREATH_IN]` |
| 5 | 00:10.8 | 减法 | 那些买来只穿过一次的，那些"总有一天会用到"的。 | The once-worn ones. The "someday" ones. | 两个"那些"等速 |
| 6 | 00:16.6 | 减法 | 还有，抽屉里十几根不知道是什么的数据线。 | And a dozen mystery cables in a drawer. | `[SIGH_SOFT]` 句前 |
| 7 | 00:22.0 | 留下 | 现在，桌上只有一盏灯，[OBJECT_PAUSE] | Now the desk holds one lamp, | `[OBJECT_PAUSE]` |
| 8 | 00:25.4 | 留下 | 一个杯子，[OBJECT_PAUSE]和一本还没读完的书。 | one cup, and an unfinished book. | `[OBJECT_PAUSE]` |
| 9 | 00:30.4 | 留下 | 每样东西，都有自己的位置。 | Everything has its place. | `[LOOSE_TAIL]` |
| 10 | 00:33.4 | 留白 | — | — | `[PAUSE_900MS]` |
| 11 | 00:36.0 | 感受 | 奇怪的是，东西少了，时间好像多了。 | Strangely, fewer things — more time. | 逗号 350ms |
| 12 | 00:40.6 | 感受 | 找东西的时间，都还给了自己。 | The searching time came back to me. | `[SIGH_SOFT]` 句后 |
| 13 | 00:45.0 | 收尾 | 生活不用满，刚好就行。 | Life needn't be full. Just enough. | `[SLOW_DOWN_85]` `[LOOSE_TAIL]` |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 碎景句 | 3–7 | 极短 | 开场两个短句建立"慢" |
| 列举句 | 8 + 10 | "那些……那些……" | 排比不超过 2 项 |
| 物件句 | 4–6 一组 | 名词 + 停顿 | 每个物件给画面 500ms |
| 反差句 | 5 + 6 | "A 少了，B 多了" | 逗号 350ms |
| 态度句 | 5 + 4 | 短、轻 | 不用"一定要""必须" |

松弛感的关键是 **"不完整句"**：允许"现在，桌上只有一盏灯，一个杯子……"跨两条字幕自然流动，不强行收句号。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 280–350ms | 12 | ≈ 3.8s |
| 句号 | 500–600ms | 9 | ≈ 5.0s |
| 物件停顿 | 500ms | 2 | 1.0s |
| 留白 | 900ms | 1 | 0.9s |

停顿期间保留温室晨光底噪与极轻的环境细节（翻页、杯子放下），让"安静"可被听见。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 9 字，治愈柔光弹入样式，弹入幅度减半（松弛感不宜跳跃）。
2. 字幕位置固定在画面下 1/4，留出上方大面积留白构图。
3. 物件名词可单独作为一条极短字幕（"一盏灯""一个杯子"）。
4. 英文副字幕全小写，≤ 30 字符/行。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_09_治愈自然纪录人声槽混音_HealingNatureDocVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`
- **四轨分轨（90 BPM / G，drums 静音，bass −6 dB）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_06_cozy_acoustic_healing.json`
- **空间 IR（石室温泉 3.40s，wet 仅 0.04，提供"空旷"而不糊字）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_14_stone_spa_cavern_3.40s.wav`
- **底噪（晨间植物温室，−32 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_23_botanical_glasshouse_morning_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_23_治愈系柔光弹入_9x16.ass`
- **节拍网格（96 BPM 慢生活）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_10_治愈慢生活96BPM昼夜柔光旅拍_Healing96SlowLife_60s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_45_极简水疗水滴与颂钵清音_MinimalistSpaWaterDropSingingBowlChime.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-26%" range="low" volume="-4dB">周日，<break time="300ms"/>没有闹钟。</prosody>
<break time="600ms"/><prosody rate="-26%">现在，桌上只有一盏灯，<break time="500ms"/>一个杯子，
<break time="500ms"/>和一本还没读完的书。</prosody><break time="900ms"/>
<prosody rate="-34%">生活不用满，<break time="350ms"/>刚好就行。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 无品牌推荐、无"必须""一定"类说教词
- [ ] 停顿占比 ≥ 13%
- [ ] 人声 −16 LUFS，BGM duck 12 dB
- [ ] 大空间 IR wet ≤ 0.05，2 kHz 清晰度损失 ≤ 1 dB
