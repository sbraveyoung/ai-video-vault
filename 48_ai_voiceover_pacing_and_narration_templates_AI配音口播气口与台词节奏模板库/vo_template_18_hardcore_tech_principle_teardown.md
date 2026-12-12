# VO-18 科技硬核原理拆解中视频 / Hardcore Tech Principle Teardown Mid-Video

> **画幅** 16:9 · **时长** 180s（3 分钟）· **整体语速** 245–275 CPM / 145–160 WPM · **声线** 理性、清晰、带好奇心的工程师口吻；讲原理时慢、讲结论时快，偶尔自嘲调节气氛
> **适用**：芯片、电池、显示、通信、传感器等硬核技术原理的中视频拆解。示例主题"触摸屏如何知道你按在哪"为原创通用框架，**技术细节须按权威资料核实**，不得出现真实品牌型号对比。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 260 CPM；原理段 230 CPM | `rate="+4%"` / `-8%` |
| 音高 | 原调，"发现时刻"+1.5st | `[AHA_LIFT]` |
| 术语 | 首次出现放慢并停顿 | `[TERM_INTRO]` 前后 200ms |
| 节奏 | "提问—拆解—验证—结论"四步循环 | 每循环 40–50s |
| 情绪 | 好奇、兴奋但不夸张 | 每循环一次轻松调侃 |

**标记**：`[TERM_INTRO]` 术语引入；`[AHA_LIFT]` 恍然大悟句音高上扬；`[STEP_n]` 分步骤讲解序号 150ms；`[ZOOM_CUE]` 画面放大提示，口播同步停顿 400ms；`[PAUSE_xxxMS]`。

---

## 2. 章节语速预算 / Chapter Speed Budget

| 章 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 0 钩子 | 0–15s | 270 | 65–68 | 日常现象提问 |
| 1 结构 | 15–55s | 245 | 160–164 | 拆开看有几层 |
| 2 原理 | 55–110s | 230 | 205–211 | 核心物理机制 |
| 3 难点 | 110–150s | 260 | 168–173 | 工程挑战 |
| 4 结论 | 150–180s | 255 | 124–128 | 回到日常 + 延伸 |
| **合计** | 180s | 均 248 | **722–744** | 停顿 ≈ 12s |

---

## 3. 章节节拍结构 / Chapter Beat Map

| # | 时间码 | 章.拍 | 原创占位台词骨架 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 0.钩 | 你每天点屏幕上千次，可屏幕怎么知道你点的是哪？ | You tap thousands of times a day — how does the screen know where? | 问句 |
| 2 | 00:07 | 0.承 | 答案藏在一层比头发还薄的透明网格里。 | It's hidden in a transparent grid thinner than hair. | `[EMPHASIS_UP]`透明网格 |
| 3 | 00:15 | 1.拆 | 我们把屏幕拆开，从上到下一共 [N] 层。 | Take the screen apart: [N] layers top to bottom. | `[ZOOM_CUE]` |
| 4 | 00:25 | 1.层 | [STEP_1]最上面是玻璃，[STEP_2]下面是触控层，[STEP_3]再往下才是显示层。 | Glass, then touch layer, then the display. | `[STEP_n]` ×3 |
| 5 | 00:42 | 1.术语 | 今天的主角，就是触控层里的 [TERM_INTRO]"电容"。 | Today's star: capacitance. | `[TERM_INTRO]` |
| 6 | 00:55 | 2.原理 | 你的手指其实是个导体，靠近时会"偷走"一点点电荷。 | Your finger is a conductor; it steals a tiny charge. | 降速 230 |
| 7 | 01:15 | 2.类比 | 就像在一张渔网上，哪个格子被拽了一下，你一摸就知道。 | Like feeling which square of a net got tugged. | 类比口语化 |
| 8 | 01:35 | 2.顿悟 | 所以，屏幕不是在"看"你的手指，而是在"感觉"电的变化。 | So it doesn't see — it feels the charge change. | `[AHA_LIFT]` |
| 9 | 01:50 | 3.难点 | 但问题来了：手上有汗、戴着手套、屏幕贴了膜，怎么办？ | But: sweat, gloves, screen protectors? | `[PAUSE_600MS]` 后 |
| 10 | 02:10 | 3.方案 | 工程师的办法是：每秒扫描 [DATA_1] 次，再用算法过滤噪声。 | Scan [DATA_1] times a second, then filter noise. | 数字降速 |
| 11 | 02:30 | 4.回归 | 下次你滑动屏幕时，可以想一想这张看不见的网。 | Next time you swipe, think of the invisible net. | `[SLOW_DOWN_85]` |
| 12 | 02:45 | 4.延伸 | 下一期，我们拆一拆：屏幕是怎么认出你的指纹的。 | Next time: how screens read fingerprints. | 预告 |

---

## 4. 句长节奏表 / Sentence Rhythm

| 段落类型 | 句长 | 结构 | 规则 |
| :--- | :--- | :--- | :--- |
| 钩子问句 | 20–24 | 日常行为 + 疑问 | 必须是观众亲身经验 |
| 结构句 | 序号 + 6–10 字 | 自上而下列举 | 与画面层级动画同步 |
| 原理句 | 18–26 | 因果 | 一句只讲一个物理量 |
| 类比句 | 16–22 | "就像……" | 每章最多一个类比 |
| 顿悟句 | 20–24 | "不是 A，而是 B" | 全片 ≤ 2 次 |
| 难点句 | 6 + 列举 3 项 | 设问 | 列举项等长 |

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 150–190ms | 42 | ≈ 7.1s |
| 句号 | 300–360ms | 30 | ≈ 9.9s（与吸气重叠） |
| 术语引入 | 200ms × 2 | 4 | 1.6s |
| 画面放大 | 400ms | 5 | 2.0s |
| 章节间 | 900ms | 4 | 3.6s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 18 字，极客终端等宽样式；术语首次出现时以 `<代码块>` 风格高亮。
2. 分步骤讲解时左侧固定显示步骤列表，当前步骤高亮。
3. 数字与单位使用国际单位，千分位分隔；口播念中文。
4. 英文副字幕 ≤ 42 字符/行，术语保留英文原词（capacitance, sensor grid）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_13_星际宇宙科幻人声槽混音_CosmicSciFiVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_13_星际宇宙科幻成套配乐包_CosmicSciFiKit.json`
- **四轨分轨（116 BPM / D；顿悟句切 `tension_build` → `climax_drop` 2 小节）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json`
- **空间 IR（木质录音间 0.50s，wet 0.05）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **底噪（化学实验室，−34 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_28_科技极客终端等宽_16x9.ass`
- **节拍网格（90s 三幕科技评测，循环两遍）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_37_横屏九十秒三幕科技硬件评测_TechHardware3ActReview_90s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_34_科学频道晶透泛音音阶_ScienceChannelCrystallineHarmonicLadder.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+4%">你每天点屏幕上千次，可屏幕怎么知道你点的是哪？</prosody>
<break time="200ms"/>今天的主角，就是触控层里的<break time="200ms"/><emphasis>电容</emphasis>。<break time="200ms"/>
<prosody pitch="+1.5st">所以，屏幕不是在"看"你的手指，而是在"感觉"电的变化。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 技术描述经权威资料核实，无品牌型号对比
- [ ] 每个术语首次出现均有屏幕解释卡
- [ ] 人声 −15 LUFS，BGM duck 11 dB
- [ ] 四步循环每段 40–50s，无超过 60s 的纯原理段
