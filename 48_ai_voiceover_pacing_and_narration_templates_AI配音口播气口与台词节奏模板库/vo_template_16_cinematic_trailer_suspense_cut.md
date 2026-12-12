# VO-16 电影感预告片悬念切分节奏 / Cinematic Trailer Suspense-Cut Narration

> **画幅** 9:16 · **时长** 45s · **整体语速** 碎片化：150–330 CPM 大幅变速 / 90–190 WPM · **声线** 低沉、浑厚、充满空间感的预告片旁白；短句、断句、留白，用沉默制造期待。避免模仿任何知名预告片配音演员的标志性声线
> **适用**：原创短剧 / 网剧 / 微电影的竖屏预告、悬念剪辑、"即将上线"宣发片。所有片名、角色、台词均为原创占位。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 无固定值，按幕切换 | 三档：慢 160 / 中 240 / 快 320 CPM |
| 音高 | −3 半音，胸腔共鸣最大化 | `pitch="-3st"`；100 Hz +2 dB |
| 空间 | 大混响 + 预延迟，制造"影院感" | 预告片是全库唯一允许 wet ≥ 0.15 的模板 |
| 句式 | 2–6 字碎片句为主 | 碎片之间配重击 / 闪白 |
| 情绪 | 克制 → 升压 → 爆裂 → 骤停 | 第三幕 `[SPEED_UP_115]` |

**标记**：`[HIT_GAP]` 碎片句后 400–700ms，用于放重击音效与闪切；`[RISER_UNDER]` 人声下方叠加爬升音效；`[CUT_TO_BLACK_1500MS]` 黑屏骤停（全片最长静默）；`[TITLE_SLAM]` 片名重读，字间 120ms；`[PAUSE_xxxMS]`。

---

## 2. 语速预算 / Speed Budget

| 幕 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 一 静 | 0–10s | 160 | 18–20 | 世界设定，碎句 |
| 二 起 | 10–22s | 240 | 32–34 | 冲突浮现 |
| 三 爆 | 22–33s | 320 | 36–38 | 快剪蒙太奇 |
| 骤停 | 33–34.5s | 0 | 0 | 黑屏 |
| 四 钩 | 34.5–40s | 200 | 12–14 | 最后一句悬念 |
| 片名 | 40–45s | 150 | 6–10 | 片名 + 日期 |
| **合计** | 45s | — | **104–116** | 静默/空隙 ≈ 11s（24%） |

预告片的"字少空多"是刻意的：**空隙占比 20–28%**，交给音效、配乐重击和画面闪切。

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 一 | 有一座城市， | There is a city | `[HIT_GAP]` 600ms |
| 2 | 00:02.4 | 一 | 从不下雨。 | where it never rains. | `[HIT_GAP]` 700ms |
| 3 | 00:05.0 | 一 | 直到那一天， | Until the day | `[PAUSE_350MS]` |
| 4 | 00:07.0 | 一 | 天空，开始倒数。 | the sky began to count down. | `[RISER_UNDER]` |
| 5 | 00:10.0 | 二 | 每个人的手腕上，都多了一串数字。 | Everyone woke with numbers on their wrist. | 中速 |
| 6 | 00:14.6 | 二 | 有人说，那是寿命。 | Some say it's a lifespan. | `[HIT_GAP]` 400ms |
| 7 | 00:17.6 | 二 | 有人说，那是倒计时。 | Some say a countdown. | `[HIT_GAP]` 400ms |
| 8 | 00:20.4 | 二 | 只有她知道—— | Only she knows— | 破折号拖 250ms |
| 9 | 00:22.0 | 三 | 那是一张地图。 | It's a map. | `[SPEED_UP_115]` `[EMPHASIS_UP]` |
| 10 | 00:24.0 | 三 | 追！跑！别回头！所有的门都在关闭！ | Run! Don't look back! Every door is closing! | 320 CPM，碎句连发 |
| 11 | 00:29.0 | 三 | 当最后一个数字归零—— | When the last number hits zero— | `[RISER_UNDER]` 顶点 |
| 12 | 00:33.0 | 骤停 | — | — | `[CUT_TO_BLACK_1500MS]` |
| 13 | 00:34.5 | 四 | 雨，会落下来吗？ | Will the rain finally fall? | `[DROP_TO_WHISPER_PACE]` |
| 14 | 00:40.0 | 片名 | 《[TITLE]》，[DATE]，敬请期待。 | [TITLE]. [DATE]. Coming soon. | `[TITLE_SLAM]` |

---

## 4. 句长节奏表 / Sentence Rhythm

| 幕 | 句长 | 节奏图形 | 规则 |
| :--- | :--- | :--- | :--- |
| 一 静 | 3–6 字 | ▪ ▪ ▪ ▪（等距碎片） | 每句后必有 `[HIT_GAP]` |
| 二 起 | 6–15 字 | ▪▪ ▪▪ ▪▪▪（成对出现） | "有人说"排比两次 |
| 三 爆 | 1–6 字连发 | ▪▪▪▪▪▪（密集） | 无停顿，靠音效切分 |
| 骤停 | 0 | ──── | 1.5s 绝对静音 |
| 四 钩 | 7 字问句 | ▪ | 唯一气声句 |
| 片名 | 片名 + 日期 | ▪ ▪ | 片名字间 120ms |

破折号"——"在预告片中代表**被画面打断**：TTS 实现为句尾元音截断 + 250ms 静音，后接重击。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 重击空隙 | 400–700ms | 6 | ≈ 3.3s |
| 破折号截断 | 250ms | 2 | 0.5s |
| 句号/逗号 | 200–350ms | 10 | ≈ 2.8s |
| 黑屏骤停 | 1500ms | 1 | 1.5s |

每个 `[HIT_GAP]` 的起点必须落在 beatgrid 的重拍上，重击音效 `sync_peak_sec` 对齐此点。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 一屏一碎句，字号大（≥ 画面宽 8%），居中；悬疑故障闪烁红白样式。
2. 第三幕连发句可不上字幕，或仅以 0.3s 闪字出现，避免阅读负担。
3. 黑屏骤停期间无字幕、无音乐、无音效。
4. 片名使用独立标题卡，不与口播字幕混用。英文副字幕全大写。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_16_史诗大片预告人声槽混音_EpicTrailerVoiceBed_60s.wav`
- **配套清单（重击 / 爬升 / 闪白音效）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_16_史诗大片预告成套配乐包_EpicTrailerKit.json`
- **四轨分轨（128 BPM / Em；一幕 `intro_hook` → 三幕 `climax_drop` → 片名 `outro_resolve`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_07_wuxia_epic_battle.json`
- **空间 IR（大教堂峡谷 4.20s，wet 0.16，预延迟 45ms）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_16_grand_cathedral_canyon_4.20s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_15_悬疑故障闪烁红白_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_25_四十五秒短剧悬念绝杀_ShortDramaCliffhanger_45s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_11_暗黑电影铜管转钢琴落幕_DarkCinematicBraaamToPianoResolve.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-36%" pitch="-3st">有一座城市，</prosody><break time="600ms"/>
<prosody rate="-36%" pitch="-3st">从不下雨。</prosody><break time="700ms"/>
<prosody rate="+28%" pitch="-2st">追！跑！别回头！所有的门都在关闭！</prosody>
<break time="1500ms"/><prosody rate="-20%" pitch="-3st" volume="-6dB">雨，会落下来吗？</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 空隙占比 20–28%；黑屏骤停总线 < −60 dBFS
- [ ] 大混响下辅音可懂：碎句 STOI ≥ 0.8
- [ ] 人声 −14 LUFS，重击峰值 ≤ −1.5 dBTP
- [ ] 片名与日期为占位，无真实影视 IP
