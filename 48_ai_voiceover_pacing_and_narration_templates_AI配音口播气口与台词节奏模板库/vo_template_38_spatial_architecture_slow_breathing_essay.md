# VO-38 建筑空间光影漫游慢呼吸散文口播 / Architecture Spatial Essay Slow-Breathing Narration

> **画幅** 16:9 · **时长** 120s · **整体语速** 148–176 CPM（中文字/分）/ 90–108 WPM（英文词/分）· **声线** 温润沉静低中音散文旁白，如美术馆语音导览般不催促、不解释过度，允许镜头比台词走得更慢
> **适用**：清水混凝土美术馆、古建院落光影推移、极简住宅空间漫游等 16:9 建筑影像散文。本模板以 **4 秒自然呼吸周期**与 **35% 以上纯空镜留白率** 为核心，避免把建筑散文念成房产中介推销词。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 162 CPM | SSML `rate="-35%"`（以 250 CPM 为 100%） |
| 基础音高 | 比自然音域低 1.0 半音 | `pitch="-1st"` |
| 能量曲线 | 极其柔和的潮汐起伏，句首轻推、句尾自然融进大厅混响 | 全片零爆破重音，音量波动在 ±1.5 dB 内 |
| 空间融合 | 借 `ir_13_museum_marble_rotunda_3.10s.wav` 叠加 0.16 湿比，让声像退后半步 | 禁止贴麦大口喘气，吸气柔化至 −38 dBFS |
| 句尾 | 末字延长 15%，尾音自然衰减入建筑空间尾响 | `<prosody rate="-40%">` 收尾短语 |

**标记语义**：`[BREATH_CYCLE_4S]` 完整 4 秒（口播 2.2s + 静默 1.8s）呼吸单元；`[LIGHT_SHIFT_3200MS]` 日影移动或横摇空镜的 3.2 秒长静默；`[DETACH_FROM_CUT]` 语音跨越镜头切点 0.6 秒后才停顿，避免机械看图说话；`[SPACE_OPEN]` 从狭小廊道切至开阔中庭时的降速留白。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| E 入口收束 | 0–22s | 158 | 34–40 | 96 | 窄廊阴影与脚步/风声定场 |
| L 光线切面 | 22–56s | 165 | 56–64 | 100 | 描写高窗、格栅与墙面明暗交界 |
| V 中庭豁然 | 56–88s | 152 | 46–54 | 92 | `[SPACE_OPEN]` 大尺度留白 12 秒 |
| M 材质时间 | 88–108s | 164 | 32–38 | 98 | 触觉：石材、旧木、水面倒影 |
| R 退场余白 | 108–120s | 148 | 12–16 | 88 | 末句落在 113s，留 7 秒纯环境声 |
| **合计** | 120s | 均值 160 | **180–212** | — | 留 ≈ 43s（≈36%）空间静默 |

> 规则：全片两分钟总汉字绝不超过 212 字；每当画面切换至新的建筑尺度（从窄门到穹顶），先让纯画面流动至少 2.5 秒，声音才轻轻浮起。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:03.0 | 延后入声 | 走进这座建筑之前，视线先被一道两米宽的矮墙收住。 | Before entering, a low wall narrows the gaze. | 0–3s 纯底噪 |
| 2 | 00:11.5 | 留白 | — | — | `[LIGHT_SHIFT_3200MS]` |
| 3 | 00:15.0 | 廊道体感 | 走廊很暗，脚步声却忽然变得清晰。 | The corridor dims, yet every footstep clarifies. | `[BREATH_CYCLE_4S]` |
| 4 | 00:25.0 | 光切面 | 上午十点，北侧天窗把一道斜光刚好切在素混凝土墙面上。 | At ten a.m., the north skylight cuts cleanly across raw concrete. | `[DETACH_FROM_CUT]` |
| 5 | 00:39.0 | 慢看材质 | 没有装饰线条，模板留下的拉杆孔，本身就是秩序。 | No ornament; the tie-rod holes form their own quiet grid. | `[LIGHT_SHIFT_3200MS]` |
| 6 | 00:56.0 | 中庭豁然 | 转过拐角，屋顶突然抬高十二米。 | Past the bend, the ceiling lifts twelve meters at once. | `[SPACE_OPEN]` |
| 7 | 01:08.0 | 长空镜 | — | — | 6 秒纯空镜 + 穹顶声场 |
| 8 | 01:14.5 | 空间与风 | 建筑并不真正围合空间，它只是给风与光线，划出一处暂留的容器。 | Architecture does not trap space; it holds a vessel for wind and light. | 语速降 4% |
| 9 | 01:30.0 | 水院倒影 | 院子中央一池浅水，把整片云影拉低到脚边。 | A shallow court of water brings the drifting clouds to foot level. | `[LIGHT_SHIFT_3200MS]` |
| 10 | 01:44.0 | 退场尾句 | 好的空间从不要求你仰望，它只让你慢下来。 | Good architecture never demands awe; it simply asks you to slow down. | 113s 后静默至 120s |
| 11 | 01:55.5 | 尾声颂钵 | — | — | 水滴颂钵清音标识 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

空间散文遵循"短起—长展—静默—微收"的呼吸潮汐：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 空间触发句 | 12–16 字 | 轻轻点出光线或尺度变化 | 逗号停 360ms |
| 肌理展开句 | 18–24 字 | 延展视觉停留时间 | 逗号停 320ms |
| 哲学凝练句 | 20–26 字 | 全片仅 2 处，前后各留 ≥ 3s | 逗号停 420ms |
| 尾声余白句 | 14–18 字 | 不做号召，静静收束 | 逗号停 450ms |

**禁忌**：在镜头切点整秒开口（显得像自动配图）；使用"震撼/绝美/大师级"等空洞赞美词，全部替换为具体尺度、方位与材质词。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号呼吸 | 320–420ms | 10 | ≈ 3.7s |
| 句号长休止 | 1200–1600ms | 7 | ≈ 9.8s |
| 光影长留白 | 3200–6000ms | 5 | ≈ 22.5s |
| 片头片尾纯声场 | 3000 + 7000ms | 2 | 10.0s |

与配乐对齐：读取 `beatgrid_12` 80 BPM 胶片留白慢剪网格，语音不在重拍起句，而落在每两小节的第三拍弱拍轻轻浮出，制造漂浮电影感。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 16:9 套用慢电影诗意留白衬线样式（`preset_40`），单行 ≤ 18 汉字，字号偏小而精致，底部留白 ≥ 7% 画面高度。
2. 字幕采用 350ms 淡入 / 350ms 淡出，拒绝硬切弹出；长静默段完全清屏，让建筑构图 100% 裸露。
3. 英文副字幕 ≤ 42 字符/行，全句柔和淡入，不拆断诗意隐喻短语。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_09_治愈自然纪录人声槽混音_HealingNatureDocVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_09_治愈自然纪录成套配乐包_HealingNatureDocKit.json`
- **四轨分轨（`dialogue_voice_pocket` 留极轻弦乐空气垫）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json`
- **空间 IR（大理石穹顶大厅 3.10s，wet 0.16）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav`
- **环境底噪（美术馆石厅空气声 −32 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_40_慢电影诗意留白衬线_16x9.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_12_人文纪录80BPM胶片留白慢剪_DocLofi80FilmPacing_60s_16x9.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_45_极简水疗水滴与颂钵清音_MinimalistSpaWaterDropSingingBowlChime.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav" \
  -filter_complex "[0]highpass=f=80,lowpass=f=14500[d];[d][1]afir=dry=10:wet=2[w];[d][w]amix=2:weights='1 0.16',loudnorm=I=-16.5:TP=-1.5:LRA=6" \
  vo_arch_essay.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><break time="3000ms"/><prosody rate="-35%" pitch="-1st">走进这座建筑之前，<break time="360ms"/>视线先被一道两米宽的矮墙收住。</prosody>
<break time="3200ms"/><prosody rate="-36%" pitch="-1st">转过拐角，<break time="380ms"/>屋顶突然抬高十二米。</prosody>
<break time="3200ms"/><prosody rate="-40%" pitch="-1.2st">好的空间从不要求你仰望，<break time="450ms"/>它只让你慢下来。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 纯静默与环境留白占总时长 ≥ 35%（≥ 42 秒）
- [ ] 首句延后 ≥ 2.5 秒进入，尾句早于画面结束 ≥ 6 秒收声
- [ ] 大理石穹顶 IR 经 80 Hz 高通与 14.5 kHz 柔滚降，不浑浊不刺耳
- [ ] 人声积分响度 −16.5 LUFS ±0.8，真峰值 ≤ −1.5 dBTP
