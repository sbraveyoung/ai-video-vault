# VO-27 商业案例成败复盘四段法 / Business Case Rise-and-Fall Four-Part Review

> **画幅** 16:9 · **时长** 240s · **整体语速** 245–275 CPM / 145–160 WPM · **声线** 理性、犀利、有洞察力的商业评论员中音；陈述事实时克制，下判断时笃定，但始终对事不对人
> **适用**：企业兴衰、产品成败、商业模式复盘中视频。四段法 = **高光 → 隐患 → 转折 → 教训**。示例为**虚构公司"晨灯科技"**；若复盘真实企业，必须基于公开可查资料、避免诽谤性推断、不构成投资建议。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 260 CPM | `rate="+4%"` |
| 音高 | 高光段 +0.5st，转折段 −1.5st | 按段落切换 |
| 情绪曲线 | 兴奋 → 疑虑 → 沉重 → 冷静 | 四段音高呈"∩"形 |
| 判断句 | 观点句前置"复盘来看" | `[VERDICT]` |
| 数字 | 关键财务/用户数据放慢 | `[DATA_READ]` |

**标记**：`[RISE_ENERGY]` 高光段整体 +2 dB、+5% 速；`[CRACK_HINT]` 隐患埋点句，句尾留 500ms 让观众"察觉"；`[FALL_TURN]` 转折句前 1000ms 静默；`[VERDICT]` 结论句降速 10%、重音落在动词；`[PAUSE_xxxMS]`。

---

## 2. 四段语速预算 / Four-Part Speed Budget

| 段 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 引 · 悬念 | 0–20s | 265 | 86–89 | 先给结局反差 |
| 一 · 高光 | 20–75s | 275 | 248–253 | 增长、融资、口碑 |
| 二 · 隐患 | 75–130s | 255 | 230–235 | 被忽视的三个信号 |
| 三 · 转折 | 130–190s | 245 | 240–246 | 一个决策引发连锁 |
| 四 · 教训 | 190–240s | 235 | 192–197 | 三条可迁移教训 |
| **合计** | 240s | 均 254 | **996–1020** | 停顿 ≈ 17s |

---

## 3. 段落节拍结构 / Part Beat Map

| # | 时间码 | 段.拍 | 原创占位台词骨架 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 引 | 三年，从零做到行业第一；又用了十一个月，从第一走到清算。 | Three years to No.1; eleven months to liquidation. | 对比句 |
| 2 | 00:10 | 引 | 今天我们用四段法，复盘"晨灯科技"的起落。 | Four parts to review Morning Lamp Tech. | 虚构公司 |
| 3 | 00:20 | 一 | [RISE_ENERGY]它做的是智能台灯，第一年卖出 [DATA_1] 台。 | Smart lamps: [DATA_1] units in year one. | `[RISE_ENERGY]` |
| 4 | 00:40 | 一 | 用户评价里出现最多的词是："它懂我。" | The most common review: "It gets me." | 引号 |
| 5 | 01:00 | 一 | 第二年，估值翻了 [DATA_2] 倍，所有人都在问：下一步做什么？ | Year two: valuation ×[DATA_2]. Everyone asked: what's next? | 问句 |
| 6 | 01:15 | 二 | 但如果回头看，隐患在高光时就已经出现。 | Looking back, cracks showed at the peak. | `[LOGIC_PIVOT]` |
| 7 | 01:25 | 二 | 信号一：退货率悄悄从 [DATA_3] 涨到了 [DATA_4]。[CRACK_HINT] | Signal one: returns crept from [DATA_3] to [DATA_4]. | `[CRACK_HINT]` |
| 8 | 01:45 | 二 | 信号二：研发团队一半人，被调去做新品类。[CRACK_HINT] | Signal two: half of R&D moved to new categories. | `[CRACK_HINT]` |
| 9 | 02:05 | 二 | 信号三：客服电话的平均等待，超过了二十分钟。[CRACK_HINT] | Signal three: support wait times over twenty minutes. | `[CRACK_HINT]` |
| 10 | 02:10 | 三 | — | — | `[FALL_TURN]` |
| 11 | 02:11 | 三 | 真正的转折，是一个看似漂亮的决定：一年内铺开十个新品类。 | The turn: a shiny decision — ten new categories in a year. | −1.5st |
| 12 | 02:40 | 三 | 现金流被拉长，供应商开始催款，老用户开始离开。 | Cash stretched, suppliers pressed, loyal users left. | 三连递进 |
| 13 | 03:10 | 四 | 复盘来看，有三条教训值得记住。 | Three lessons stand out. | `[VERDICT]` |
| 14 | 03:20 | 四 | 第一，增长掩盖问题，但不会消灭问题。 | One: growth hides problems; it doesn't kill them. | `[VERDICT]` |
| 15 | 03:45 | 四 | 第三，最贵的扩张，是离开你最懂的用户。 | Three: the costliest expansion is leaving your best-known users. | `[SLOW_DOWN_85]` |

---

## 4. 句长节奏表 / Sentence Rhythm

| 段 | 平均句长 | 节奏特征 | 规则 |
| :--- | :--- | :--- | :--- |
| 引 | 24–28 字 | 对比长句 | 两组数字反差 |
| 高光 | 16–22 字 | 短促、上扬 | 每句含一个正面数据 |
| 隐患 | "信号 N：" + 14–20 字 | 平行体 + 句尾留白 | 三句结构一致 |
| 转折 | 20–30 字 | 长句 + 三连递进 | 递进三项各 4–6 字 |
| 教训 | "第 N，" + 12–20 字 | 对仗、可截图 | 每条 ≤ 20 字 |

复盘评论红线：**对事不对人**，不评价真实个人品行；推断用"可能""从公开信息看"限定。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 140–180ms | 50 | ≈ 8.0s |
| 句号 | 280–340ms | 38 | ≈ 11.4s（与吸气重叠） |
| 隐患埋点 | 500ms | 3 | 1.5s |
| 转折静默 | 1000ms | 1 | 1.0s |
| 段间 | 800ms | 4 | 3.2s |

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 18 字，商业财经数据高亮标尺样式；高光段数据绿色，隐患段数据琥珀色（按平台习惯统一）。
2. 四段各配段落标签："高光 / 隐患 / 转折 / 教训"，常驻左上角。
3. 三个隐患信号以清单形式逐条累积，转折句出现时清单整体变暗。
4. 英文副字幕 ≤ 42 字符/行；公司名保持虚构名拼写。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_01_都市悬疑人声槽混音_UrbanSuspenseVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_01_都市悬疑成套配乐包_UrbanSuspenseKit.json`
- **四轨分轨（96 BPM / Dm；高光 `intro_hook`，隐患 `dialogue_voice_pocket`，转折 `tension_build`，教训 `outro_resolve`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json`
- **空间 IR（钢制金库 2.10s，wet 0.04，仅给转折段加冷感）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_10_steel_bank_vault_2.10s.wav`
- **底噪（黄昏屋顶停机坪，−34 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_20_rooftop_helipad_twilight_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_31_商业财经数据高亮标尺_16x9.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_35_横屏四十五秒探案悬念终章_NoirCrimeCliffhanger_45s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_17_戏剧金库重门闭合余震_DramaticVaultSlamResonantResolve.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+9%" pitch="+0.5st" volume="+2dB">它做的是智能台灯，第一年卖出 [DATA_1] 台。</prosody>
<prosody rate="+4%">信号一：退货率悄悄从 [DATA_3] 涨到了 [DATA_4]。</prosody><break time="500ms"/>
<break time="1000ms"/><prosody rate="-2%" pitch="-1.5st">真正的转折，是一个看似漂亮的决定。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 四段时长比例约 1 : 2.3 : 2.3 : 2.5 : 2
- [ ] 真实企业复盘时资料可查、无诽谤推断
- [ ] 人声 −15 LUFS，BGM duck 11 dB
- [ ] 三条教训均 ≤ 20 字、可独立截图
