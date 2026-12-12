# VO-09 知识科普痛点拆解 30s / 30-Second Pain-Point Knowledge Explainer

> **画幅** 9:16 · **时长** 30s · **整体语速** 290–320 CPM / 170–185 WPM · **声线** 明亮、口语化、带一点"老朋友提醒你"的亲切感；语速快但每个关键词都要咬清
> **适用**：生活常识、健康习惯（非医疗建议）、效率技巧、冷门原理等 30 秒竖屏科普。结构 = 痛点 → 误区 → 原理 → 方法 → 记忆点。示例主题为原创"为什么手机充到 100% 反而伤电池"式占位，需按事实核查后替换。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 305 CPM | `rate="+22%"` |
| 音高 | +0.5 半音，问句明显上扬 | `pitch="+0.5st"` |
| 重音 | 每句一个关键词 | `[KEYWORD_PUNCH]` = +3 dB、时长 ×1.15 |
| 情绪 | 好奇 → 揭秘 → 爽快 | 方法段 `[SMILE_TONE]` |
| 气息 | 快吸气 120ms，段落之间 | `[BREATH_IN]` |

**标记**：`[KEYWORD_PUNCH]` 关键词强调；`[MYTH_BUZZER_200MS]` 误区句后 200ms 停顿，配"错误"提示音；`[LIST_TICK]` 方法列表每项前 120ms，配勾选音效；`[PAUSE_xxxMS]`。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 痛点 | 0–3s | 300 | 15 | 一句"你是不是也……" |
| 误区 | 3–8s | 310 | 25–26 | 指出常见错误做法 |
| 原理 | 8–17s | 295 | 43–45 | 一个类比讲清机制 |
| 方法 | 17–26s | 320 | 46–48 | 三条可执行建议 |
| 记忆点 | 26–30s | 270 | 17–18 | 口诀式总结 |
| **合计** | 30s | 均 300 | **146–152** | 停顿 ≈ 1.9s |

30 秒科普的硬约束：**一个视频只讲一个知识点**；类比只用一个；方法 ≤ 3 条。

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 痛点 | 你是不是每晚都把手机充到百分之百？ | Do you charge your phone to 100% every night? | 问句上扬 |
| 2 | 00:03.0 | 误区 | 很多人觉得，充满才安心。[MYTH_BUZZER_200MS] | Many think full means safe. | `[MYTH_BUZZER_200MS]` |
| 3 | 00:05.4 | 误区 | 其实，这恰恰是电池老得快的原因之一。 | Actually, that's one reason batteries age fast. | `[KEYWORD_PUNCH]`老得快 |
| 4 | 00:08.0 | 原理 | 打个比方：电池像一个弹簧。 | Think of the battery as a spring. | 冒号 180ms |
| 5 | 00:10.4 | 原理 | 一直压到底，弹簧就慢慢没劲了。 | Keep it fully compressed and it weakens. | `[KEYWORD_PUNCH]`压到底 |
| 6 | 00:13.4 | 原理 | 电池长期满电，内部压力大，衰减就更快。 | Lithium cells held at full charge stress and fade faster. | `[BREATH_IN]` |
| 7 | 00:17.0 | 方法 1 | [LIST_TICK]第一，日常保持在两成到八成之间。 | One: keep it between 20 and 80 percent. | `[LIST_TICK]` |
| 8 | 00:20.0 | 方法 2 | [LIST_TICK]第二，打开系统自带的优化充电。 | Two: turn on optimized charging. | `[LIST_TICK]` |
| 9 | 00:23.0 | 方法 3 | [LIST_TICK]第三，别边充电边玩大型游戏。 | Three: no heavy gaming while charging. | `[LIST_TICK]` |
| 10 | 00:25.6 | 停 | — | — | `[PAUSE_350MS]` |
| 11 | 00:26.0 | 记忆 | 记住口诀：不满不空，电池轻松。 | Remember: not full, not empty — easy battery. | `[SMILE_TONE]` `[SLOW_DOWN_85]` |
| 12 | 00:29.2 | 尾标 | — | — | 火花三和弦 |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 痛点问句 | 14–16 | 快、上扬 | 必须含"你" |
| 误区句 | 8–10 + 14–16 | 短 + 长 | 短句后提示音 |
| 类比句 | 10–12 | "像一个……" | 类比名词加重 |
| 原理句 | 16–18 | 因果链 | 只允许一个"所以/就" |
| 方法句 | "第 N，" + 10–14 | 等长三连 | 三句时长差 ≤ 200ms |
| 口诀 | 4 + 4 | 押韵 | 两组间 200ms |

口诀必须 **8 字以内、押韵、可单独截图传播**，这是 30 秒科普的完播与转发关键。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 110–140ms | 7 | ≈ 0.9s |
| 句号 | 220–260ms | 6 | ≈ 1.4s |
| 误区提示 | 200ms | 1 | 0.2s |
| 列表勾选 | 120ms | 3 | 0.36s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 12 字，综艺弹跳圆角描边，关键词用色块底高亮。
2. 误区句加删除线动效，同步提示音；方法三条以清单卡片累积显示。
3. 数字统一阿拉伯数字："20%–80%"，旁白念"两成到八成"。
4. 口诀单独一屏放大至 1.5 倍，停留到视频结束。
5. 英文副字幕 ≤ 40 字符/行。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_11_轻喜剧综艺快剪人声槽混音_ComedyFastCutVoiceBed_60s.wav`
- **配套清单（勾选/错误提示音）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_11_轻喜剧综艺快剪成套配乐包_ComedyFastCutKit.json`
- **四轨分轨（110 BPM / A 拨弦科普）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_12_lighthearted_pizzicato_explainer.json`
- **空间 IR（木质录音间 0.50s，wet 0.05）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **底噪（黄昏教室，−32 dB，可选）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_11_university_classroom_sunset_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_18_综艺弹跳圆角描边_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_07_抖音124BPM四拍潮流种草节奏_Pop124FourOnFloor_30s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_09_明亮界面火花三和弦_BrightUISparkTriad.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+22%" pitch="+0.5st">你是不是每晚都把手机充到百分之百？</prosody>
<prosody rate="+22%">很多人觉得，充满才安心。<break time="200ms"/>
其实，这恰恰是电池<emphasis level="strong">老得快</emphasis>的原因之一。</prosody>
<break time="350ms"/><prosody rate="+8%">记住口诀：<break time="180ms"/>不满不空，<break time="200ms"/>电池轻松。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 知识点经过事实核查，健康/医疗类加"仅供参考"字幕
- [ ] 口诀 ≤ 8 字且押韵
- [ ] 人声 −14 LUFS，BGM duck 9 dB
- [ ] 前 3 秒出现"你"，完成痛点提问
