# VO-10 美食非遗微纪录温润口播 / Intangible-Heritage Food Micro-Doc Warm Narration

> **画幅** 9:16 · **时长** 60s · **整体语速** 200–225 CPM / 115–130 WPM · **声线** 温润、醇厚的中音，有生活气的讲述者；像坐在灶台边聊手艺，带着敬意但不端着
> **适用**：传统手工美食、地方小吃、节令食物的微纪录竖屏。工艺步骤需按真实工序核实后替换；本模板示例"手工晾面"为原创占位描述，不涉及任何真实店铺或传承人姓名。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 212 CPM | `rate="-15%"` |
| 音高 | −0.5 半音，暖 | `pitch="-0.5st"`；250 Hz +1 dB |
| 节奏 | 跟随工序动作：揉、拉、晾、煮 | 动作词后 `[ACTION_GAP]` |
| 情绪 | 敬意 + 烟火气 | 收尾 `[SMILE_TONE]` |
| 气息 | 自然吸气保留 | −26 dB |

**标记**：`[ACTION_GAP]` 动作词后 450ms，留给现场声（揉面、水沸）；`[SENSORY_SLOW]` 描写气味/口感时 180 CPM；`[NUMBER_WEIGHT]` 时间/数量词加重并前置 150ms 停顿；`[PAUSE_xxxMS]`。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 时令开场 | 0–6s | 205 | 20–21 | 时间 + 地方 + 气味 |
| 工序一 | 6–22s | 220 | 56–58 | 和面、揉面 |
| 工序二 | 22–38s | 215 | 55–57 | 拉面、晾面 |
| 出锅 | 38–50s | 190 | 37–38 | 口感描写 |
| 传承 | 50–60s | 195 | 31–33 | 一句态度 |
| **合计** | 60s | 均 206 | **199–207** | 停顿 ≈ 5.5s（含动作空隙） |

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 时令 | 霜降过后，山里的面，才算晾得透。 | After first frost, the mountain noodles finally dry right. | 逗号 260ms |
| 2 | 00:04.8 | 气味 | 一进村口，就能闻到麦子的香味。 | At the village gate, you smell the wheat. | `[SENSORY_SLOW]` |
| 3 | 00:08.6 | 工序 1 | 凌晨四点，和面。[ACTION_GAP] | 4 a.m. Mixing the dough. | `[NUMBER_WEIGHT]` |
| 4 | 00:11.8 | 工序 1 | 盐水分三次加，每一次，都要等面团喝饱。 | Salt water in three rounds — let the dough drink. | 逗号 240ms |
| 5 | 00:17.2 | 工序 1 | 揉到表面发亮，再盖上湿布，醒两个钟头。[ACTION_GAP] | Knead till it shines, cover, rest two hours. | `[ACTION_GAP]` |
| 6 | 00:22.6 | 工序 2 | 天刚亮，开始拉面。[ACTION_GAP] | At dawn, stretching begins. | `[ACTION_GAP]` |
| 7 | 00:26.0 | 工序 2 | 一根变两根，两根变四根，最后细得能穿针。 | One strand to two, to four — thin enough to thread a needle. | 递进加速 3% |
| 8 | 00:32.0 | 工序 2 | 挂上竹竿，让山风，吹一整天。 | Hung on bamboo poles, dried by mountain wind all day. | `[PAUSE_600MS]` |
| 9 | 00:38.0 | 出锅 | 水开下面，十秒就浮起来。[ACTION_GAP] | Into boiling water — afloat in ten seconds. | `[NUMBER_WEIGHT]` |
| 10 | 00:42.0 | 口感 | 入口是韧的，咽下去，有一点回甜。 | Chewy at first, then a faint sweetness. | `[SENSORY_SLOW]` `[HOLD_VOWEL]`甜 |
| 11 | 00:48.0 | 留白 | — | — | `[PAUSE_900MS]` 吸面声 |
| 12 | 00:49.6 | 传承 | 手艺没有秘诀，就是每一步，都不偷懒。 | No secret. Just never cut a corner. | `[SMILE_TONE]` |
| 13 | 00:55.4 | 尾句 | 慢一点的东西，才留得住。 | Slow things are the ones that last. | 句后醒木标识 |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 时令句 | 12–16 | 逗号切三段 | 定场，平稳 |
| 动作短句 | 4–8 | "时间，动作。" | 后接 450ms 现场声 |
| 工艺长句 | 16–20 | 带数量词 | 数量词前 150ms |
| 递进句 | 18–20 | A 变 B，B 变 C | 逐段加速 3% |
| 口感句 | 12–14 | 先 A 后 B | 慢、轻 |
| 态度句 | 10–16 | 朴素口语 | 拒绝"匠心""传承千年"等套话 |

套话黑名单：匠心、传承千年、舌尖上的、味蕾的盛宴——用具体动作和数字代替。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 220–260ms | 14 | ≈ 3.4s |
| 句号 | 380–450ms | 10 | ≈ 4.1s |
| 动作空隙 | 450ms | 5 | 2.25s |
| 留白 | 900ms | 1 | 0.9s |

动作空隙中现场声电平 −18 dB，人声回来时现场声 120ms 内压回 −28 dB。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 10 字；工序名称（和面/醒面/拉面/晾面）以竖排朱砂印章形式出现在画面右侧。
2. 时间与数量词用中文："凌晨四点""两个钟头""十秒"，与口播一致。
3. 动作空隙期间不出字幕，让画面与现场声说话。
4. 英文副字幕 ≤ 36 字符/行；工序名可附拼音小字。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_09_治愈自然纪录人声槽混音_HealingNatureDocVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`
- **四轨分轨（104 BPM / F，工序段 `dialogue_voice_pocket`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json`
- **空间 IR（木质书房 0.95s，wet 0.12，模拟老屋）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav`
- **底噪（大理石厨房，−30 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_08_marble_kitchen_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_10_国风朱砂竖排印章_9x16.ass`
- **节拍网格（3/4 慢旅拍）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_30_三拍暖烛治愈慢旅拍_Waltz34CandleHealing_45s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_25_水墨卷轴醒木与竖琴_InkScrollWarmWoodenClapperHarp.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-15%" pitch="-0.5st">霜降过后，<break time="260ms"/>山里的面，才算晾得透。
<break time="150ms"/>凌晨四点，和面。</prosody><break time="450ms"/>
<prosody rate="-22%">入口是韧的，咽下去，有一点回甜。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 工序事实已核对，无夸大"千年"类宣传
- [ ] 动作空隙均有现场声，空白 ≤ 150ms
- [ ] 人声 −15 LUFS，BGM duck 10 dB
- [ ] 不出现真实店名、商标与个人姓名
