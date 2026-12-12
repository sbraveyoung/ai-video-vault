# VO-26 AI 工具流实操教程口播标尺 / AI Workflow Hands-On Tutorial Narration Ruler

> **画幅** 16:9 · **时长** 240s · **整体语速** 230–260 CPM（操作段 200 CPM）/ 135–150 WPM · **声线** 友好、耐心、条理清楚的中音讲师；像坐在你旁边手把手带你点鼠标，节奏跟着屏幕操作走
> **适用**：AI 工具、软件流程、自动化工作流的录屏实操教程。工具以"本工具""生成面板"等泛称占位，**不得写入真实软件品牌名或界面截图描述中的商标**；步骤与参数须以实际版本核实。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 245 CPM；点击操作时 200 CPM | `rate="-2%"` / `-20%` |
| 音高 | 原调，步骤序号 +1st | `[STEP_CALL]` |
| 节奏同步 | 口播动词与鼠标点击帧对齐 | `[CLICK_SYNC]` |
| 容错 | 每个易错点后加"如果你看到……" | `[TROUBLESHOOT]` |
| 情绪 | 轻松、鼓励 | 每完成一大步 `[SMILE_TONE]` |

**标记**：`[STEP_CALL]` "第 N 步"后 250ms；`[CLICK_SYNC]` 动词（点击/拖入/输入）发音起点对齐点击帧；`[WAIT_LOAD_xS]` 等待生成/加载时的口播空档，可讲原理或保持静默；`[TROUBLESHOOT]` 排错句，语速 −10%；`[RECAP_CARD]` 阶段小结，停顿 600ms；`[PAUSE_xxxMS]`。

---

## 2. 章节语速预算 / Chapter Speed Budget

| 章 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 0 成果先看 | 0–15s | 255 | 62–64 | 先展示最终效果 |
| 1 准备 | 15–45s | 245 | 120–123 | 需要什么、在哪打开 |
| 2 步骤一~三 | 45–130s | 220 | 305–315 | 核心操作 |
| 3 等待 + 原理 | 130–160s | 250 | 120–125 | 加载空档讲原理 |
| 4 步骤四~五 | 160–210s | 225 | 182–188 | 调参与导出 |
| 5 小结 | 210–240s | 245 | 120–123 | 回顾 + 进阶提示 |
| **合计** | 240s | 均 235 | **909–938** | 停顿 ≈ 20s |

---

## 3. 章节节拍结构 / Chapter Beat Map

| # | 时间码 | 章.拍 | 原创占位台词骨架 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 0 | 先看结果：一段文字，三分钟变成一张带字幕的视频封面。 | Result first: text to captioned cover in three minutes. | 平叙 |
| 2 | 00:08 | 0 | 整个过程只要五步，跟着做就行。 | Five steps. Just follow along. | `[SMILE_TONE]` |
| 3 | 00:15 | 1 | 开始前，准备好两样东西：一段文案，和一张参考图。 | Before starting: a script and a reference image. | 冒号 200ms |
| 4 | 00:45 | 2 | [STEP_CALL]第一步，[CLICK_SYNC]点击左上角的"新建项目"。 | Step one: click New Project top-left. | `[STEP_CALL]` `[CLICK_SYNC]` |
| 5 | 00:58 | 2 | [STEP_CALL]第二步，把参考图[CLICK_SYNC]拖进中间的画布。 | Step two: drag the image onto the canvas. | `[CLICK_SYNC]` 拖 |
| 6 | 01:15 | 2 | 注意，图片尺寸建议用 16 比 9，不然后面会被裁切。 | Tip: use 16:9 or it'll be cropped. | `[TROUBLESHOOT]` |
| 7 | 01:35 | 2 | [STEP_CALL]第三步，在提示框里[CLICK_SYNC]输入文案，点生成。 | Step three: type the prompt, hit Generate. | `[CLICK_SYNC]` |
| 8 | 02:10 | 3 | 生成大概需要二十秒，趁这个时间说说它的原理。 | ~20 seconds to generate — here's how it works. | `[WAIT_LOAD_20S]` |
| 9 | 02:40 | 4 | 好，结果出来了。[STEP_CALL]第四步，调整字幕位置。 | Done. Step four: adjust caption position. | `[SMILE_TONE]` |
| 10 | 03:00 | 4 | 如果你看到字幕被挡住，把"安全边距"调到百分之八。 | If the caption is cut, set safe margin to 8%. | `[TROUBLESHOOT]` |
| 11 | 03:15 | 4 | [STEP_CALL]第五步，[CLICK_SYNC]导出，选 PNG。 | Step five: export as PNG. | `[CLICK_SYNC]` |
| 12 | 03:30 | 5 | 我们回顾一下：新建、拖图、输入、调整、导出。 | Recap: new, drag, prompt, adjust, export. | `[RECAP_CARD]` |
| 13 | 03:50 | 5 | 学会这五步，下一期我们把它做成批量自动化。 | Master these; next time we batch-automate. | 预告 |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 结构 | 字数 | 规则 |
| :--- | :--- | :--- | :--- |
| 步骤句 | "第 N 步，" + 动词 + 位置 + 对象 | 12–20 | 动词必须是屏幕上可见动作 |
| 位置描述 | 左上角/中间/右侧面板 | 3–6 | 先位置后对象 |
| 提示句 | "注意，……" | 16–24 | 每步最多一个 |
| 排错句 | "如果你看到 A，就 B" | 18–26 | 条件 + 动作，降速 |
| 回顾句 | 5 个二字动词并列 | 14–16 | 顿号 180ms，等速 |

"一句一动作"原则：**一句话只对应一个鼠标动作**；若一句含两个动作，拆成两句并在中间留 300ms 给画面。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 160–200ms | 45 | ≈ 8.1s |
| 句号 | 300–360ms | 34 | ≈ 11s（与吸气重叠） |
| 步骤序号 | 250ms | 5 | 1.25s |
| 动作间隔 | 300ms | 8 | 2.4s |
| 小结卡 | 600ms | 2 | 1.2s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 18 字，视频号极简知识黑底白字卡片样式；按钮名用「」包裹并高亮。
2. 每一步开始时右上角显示步骤进度条（1/5 … 5/5）。
3. 参数值（16:9、8%、PNG）用等宽字体，便于观众暂停对照。
4. 英文副字幕 ≤ 42 字符/行，按钮名保留中文 + 英文括注。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_15_治愈咖啡馆Vlog人声槽混音_CozyCafeVlogVoiceBed_60s.wav`
- **配套清单（点击 / 完成提示音）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_15_治愈咖啡馆Vlog成套配乐包_CozyCafeVlogKit.json`
- **四轨分轨（110 BPM / A 拨弦；等待段可切 `intro_hook`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_12_lighthearted_pizzicato_explainer.json`
- **空间 IR（现代公寓 0.65s，wet 0.05）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav`
- **底噪（晨间咖啡烘焙坊，−36 dB，可选）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_27_coffee_roastery_morning_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_04_视频号极简知识黑底白字卡片_16x9.ass`
- **节拍网格（90s 三幕科普，循环）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_36_微信中视频九十秒三幕深度科普_WeChatMidVideo3ActExplainer_90s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_05_极简硅晶钟琴琶音_MinimalSiliconBellArpeggio.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-2%" pitch="+1st">第一步，</prosody><break time="250ms"/>
<prosody rate="-20%">点击左上角的"新建项目"。</prosody><break time="300ms"/>
<prosody rate="-12%">如果你看到字幕被挡住，把"安全边距"调到百分之八。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 动词起点与点击帧偏差 ≤ 120ms
- [ ] 每一步都可暂停复现；参数与实际版本一致
- [ ] 人声 −15 LUFS，BGM duck 14 dB（教程音乐更轻）
- [ ] 无真实软件品牌与界面商标
