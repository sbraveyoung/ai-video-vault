# VO-29 音频播客转视频双声道气口规范 / Podcast-to-Video Dual-Voice Breathing Spec

> **画幅** 16:9 · **时长** 300s（节选片段）· **整体语速** 主持 A 240–265 CPM / 主持 B 220–245 CPM · **声线** 两位风格互补的 TTS 声线或配音员：A 偏快、提问型、明亮；B 偏慢、解答型、温厚。**不得克隆任何真实播客主持人的声音**
> **适用**：音频播客剪成视频、双人对谈类知识节目、AI 双声线对话式解说。本模板规定**换人气口、抢话重叠、应和词、声道摆位**的工程规范，对话内容为原创占位。

---

## 1. 双声线 DNA / Dual-Voice Prosody DNA

| 维度 | 主持 A（提问者） | 主持 B（解答者） |
| :--- | :--- | :--- |
| 基础语速 | 252 CPM，`rate="+1%"` | 232 CPM，`rate="-7%"` |
| 音高 | +1 半音 | −1 半音 |
| 声像 | Pan L 15%（视频版） | Pan R 15% |
| 句型 | 短问句、追问、总结复述 | 长解释句、举例 |
| 应和词 | "嗯""对""然后呢" | "没错""是这样" |
| 吸气 | 保留，−28 dB | 保留，−26 dB |

**标记**：`[HANDOFF_xxxMS]` 换人间隙（标准 250ms，思考型 600ms）；`[OVERLAP_150MS]` 应和词与对方句尾重叠 150ms（制造真实对话感）；`[BACKCHANNEL]` 应和词，音量 −8 dB；`[LAUGH_AIR]` 轻笑气声 200ms（非录制笑声，由 TTS 风格或配音员即兴）；`[TOPIC_STINGER]` 话题切换 1200ms + 提示音。

---

## 2. 换人节奏预算 / Turn-Taking Budget

| 段落 | 时间窗 | A 占比 | B 占比 | 平均轮次时长 | 功能 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| 开场 | 0–30s | 60% | 40% | 5s | 寒暄 + 抛题 |
| 话题一 | 30–120s | 35% | 65% | 12s | B 主讲，A 追问 |
| 话题二 | 120–210s | 45% | 55% | 9s | 来回讨论 |
| 话题三 | 210–270s | 30% | 70% | 15s | B 深讲案例 |
| 收尾 | 270–300s | 55% | 45% | 6s | A 总结，B 补充 |
| **合计** | 300s | ≈ 42% | ≈ 58% | — | 总字数约 1180–1230 |

> 视频版播客的核心是**轮次时长控制**：任何一方单次连续发言 ≤ 25s，否则插入对方应和或画面图卡。

---

## 3. 对话节拍结构 / Dialogue Beat Map

| # | 时间码 | 说话人 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00 | A | 今天想聊一个很多人都有的困扰：为什么越休息越累？ | Today: why does resting make us more tired? | 明亮开场 |
| 2 | 00:06 | B | 嗯，这个问题我自己也想过很久。 | Hmm, I've wondered that for ages. | `[HANDOFF_250MS]` |
| 3 | 00:10 | A | 那你先说说，你的"休息"一般是什么样的？ | So what does your "rest" look like? | `[HANDOFF_250MS]` |
| 4 | 00:30 | — | — 话题卡：休息的误区 — | — | `[TOPIC_STINGER]` |
| 5 | 00:32 | B | 很多人以为躺着刷手机就是休息，其实大脑一直在处理信息…… | Many think scrolling is rest, but the brain keeps processing… | 长解释 |
| 6 | 00:44 | A | 对。 | Right. | `[BACKCHANNEL]` `[OVERLAP_150MS]` |
| 7 | 00:45 | B | ……就像一台电脑，你关了屏幕，后台程序却一个没停。 | …like a laptop: screen off, apps still running. | 继续 |
| 8 | 00:55 | A | 哈，这个比喻好。那真正的休息应该是什么？ | Ha, nice analogy. So what's real rest? | `[LAUGH_AIR]` `[HANDOFF_250MS]` |
| 9 | 01:00 | B | 这个嘛……我觉得可以分成三种。 | Well… I'd split it into three kinds. | `[HANDOFF_600MS]` 思考型 |
| 10 | 02:00 | — | — 话题卡：三种休息 — | — | `[TOPIC_STINGER]` |
| 11 | 04:30 | A | 好，我来总结一下今天聊的三点…… | Let me sum up our three points… | 复述 |
| 12 | 04:50 | B | 没错，最后再补一句：休息不是浪费时间。 | Exactly. One last thing: rest isn't wasted time. | `[SLOW_DOWN_85]` |
| 13 | 04:56 | A | 那我们下期见。 | See you next episode. | 片尾标识 |

---

## 4. 句长与轮次节奏表 / Sentence & Turn Rhythm

| 类型 | 字数 | 时长 | 规则 |
| :--- | :--- | :--- | :--- |
| A 提问句 | 10–24 | 2–6s | 问号结尾，上扬 |
| A 追问句 | 4–12 | 1–3s | "那……呢？" |
| B 解释句 | 20–40 | 5–10s | 中途允许 A 应和 |
| B 举例段 | 60–100 | 15–25s | 必须分 2–3 句，中间插 A 应和 |
| 应和词 | 1–3 | 0.3–0.8s | 与对方句尾重叠 150ms |
| 总结复述 | 30–50 | 8–12s | 由 A 完成，序号起头 |

**禁忌**：两人同时说完整句子（重叠只允许应和词）；连续两轮都由同一人提问。

---

## 5. 气口与换人预算 / Pause & Handoff Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 标准换人 | 250ms | 40 | 10s |
| 思考型换人 | 600ms | 6 | 3.6s |
| 应和重叠 | −150ms | 12 | −1.8s（负值表示重叠） |
| 话题切换 | 1200ms | 3 | 3.6s |
| 句内逗号 | 150–200ms | 70 | ≈ 12s |

换人间隙 < 150ms 听感像抢话，> 800ms 听感像冷场；**250ms 是默认值**。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 18 字；A 字幕左对齐、B 字幕右对齐，或以颜色区分（A 暖白 / B 浅蓝），说话人标签"A："可选。
2. 应和词（嗯、对）不上字幕，避免画面碎片化。
3. 话题切换时插入 2s 话题卡，字幕清空。
4. 英文副字幕 ≤ 42 字符/行，按说话人分色。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_11_轻喜剧综艺快剪人声槽混音_ComedyFastCutVoiceBed_60s.wav`
- **配套清单（话题提示音）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_11_轻喜剧综艺快剪成套配乐包_ComedyFastCutKit.json`
- **四轨分轨（90 BPM / G；对话全程 `dialogue_voice_pocket`，话题卡 `intro_hook`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_06_cozy_acoustic_healing.json`
- **空间 IR（播客木质录音间 0.50s，A/B 同一空间 wet 0.08，保证"同处一室"）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **底噪（复古餐厅卡座夜间，−38 dB，可选）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_22_retro_diner_booth_night_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_04_视频号极简知识黑底白字卡片_16x9.ass`
- **节拍网格（80 BPM 慢剪，用于话题卡节奏）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_39_清净播客片尾木吉他弹拨_CleanPodcastOutroAcousticPluckCadence.wav`

```bash
# A/B 双轨同 IR 卷积后左右轻摆位再合并
ffmpeg -i A.wav -i B.wav -filter_complex \
  "[0]pan=stereo|c0=0.575*c0|c1=0.425*c0[a];[1]pan=stereo|c0=0.425*c0|c1=0.575*c0[b];[a][b]amix=2:normalize=0" dialog.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><voice name="[VOICE_A]"><prosody rate="+1%" pitch="+1st">那真正的休息应该是什么？</prosody></voice>
<break time="600ms"/><voice name="[VOICE_B]"><prosody rate="-7%" pitch="-1st">这个嘛……我觉得可以分成三种。</prosody></voice></speak>
```

## 9. 验收清单 / QA

- [ ] 单人连续发言 ≤ 25s；换人间隙默认 250ms
- [ ] A/B 响度差 ≤ 1 LU，合并后人声 −16 LUFS（播客标准）
- [ ] 应和词仅在对方句尾重叠，无完整句重叠
- [ ] 两条声线均非真实人物克隆
