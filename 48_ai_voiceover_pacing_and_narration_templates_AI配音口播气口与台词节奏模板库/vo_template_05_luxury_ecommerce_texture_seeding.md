# VO-05 奢品电商质感种草脚本框架 / Luxury E-commerce Texture Seeding Narration

> **画幅** 9:16 · **时长** 35s · **整体语速** 200–230 CPM / 115–135 WPM · **声线** 温润中音、近讲、带轻微微笑感；说话像在安静的精品店里向一个人介绍，而非直播间喊麦
> **适用**：高客单价香氛、皮具、腕表、家居器物等质感种草短视频。全片以 `[PRODUCT]`、`[MATERIAL]` 等占位符代替具体商品名，**不得写入任何真实品牌名或商标**。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 215 CPM（"慢即贵"） | `rate="-14%"` |
| 音高 | 原调 −0.5 半音，句尾轻扬后回落 | `pitch="-0.5st"` |
| 质感 | 近讲效应、齿音柔化 | `deesser`，6–8 kHz −3 dB；200 Hz +1 dB |
| 情绪 | 克制赞叹，用形容词的"具体"代替音量 | 禁止 "家人们""冲" 等直播口头禅 |
| 微笑 | 介绍触感时开启 | `[SMILE_TONE]` = 共振峰 +3%，F0 +0.5st |

**标记**：`[TEXTURE_SLOW]` 描述材质时语速降至 180 CPM；`[PRICE_WHISPER]` 价格/限量信息用轻声；`[PAUSE_xxxMS]` 静音时长。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 感官开场 | 0–4s | 200 | 13–14 | 先说一个感受，不说商品 |
| 材质 | 4–14s | 185 | 30–32 | 三处细节特写对白 |
| 场景 | 14–23s | 225 | 33–35 | 使用场景代入 |
| 价值 | 23–30s | 230 | 26–27 | 工艺/时间成本 |
| 收束 | 30–35s | 190 | 15–16 | 一句态度 + 行动暗示 |
| **合计** | 35s | 均 207 | **117–124** | 停顿 ≈ 4.4s |

奢品口播的留白比例高达 12%，字数少于大众电商一半，**镜头与触感音效承担剩余信息**。

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 感官 | 你有没有，摸过会呼吸的皮革？ | Ever touched leather that breathes? | `[SMILE_TONE]` |
| 2 | 00:03.6 | 停 | — | — | `[PAUSE_600MS]` 配开盒声 |
| 3 | 00:04.2 | 材质 1 | 这是 [MATERIAL]，鞣制了整整九十天。 | This is [MATERIAL], tanned for ninety days. | `[TEXTURE_SLOW]` |
| 4 | 00:08.4 | 材质 2 | 边缘手工封油，七遍。 | Hand-sealed edges. Seven coats. | `[EMPHASIS_UP]`七遍 |
| 5 | 00:11.2 | 材质 3 | 指尖划过去，几乎没有声音。 | Run a fingertip across — almost silent. | `[PAUSE_350MS]` 配摩擦拟音 |
| 6 | 00:14.0 | 场景 | 它适合周一早上的会议，也适合周五晚上的晚餐。 | Monday's meeting, Friday's dinner. | 逗号 220ms |
| 7 | 00:19.0 | 场景 | 不抢风头，但每个人都会问你一句。 | It never shouts, yet everyone asks. | 句尾回落 |
| 8 | 00:23.0 | 价值 | 一位匠人，一天只能完成两只。 | One artisan. Two pieces a day. | `[PAUSE_350MS]` |
| 9 | 00:26.4 | 价值 | 所以每一只，内侧都有编号。 | So each one is numbered inside. | `[PRICE_WHISPER]` |
| 10 | 00:30.0 | 留白 | — | — | `[PAUSE_600MS]` |
| 11 | 00:30.6 | 收束 | 好东西，不需要被大声介绍。 | Good things don't need to be loud. | `[SMILE_TONE]` |
| 12 | 00:33.4 | 尾标 | — | — | 钢片琴标识 |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 节奏 | 规则 |
| :--- | :--- | :--- | :--- |
| 感官问句 | 10–13 | 中速，句尾上扬 | 唯一问句 |
| 材质短句 | 6–12 | "名词 + 数字" | 数字前 150ms 预停顿 |
| 场景对仗句 | 18–22 | A 也 B 结构 | 两半句等速 |
| 价值句 | 10–12 | 陈述 + 数量 | 不使用"最""第一"等绝对化用语 |
| 态度句 | 10–12 | 慢、轻 | 句后留 ≥ 1s |

合规提醒：电商广告禁用"最好""顶级""国家级"等绝对化表述；功效类描述须可证实。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号 | 200–240ms | 8 | ≈ 1.8s |
| 句号 | 350–420ms | 7 | ≈ 2.7s |
| 产品留白 | 600ms | 2 | 1.2s |

每个材质句后的 350ms 停顿必须塞入对应拟音（开盒、摩擦、扣合），让静默"有质感"而不是空。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 单行 ≤ 10 字，极简磨砂白条，字距 +8%，避免任何促销红黄配色。
2. 数字（九十天、七遍、两只）单独放大 1.4 倍成为视觉锚点。
3. 价格与限量信息不在口播中直说具体金额，交给画面角标处理。
4. 英文副字幕使用小写衬线感文案，≤ 34 字符/行。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_10_高奢商业广告人声槽混音_LuxuryCommercialVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_10_高奢商业广告成套配乐包_LuxuryCommercialKit.json`
- **四轨分轨（120 BPM / Cm，全程 `dialogue_voice_pocket`，收束段切 `outro_resolve`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_08_luxury_fashion_house.json`
- **空间 IR（小衣帽间 0.35s，wet 0.08，保持贴耳）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_01_tight_closet_0.35s.wav`
- **底噪（奢华衣帽间，−32 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_17_luxury_walkin_closet_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_09_极简磨砂白条_9x16.ass`
- **节拍网格（6/8）**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_29_六八拍高奢棱镜时尚秀_Compound68LuxuryPrism_45s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_41_香槟钢片琴奢华星光绽放_ChampagneCelestaSparklingLuxuryBloom.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-14%" pitch="-0.5st">你有没有，摸过会呼吸的皮革？</prosody>
<break time="600ms"/><prosody rate="-22%">这是 [MATERIAL]，鞣制了整整<emphasis>九十天</emphasis>。</prosody>
<break time="600ms"/><prosody rate="-18%" volume="-2dB">好东西，不需要被大声介绍。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 全文无品牌名、无绝对化广告用语
- [ ] 人声 −16 LUFS（奢品偏轻），BGM duck 10 dB
- [ ] 每个材质停顿均有拟音填充，空白 ≤ 200ms
- [ ] 齿音 6–8 kHz 峰值比 2 kHz 低 ≥ 4 dB
