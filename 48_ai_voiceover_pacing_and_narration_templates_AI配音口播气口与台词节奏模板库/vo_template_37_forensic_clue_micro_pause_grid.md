# VO-37 物证微距线索微停顿时间网格 / Forensic Clue Reveal Micro-Pause Structure

> **画幅** 9:16 · **时长** 45s · **整体语速** 230–255 CPM（中文字/分）/ 138–154 WPM（英文词/分）· **声线** 极干冷临床观察旁白，无情绪起伏、咬字锋利如手术刀，全靠三级微停顿切出推理节奏
> **适用**：刑侦推演微距物证图卡、密室时间线排错、悬疑档案逐项核验。区别于整体讲述型卷宗，本模板精确规定 **150ms（标点锁词）/ 320ms（镜头切特写）/ 700ms（矛盾浮现）** 三级微停顿标尺。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 242 CPM | SSML `rate="-3%"`（以 250 CPM 为 100%） |
| 基础音高 | 比自然音域低 1.2 半音 | `pitch="-1.2st"` |
| 能量曲线 | 全片近乎平直（LRA 4.5 LU），仅用停顿而非嘶吼制造张力 | 严禁提高音量，改用微停顿前后对比突出物证词 |
| 口腔干度 | 近场干声 + 极低审讯室混响（wet 0.10），高通 100 Hz | 剔除温暖低频胸腔共振，强化 3.2 kHz 清晰度 |
| 句尾 | 干脆断尾，不做拖腔 | 每个物证编号后精确停 150ms |

**标记语义**：`[MICRO_150MS]` 一级微停顿（物证编号与时间点之间，制造打字机机械感）；`[CUT_320MS]` 二级微停顿（等待微距特写定格再报特征）；`[CONFLICT_700MS]` 三级微停顿（抛出与常规供词矛盾的物理细节后，留给观众 0.7 秒自行反应）；`[ELIMINATE_CLIP]` 排除某条假设时的短促利落收束。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| T 时间锚定 | 0.0–6.0s | 250 | 20–23 | 150 | 报出地点与封存时间点 |
| E1 物证一号 | 6.0–16.0s | 240 | 32–36 | 144 | 微距细节 + `[MICRO_150MS]` 标尺 |
| E2 物证二号 | 16.0–27.0s | 238 | 36–40 | 142 | 叠入反向时间矛盾 `[CONFLICT_700MS]` |
| E3 排除推理 | 27.0–37.0s | 248 | 34–38 | 148 | 排除伪造路径 `[ELIMINATE_CLIP]` |
| R 唯一指向 | 37.0–45.0s | 228 | 22–26 | 136 | 锁定唯一物证缺口，不讲破案全貌 |
| **合计** | 45s | 均值 241 | **144–163** | — | 留 ≈ 6.9s 三级微停顿总和 |

> 规则：每条线索严格遵循“编号 → `[MICRO_150MS]` → 物理现象 → `[CUT_320MS]` → 反常推论 → `[CONFLICT_700MS]`”六步闭环，禁止跳步。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 封存坐标 | 二十三点十四分，现场封存三件物证，但其中一件不属于这里。 | 23:14. Three items sealed; one does not belong here. | `[MICRO_150MS]` 23:14 后 |
| 2 | 00:06.0 | 物证一 | 物证零一：门把手内侧，没有任何擦拭纤维。 | Item 01: inside door handle, zero wiping fibers. | `[MICRO_150MS]` + `[CUT_320MS]` |
| 3 | 00:11.2 | 推论一 | 说明离开的人，根本没碰过门锁。 | Whoever left never touched the latch. | `[CONFLICT_700MS]` |
| 4 | 00:16.0 | 物证二 | 物证零二：窗台灰尘厚两毫米，却印着一道向内的划痕。 | Item 02: two millimeters of sill dust, scored inward. | `[MICRO_150MS]` + `[CUT_320MS]` |
| 5 | 00:21.8 | 推论二 | 划痕边缘无风化，时间不到一小时。 | Crisp ridge, unweathered—under one hour old. | `[CONFLICT_700MS]` |
| 6 | 00:27.0 | 物证三 | 物证零三：停摆的机械怀表，表盘朝下压在碎玻璃之上。 | Item 03: stopped pocket watch, face down on top of shattered glass. | `[CUT_320MS]` |
| 7 | 00:32.8 | 排除项 | 玻璃先碎，表后落地，打斗假说直接排除。 | Glass broke first, watch fell after; struggle ruled out. | `[ELIMINATE_CLIP]` |
| 8 | 00:37.0 | 最终指向 | 唯一无法解释的，是怀表背壳上缺失的那半枚指纹。 | What remains unexplained is the half-print missing from the back case. | `[CONFLICT_700MS]` |
| 9 | 00:42.8 | 标识落幕 | — | — | 玻璃琴悬疑和弦进入 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

物证微停顿网格像节拍器扫描仪，强调极度克制的短分句对称：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 编号引词 | 4–5 字（物证零一） | 机械化切章标记 | 否，强制 `[MICRO_150MS]` |
| 物理实测 | 11–16 字 | 零形容词客观测量 | 逗号停 150ms |
| 矛盾结论 | 12–15 字 | 一刀切出物理推论 | 句后强制 `[CONFLICT_700MS]` |
| 排除句 | 14–18 字 | 两短分句斩断错误线 | 分句间停 180ms |

**禁忌**：在物证陈述中加入主观揣测词（"可怕的是/令人毛骨悚然"）；破坏三级停顿比例（三级停顿必须至少是二级停顿的 2 倍）。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 一级标尺微停 | 150ms | 9 | 1.35s |
| 二级切镜停顿 | 320ms | 6 | 1.92s |
| 三级矛盾留白 | 700ms | 4 | 2.80s |
| 尾声标识空隙 | 850ms | 1 | 0.85s |

与配乐对齐：读取 `beatgrid_04` 112 BPM 悬疑阶梯网格（每拍 535.7ms），将 `[CONFLICT_700MS]` 结束后的第一字精准踩在下个重拍，形成侦探核对证据的冷冽卡点。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 9:16 套用刑侦卷宗打字高亮样式（`preset_33`），单行 ≤ 12 汉字，物证编号前缀采用等宽标签体（`[E-01]`）。
2. `[MICRO_150MS]` 处字幕先弹出编号，150ms 后再逐字打出测量描述，与语音形成视觉敲击同步。
3. `[CONFLICT_700MS]` 期间文字保持静止驻留，在关键矛盾词上叠加浅红下划线（如“之上”“不到一小时”）。
4. 英文副字幕 ≤ 36 字符/行，保留电报体去冠词风格（`Glass broke first, watch fell after.`）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_12_悬疑探案推理人声槽混音_MysteryInvestigationVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_12_悬疑探案推理成套配乐包_MysteryInvestigationKit.json`
- **四轨分轨（`dialogue_voice_pocket` 留冷脉冲）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json`
- **空间 IR（审讯室水泥短混响 0.85s，wet 0.10）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav`
- **环境底噪（暗夜审讯室极微底噪 −36 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_04_noir_interrogation_room_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_33_刑侦卷宗打字高亮_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_04_都市悬疑112BPM短剧反转阶梯_UrbanSuspense112Stair_30s_9x16.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_15_幽秘玻璃琴悬疑和弦_HauntingGlassHarmonicaMysteryChord.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav" \
  -filter_complex "[0]highpass=f=100,equalizer=f=3200:t=q:w=1.2:g=2.5[c];[c][1]afir=dry=10:wet=2[w];[c][w]amix=2:weights='1 0.10',loudnorm=I=-15.0:TP=-1.5:LRA=5" \
  vo_forensic_grid.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-3%" pitch="-1.2st">物证零一：<break time="150ms"/>门把手内侧，<break time="150ms"/>没有任何擦拭纤维。</prosody>
<break time="320ms"/><prosody rate="-4%" pitch="-1.2st">说明离开的人，根本没碰过门锁。</prosody>
<break time="700ms"/><prosody rate="-2%" pitch="-1.2st">玻璃先碎，<break time="180ms"/>表后落地，<break time="180ms"/>打斗假说直接排除。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 三级微停顿（150ms / 320ms / 700ms）在波形上误差 ≤ 25ms
- [ ] 全片声压动态平稳（LRA ≤ 5.5 LU），无任何戏剧化吼叫或夸张升调
- [ ] 物证描述零情绪形容词，全为可验证空间/时间度量
- [ ] 人声积分响度 −15.0 LUFS ±0.8，真峰值 ≤ −1.5 dBTP
