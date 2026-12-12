# VO-36 庭审律政判决倒计时悬念口播 / Legal & Courtroom Verdict Suspense Countdown Narration

> **画幅** 9:16 · **时长** 60s · **整体语速** 240–272 CPM（中文字/分）/ 145–164 WPM（英文词/分）· **声线** 冷峻坚定中音旁白，法庭陈述般逻辑严密，质证段加速施压、条文引用骤然冷静
> **适用**：律政普法案例复盘、庭审举证反转短剧、商业合同争议拆解。本模板仅构建纯韵律与倒计时结构，所有案情占位均为虚构教学句，不含真实当事人或法律意见。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 256 CPM | SSML `rate="+2%"`（以 250 CPM 为 100%） |
| 基础音高 | 比自然音域低 1.0 半音 | `pitch="-1st"` |
| 能量曲线 | 0–8s 悬案定调 → 8–26s 控辩交锋 → 26–38s 条文降温 → 38–52s 倒计时逼近 → 52–60s 落槌宣判 | 质证段 +8% 语速，法条段 −14% 语速 |
| 口腔清晰度 | 强辅音边界，法庭大厅短混响控制在 wet 0.12 | 避免连音吞字，尤其是年份、金额与条款序号 |
| 句尾 | 质询句上挑收紧，宣判句重沉下压 −2st | 倒计时三连拍每拍等距 1.2s |

**标记语义**：`[CROSS_EXAM_FAST]` 语速提至 272 CPM 的控辩快节奏；`[STATUTE_COOL]` 引用规则/合同时骤降至 215 CPM 的冷静客观腔；`[COUNTDOWN_TICK]` 倒计时三步递进锚点（对齐时钟滴答音效）；`[GAVEL_SILENCE_900MS]` 落槌宣判前的 900ms 全频静音压缩。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| O 焦点抛案 | 0.0–8.0s | 260 | 30–34 | 156 | 直接抛出争议标的与倒计时 |
| A 控方逻辑 | 8.0–22.0s | 270 | 56–62 | 162 | `[CROSS_EXAM_FAST]` 表面铁证 |
| B 关键漏洞 | 22.0–36.0s | 218 | 44–49 | 132 | `[STATUTE_COOL]` 放慢核对条款 |
| C 三步倒计时 | 36.0–49.0s | 265 | 46–52 | 158 | `[COUNTDOWN_TICK]` 3→2→1 排除法 |
| V 落槌结论 | 49.0–60.0s | 232 | 32–36 | 140 | `[GAVEL_SILENCE_900MS]` 后给终判 |
| **合计** | 60s | 均值 249 | **208–233** | — | 留 ≈ 5.6s 质证与落槌停顿 |

> 规则：控方陈述与漏洞反驳必须形成 ≥ 45 CPM 的语速落差，听觉上立刻区分“情绪表象”与“规则事实”。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 争议焦点 | 离宣判只剩三分钟，一份迟到十天的附件，改写了整份裁决。 | Three minutes before the verdict, an annex ten days late rewrote the ruling. | `[EMPHASIS_UP]` 三分钟 |
| 2 | 00:08.0 | 表面铁证 | 原告亮出签字原件、转账回单与公证记录，看上去无懈可击。 | The claimant showed signed originals, wire receipts, and notarized logs. | `[CROSS_EXAM_FAST]` |
| 3 | 00:15.5 | 施压推进 | 按常规推理，违约金几乎板上钉钉。 | By ordinary logic, the penalty looked sealed. | `[PAUSE_400MS]` |
| 4 | 00:22.0 | 条文降温 | 但请看合同第七条第三款：生效前提，是双方同时回执确认。 | Yet read Clause 7.3: validity requires mutual receipt confirmation. | `[STATUTE_COOL]` |
| 5 | 00:30.0 | 细节放大 | 邮件服务器的底层时间戳，暴露了真正顺序。 | The mail server timestamp exposed the true sequence. | `[PAUSE_450MS]` |
| 6 | 00:36.0 | 倒计时三 | 第三秒，回执发出于修改版之前。 | Three: the receipt left before the revision. | `[COUNTDOWN_TICK]` |
| 7 | 00:40.2 | 倒计时二 | 第二秒，附件哈希值与原稿不符。 | Two: the annex hash failed to match the draft. | `[COUNTDOWN_TICK]` |
| 8 | 00:44.5 | 倒计时一 | 第一秒，签章页码跳过了空白附录。 | One: the seal skipped the blank appendix. | `[COUNTDOWN_TICK]` |
| 9 | 00:48.8 | 落槌静默 | — | — | `[GAVEL_SILENCE_900MS]` |
| 10 | 00:49.8 | 终判落槌 | 证据链在最关键的一环断裂，核心诉求不予支持。 | The chain broke at its core link; the main claim failed. | 降调 −2st 沉判 |
| 11 | 00:55.5 | 普法收尾 | 纸面越完整，越要查时间顺序。 | The neater the file, the closer you check the clock. | `[PAUSE_400MS]` |
| 12 | 00:58.2 | 标识收束 | — | — | 重门闭合余震标识 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

律政悬念依赖"长链举证 → 短句拆解 → 等距三连拍 → 一句落槌"的声压控制：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 焦点抛案 | 18–24 字 | 交代时间压力与标的 | 逗号停 180ms |
| 举证快推 | 18–22 字 | 堆积表面压迫感 | 顿号仅停 90ms |
| 条文冷静 | 16–22 字 | 降温建立权威可信度 | 冒号后 240ms |
| 倒计时拍 | 11–14 字/条 | 三条严格同字数区间 | 序号后 160ms |
| 终判落槌 | 16–20 字 | 明确给出裁决结果 | 逗号停 220ms |

**禁忌**：倒计时三条长短参差超过 4 个字（会破坏滴答节拍感）；法条引用语速过快导致条款编号听不清。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 顿号/快速逗号 | 90–140ms | 7 | ≈ 0.8s |
| 常规句号 | 350–450ms | 7 | ≈ 2.8s |
| 倒计时节拍空隙 | 360ms | 3 | 1.08s |
| 落槌前静默 | 900ms | 1 | 0.9s |

与配乐对齐：`28_/mix_02` 与 `40_/bundle_09` 在倒计时段启用低频心跳/半拍张力（配合 `beatgrid_23` 140→70 半拍重坠），`[GAVEL_SILENCE_900MS]` 处所有乐器彻底切零。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 9:16 使用纪实罪案涂黑高亮样式（`preset_22`），单行 ≤ 13 汉字；关键条文与时间戳触发荧光涂黑反转动画。
2. 倒计时段在画面左上角同步弹出 `03` / `02` / `01` 视觉计时标，与语音 `[COUNTDOWN_TICK]` 误差 ≤ 50ms。
3. `[GAVEL_SILENCE_900MS]` 期间清屏留黑底微光，落槌句以居中大字压阵出现。
4. 英文副字幕 ≤ 38 字符/行，法律/合同术语保持精确一致（`Clause 7.3`、`timestamp`）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_02_法庭庭审悬疑人声槽混音_CourtroomTensionVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_02_法庭庭审悬疑成套配乐包_CourtroomTensionKit.json`
- **四轨分轨（`dialogue_voice_pocket` 控辩压低旋律）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json`
- **空间 IR（法庭大厅 1.80s，wet 0.12 保留庄严空间但不拖尾）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_09_courthouse_hall_1.80s.wav`
- **环境底噪（大型法庭微氛围 −34 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_03_grand_courtroom_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_22_纪实罪案涂黑高亮_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_23_半拍悬疑陷阱重坠_HalftimeTrap140to70_30s_9x16.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_17_戏剧金库重门闭合余震_DramaticVaultSlamResonantResolve.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_09_courthouse_hall_1.80s.wav" \
  -filter_complex "[0]highpass=f=90,acompressor=threshold=-18dB:ratio=3:attack=8:release=120[c];[c][1]afir=dry=10:wet=2[w];[c][w]amix=2:weights='1 0.12',loudnorm=I=-15.0:TP=-1.5:LRA=7" \
  vo_courtroom.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+8%" pitch="-1st">原告亮出签字原件、转账回单与公证记录，看上去无懈可击。</prosody>
<break time="400ms"/><prosody rate="-14%" pitch="-1st">但请看合同第七条第三款：<break time="240ms"/>生效前提，是双方同时回执确认。</prosody>
<break time="900ms"/><prosody rate="-6%" pitch="-2st">证据链在最关键的一环断裂，<break time="220ms"/>核心诉求不予支持。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 控方快推段与条文降温段语速差 ≥ 45 CPM，听感层次分明
- [ ] 三段倒计时字数差 ≤ 3 字，间隔误差 ≤ 80ms
- [ ] `[GAVEL_SILENCE_900MS]` 内彻底静音，无 BGM 低频残留
- [ ] 人声积分响度 −15.0 LUFS ±1，真峰值 ≤ −1.5 dBTP，文案已标注虚构演示免责
