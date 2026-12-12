# VO-24 慢电影视觉散文留白气口指南 / Slow-Cinema Visual Essay Breathing-Space Guide

> **画幅** 16:9 · **时长** 240s · **整体语速** 140–175 CPM / 85–100 WPM · **声线** 低声、诗性、内省的叙述者；声音像从画面深处浮出来，又沉回去。可男可女，但必须"不表演"
> **适用**：视觉散文（video essay）、实验短片、城市漫游、四季影像诗。本模板的核心不是"说什么"，而是**"何时不说"**——人声仅占全片约 35%。文本为原创占位诗性短句。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 158 CPM（全库最慢） | `rate="-36%"` |
| 音高 | −1 半音，几乎无起伏 | `pitch="-1st"`，`range="x-low"` |
| 音量 | −6 dB 于标准口播，靠近麦克风 | 近讲，200 Hz +1.5 dB |
| 断句 | 一句话常拆成 2–3 个"意群"，意群间长停顿 | `[DRIFT_GAP]` |
| 情绪 | 冥想、观察、无评判 | 禁用一切强调标记 |

**标记**：`[DRIFT_GAP]` 意群间 700–1000ms；`[IMAGE_HOLD_xS]` 纯画面段，人声静默 x 秒（3–12s）；`[BREATH_VISIBLE]` 可闻呼吸 350ms，作为声音质感的一部分；`[FADE_WORD]` 句末字音量渐弱 −6 dB；`[PAUSE_xxxMS]`。

---

## 2. 留白比例预算 / Silence-Ratio Budget

| 段落 | 时间窗 | 人声时长 | 画面独占 | CPM | 字数 |
| :--- | :--- | ---: | ---: | ---: | ---: |
| 序 · 晨 | 0–45s | 14s | 31s | 150 | 34–36 |
| 一 · 城 | 45–100s | 20s | 35s | 160 | 52–54 |
| 二 · 人群之外 | 100–155s | 20s | 35s | 160 | 52–54 |
| 三 · 夜 | 155–210s | 18s | 37s | 155 | 45–47 |
| 尾 · 雪 | 210–240s | 12s | 18s | 140 | 27–29 |
| **合计** | 240s | **84s（35%）** | **156s** | 均 155 | **210–220** |

> 240 秒只用约 215 个字。**每写一句，先问：画面能不能自己说？能，就删掉。**

---

## 3. 段落节拍结构 / Section Beat Map

| # | 时间码 | 段.拍 | 原创占位文本（意群以 / 分隔） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 序 | — 天光渐亮，空镜 — | — | `[IMAGE_HOLD_12S]` |
| 2 | 00:12 | 序 | 每一天 / 都从一扇窗开始。 | Every day / begins with a window. | `[DRIFT_GAP]` |
| 3 | 00:18 | 序 | — 窗帘被风掀起 — | — | `[IMAGE_HOLD_8S]` |
| 4 | 00:28 | 序 | 光进来的时候 / 不敲门。 | When light comes in / it doesn't knock. | `[FADE_WORD]` |
| 5 | 00:45 | 一 | 城市醒得很早 / 比人早。 | The city wakes early / earlier than us. | `[BREATH_VISIBLE]` 句前 |
| 6 | 00:58 | 一 | — 早班电车驶过 — | — | `[IMAGE_HOLD_10S]` |
| 7 | 01:12 | 一 | 有人赶路 / 有人只是路过 / 有人停下来，看一只鸽子。 | Some rush / some pass / one stops for a pigeon. | 三意群 `[DRIFT_GAP]` ×2 |
| 8 | 01:40 | 二 | 在人群里 / 我们常常忘记自己的脚步声。 | In crowds / we forget our own footsteps. | `[FADE_WORD]` |
| 9 | 01:55 | 二 | — 单人脚步拟音，环境声渐弱 — | — | `[IMAGE_HOLD_9S]` |
| 10 | 02:10 | 二 | 直到走进一条 / 没有名字的小巷。 | Until an alley / with no name. | `[DRIFT_GAP]` |
| 11 | 02:35 | 三 | 夜晚 / 是城市留给自己的时间。 | Night / is the city's time for itself. | `[BREATH_VISIBLE]` |
| 12 | 02:50 | 三 | — 霓虹倒影，雨 — | — | `[IMAGE_HOLD_12S]` |
| 13 | 03:30 | 尾 | 下雪了。 | It's snowing. | 单意群，句后长留白 |
| 14 | 03:42 | 尾 | 所有的声音 / 都轻了一点。 | Every sound / a little softer. | `[FADE_WORD]` |
| 15 | 03:52 | 尾 | — 雪落空站台，渐黑 — | — | `[IMAGE_HOLD_8S]` |

---

## 4. 意群节奏表 / Phrase-Group Rhythm

| 结构 | 意群字数 | 间隔 | 用途 |
| :--- | :--- | :--- | :--- |
| 单意群 | 3–5 字 | 后接 ≥ 3s 留白 | 段落首句或末句 |
| 双意群 | 3–6 / 3–8 字 | 700–900ms | 主力句式（占 60%） |
| 三意群 | 4 / 4 / 8–12 字 | 800ms / 1000ms | 每段最多一次，渐长 |
| 禁止 | 单意群 > 10 字 | — | 太满，失去呼吸 |

写作要点：**名词具体（窗、鸽子、站台）、动词轻（进来、路过、停下）、形容词几乎为零。**

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 意群间隔 | 700–1000ms | 18 | ≈ 15s |
| 句末 | 1200–1800ms | 14 | ≈ 21s |
| 画面独占 | 3–12s | 12 | ≈ 120s |
| 可闻呼吸 | 350ms | 4 | 1.4s |

画面独占段的声音设计：环境声为主体（−22 LUFS），音乐只保留 harmony_pad，旋律在全片最多出现 2 次。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 一个意群 = 一条字幕；单行 ≤ 10 字，纪录片极简细体双语样式。
2. 字幕淡入 500ms、淡出 700ms，长于普通字幕，与声音的"浮出—沉回"一致。
3. 画面独占段不出任何文字；也可选择全片无字幕版本。
4. 英文副字幕保持诗性断行，与中文意群一一对应。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（空灵）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_05_仙侠云境御剑人声槽混音_XianxiaCloudRealmVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_05_仙侠云境御剑成套配乐包_XianxiaCloudRealmKit.json`
- **四轨分轨（75 BPM / C；仅用 harmony_pad + bass，lead 全片 ≤ 2 次）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json`
- **空间 IR（竹茶亭 1.10s，wet 0.14）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_07_bamboo_tea_pavilion_1.10s.wav`
- **底噪（雪夜站台，尾段 −24 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_19_snowy_train_platform_night_30s.wav`
- **底噪（夜间地铁站台，三段 −26 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_26_subway_platform_night_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass`
- **节拍网格（3/4 电影华尔兹，用作剪辑呼吸参考）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_31_横屏三拍电影华尔兹漫摇_CinemaWaltz34Sway_45s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_28_空山笛韵纯泛音收束_SereneMountainFluteTimbreOvertoneResolve.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><break time="12000ms"/><prosody rate="-36%" pitch="-1st" volume="-6dB">每一天，</prosody>
<break time="800ms"/><prosody rate="-36%" pitch="-1st" volume="-6dB">都从一扇窗开始。</prosody>
<break time="8000ms"/><prosody rate="-40%" volume="-8dB">下雪了。</prosody><break time="3000ms"/></speak>
```

## 9. 验收清单 / QA

- [ ] 人声占比 30–40%；单意群 ≤ 10 字
- [ ] 全片无 `[EMPHASIS_UP]`、无形容词堆叠
- [ ] 人声 −16 LUFS，画面独占段环境声 −22 LUFS
- [ ] 字幕淡入淡出时长符合 500/700ms
