# VO-43 A/B 方案硬核对比拆解口播节奏 / Comparative A/B Teardown Pacing Blueprint (16:9)

> **画幅** 16:9 · **时长** 90s · **整体语速** 245–272 CPM（中文字/分）/ 148–164 WPM（英文词/分）· **声线** 客观公正评测工程中音，吐字利落带对仗节拍，绝不拉踩情绪化，靠对称结构与实测数字让观众自己下结论
> **适用**：双架构对比、两款软件/镜头/材质/算法 A/B 左右分屏实测（可配 `29_` 双屏分镜模板）。核心解决**“左右视角切换不串台、同维度公平计时、先报数据再给适用人群”**的听觉秩序。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 258 CPM | SSML `rate="+3%"`（以 250 CPM 为 100%） |
| 基础音高 | 基准原调；读方案 A 用原调，读方案 B 略降 −0.6st 作声学区分 | 仅微妙音色区分，绝不扮演阴阳怪气角色 |
| 能量曲线 | 维度定标干脆 → 方案 A/B 等距交替 → 差距揭示微提亮 → 选型矩阵冷静收口 | 每个回合严格对称时长（误差 ≤ 0.5s） |
| 咬字清晰度 | 毫秒、瓦特、分贝、帧率等测试单位前停 100ms 报清 | 高通 90 Hz + 2.6 kHz 微提 +1.8 dB |
| 句尾 | A 方案平收带延续感，B 方案降调落定本轮对比 | 回合结算句沉稳收束 |

**标记语义**：`[ROUND_HEADER]` 维度回合报幕（第一轮/第二轮，后停 200ms）；`[SIDE_A_CUE]` 画面左屏高亮触发锚点；`[SIDE_B_CUE]` 画面右屏高亮触发锚点（两屏切换间强制 240ms 跨屏停顿）；`[VERDICT_SPLIT]` 不给绝对输赢，而是“如果你重 X 选 A，重 Y 选 B”的分流结论。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| S 基准声明 | 0.0–12.0s | 255 | 44–49 | 154 | 交代测试条件一致（同环境/同负载） |
| R1 维度一 | 12.0–32.0s | 262 | 76–84 | 158 | A 8s + 切屏 + B 8s + 结算 4s |
| R2 维度二 | 32.0–52.0s | 260 | 76–84 | 156 | 同上，保证观众建立节奏预期 |
| R3 维度三 | 52.0–72.0s | 258 | 74–82 | 155 | 极端边界压力测试对比 |
| V 选型分流 | 72.0–90.0s | 242 | 60–68 | 146 | `[VERDICT_SPLIT]` 矩阵总结无偏颇 |
| **合计** | 90s | 均值 256 | **330–367** | — | 留 ≈ 7.6s 跨屏与回合切分停顿 |

> 规则：每轮对比里，方案 A 与方案 B 的中文字数差必须 **≤ 6 字**，防止字数倾斜在潜意识里制造偏袒感。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 同条件定锚 | 同样预算、同一套测试工程、二十五度室温，今天只看实测数据，不谈情怀。 | Same budget, same project, twenty-five degrees ambient—only measured data today. | 干脆开场 |
| 2 | 00:12.0 | 第一轮报幕 | 第一轮，连续高负载吞吐速度。 | Round one: sustained high-load throughput. | `[ROUND_HEADER]` |
| 3 | 00:15.2 | 左屏 A | 左侧方案 A 跑完全程耗时四十二秒，峰值功耗稳定在六十五瓦。 | Option A on the left finishes in 42 seconds, holding 65 watts peak. | `[SIDE_A_CUE]` |
| 4 | 00:22.4 | 右屏 B | 右侧方案 B 耗时三十七秒，快了百分之十二，但风扇噪音抬高了六分贝。 | Option B finishes in 37 seconds—twelve percent faster, yet six decibels louder. | `[SIDE_B_CUE]` |
| 5 | 00:32.0 | 第二轮报幕 | 第二轮，弱光边缘细节与色彩还原。 | Round two: low-light edge detail and color accuracy. | `[ROUND_HEADER]` |
| 6 | 00:35.2 | 左屏 A | 放大百分之两百后，方案 A 暗部噪点更克制，高光过渡平滑。 | At two-hundred percent zoom, A keeps cleaner shadows and smoother roll-off. | `[SIDE_A_CUE]` |
| 7 | 00:43.0 | 右屏 B | 方案 B 锐度更高、第一眼更抓人，但高对比边缘出现轻微紫边。 | B looks sharper at first glance, yet shows faint fringing on high-contrast edges. | `[SIDE_B_CUE]` |
| 8 | 00:52.0 | 第三轮报幕 | 第三轮，三十分钟长时热稳定性。 | Round three: thirty-minute thermal stability. | `[ROUND_HEADER]` |
| 9 | 00:55.5 | 压力揭示 | 第二十分钟后，方案 B 触发降频，成绩与方案 A 彻底拉平。 | Past minute twenty, B throttles down and ties A in steady output. | `[PAUSE_500MS]` |
| 10 | 01:12.0 | 选型分流 | 结论很清楚：需要静音与长时稳态，选方案 A；追求短时爆发与极限速度，选方案 B。 | Clear split: pick A for quiet sustained work; pick B for short burst speed. | `[VERDICT_SPLIT]` |
| 11 | 01:26.8 | 汇总标识 | — | — | 数据看板钟音标识 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

对比拆解依靠“对仗平衡 + 跨屏清晰分隔”实现极低听觉摩擦：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 回合标题 | 8–12 字 | 切换测评维度卡片 | 否，后停 200ms |
| A 屏实测 | 20–26 字 | 先结果、后代价 | 逗号停 180ms |
| B 屏实测 | 20–26 字（与 A 差 ≤ 6 字） | 先差值、后权衡 | 切屏前强制 240ms |
| 分流结论 | 22–28 字（分号对称） | 直接给决策条件 | 分号停 320ms |

**禁忌**：用"吊打/完爆/碾压"等情绪词替代百分比与物理量；在切到右屏 B 时忘记说出“右侧/方案 B”导致只听音频的人迷路。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 数值前微停 | 100ms | 8 | 0.80s |
| 回合报幕停顿 | 200ms | 3 | 0.60s |
| A→B 跨屏切镜停 | 240–280ms | 4 | ≈ 1.04s |
| 回合结束切卡 | 520–600ms | 4 | ≈ 2.24s |
| 句间换气 | 320–380ms | 8 | ≈ 2.80s |

与配乐对齐：贴合 `beatgrid_37` 90 秒三幕科技硬件评测网格，每一轮 `[ROUND_HEADER]` 对齐 20 秒大节拍锚点，并配合清脆 UI 切换短音效标注 A/B 屏切换。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 16:9 套用科技极客终端等宽样式（`preset_28`），单行 ≤ 20 汉字；当播报 `[SIDE_A_CUE]` 时左上角青色边框微亮，`[SIDE_B_CUE]` 时右上角琥珀边框微亮。
2. 所有实测数值采用阿拉伯数字 + 标准单位（`42s`、`65W`、`+6 dB`），与画面底栏实时评分条同帧弹出。
3. 英文副字幕 ≤ 44 字符/行，始终明确标注 `Option A` / `Option B`。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_08_科技硬件发布人声槽混音_TechKeynoteVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`
- **四轨分轨（`dialogue_voice_pocket` 精密节拍衬底）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json`
- **空间 IR（干爽播音室 0.50s，wet 0.08）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **环境底噪（阳光工作室极低底噪 −40 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_31_sunlit_art_loft_studio_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_28_科技极客终端等宽_16x9.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_37_横屏九十秒三幕科技硬件评测_TechHardware3ActReview_90s_16x9.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_36_数据看板疾速钟音汇总_DataDashboardRapidChimeSummaryCue.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav" \
  -filter_complex "[0]highpass=f=90,equalizer=f=2600:t=q:w=1.3:g=1.8[e];[e][1]afir=dry=10:wet=2[w];[e][w]amix=2:weights='1 0.08',loudnorm=I=-15.0:TP=-1.5:LRA=6" \
  vo_ab_teardown.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+3%" pitch="+0st">第一轮，<break time="200ms"/>连续高负载吞吐速度。</prosody>
<break time="240ms"/><prosody rate="+3%" pitch="+0st">左侧方案 A 耗时<break time="100ms"/>四十二秒，峰值功耗六十五瓦。</prosody>
<break time="240ms"/><prosody rate="+3%" pitch="-0.6st">右侧方案 B 耗时<break time="100ms"/>三十七秒，但风扇噪音抬高六分贝。</prosody>
<break time="520ms"/><prosody rate="-3%" pitch="-0.5st">需要静音稳态选 A；<break time="320ms"/>追求短时爆发选 B。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 三轮实测中 A/B 字数对称（差值 ≤ 6 字），无拉踩情绪化词汇
- [ ] A→B 跨屏切镜处强制 ≥ 240ms 停顿并伴随声像/画面高亮同步
- [ ] 结尾提供明确的分场景选型矩阵，而非单一主观排名
- [ ] 人声积分响度 −15.0 LUFS ±0.8，真峰值 ≤ −1.5 dBTP
