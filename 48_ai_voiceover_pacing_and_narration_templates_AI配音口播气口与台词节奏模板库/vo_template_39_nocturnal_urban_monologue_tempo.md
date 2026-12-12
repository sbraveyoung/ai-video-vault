# VO-39 深夜都市霓虹独白节奏模板 / Nocturnal Urban Monologue Tempo Guide

> **画幅** 9:16 · **时长** 60s · **整体语速** 188–218 CPM（中文字/分）/ 114–132 WPM（英文词/分）· **声线** 略带夜色倦意的近场低语独白，像凌晨末班车或雨夜车窗前的自言自语，前半程冷疏离、后半程微微回暖
> **适用**：雨夜高架空镜、24 小时便利店光影、霓虹街景延时等 9:16 都市情绪短片。本模板通过 **句尾气声衰减 + 车厢近场 IR + 3/4 华尔兹摇曳节拍** 构建沉浸夜感，不鸡汤、不喊口号。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 202 CPM | SSML `rate="-19%"`（以 250 CPM 为 100%） |
| 基础音高 | 比自然音域低 1.5 半音（后 20s 回升至 −0.5st） | `pitch="-1.5st"` → `"-0.5st"` |
| 能量曲线 | 0–22s 疏离微冷 → 22–42s 内心松动 → 42–60s 一点微光回暖 | 音量维持 −16 LUFS，极度克制 |
| 尾音气声 | 句末最后一字轻放气，不硬切断 | 句尾 2 字 `volume="-2dB" rate="-24%"` |
| 声场贴合 | 使用车厢内景极短混响（0.40s，wet 0.14）+ 窗外夜雨底噪 | 制造玻璃内外的“安全私密包裹感” |

**标记语义**：`[NEON_DRIFT_700MS]` 给车灯拉丝或雨刷掠过留出的 700ms 思绪漂移；`[TAIL_EXHALE]` 句末轻叹放气位（280ms）；`[WARM_TURN]` 第 38 秒音高回升 1 半音的情绪转暖锚点；`[NIGHT_FADE]` 末句渐轻融入暮色大提琴尾音。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| N 深夜坐标 | 0.0–12.0s | 195 | 32–36 | 118 | 具体时间点 + 一个城市声音/光影 |
| D 疏离独白 | 12.0–28.0s | 206 | 46–52 | 124 | 白天与黑夜的反差切片 |
| W 情绪转折 | 28.0–44.0s | 200 | 44–49 | 120 | `[WARM_TURN]` 捕捉微小善意或暖光 |
| R 微光落幕 | 44.0–60.0s | 188 | 36–42 | 114 | 不强行升华，留一句安放自己的话 |
| **合计** | 60s | 均值 198 | **158–179** | — | 留 ≈ 8.2s 夜色停顿 |

> 规则：禁止使用"加油/你会更好/别放弃"等说教式鸡汤词；全部用具体都市意象（红绿灯秒数、热豆浆白气、末班车报站灯）承载情绪。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 夜色切入 | 凌晨一点半的十字路口，红绿灯还在替空车数秒。 | At 1:30 a.m., the traffic light still counts down for empty lanes. | `pitch="-1.5st"` |
| 2 | 00:06.2 | 车窗留白 | — | — | `[NEON_DRIFT_700MS]` |
| 3 | 00:07.0 | 细节特写 | 玻璃上全是雨水，把远处招牌折成一条条橘色光带。 | Rain streaks the glass, stretching distant signs into amber ribbons. | `[TAIL_EXHALE]` |
| 4 | 00:14.2 | 白昼反差 | 白天我们总在赶下一场会议、下一条消息，像永远慢了半拍。 | By day we chase the next meeting and message, always half a beat late. | 稳速 208 CPM |
| 5 | 00:22.4 | 停顿松气 | 直到城市安静下来，才听见自己呼吸的速度。 | Only when the city hushes do you hear your own breath again. | `[NEON_DRIFT_700MS]` |
| 6 | 00:29.5 | 转暖切口 | 街角二十四小时便利店的灯箱还亮着，门一推，风铃响了一声。 | The corner store sign stays lit; push the door and a small chime rings. | `[WARM_TURN]` |
| 7 | 00:38.2 | 微暖细节 | 货架上的热饮刚刚补满，掌心握住温度的那三秒，焦躁散了一半。 | Warm cans sit freshly stocked; three seconds in your palm melt half the rush. | 音高回暖 −0.5st |
| 8 | 00:46.8 | 漂移留白 | — | — | `[NEON_DRIFT_700MS]` |
| 9 | 00:47.6 | 安放尾句 | 也许不需要把明天想明白，把今晚平安渡过去，就已经很好。 | Maybe tomorrow does not need an answer; crossing tonight gently is enough. | `[NIGHT_FADE]` |
| 10 | 00:56.2 | 尾声大提琴 | — | — | 暮色大提琴暖垫标识 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

都市独白靠"中长流淌句 + 轻短收尾句"模拟思绪的松弛惯性：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 场景开句 | 18–22 字 | 把听众拉进雨夜感官 | 逗号停 260ms |
| 疲惫自述 | 20–25 字 | 略微连贯模拟白天的急促 | 顿号仅停 120ms |
| 转暖意象 | 18–24 字 | 节奏舒缓下来 | 逗号停 280ms |
| 深夜安放句 | 18–22 字 | 慢读柔收 | 逗号停 360ms |

**禁忌**：连续三句出现"其实/也许/总是"等虚词开头；音量起伏过大打破深夜耳机聆听舒适度。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 柔和逗号 | 240–320ms | 9 | ≈ 2.5s |
| 句末放气停 | 480–580ms | 6 | ≈ 3.2s |
| 霓虹空镜漂移 | 700–900ms | 3 | ≈ 2.5s |

与配乐对齐：贴合 `beatgrid_30` 三拍华尔兹摇曳律动，语音句末放气恰好踩在三拍子第三拍，自然接续雨声底噪与暖垫弦乐。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 9:16 套用极简磨砂白条样式（`preset_09`），单行 ≤ 13 汉字，低对比柔白字体避免深夜刷屏刺眼。
2. 字幕置中偏下（y ≈ 1160px），配合 250ms 轻柔淡入淡出，禁止弹跳与震动特效。
3. 英文副字幕 ≤ 38 字符/行，斜体或细体置于中文下方，行距宽松。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_14_复古港风霓虹人声槽混音_RetroHongKongVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_14_复古港风霓虹成套配乐包_RetroHongKongKit.json`
- **四轨分轨（`dialogue_voice_pocket` 留钢琴暖弦）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json`
- **空间 IR（私密车厢短混响 0.40s，wet 0.14）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_02_car_interior_0.40s.wav`
- **环境底噪（雨夜窗外细雨 −31 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_07_rainy_night_bedroom_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_09_极简磨砂白条_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_30_三拍暖烛治愈慢旅拍_Waltz34CandleHealing_45s_9x16.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_18_暮色大提琴暖垫苦甜尾声_TwilightCelloPadBittersweetCoda.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_02_car_interior_0.40s.wav" \
  -filter_complex "[0]highpass=f=85,equalizer=f=220:t=q:w=1.2:g=1.5[w0];[w0][1]afir=dry=10:wet=2[w];[w0][w]amix=2:weights='1 0.14',loudnorm=I=-16.0:TP=-1.5:LRA=6" \
  vo_nocturnal.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-20%" pitch="-1.5st">凌晨一点半的十字路口，<break time="260ms"/>红绿灯还在替空车数秒。</prosody>
<break time="700ms"/><prosody rate="-18%" pitch="-0.5st">街角二十四小时便利店的灯箱还亮着，<break time="240ms"/>门一推，风铃响了一声。</prosody>
<break time="700ms"/><prosody rate="-24%" pitch="-0.8st" volume="-2dB">把今晚平安渡过去，<break time="340ms"/>就已经很好。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 前半段（0–28s）与转暖段（29–60s）音高形成 +1 半音自然过渡
- [ ] 雨夜底噪在句间间隙清晰可闻，人声响度 −16.0 LUFS ±0.8 不刺耳
- [ ] 全片零说教鸡汤词，字幕柔和淡入淡出无跳闪
- [ ] 车厢 IR 湿比 ≤ 0.15，220 Hz 暖声激励不超过 +2 dB
