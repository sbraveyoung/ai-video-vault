# VO-02 古风宫斗冷峻旁白 / Palace Intrigue Cold Narration

> **画幅** 9:16 · **时长** 50s · **整体语速** 205–235 CPM / 120–140 WPM · **声线** 偏冷的中音旁白，字字落地，像史官念奏折；不用戏腔、不用拖长哭腔
> **适用**：宫廷权谋短剧前情提要、后宫人物关系揭示、"三句话讲清一场宫变"类竖屏旁白。台词全部为原创占位文本。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地参数 |
| :--- | :--- | :--- |
| 基础语速 | 220 CPM（比现代口播慢 15%） | `rate="-12%"` |
| 音高 | 自然音高 −1 半音，句中平直 | `pitch="-1st"`，禁用随机抑扬 |
| 咬字 | 四字格逐字清晰，入声字短促收 | 四字词内部不连读 |
| 句尾 | 平收或微降，不拖腔 | 句尾元音时长 ≤ 1.2 倍 |
| 情绪 | 冷静旁观，越是杀机越平静 | 关键处用 `[DROP_TO_WHISPER_PACE]` 而非加音量 |

**标记**：`[PAUSE_xxxMS]` 静音；`[HOLD_VOWEL]` 句尾元音延长 180ms；`[EMPHASIS_DOWN]` 下沉重音（−1st、+2 dB）——宫斗题材以"下压重音"为主，`[EMPHASIS_UP]` 全片最多 1 次。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | CPM | 汉字预算 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 卷首 | 0–5s | 210 | 15–17 | 时间+权力格局 |
| 人物 | 5–20s | 225 | 52–56 | 三方势力各一句 |
| 暗涌 | 20–34s | 230 | 50–54 | 一个物件牵出杀机 |
| 定局 | 34–44s | 200 | 30–33 | 静默后宣判 |
| 余韵 | 44–50s | 180 | 14–16 | 留白 + 锣声 |
| **合计** | 50s | 均 215 | **161–176** | 停顿约 4.8s |

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 卷首 | 承平十七年，冬。 | Winter, the seventeenth year of peace. | 逗号后 `[PAUSE_350MS]` |
| 2 | 00:02.2 | 格局 | 宫里的灯，一夜灭了三盏。 | Three palace lamps went dark in one night. | `[EMPHASIS_DOWN]`三盏 |
| 3 | 00:05.0 | 人物甲 | 东宫掌印，素来不言。 | The east-wing seal-keeper never speaks. | `[PAUSE_350MS]` |
| 4 | 00:09.6 | 人物乙 | 西殿新宠，笑里藏针。 | The new favorite smiles with a needle hidden. | 四字格逐字 |
| 5 | 00:14.4 | 人物丙 | 而真正执棋的人，此刻在佛堂抄经。 | The true player copies sutras in the shrine. | `[BREATH_IN]` 句前 |
| 6 | 00:20.0 | 物件 | 一盏赐下的安神汤，银针没有变色。 | A gifted calming broth. The silver pin stays clean. | `[PAUSE_600MS]` |
| 7 | 00:25.6 | 暗涌 | 可汤碗底下，压着半枚断玉。 | But under the bowl lies half a broken jade. | `[DROP_TO_WHISPER_PACE]` |
| 8 | 00:30.4 | 留白 | — | — | `[PAUSE_900MS]` |
| 9 | 00:31.3 | 连接 | 那是二十年前，先皇后的旧物。 | It belonged to the late empress, twenty years ago. | `[HOLD_VOWEL]`物 |
| 10 | 00:34.6 | 宣判前 | — | — | `[TWIST_SILENCE_1000MS]` |
| 11 | 00:35.6 | 定局 | 这一局，从一开始，就不是为了争宠。 | This game was never about favor. | `[EMPHASIS_DOWN]`不是 |
| 12 | 00:40.2 | 落锤 | 是为了，翻一桩旧案。 | It was to reopen an old case. | `[EMPHASIS_UP]`旧案（唯一一次） |
| 13 | 00:44.0 | 余韵 | 雪，还没停。 | The snow has not stopped. | 句后锣声 |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 结构 | 换气规则 |
| :--- | :--- | :--- | :--- |
| 卷首短句 | 4–7 | "时间，季节。" | 逗号处 350ms（古风逗号加长） |
| 对仗句 | 8 字（4+4） | 主语四字 + 评语四字 | 四字间 180ms |
| 叙事长句 | 12–16 | 转折连词起句 | 连词前换气 |
| 判词句 | 10–14 | "这一局，……，就……" | 每个逗号 220ms |
| 收束句 | 3–5 | 景物句 | 句后 ≥ 1.2s 留白 |

对仗句（人物甲/乙）必须**等长等速**，制造"棋盘对称感"；人物丙必须打破对称（加长到 14 字以上），暗示真正主角。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 200–260ms | 12 | ≈ 2.8s |
| 句号 | 400–480ms | 9 | ≈ 3.9s |
| 留白 | 900ms | 1 | 0.9s |
| 宣判静默 | 1000ms | 1 | 1.0s |

古风逗号普遍比现代口播长 80–100ms，这是"冷峻感"的主要来源，切勿在后期压缩静音。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 10 字；四字格成对出现时可合并一行"东宫掌印，素来不言"。
2. 年号/人物称谓首次出现可加 0.4s 小字注释，注释不念出。
3. 判词两句分两屏，第二屏"是为了，翻一桩旧案"停留 ≥ 2.0s。
4. 字幕用金墨卷轴样式，逐字显影速度匹配 220 CPM（每字约 270ms）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_04_古风宫廷权谋人声槽混音_AncientPalaceVoiceBed_60s.wav`
- **题材音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_04_古风宫廷权谋成套配乐包_AncientPalaceKit.json`
- **四轨分轨（80 BPM / Am 五声，`dialogue_voice_pocket` 状态铺人声）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json`
- **空间 IR（宫院 2.90s，wet 0.12，预延迟 25ms）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_15_ancient_palace_courtyard_2.90s.wav`
- **底噪（雨庭，−28 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_16_red_silk_rainy_courtyard_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_20_古风金墨卷轴_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_26_四十五秒古风权谋反转_PalaceDramaTwist_45s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_26_宫廷大锣与丰润五度推升_ImperialPalaceGongLushFifthSwell.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-12%" pitch="-1st">承平十七年，<break time="350ms"/>冬。
宫里的灯，一夜灭了<emphasis level="moderate">三盏</emphasis>。</prosody>
<break time="1000ms"/><prosody rate="-18%" pitch="-2st">这一局，从一开始，就不是为了争宠。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 对仗句甲/乙时长差 ≤ 120ms
- [ ] IR 湿声不得盖过辅音，2–4 kHz 清晰度损失 ≤ 1.5 dB
- [ ] 人声 −15 LUFS，锣声标识峰值 ≤ −3 dBTP 且在最后一字后 ≥ 400ms 进入
- [ ] 全片无现代网络用语、无真实朝代人物姓名
