# VO-40 烹饪工艺分步实操口播节奏 / Culinary Craft Step-by-Step Narration Cadence

> **画幅** 9:16 · **时长** 60s · **整体语速** 235–265 CPM（中文字/分）/ 142–160 WPM（英文词/分）· **声线** 明快温暖生活化中音，干脆利落不油腻；关键在“人声开口给指令、人声停顿让切菜/滋啦油响/沸腾声钻出来”
> **适用**：食谱教学、手冲咖啡参数拆解、烘焙工艺分步操作等 9:16 实操短视频。本模板采用**“参数前置 + 动作留声孔 + 失败避坑点”**结构，严格区别于抒情纪录片旁白。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 250 CPM | SSML `rate="+0%"`（以 250 CPM 为 100%） |
| 基础音高 | 比自然音域高 0.5 半音（清亮有干劲） | `pitch="+0.5st"` |
| 能量曲线 | 成品钩子明亮 → 备料干脆 → 火候/克重稳准 → 避坑提醒加亮 → 出锅满足收尾 | 步骤编号轻微上扬，克重与温度平准吐清 |
| 动效声孔 | 每完成一个物理动作立刻空出 800ms `[FOLEY_POCKET_800MS]` | 绝不在油锅滋啦、刀切砧板或水柱冲煮声上全程叠满人声 |
| 句尾 | 干脆俐落，不拖尾音 | 动词落拍清脆 |

**标记语义**：`[STEP_TAG]` 步骤编号锚点（第一步/第二步，后停 160ms）；`[RATIO_CLEAR]` 克重、水温、时长三要素慢 10% 播报；`[FOLEY_POCKET_800MS]` 留给真实厨房/冲煮环境音效的 800ms 语音孔洞（BGM 同步 −6 dB）；`[PITFALL_PING]` 易翻车细节的轻快提醒重音。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| H 成品与痛点 | 0.0–6.0s | 265 | 22–26 | 158 | 一句话给出结果标准（外脆内嫩/不苦不涩） |
| S1 备料配比 | 6.0–18.0s | 242 | 40–45 | 146 | `[RATIO_CLEAR]` 交代 3 个核心克重/温度 |
| S2 关键火候 | 18.0–36.0s | 252 | 56–64 | 152 | 2 次 `[FOLEY_POCKET_800MS]` 放食材音效 |
| S3 避坑收汁 | 36.0–51.0s | 248 | 48–54 | 148 | 指出最常见翻车点 `[PITFALL_PING]` |
| E 出锅总结 | 51.0–60.0s | 235 | 24–28 | 140 | 复述一条记忆口诀 + 成品特写留白 |
| **合计** | 60s | 均值 248 | **190–217** | — | 留 ≈ 7.8s 食材声孔与换气 |

> 规则：每个步骤只讲 **1 个动作 + 1 个感官判断标准**（如“冒泡变密/边缘微焦”），禁止在 10 秒内报超过 4 种调料克重。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 成品钩子 | 想把一杯手冲做得清甜不涩，关键全在前四十秒的闷蒸。 | For a sweet, clean pour-over, the first forty seconds of bloom decide it all. | 亮起 265 CPM |
| 2 | 00:06.0 | 步骤一配比 | 第一步，十五克中浅烘豆，配九十二度热水，粉水比一比十五。 | Step one: fifteen grams medium-light roast, ninety-two degrees, one-to-fifteen ratio. | `[STEP_TAG]` + `[RATIO_CLEAR]` |
| 3 | 00:14.2 | 研磨声孔 | — | — | `[FOLEY_POCKET_800MS]` 磨豆/滤纸声 |
| 4 | 00:15.2 | 润湿滤纸 | 先用热水润湿滤纸并温杯，把多余积水彻底倒干。 | Rinse the filter and warm the server, then empty the water completely. | `[PAUSE_300MS]` |
| 5 | 00:21.5 | 步骤二闷蒸 | 第二步，中心轻注三十克水，让粉层完整鼓起一个圆顶。 | Step two: pour thirty grams gently at the center until the bed domes. | `[STEP_TAG]` + `[RATIO_CLEAR]` |
| 6 | 00:29.0 | 滴滤声孔 | — | — | `[FOLEY_POCKET_800MS]` 水流与气泡声 |
| 7 | 00:30.0 | 步骤三绕圈 | 第三步，分段缓慢绕圈，把水位稳在滤杯中段，不要冲刷杯壁。 | Step three: pour in slow spirals, keeping water mid-cone off the paper wall. | `[PITFALL_PING]` 不要冲刷杯壁 |
| 8 | 00:39.5 | 避坑标准 | 千万别等到液面完全抽干再续水，否则尾段杂味会瞬间放大。 | Never let the bed drain dry between pours, or astringency spikes. | `[PITFALL_PING]` |
| 9 | 00:47.0 | 出锅声孔 | — | — | `[FOLEY_POCKET_800MS]` 倒入玻璃杯声 |
| 10 | 00:51.0 | 记忆口诀 | 记住九十二度、两分钟落杯，在家也能稳定复刻干净果酸。 | Ninety-two degrees and two minutes flat—repeatable bright sweetness at home. | 暖收 235 CPM |
| 11 | 00:57.5 | 尾声标识 | — | — | 暖咖电钢大七和弦 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

实操工艺口播依赖"口令式短头 + 标准操作中句 + 声孔停顿"的模块化节拍：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 步骤口令 | 3–4 字（第一步） | 锚定操作阶段 | 否，强制停 160ms |
| 参数播报 | 15–22 字 | 报出温度/克重/时间 | 参数逗号停 200ms |
| 避坑警示 | 18–24 字 | 指出错误后果 | 逗号停 220ms |
| 记忆口诀 | 16–20 字 | 便于观众收藏复查 | 顿号停 140ms |

**禁忌**：用"适量/少许/凭感觉"替代具体数值或视觉状态；在声孔期间仍塞入冗余语气词（"哇好香啊"）。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 步骤标签停 | 160ms | 4 | 0.64s |
| 参数间逗号 | 200ms | 8 | 1.60s |
| 句号换气 | 320–380ms | 7 | ≈ 2.45s |
| 食材音效声孔 | 800–1000ms | 3 | ≈ 2.70s |

与配乐对齐：贴合 `beatgrid_07` 124 BPM 轻快四拍网格，每次步骤编号与食材落锅/注水声孔精准对齐小节起拍，保持清爽明快的观看体感。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 9:16 套用治愈系奶油柔和微阴影样式（`preset_06`），单行 ≤ 13 汉字；左上角常驻小胶囊标签实时显示当前参数（如 `15g · 92°C · 1:15`）。
2. `[PITFALL_PING]` 避坑句改用琥珀红提醒色高亮动词（"不要冲刷杯壁"）。
3. `[FOLEY_POCKET_800MS]` 期间关闭主字幕，让画面里的蒸汽、粉层鼓包或焦糖色泽完整展示。
4. 英文副字幕 ≤ 38 字符/行，度量衡规范标注（`15 g`, `92 °C`, `1:15`）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_15_治愈咖啡馆Vlog人声槽混音_CozyCafeVlogVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_15_治愈咖啡馆Vlog成套配乐包_CozyCafeVlogKit.json`
- **四轨分轨（`dialogue_voice_pocket` 保持轻木吉他律动）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_06_cozy_acoustic_healing.json`
- **空间 IR（现代家居 0.65s，wet 0.10 贴近真实厨房）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav`
- **环境底噪（大理石厨房微氛围 −34 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_08_marble_kitchen_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_06_治愈系奶油柔和微阴影_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_07_抖音124BPM四拍潮流种草节奏_Pop124FourOnFloor_30s_9x16.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_44_暖咖电钢琴大七和弦收束_WarmCafeElectricPianoMajor7thResolve.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav" \
  -filter_complex "[0]highpass=f=90,equalizer=f=4200:t=q:w=1.5:g=1.5[b];[b][1]afir=dry=10:wet=2[w];[b][w]amix=2:weights='1 0.10',loudnorm=I=-14.5:TP=-1.5:LRA=6" \
  vo_culinary_step.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+4%" pitch="+0.5st">第一步，<break time="160ms"/><prosody rate="-8%">十五克中浅烘豆，配九十二度热水，粉水比一比十五。</prosody></prosody>
<break time="800ms"/><prosody rate="+0%" pitch="+0.5st">第三步，<break time="160ms"/>分段缓慢绕圈，<emphasis level="moderate">不要冲刷杯壁</emphasis>。</prosody>
<break time="800ms"/><prosody rate="-5%" pitch="+0.2st">记住九十二度、两分钟落杯，在家也能稳定复刻干净果酸。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 全片至少预留 3 处 ≥ 800ms 的厨房/冲煮音效声孔，无全程话痨压底
- [ ] 每个温度、克重与时长参数均有屏幕同步角标呼应
- [ ] 人声积分响度 −14.5 LUFS ±0.8，明亮清晰无刺耳高频齿音
- [ ] 结尾 10 秒给出可复述的一句话记忆口诀
