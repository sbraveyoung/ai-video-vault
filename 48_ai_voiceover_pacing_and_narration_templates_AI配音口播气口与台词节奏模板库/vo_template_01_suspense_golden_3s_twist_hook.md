# VO-01 悬疑黄金三秒反转口播 / Suspense Golden-3s Twist Hook Narration

> **画幅** 9:16 · **时长** 45s · **整体语速** 255–285 CPM（中文字/分）/ 150–170 WPM（英文词/分）· **声线** 中低音男/女旁白均可，冷、近、克制，不用夸张综艺腔
> **适用**：都市悬疑短剧开场、反转类剧情号、"你绝对想不到"式钩子口播。本模板只规定节奏、气口与提示标记，文本均为原创占位句，可整句替换。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 270 CPM | SSML `rate="+8%"`（以 250 CPM 为 100%） |
| 基础音高 | 比自然音域低 1.5 半音 | `pitch="-1.5st"` |
| 能量曲线 | 0–3s 高压 → 3–30s 平稳压低 → 30–40s 爆点 → 40–45s 收冷 | 用 `[EMPHASIS_UP]` 只在 3 个锚点出现 |
| 气息 | 吸气声保留但压低 12 dB，制造"贴耳"感 | 呼吸不删，过 `-35 dB` 门限 |
| 句尾 | 一律下沉（降调），禁止上扬疑问腔，反问句除外 | `<prosody pitch="-2st">` 包句尾 2 字 |

**标记语义**：`[PAUSE_xxxMS]` 精确静音；`[BREATH_IN]` 留 220ms 吸气位；`[EMPHASIS_UP]` 下一词组 +2st、+3 dB；`[DROP_TO_WHISPER_PACE]` 语速降到 190 CPM、音量 −6 dB、气声比例上升；`[TWIST_SILENCE_1200MS]` 反转前绝对静默（BGM 同步 duck 到 −30 dB）。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| H 钩子 | 0.0–3.0s | 300 | 13–15 | 175 | 一句话抛出矛盾，无铺垫 |
| S 铺陈 | 3.0–14.0s | 265 | 44–48 | 155 | 交代时间/地点/物件 |
| C 线索 | 14.0–28.0s | 255 | 55–60 | 150 | 三个线索，每条一口气 |
| W 压低 | 28.0–33.0s | 190 | 14–16 | 115 | `[DROP_TO_WHISPER_PACE]` |
| T 反转 | 33.0–40.0s | 285 | 24–28 | 165 | 静默后爆出真相 |
| E 收尾 | 40.0–45.0s | 220 | 12–15 | 130 | 留下钩子问题 |
| **合计** | 45s | 均值 258 | **162–182** | — | 留 ≈ 4.2s 纯停顿 |

> 规则：总字数超过 182 字必须删句，不允许靠提速塞字；超速会让 TTS 吞字、观众读不完字幕。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 冷开 | 这扇门，十二年没人开过。 | This door stayed shut for twelve years. | `[EMPHASIS_UP]`十二年 |
| 2 | 00:02.4 | 停 | — | — | `[PAUSE_350MS]` |
| 3 | 00:02.8 | 钩子二 | 直到今晚，它自己亮了灯。 | Until tonight — the light came on. | 句尾降调 |
| 4 | 00:05.6 | 铺陈 | 凌晨两点零七分，走廊尽头只剩雨声。 | 2:07 a.m. Only rain at the end of the hall. | `[BREATH_IN]` |
| 5 | 00:09.5 | 物件 | 桌上一封信，封口的火漆还是热的。 | A letter. The wax seal still warm. | `[PAUSE_350MS]` |
| 6 | 00:14.0 | 线索 1 | 第一，信上的日期，是明天。 | One: the letter is dated tomorrow. | "第一"后 `[PAUSE_150MS]` |
| 7 | 00:18.6 | 线索 2 | 第二，钟停在两点零七，和现在分秒不差。 | Two: the clock stopped at 2:07. Exactly now. | `[EMPHASIS_UP]`分秒不差 |
| 8 | 00:23.4 | 线索 3 | 第三，门锁是从里面扣上的。 | Three: it was locked from the inside. | 句后 `[PAUSE_600MS]` |
| 9 | 00:28.0 | 压低 | 也就是说……屋里，一直有人。 | Which means… someone never left. | `[DROP_TO_WHISPER_PACE]` |
| 10 | 00:32.0 | 反转静默 | — | — | `[TWIST_SILENCE_1200MS]` |
| 11 | 00:33.2 | 反转 | 可登记簿上写着：这间房，从来没有住过任何人。 | But the ledger says: no one ever stayed here. | `[EMPHASIS_UP]`从来没有 |
| 12 | 00:38.6 | 停 | — | — | `[PAUSE_600MS]` |
| 13 | 00:40.0 | 收钩 | 那么，灯是谁开的？ | So who turned on the light? | 唯一允许上扬 |
| 14 | 00:43.5 | 尾声标识 | — | — | 声音标识进入 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

悬疑钩子靠"短—短—长—极短"的不对称制造压迫感：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 钩子句 | 8–12 字 | 抛矛盾 | 否，整句一口气 |
| 铺陈句 | 14–18 字 | 建立空间 | 可在逗号处换气 |
| 线索句 | 12–20 字，以序号起头 | 计数推进 | 序号后强制 150ms |
| 压低句 | 6–10 字 + 省略号 | 降温 | 省略号 = 450ms |
| 反转句 | 18–24 字（全片最长） | 信息爆破 | 冒号后 200ms |
| 收钩句 | 6–9 字问句 | 留悬念 | 否 |

**禁忌**：连续三句同长度；两个 `[EMPHASIS_UP]` 间隔小于 6 秒（重音疲劳）。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 120–160ms | 9 | ≈ 1.3s |
| 句号 | 300–380ms | 8 | ≈ 2.7s |
| 段落换气 | 550–650ms | 3 | ≈ 1.8s |
| 反转静默 | 1200ms | 1 | 1.2s |

停顿与配乐对齐：反转静默开始点应落在 BGM 的一个小节线上，静默结束（反转句第一字）落在下一拍的重拍，可直接读取下方 beatgrid 的 `beats` 时间戳吸附。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 9:16 单行 ≤ 12 汉字，超出在语义停顿处拆两行，**绝不拆词组**（"分秒不差"不可拆）。
2. 每条字幕最短 0.8s、最长 3.2s；反转句拆为"可登记簿上写着："+"这间房，从来没有住过任何人。"两条。
3. `[EMPHASIS_UP]` 对应词套红色高亮样式；静默期间字幕清空，制造"黑屏无字"窒息感。
4. 英文副字幕 ≤ 38 字符/行，与中文同进同出，不做逐词卡拉 OK。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS 预挖 1–3.5 kHz）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_01_都市悬疑人声槽混音_UrbanSuspenseVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_01_都市悬疑成套配乐包_UrbanSuspenseKit.json`
- **四轨分轨（读取 `dialogue_voice_pocket` 状态：lead_melody 静音、pad −4 dB、drums −3.5 dB）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json`
- **空间 IR（afir 卷积，干湿 0.18）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_07_悬疑惊悚红黑冲击标题_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_25_四十五秒短剧悬念绝杀_ShortDramaCliffhanger_45s_9x16.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_12_黑色电影颤音琴悬念刺音_NoirVibraphoneSuspenseSting.wav`

```bash
ffmpeg -i vo_dry.wav -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav" \
  -filter_complex "[0][1]afir=dry=10:wet=2[w];[0][w]amix=2:weights='1 0.18'" vo_room.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+12%" pitch="-1.5st">这扇门，<emphasis level="strong">十二年</emphasis>没人开过。</prosody>
<break time="350ms"/><prosody rate="+8%">直到今晚，它自己亮了灯。</prosody>
<break time="1200ms"/><prosody rate="+14%" volume="+3dB">可登记簿上写着：这间房，从来没有住过任何人。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 前 3 秒内完成第一个矛盾陈述，首字距 0s ≤ 0.15s
- [ ] 人声积分响度 −15 LUFS ±1，BGM 人声段 duck ≥ 9 dB
- [ ] 反转静默期间无任何音乐尾音拖入
- [ ] 全片 `[EMPHASIS_UP]` ≤ 4 次，字幕与音频偏移 ≤ 80ms
