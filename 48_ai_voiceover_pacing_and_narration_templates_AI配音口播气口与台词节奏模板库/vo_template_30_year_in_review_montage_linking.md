# VO-30 年度盘点混剪高能串词结构 / Year-in-Review Montage High-Energy Linking Narration

> **画幅** 16:9 · **时长** 180s · **整体语速** 260–320 CPM（分段变速）/ 150–185 WPM · **声线** 有感染力、节奏感极强的中音主持；串词像 DJ 接歌，短、准、带劲，结尾转为温情回望
> **适用**：频道年度回顾、行业年度十大事件、个人年度混剪、节目季终盘点。条目以 `[ITEM_x]` 占位，**真实事件盘点须核实时间与事实，不使用未授权影视/赛事画面与他人商标**。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 290 CPM；温情尾段 220 CPM | `rate="+16%"` / `-12%` |
| 音高 | +1 半音，倒数序号 +2st | `[COUNTDOWN_CALL]` |
| 串词长度 | 每条 ≤ 3 句、≤ 6s | 其余时间交给混剪画面 |
| 卡点 | 序号首字与鼓点重拍同帧 | `[ON_DOWNBEAT]` |
| 情绪 | 高能 → 更高能 → 骤停 → 温情 | 第 1 名前 `[TWIST_SILENCE_1200MS]` |

**标记**：`[COUNTDOWN_CALL]` "第 N 名/No.N"重读 + 200ms；`[MONTAGE_GAP_xS]` 串词后纯混剪时长；`[ON_DOWNBEAT]` 强拍对齐；`[HYPE_STACK]` 三连短语递进，每项 +1st；`[WARM_TURN]` 转温情，语速 −25%、音量 −3 dB；`[PAUSE_xxxMS]`。

---

## 2. 段落语速预算 / Section Speed Budget

| 段 | 时间窗 | 串词时长 | 混剪时长 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| 开场 | 0–12s | 8s | 4s | 300 | 38–40 | 年份 + 总体气质 |
| No.10–6 | 12–72s | 25s | 35s | 300 | 122–126 | 每条 5s 串词 + 7s 混剪 |
| No.5–2 | 72–132s | 24s | 36s | 315 | 124–128 | 每条 6s 串词 + 9s 混剪 |
| No.1 | 132–155s | 10s | 13s | 280 | 46–48 | 静默后揭晓 |
| 温情尾 | 155–180s | 16s | 9s | 220 | 58–60 | 感谢 + 展望 |
| **合计** | 180s | **83s** | **97s** | 均 290 | **388–402** | 混剪占 54% |

---

## 3. 段落节拍结构 / Section Beat Map

| # | 时间码 | 段.拍 | 原创占位串词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | 开场 | 这一年，我们一起熬过夜，[HYPE_STACK]追过光，也赢过几次。 | This year we stayed up, chased light, won a few. | `[HYPE_STACK]` |
| 2 | 00:06 | 开场 | 年度十大时刻，现在开始倒数！ | Top ten moments — counting down now! | `[ON_DOWNBEAT]` |
| 3 | 00:12 | No.10 | 第十名！[ITEM_10]——那个谁都没想到的开头。 | No.10! [ITEM_10] — the start no one saw coming. | `[COUNTDOWN_CALL]` `[MONTAGE_GAP_7S]` |
| 4 | 00:24 | No.9 | 第九名，[ITEM_9]，一夜之间刷屏。 | No.9, [ITEM_9], everywhere overnight. | `[COUNTDOWN_CALL]` `[MONTAGE_GAP_7S]` |
| 5 | 00:36 | No.8–6 | 第八名……第七名……第六名……（同结构） | No.8… No.7… No.6… | 每条递进 +1% 速 |
| 6 | 01:12 | No.5 | 进入前五！第五名，[ITEM_5]。 | Top five! No.5, [ITEM_5]. | `[EMPHASIS_UP]`前五 `[MONTAGE_GAP_9S]` |
| 7 | 01:27 | No.4–2 | 第四名……第三名……第二名，[ITEM_2]，差一点就是冠军。 | No.4… No.3… No.2, [ITEM_2], so close. | `[HYPE_STACK]` 序号音高递升 |
| 8 | 02:10 | 静默 | — | — | `[TWIST_SILENCE_1200MS]` 全部静音 |
| 9 | 02:12 | No.1 | 年度第一名—— | And the number one— | 破折号拖 300ms |
| 10 | 02:15 | No.1 | [ITEM_1]！ | [ITEM_1]! | `[ON_DOWNBEAT]` 全编制爆发 `[MONTAGE_GAP_13S]` |
| 11 | 02:35 | 温情 | 回头看，最难忘的，其实不是哪一个第一名。 | Looking back, what stays isn't any No.1. | `[WARM_TURN]` |
| 12 | 02:45 | 温情 | 是每一次，你都在。 | It's that you were there, every time. | `[PAUSE_600MS]` |
| 13 | 02:52 | 温情 | 谢谢你陪我们走完这一年，明年见。 | Thanks for this year. See you next year. | 句后标识 |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 时长 | 规则 |
| :--- | :--- | :--- | :--- |
| 序号呼叫 | 3–4（"第十名！"） | 0.8s | 落强拍，+2st |
| 条目名 | 2–10 | 1–2s | 占位，名词短语 |
| 一句点评 | 8–14 | 2–3s | 破折号或逗号引出 |
| 三连递进 | 3 × 3–5 字 | 2–3s | 每项音高 +1st |
| 温情句 | 10–18 | 3–5s | 第二人称"你" |

倒数节奏规律：**No.10–6 串词 5s/混剪 7s，No.5–2 串词 6s/混剪 9s，No.1 串词 10s/混剪 13s**——越往后画面越长，给情绪发酵。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 序号后 | 200ms | 10 | 2.0s |
| 逗号 | 120–160ms | 18 | ≈ 2.5s |
| 混剪空档 | 7–13s | 10 | ≈ 97s |
| 揭晓静默 | 1200ms | 1 | 1.2s |
| 温情停顿 | 600ms | 2 | 1.2s |

混剪空档内人声槽 BGM 上推至 −14 LUFS（混剪主导），串词进入前 200ms duck 回 −24 LUFS。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 序号使用黑底金框章节卡（"No.10"大字），独立于串词字幕，停留 1.5s。
2. 串词单行 ≤ 16 字；条目名加粗金色。
3. 混剪空档不出串词字幕，可保留角标"No.N"。
4. 揭晓静默 1.2s 期间纯黑屏无字；英文副字幕 ≤ 40 字符/行。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（高能段）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_16_史诗大片预告人声槽混音_EpicTrailerVoiceBed_60s.wav`
- **人声槽铺底（温情尾段交叉淡化 3s）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_03_医院情感催泪人声槽混音_HospitalEmotionalVoiceBed_60s.wav`
- **配套清单（冲击 / 爬升）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_16_史诗大片预告成套配乐包_EpicTrailerKit.json`
- **四轨分轨（120 BPM / Fm；倒数 `tension_build`，No.1 `climax_drop`，温情 `outro_resolve`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_03_cyberpunk_neon_drive.json`
- **空间 IR（地铁隧道 2.40s，wet 0.06，制造"场馆感"）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_11_subway_tunnel_2.40s.wav`
- **序号卡样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_17_影评黑底金框章节卡_16x9.ass`
- **节拍网格（132 BPM 三幕高潮）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_15_史诗大片132BPM三幕高潮预告_Epic132ThreeActTrailer_60s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_04_未来全息能量绽放_FuturisticHologramPowerBloom.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+16%" pitch="+2st">第十名！</prosody><break time="200ms"/>
<prosody rate="+16%" pitch="+1st">[ITEM_10]——那个谁都没想到的开头。</prosody>
<break time="1200ms"/><prosody rate="+5%" pitch="+1st">年度第一名——</prosody><break time="300ms"/>
<prosody rate="-12%" volume="-3dB">是每一次，你都在。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 序号首字与强拍偏差 ≤ 30ms
- [ ] 混剪占比 50–60%；倒数串词结构一致
- [ ] 人声 −14 LUFS，混剪段 BGM 峰值 ≤ −1.5 dBTP
- [ ] 无未授权画面与商标；事件时间已核实
