# VO-33 年代古风悬疑冷开耳语口播 / Period Mystery Cold-Open Whisper Cadence

> **画幅** 9:16 · **时长** 45s · **整体语速** 195–225 CPM（中文字/分）/ 118–136 WPM（英文词/分）· **声线** 极近距离低沉气声旁白，克制如灯下密语，禁止戏曲腔与夸张抖颤
> **适用**：古风奇案、晚清民国宅院秘闻、文物疑案的冷开前 45 秒。核心技法是前 4 秒用耳语压低环境噪声，再借雨檐滴水与醒木骤停完成物证翻盘。本模板为纯结构韵律蓝图，不含录音或人物。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 210 CPM | SSML `rate="-16%"`（以 250 CPM 为 100%） |
| 基础音高 | 比自然音域低 2.0 半音 | `pitch="-2st"` |
| 能量曲线 | 0–5s 极低贴耳耳语 → 5–26s 匀速暗流 → 26–36s 骤紧逼问 → 36–45s 沉冷收束 | 仅 2 处 `[EMPHASIS_COLD]` 咬字不提音量 |
| 气声处理 | 6–9 kHz 空气感保留，齿音压限 −4 dB（De-Esser 7.2 kHz） | 吸气保留 260ms 但压在 −34 dBFS |
| 句尾 | 一律平收略沉，保留半拍残响进入古院混响 | 句尾 2 字 `rate="-22%" pitch="-2.5st"` |

**标记语义**：`[WHISPER_COLD_OPEN]` 语速 185 CPM、音量 −5 dB、近讲效应显著；`[RAIN_GAP_500MS]` 留给雨声底噪探头的 500ms 呼吸缝；`[EMPHASIS_COLD]` 不提高音量，仅拉长字长 15% 并加重辅音起音；`[CLAPPER_STOP_950MS]` 物证揭晓前的绝对静止（配乐切至 −32 dB，仅留古院混响自然尾音）。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| O 耳语冷开 | 0.0–5.0s | 185 | 13–15 | 112 | `[WHISPER_COLD_OPEN]` 禁句首寒暄 |
| S 院落定场 | 5.0–15.0s | 215 | 32–36 | 130 | 交代更漏、灯火、封条等器物 |
| C 秘闻递进 | 15.0–27.0s | 220 | 40–44 | 134 | 两条反常细节，每条后留雨隙 |
| P 静默蓄压 | 27.0–31.0s | 180 | 10–12 | 110 | 贴耳低问 + `[CLAPPER_STOP_950MS]` |
| R 物证翻盘 | 31.0–39.5s | 230 | 28–32 | 140 | 唯一提速段，点破时间/落款矛盾 |
| E 残响悬尾 | 39.5–45.0s | 190 | 11–14 | 115 | 半句留白交给醒木竖琴标识 |
| **合计** | 45s | 均值 208 | **134–153** | — | 留 ≈ 6.1s 纯气口与雨隙 |

> 规则：总字数严控 ≤ 153 字；耳语腔信息密度低、辅音拖尾长，超字数必须删形容词，绝不靠拉高语速破坏贴耳气压。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 耳语起 | 别点灯，听檐下的雨声。 | Do not light the lamp. Listen to the eaves. | `[WHISPER_COLD_OPEN]` |
| 2 | 00:04.2 | 雨隙 | — | — | `[RAIN_GAP_500MS]` |
| 3 | 00:04.7 | 器物定场 | 三更刚过，东厢房的铜锁却自己落了地。 | Past the third watch, the brass lock fell on its own. | `[BREATH_IN]` |
| 4 | 00:10.4 | 视觉特写 | 案上摊着半卷族谱，墨迹居然还没干透。 | Half a clan scroll lay open, its ink still wet. | `[PAUSE_400MS]` |
| 5 | 00:15.5 | 异象一 | 第一桩怪事，写字的狼毫，断在三年前。 | First oddity: the brush snapped three years ago. | `[EMPHASIS_COLD]`三年前 |
| 6 | 00:20.8 | 异象二 | 第二桩怪事，门槛外，一双湿脚印只进不出。 | Second: wet footprints crossed in, never out. | `[RAIN_GAP_500MS]` |
| 7 | 00:27.0 | 压低贴耳 | 你以为，屋里藏着偷书的贼？ | You think a thief hides inside? | `rate="-22%"` |
| 8 | 00:30.0 | 醒木骤停 | — | — | `[CLAPPER_STOP_950MS]` |
| 9 | 00:31.0 | 翻盘揭晓 | 翻到末页才看清：新添的那行名字，写的是守门人自己。 | On the last page, the fresh name belongs to the gatekeeper. | `[EMPHASIS_COLD]`守门人自己 |
| 10 | 00:38.5 | 沉停 | — | — | `[PAUSE_650MS]` |
| 11 | 00:39.5 | 悬尾 | 可今夜落锁的人，正是他。 | Yet he was the one who bolted the gate. | 句尾沉收 −2.5st |
| 12 | 00:43.2 | 声音标识 | — | — | 醒木竖琴标识进入 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

年代悬疑耳语强调"轻起—缓推—骤停—冷落"的呼吸张力：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 耳语冷开 | 8–11 字 | 降噪贴耳，强迫观众专注 | 否，逗号强制 240ms |
| 器物定场 | 15–19 字 | 建立空间与触觉材质 | 逗号处 200ms 轻换气 |
| 异象递进 | 14–18 字 | 枚举反常证据 | 序号后强制 180ms |
| 压低反问 | 9–12 字 | 误导常规判断 | 逗号处 320ms 悬停 |
| 翻盘句 | 20–24 字（全片最长） | 信息反转落锤 | 冒号后 260ms |
| 悬尾句 | 9–12 字 | 余韵留钩 | 否，慢吐末三字 |

**禁忌**：首句用"大家好/今天讲一个故事"；使用现代口语感叹词；耳语段音量高于 −18 LUFS 导致失去近场压迫。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 短逗号 | 180–240ms | 8 | ≈ 1.7s |
| 句号换气 | 380–450ms | 6 | ≈ 2.5s |
| 雨隙留白 | 500ms | 2 | 1.0s |
| 醒木骤停 | 950ms | 1 | 0.95s |

与配乐对齐：雨隙与醒木骤停点对齐 `beatgrid_26` 的小节换气拍；`40_/bundle_02` 在 0–5s 仅保留 `pad` 轨 −8 dB，5s 之后再切入 `dialogue_voice_pocket`。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 9:16 单行 ≤ 11 汉字，衬线体烫金或金墨卷轴样式，留足字间距（Tracking +1.5）。
2. 耳语冷开句单独居中略小 10% 字号，营造贴耳克制视觉；翻盘句恢复标准字号并高亮主语。
3. `[CLAPPER_STOP_950MS]` 期间彻底清屏，画面仅留慢推空镜或残烛微光。
4. 英文副字幕 ≤ 36 字符/行，避免古风生僻译词，用极简短句保冷峻感。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_04_古风宫廷权谋人声槽混音_AncientPalaceVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_04_古风宫廷权谋成套配乐包_AncientPalaceKit.json`
- **四轨分轨（`dialogue_voice_pocket` 声部避让）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json`
- **空间 IR（古院回廊 2.90s，干湿 0.14 保清晰度）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_15_ancient_palace_courtyard_2.90s.wav`
- **环境雨声底噪（红绸雨院 −30 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_16_red_silk_rainy_courtyard_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_20_古风金墨卷轴_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_26_四十五秒古风权谋反转_PalaceDramaTwist_45s_9x16.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_25_水墨卷轴醒木与竖琴_InkScrollWarmWoodenClapperHarp.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_15_ancient_palace_courtyard_2.90s.wav" \
  -filter_complex "[0]highpass=f=95,deesser=i=0.4:f=0.5[d];[d][1]afir=dry=10:wet=2[w];[d][w]amix=2:weights='1 0.14',loudnorm=I=-15.5:TP=-1.5:LRA=8" \
  vo_period_whisper.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-24%" pitch="-2st" volume="-5dB">别点灯，<break time="240ms"/>听檐下的雨声。</prosody>
<break time="500ms"/><prosody rate="-16%" pitch="-2st">三更刚过，东厢房的铜锁却自己落了地。</prosody>
<break time="950ms"/><prosody rate="-8%" pitch="-1.5st">翻到末页才看清：<break time="260ms"/>新添的那行名字，写的是<emphasis level="moderate">守门人自己</emphasis>。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 前 5 秒处于低音量贴耳状态，齿音经 7 kHz 去嘶声处理无刺耳感
- [ ] 古院 IR 湿比 ≤ 0.15，确保耳语辅音不被长混响糊化
- [ ] `[CLAPPER_STOP_950MS]` 前后配乐无突兀断刀，使用 120ms 淡出
- [ ] 全片字数 ≤ 153 字，人声积分响度 −15.5 LUFS ±1，真峰值 ≤ −1.5 dBTP
