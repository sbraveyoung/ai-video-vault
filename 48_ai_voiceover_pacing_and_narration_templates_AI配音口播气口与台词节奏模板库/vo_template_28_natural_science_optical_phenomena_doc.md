# VO-28 自然科学与光学奇观纪录解说 / Natural Science & Optical Phenomena Documentary Narration

> **画幅** 16:9 · **时长** 180s · **整体语速** 215–245 CPM / 125–140 WPM · **声线** 温和、充满好奇与敬畏的中音解说者；像在野外营地边的星空下给孩子讲科学，准确但不枯燥
> **适用**：彩虹、极光、海市蜃楼、日晕、生物荧光等自然与光学奇观的纪录解说中视频。示例主题"日晕为什么是一个圆"为通用框架，**物理解释须以权威科普资料核实**，避免过度简化导致错误。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 230 CPM；奇观画面时 190 CPM | `rate="-8%"` / `-24%` |
| 音高 | +0.5 半音，惊叹句 +1.5st | `[WONDER_LIFT]` |
| 科学精度 | 数字与术语逐字清晰 | `[TERM_INTRO]` |
| 画面优先 | 奇观首次出现时人声让位 3–5s | `[VISTA_HOLD]` |
| 情绪 | 惊奇 → 理解 → 敬畏 | 结尾降速 |

**标记**：`[WONDER_LIFT]` 惊叹句上扬；`[VISTA_HOLD_xS]` 奇观镜头人声静默；`[TERM_INTRO]` 术语前后 200ms；`[DIAGRAM_CUE]` 动画图示出现，口播配合放慢 15%；`[PAUSE_xxxMS]`。

---

## 2. 章节语速预算 / Chapter Speed Budget

| 章 | 时间窗 | 口播 | 留白 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| 0 奇观 | 0–20s | 12s | 8s | 220 | 44–46 | 先让画面震撼 |
| 1 现象 | 20–60s | 32s | 8s | 235 | 125–128 | 什么时候、在哪看到 |
| 2 原理 | 60–120s | 50s | 10s | 215 | 178–182 | 冰晶折射图解 |
| 3 变体 | 120–155s | 28s | 7s | 240 | 112–115 | 相关光学现象 |
| 4 敬畏 | 155–180s | 18s | 7s | 200 | 60–62 | 回到人与自然 |
| **合计** | 180s | **140s** | **40s** | 均 224 | **519–533** | 留白 22% |

---

## 3. 章节节拍结构 / Chapter Beat Map

| # | 时间码 | 章.拍 | 原创占位台词骨架 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 0 | — 太阳周围出现完整光环 — | — | `[VISTA_HOLD_5S]` |
| 2 | 00:05 | 0 | 抬头的那一刻，太阳被一个巨大的光环围住了。 | Look up: a giant ring circles the sun. | `[WONDER_LIFT]` |
| 3 | 00:12 | 0 | 它不是神话，也不是滤镜，而是数十亿颗冰晶，在同时做同一道物理题。 | Not myth, not filter — billions of ice crystals solving one physics problem. | 逗号 200ms |
| 4 | 00:20 | 1 | 这种现象叫 [TERM_INTRO]"日晕"，常出现在晴朗但有薄云的日子。 | It's called a halo, common on clear days with thin cloud. | `[TERM_INTRO]` |
| 5 | 00:35 | 1 | 那层薄薄的云，在几千米的高空，由细小的冰晶组成。 | That thin cloud, kilometers up, is made of tiny ice crystals. | 数字清晰 |
| 6 | 01:00 | 2 | 我们放大其中一颗冰晶：它是一个六棱柱。 | Zoom into one crystal: a hexagonal prism. | `[DIAGRAM_CUE]` |
| 7 | 01:15 | 2 | 阳光从一个侧面射入，再从相隔一面的另一侧射出。 | Light enters one face, exits a face two sides over. | `[DIAGRAM_CUE]` |
| 8 | 01:30 | 2 | 这一进一出，光线大约偏转二十二度。 | In and out, light bends about 22 degrees. | `[EMPHASIS_UP]`二十二度 |
| 9 | 01:45 | 2 | 无数冰晶朝着各个方向，于是所有偏转二十二度的光，拼成了一个圆。 | Countless crystals, all angles — every 22° ray forms a circle. | `[WONDER_LIFT]` |
| 10 | 02:00 | 2 | — 动画：光线汇成圆环 — | — | `[VISTA_HOLD_4S]` |
| 11 | 02:05 | 3 | 如果冰晶排列得更整齐，你还可能看到太阳两侧的"幻日"。 | Aligned crystals may add "sun dogs" on both sides. | 引号术语 |
| 12 | 02:35 | 4 | 下次看到日晕，不妨停下来几秒。 | Next time you see a halo, pause a moment. | `[SLOW_DOWN_85]` |
| 13 | 02:45 | 4 | 天空正在用光，给我们上一堂几何课。 | The sky is teaching geometry with light. | 句后晶透和弦 |

> 事实核查提示：22° 晕的成因为六角柱冰晶 60° 楔角折射的最小偏向角，发布前请以权威大气光学资料复核表述。

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 惊叹句 | 16–22 | 上扬 | 每章 ≤ 1 次 |
| 否定排除句 | "不是 A，也不是 B，而是 C" | 28–36 | 全片 1 次，用于破除误解 |
| 术语句 | 18–26 | 术语前后停顿 | 术语首现必须解释 |
| 图解句 | 14–22 | 配动画慢读 | 一句对应一帧图示变化 |
| 数字句 | 12–16 | 数字句尾 | 角度/高度/数量需核实 |
| 敬畏句 | 12–16 | 慢、轻 | 拟人修辞可用 1 次 |

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 180–220ms | 32 | ≈ 6.4s |
| 句号 | 350–420ms | 26 | ≈ 10s（与吸气重叠） |
| 奇观留白 | 3–5s | 6 | ≈ 24s |
| 术语 | 200ms × 2 | 3 | 1.2s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 18 字，旅拍柔光手写风样式（纪录片可切换为细体）；术语首次出现以括注英文显示。
2. 角度、高度等数值在图解动画中以标注线形式出现，与口播同帧。
3. 奇观留白段不出字幕。
4. 英文副字幕 ≤ 42 字符/行，术语使用标准名（22° halo, sun dog, parhelion）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（宇宙感）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_13_星际宇宙科幻人声槽混音_CosmicSciFiVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_13_星际宇宙科幻成套配乐包_CosmicSciFiKit.json`
- **四轨分轨（104 BPM / F；奇观留白 `intro_hook`，原理段 `dialogue_voice_pocket`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json`
- **空间 IR（大教堂峡谷 4.20s，wet 0.05，制造户外开阔感）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav`
- **底噪（晨间植物温室，−32 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_23_botanical_glasshouse_morning_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_14_浪漫旅拍柔光手写风_16x9.ass`
- **节拍网格（90s 三幕东方美学纪录，循环两遍）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_38_横屏九十秒三幕东方美学纪录_Guofeng3ActDocumentary_90s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_01_晶透泛音微光和弦_GlassyHarmonicShimmerChord.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><break time="5000ms"/><prosody rate="-8%" pitch="+1.5st">抬头的那一刻，太阳被一个巨大的光环围住了。</prosody>
<prosody rate="-24%">这一进一出，光线大约偏转<emphasis>二十二度</emphasis>。</prosody>
<break time="4000ms"/><prosody rate="-28%">天空正在用光，给我们上一堂几何课。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 物理解释经权威资料复核
- [ ] 留白占比 18–25%；图解句与动画同帧
- [ ] 人声 −15.5 LUFS，留白段音乐 −20 LUFS
- [ ] 大空间 IR wet ≤ 0.06
