# VO-47 默片字幕卡与零旁白文字节奏指南 / Silent-Cinema Intertitle & Zero-Narration Text Rhythm Guide (16:9)

> **画幅** 16:9 · **时长** 60s · **等效阅读节奏** 0 CPM 语音（纯视觉阅读预算：中文 180ms/字 + 650ms 视觉入眼缓冲；英文 310ms/词 + 650ms）· **声场** **零人声旁白**，全部叙事张力由黑底金框默片字幕卡（Intertitle）、钢琴独奏呼吸、胶片底噪与环境音响承托
> **适用**：艺术策展短片、静音刷屏友好型概念预告、复古文学/默片致敬影评、极简博物馆影像装置。本模板把“无声文字停留秒数”做成精确声画节拍表，彻底杜绝字幕卡一闪而过看不完或傻呆过长拖垮节奏。

---

## 1. 默片阅读节奏 DNA / Intertitle Reading DNA

| 维度 | 设定 | 剪辑引擎 / 后期落地 |
| :--- | :--- | :--- |
| 阅读停留公式（中） | `T_card = max(2.0s, 0.65s + N_chars × 0.18s)` | 10 字卡片 = 2.45s；16 字卡片 = 3.53s |
| 阅读停留公式（英） | `T_card = max(2.2s, 0.65s + N_words × 0.31s)` | 8 词卡片 = 3.13s；12 词卡片 = 4.37s |
| 卡画比（Card:Footage） | 文字卡占总时长 28%–35%，纯影像占 65%–72% | 禁止文字卡时长反客为主超过 40% |
| 声画呼吸联动 | 文字卡切入前 150ms 音乐微降 −3 dB（视读空间），切回影像后回升 | 钢琴低音和弦或翻页声踩在字幕卡淡入第 1 帧 |
| 卡片转场 | 200ms 胶片黑场呼吸（Dip to Black）或硬切，禁用花哨飞入动画 | 字体采用衬线体金白配色 + 极细装饰边线 |

**标记语义**：`[CARD_IN_HOLD]` 全屏黑底金框字幕卡停留窗口（精确到 0.1s）；`[PICTURE_ANSWER]` 字幕卡结束后用纯画面回应文字的镜头窗（严禁画面简单重复文字字面意思，而要做反差或隐喻回应）；`[PIANO_CADENCE]` 伴随钢琴弱音脉冲的静音卡点；`[FINAL_STILL_4S]` 结尾最后一张金句卡停留 4.0 秒缓慢淡黑。

---

## 2. 时长与视觉阅读预算 / Visual-Reading Budget

| 段落 | 时间窗 | 卡片数 | 汉字总量 | 画面占比 | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| C1 序幕卡片 | 0.0–12.0s | 2 | 16–20 | 55% | 定调短句 + 开场静物/雨景回应 |
| C2 冲突推进 | 12.0–32.0s | 3 | 30–38 | 66% | 卡片只给一半信息，画面补全另一半 |
| C3 静默转折 | 32.0–46.0s | 2 | 14–18 | 68% | 最短字数（4–7 字）制造强停顿 |
| C4 落幕尾卡 | 46.0–60.0s | 2 | 16–22 | 64% | `[FINAL_STILL_4S]` + 弱音钢琴尾韵 |
| **合计** | 60s | **9 张** | **76–98** | **≈ 65%** | 纯零语音，信息凝练如俳句 |

> 规则：单张默片字幕卡严格限制 **≤ 18 汉字（最多 2 行）**；若一句话超过 18 字，必须拆为两张卡并用 3 秒纯影像镜头隔开。

---

## 3. 逐拍卡画交替表 / Beat-by-Beat Intertitle & Picture Map

| # | 时间码 | 类型 | 原创占位卡文（中） / 画面回应 | English Intertitle | 停留 / 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 卡 01 | 第一幕：钟声停在七点。 | Act I: The bell stopped at seven. | 2.6s `[CARD_IN_HOLD]` |
| 2 | 00:02.6 | 画面 01 | 空荡候车厅光束缓移，灰尘微浮。 | *(Empty hall beam slowly drifting)* | 4.4s `[PICTURE_ANSWER]` |
| 3 | 00:07.0 | 卡 02 | 站台上只剩一只未寄出的木箱。 | Only one unmailed wooden case remained. | 3.1s `[CARD_IN_HOLD]` |
| 4 | 00:10.1 | 画面 02 | 特写铜扣与褪色邮戳，风掠纸角。 | *(Close-up brass clasp & faded stamp)* | 5.9s `[PICTURE_ANSWER]` |
| 5 | 00:16.0 | 卡 03 | 寄件人栏空白，收件地址却写着四十年前的旧街名。 | Sender blank. Destination: a street renamed forty years ago. | 4.2s `[CARD_IN_HOLD]` |
| 6 | 00:20.2 | 画面 03 | 老街巷口晨雾与现代高楼远景叠化。 | *(Old alley mist dissolving to modern skyline)* | 7.8s `[PIANO_CADENCE]` |
| 7 | 00:28.0 | 卡 04 | 邮局早已拆迁。 | The post office is long gone. | 2.2s `[CARD_IN_HOLD]` |
| 8 | 00:30.2 | 画面 04 | 玻璃幕墙倒映云层疾走，低频钢琴单音落下。 | *(Glass facade reflecting racing clouds)* | 6.8s `[PICTURE_ANSWER]` |
| 9 | 00:37.0 | 卡 05 | 唯有那把铜钥匙，仍能打开老阁楼。 | Yet the brass key still turns the attic lock. | 3.5s `[CARD_IN_HOLD]` |
| 10 | 00:40.5 | 画面 05 | 光线从门缝漫进旧书架，一页笔记翻动。 | *(Light floods an attic shelf; a page turns)* | 9.5s `[PIANO_CADENCE]` |
| 11 | 00:50.0 | 卡 06 | 有些信，本就不是寄给当年的。 | Some letters were never meant for their own decade. | 4.0s `[FINAL_STILL_4S]` |
| 12 | 00:54.0 | 尾声黑场 | 钢琴尾音自然消散 + 标识轻落 | *(Piano decay + subtle sonic logo)* | 6.0s 渐黑收尾 |

---

## 4. 卡片字数与视觉停留换算表 / Card-Length & Hold Lookup

| 卡片中文字数 | 对应英文词数 | 最短停留时长 | 视觉功能 |
| :--- | :--- | ---: | :--- |
| 4–7 字 | 3–5 词 | 2.0–2.2s | 剧烈心理顿挫、反差一击 |
| 8–12 字 | 6–8 词 | 2.5–3.0s | 标准叙事推进卡 |
| 13–18 字（上限） | 9–12 词 | 3.4–4.2s | 关键转折或落幕金句 |
| > 18 字 | > 12 词 | **禁止** | 拆卡并插入纯影像镜头 |

**禁忌**：连续切两张文字卡中间不插镜头；给默片卡片加闪烁霓虹、弹跳缩放等短视频花字动效。

---

## 5. 静音与声学呼吸预算 / Acoustic Breathing Budget

| 元素 | 响度目标 | 出现时机 | 作用 |
| :--- | ---: | :--- | :--- |
| 主钢琴/弦乐铺底 | −18.5 LUFS（卡期 −21.5 LUFS） | 全片连续 | 替代旁白提供情绪弧线 |
| 旧书馆/胶片环境底噪 | −34 dB | 全片极微托底 | 填补黑场与画面切换的真空感 |
| 画面实感小音效 | −16 dB 峰值 | 仅在画面窗出现 | 钟摆、翻纸、风声触发感官真实 |
| 绝对静默（黑场切卡） | −∞ dB（180ms） | 转折卡 04 前 | 制造呼吸一滞的默片戏剧张力 |

与配乐对齐：贴合 `beatgrid_31` 横屏 3/4 电影华尔兹漫摇网格，每张字幕卡的切入与切出严格落在三拍子第一拍，让文字本身像无声舞步一样流淌。

---

## 6. 字幕卡版式规则 / Intertitle Layout Rules

1. 16:9 套用影评黑底金框章节卡样式（`preset_17`），底色用深暖炭黑 `#0E0D0B`（不用死纯黑 `#000000`），字色用旧纸象牙白 `#EFE8D8` 避免刺眼。
2. 正文绝对居中，四周保留 ≥ 22% 安全留白；中英文双语卡片采用“中文在上 54px、细分隔线 60px 宽、英文斜体在下 30px”经典装帧构图。
3. 严禁在纯影像画面上再叠普通对白字幕，保持“卡即字、画即画”的纯粹默片美学。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **情感钢琴铺底（−20 LUFS，零人声可适度提至 −18.5 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_03_医院情感催泪人声槽混音_HospitalEmotionalVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_03_医院情感催泪成套配乐包_HospitalEmotionalKit.json`
- **四轨分轨（卡期保留 `piano/pad`，画面窗渐入弦乐）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json`
- **空间 IR（木质书房 0.95s，用于环境小音效统一声场）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav`
- **环境底噪（旧书馆档案静谧空气 −34 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_24_vintage_bookstore_aisle_30s.wav`
- **字幕卡样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_17_影评黑底金框章节卡_16x9.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_31_横屏三拍电影华尔兹漫摇_CinemaWaltz34Sway_45s_16x9.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_33_深度调查弱音钢琴脉冲_InvestigativeDocumentaryMutedPianoPulse.wav`

```bash
# 无旁白默片母带混音：音乐主轨 + 旧书馆底噪(-34dB) + 双遍 R128 响度至 -16 LUFS
ffmpeg -i "$ROOT/28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_03_医院情感催泪人声槽混音_HospitalEmotionalVoiceBed_60s.wav" \
  -stream_loop 1 -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_24_vintage_bookstore_aisle_30s.wav" \
  -filter_complex "[0]volume=+1.5dB[m];[1]atrim=0:60,volume=-14dB[a];[m][a]amix=2:duration=first,loudnorm=I=-16:TP=-1.5:LRA=9" \
  silent_cinema_bed.wav
```

---

## 8. 时间码占位 SSML（仅供盲人无障碍口述音轨参考） / Optional Audio-Description SSML

```xml
<speak><prosody rate="-22%" pitch="-1st">第一幕：<break time="280ms"/>钟声停在七点。</prosody>
<break time="4400ms"/><prosody rate="-22%" pitch="-1st">邮局早已拆迁。</prosody>
<break time="4000ms"/><prosody rate="-26%" pitch="-1.2st">有些信，<break time="360ms"/>本就不是寄给当年的。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 全片主成片保持零人声旁白，单张字幕卡字数 ≤ 18 字且满足停留时长公式
- [ ] 文字卡总占比控制在 28%–35%，绝不连续出现两张文字卡无画面隔开
- [ ] 卡片底色采用暖炭黑 `#0E0D0B`，无闪烁花字动画
- [ ] 音频母带积分响度 −16.0 LUFS ±1，卡期音乐微降 −3 dB 制造视读呼吸
