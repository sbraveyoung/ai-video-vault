# VO-21 品牌 / 产品发布会主题演讲节奏 / Product Launch Keynote Speech Pacing

> **画幅** 16:9 · **时长** 180s · **整体语速** 190–230 CPM（演讲体）/ 115–135 WPM · **声线** 自信、温暖、有舞台感的中音演讲者；不急不躁，善用停顿等"掌声"，像站在聚光灯下对一千人说话
> **适用**：产品发布会片段、品牌年度主题演讲、新功能发布视频的口播/AI 配音。产品以 `[PRODUCT]`、功能以 `[FEATURE_x]` 占位，**不得模仿任何真实企业发布会的标志性话术或人物**。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 210 CPM（演讲比口播慢） | `rate="-16%"` |
| 音高 | 原调，揭晓词 +2st | `[REVEAL_WORD]` |
| 停顿 | "掌声位"——揭晓后 1.5–2.5s 空白 | `[APPLAUSE_GAP]` |
| 三段论 | 每个功能按"痛点—方案—演示"讲 | 每功能 35–45s |
| 情绪 | 共情 → 期待 → 揭晓 → 愿景 | 结尾愿景句 `[SLOW_DOWN_85]` |

**标记**：`[REVEAL_WORD]` 揭晓词前 600ms 静默 + 重读；`[APPLAUSE_GAP]` 2000ms 留给掌声/音乐上推（无掌声素材时保持音乐）；`[ONE_MORE]` 收尾前额外亮点预告 900ms 悬停；`[RULE_OF_THREE]` 三连词等长等速；`[PAUSE_xxxMS]`。

---

## 2. 章节语速预算 / Chapter Speed Budget

| 章 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 开场共情 | 0–25s | 200 | 72–76 | 描述一个普遍困扰 |
| 揭晓产品 | 25–45s | 180 | 45–48 | 名字揭晓 + 掌声位 |
| 功能一 | 45–85s | 220 | 128–132 | 痛点—方案—演示 |
| 功能二 | 85–125s | 225 | 130–135 | 同上 |
| 额外亮点 | 125–155s | 210 | 90–95 | `[ONE_MORE]` |
| 愿景收尾 | 155–180s | 185 | 65–70 | 价值观 + 上市信息 |
| **合计** | 180s | 均 207 | **530–556** | 停顿 ≈ 22s（含掌声位） |

---

## 3. 章节节拍结构 / Chapter Beat Map

| # | 时间码 | 章.拍 | 原创占位台词骨架 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 开场 | 我们每个人，每天都在和一件事较劲：时间不够用。 | Every day we fight one thing: not enough time. | 冒号 300ms |
| 2 | 00:10 | 开场 | 消息太多，[RULE_OF_THREE]会议太多，待办太多。 | Too many messages, meetings, to-dos. | `[RULE_OF_THREE]` |
| 3 | 00:18 | 开场 | 所以我们一直在想：能不能把时间，还给你？ | So we asked: can we give your time back? | 问句后 800ms |
| 4 | 00:25 | 揭晓 | 今天，我们带来了—— | Today, we bring you— | `[REVEAL_WORD]` 前置 600ms |
| 5 | 00:30 | 揭晓 | [PRODUCT]。 | [PRODUCT]. | +2st 重读 |
| 6 | 00:32 | 掌声 | — | — | `[APPLAUSE_GAP]` |
| 7 | 00:45 | 功能一 | 先说一个场景：早上九点，你打开电脑，有四十封未读邮件。 | Scene: 9 a.m., forty unread emails. | 痛点 |
| 8 | 00:58 | 功能一 | 有了 [FEATURE_1]，它会在你喝完咖啡之前，帮你整理好。 | With [FEATURE_1], sorted before your coffee's done. | 方案 |
| 9 | 01:10 | 功能一 | 我们来看一下。 | Let's take a look. | `[PAUSE_900MS]` 切演示画面 |
| 10 | 01:25 | 功能二 | 第二个，是我个人最喜欢的…… | The second is my personal favorite… | 降速，亲切感 |
| 11 | 02:05 | 额外 | 哦，还有一件事。 | Oh, and one more thing. | `[ONE_MORE]` |
| 12 | 02:10 | 额外 | [FEATURE_3]。 | [FEATURE_3]. | `[REVEAL_WORD]` + `[APPLAUSE_GAP]` |
| 13 | 02:35 | 愿景 | 我们相信，科技最好的样子，是你感觉不到它的存在。 | Technology at its best is the kind you don't notice. | `[SLOW_DOWN_85]` |
| 14 | 02:50 | 收尾 | [PRODUCT]，[DATE] 正式上线。谢谢大家。 | [PRODUCT], available [DATE]. Thank you. | 句后标识 |

> 注："还有一件事"为通用演讲修辞，使用时请自然融入，勿刻意模仿特定人物的语气与停顿习惯。

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 共情句 | 18–24 | 我们 + 普遍困扰 | 第一人称复数 |
| 三连句 | 每项 4 字 | 等长等速 | 项间 220ms |
| 揭晓句 | 2–8（产品名） | 极短 | 前 600ms + 后 2000ms |
| 场景句 | 20–26 | 具体时间 + 数字 | 数字要真实可感 |
| 方案句 | 18–24 | "有了 X，它会……" | 动词具体 |
| 愿景句 | 20–26 | 价值观 | 全片最慢 |

演讲体的"三拍规则"：重要信息说三次——预告（今天带来）、揭晓（产品名）、回扣（收尾再念一次）。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 220–280ms | 30 | ≈ 7.5s |
| 句号 | 450–550ms | 22 | ≈ 11s（含吸气） |
| 揭晓前静默 | 600ms | 2 | 1.2s |
| 掌声位 | 2000ms | 2 | 4.0s |
| 演示切换 | 900ms | 3 | 2.7s |

掌声位期间：BGM 按 `climax_drop` 状态上推 6 dB，2s 后 300ms 内回落到 `dialogue_voice_pocket`。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 16 字，奢品极简衬线大片样式；产品名揭晓时全屏大字卡，不走普通字幕轨。
2. 三连词以三个并列卡片依次弹出，与口播 220ms 节奏同步。
3. 掌声位与演示切换期间不显示字幕。
4. 英文副字幕 ≤ 40 字符/行；产品名保持占位原文不翻译。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_08_科技硬件发布人声槽混音_TechKeynoteVoiceBed_60s.wav`
- **配套清单（揭晓冲击 / 上升音效）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`
- **四轨分轨（116 BPM / D）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json`
- **空间 IR（水晶宴会厅 2.70s，wet 0.10，模拟会场）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_12_crystal_banquet_ballroom_2.70s.wav`
- **底噪（水晶宴会厅，−34 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_15_crystal_banquet_hall_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_25_奢品极简衬线大片_16x9.ass`
- **节拍网格（126 BPM 科技发布）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_13_科技发布126BPM全息科普节拍_TechKeynote126Grid_30s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_07_洁净航天暖五度推升_CleanAerospaceWarmFifthSwell.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-16%">所以我们一直在想：能不能把时间，还给你？</prosody><break time="800ms"/>
<prosody rate="-20%">今天，我们带来了——</prosody><break time="600ms"/>
<prosody pitch="+2st" volume="+3dB">[PRODUCT]。</prosody><break time="2000ms"/></speak>
```

## 9. 验收清单 / QA

- [ ] 揭晓词前后静默精确（600ms / 2000ms ±50ms）
- [ ] 每个功能都包含痛点—方案—演示三段
- [ ] 人声 −15 LUFS；掌声位音乐峰值 ≤ −3 dBTP
- [ ] 无真实企业标识、口号、人物模仿
