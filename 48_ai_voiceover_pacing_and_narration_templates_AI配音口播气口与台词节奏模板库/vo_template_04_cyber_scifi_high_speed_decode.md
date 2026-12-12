# VO-04 赛博科幻高速解码播报 / Cyber Sci-Fi High-Speed Decode Broadcast

> **画幅** 9:16 · **时长** 40s · **整体语速** 300–340 CPM / 175–195 WPM · **声线** 中性、略带机械感的系统播报音，清脆、零情绪波动，可加轻微比特粉碎；不使用任何已知虚拟偶像或影视 AI 角色音色
> **适用**：赛博世界观设定速览、"系统解码"式剧情开场、科幻短剧信息流旁白。全部台词为原创占位。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | 落地 |
| :--- | :--- | :--- |
| 基础语速 | 320 CPM（全库最快档之一） | `rate="+28%"` |
| 音高 | 原调，句内几乎无起伏 | `pitch="+0st"`，`contour` 平直 |
| 音色处理 | 机械感但可懂 | `acrusher=bits=10:mix=0.12` + 3 kHz +2 dB |
| 节奏 | 以"数据包"为单位：4–6 字一组 | 组间 90ms 微停顿 |
| 情绪 | 冰冷 → 警报 → 静默 | 警报段 `[SPEED_UP_115]` |

**标记**：`[PACKET]` 4–6 字数据组边界（90ms）；`[GLITCH_STUTTER]` 首字重复一次（如"警—警告"），每 15s 最多 1 次；`[SYSTEM_SILENCE_800MS]` 断电式绝对静音，BGM 同步切断。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | CPM | 字数 | 功能 |
| :--- | :--- | ---: | ---: | :--- |
| 启动 | 0–3s | 300 | 14–15 | 系统上线提示 |
| 解码 1 | 3–14s | 330 | 58–60 | 世界观三项参数 |
| 解码 2 | 14–24s | 335 | 54–56 | 异常数据 |
| 警报 | 24–31s | 345 | 38–40 | 节奏冲顶 |
| 断电 | 31–32s | 0 | 0 | 绝对静默 |
| 结论 | 32–40s | 260 | 32–35 | 降速给出悬念 |
| **合计** | 40s | 均 305 | **196–205** | 停顿 ≈ 3.2s |

> 高速播报的可懂度红线：任意 2 秒窗口不超过 12 个汉字；超过就删修饰词，不要压缩停顿。

---

## 3. 逐拍台词结构 / Beat Map

| # | 时间码 | 拍点 | 原创占位台词 | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 启动 | 系统上线。[PACKET]正在解码第零七区。 | System online. Decoding Sector 07. | 句首 `[PAUSE_150MS]` |
| 2 | 00:03.0 | 参数 1 | 人口：一千二百万。[PACKET]夜间时长：二十一小时。 | Population: 12 million. Night length: 21 hours. | 冒号后 120ms |
| 3 | 00:07.4 | 参数 2 | 天空：被广告屏完全覆盖。 | Sky: fully covered by ad screens. | `[EMPHASIS_UP]`完全覆盖 |
| 4 | 00:10.6 | 参数 3 | 唯一的自然光源，来自地下三层的一株植物。 | The only natural light comes from one plant, three floors below. | `[PACKET]` ×2 |
| 5 | 00:14.0 | 异常 1 | 检测到异常。[PACKET]该植物，昨夜开花。 | Anomaly detected. The plant bloomed last night. | `[PAUSE_350MS]` |
| 6 | 00:18.2 | 异常 2 | 开花时间，与全城断网时间，完全重合。 | Bloom time matches the citywide blackout. | 逗号 110ms |
| 7 | 00:22.0 | 异常 3 | 误差：零点零零一秒。 | Margin: 0.001 seconds. | 数字逐字 |
| 8 | 00:24.0 | 警报 | 警—警告。[PACKET]未知信号正在接管主控。 | Wa—warning. Unknown signal seizing control. | `[GLITCH_STUTTER]` `[SPEED_UP_115]` |
| 9 | 00:27.4 | 警报 | 防火墙失效，[PACKET]六十秒内全域重启。 | Firewall down. Full reboot in sixty seconds. | `[EMPHASIS_UP]`六十秒 |
| 10 | 00:31.0 | 断电 | — | — | `[SYSTEM_SILENCE_800MS]` |
| 11 | 00:32.0 | 结论 | 重启完成。[PACKET]城市恢复正常。 | Reboot complete. City nominal. | `[SLOW_DOWN_85]` |
| 12 | 00:35.6 | 钩子 | 只是，所有的广告屏，都在播放同一朵花。 | Except every screen now shows the same flower. | `[DROP_TO_WHISPER_PACE]` |

---

## 4. 句长节奏表 / Sentence Rhythm

| 句型 | 字数 | 结构 | 规则 |
| :--- | :--- | :--- | :--- |
| 状态句 | 4–6 | "系统上线。" | 句号 220ms（比常规短） |
| 键值句 | 键 2 字 + 值 4–8 字 | "人口：一千二百万" | 冒号后 120ms，值部分 +5% 速 |
| 描述句 | 12–18 | 用 `[PACKET]` 切 2–3 组 | 组间 90ms |
| 警报句 | 8–12 | 含口吃一次 | 不换气连读 |
| 钩子句 | 16–18 | 降速长句 | 全片唯一气声 |

键值句的"值"部分统一用阿拉伯数字字幕、中文念法，确保 TTS 不读成英文。

---

## 5. 气口预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 数据包 | 90ms | 10 | 0.9s |
| 逗号/冒号 | 110–120ms | 9 | ≈ 1.0s |
| 句号 | 220–260ms | 6 | ≈ 1.4s |
| 断电静默 | 800ms | 1 | 0.8s |

高速播报几乎无吸气声：TTS 端关闭 breath 插入；真人配音需在后期把吸气衰减到 −40 dB 以下。

---

## 6. 字幕切分规则 / Subtitle Rules

1. 每个 `[PACKET]` 组 = 一条字幕，持续 0.6–1.4s，采用扫描故障花字逐字闪现。
2. 键值句的"键"用青色、"值"用洋红，数字使用等宽字形。
3. 断电 800ms 内画面与字幕同时清空，重启后字幕从屏幕底部扫描线进入。
4. 英文副字幕全大写，≤ 32 字符/行，与中文一一对应。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_06_赛博雨夜暗黑人声槽混音_CyberpunkRainNoirVoiceBed_60s.wav`
- **配套清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_06_赛博雨夜暗黑成套配乐包_CyberpunkRainNoirKit.json`
- **四轨分轨（120 BPM / Fm；警报段切 `climax_drop`）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_03_cyberpunk_neon_drive.json`
- **空间 IR（车舱 0.40s，wet 0.10，制造近讲机舱感）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_02_car_interior_0.40s.wav`
- **底噪（夜间地铁站台，−30 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_26_subway_platform_night_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_24_赛博扫描故障花字_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_09_星际科幻128BPM故障微粒跃迁_SciFi128WarpGrid_30s_9x16.json`
- **片尾标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_03_赛博霓虹合成器收束_CyberNeonSynthResolve.wav`

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+28%">系统上线。<break time="90ms"/>正在解码第零七区。
人口：<break time="120ms"/><say-as interpret-as="cardinal">12000000</say-as>。</prosody>
<break time="800ms"/><prosody rate="+5%" volume="-6dB">只是，所有的广告屏，都在播放同一朵花。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 任意 2s 窗口 ≤ 12 字；口吃标记 ≤ 2 次
- [ ] 比特粉碎 mix ≤ 0.15，STOI 可懂度 ≥ 0.85
- [ ] 断电静默期间总线电平 < −60 dBFS
- [ ] 人声 −14.5 LUFS，−1.5 dBTP
