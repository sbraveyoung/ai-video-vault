# VO-44 历史编年体三幕史诗旁白节奏 / Historical Chronicle Three-Act Narration Blueprint (16:9)

> **画幅** 16:9 · **时长** 120s · **整体语速** 192–224 CPM（中文字/分）/ 116–135 WPM（英文词/分）· **声线** 厚重沉稳史官旁白，自带时间纵深感；纪年锚点如碑刻般清晰，转折关口收声让管弦与古钟推起时代重量
> **适用**：朝代兴衰节点、科技史/贸易史编年回顾、古地图与疆域变迁三幕长片（16:9）。本模板主打 **“公元年份钉锚 + 古今双视角声调分层 + 时代转折留白”**，避免念成枯燥的教科书大事年表。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 208 CPM | SSML `rate="-17%"`（以 250 CPM 为 100%） |
| 基础音高 | 比自然音域低 1.8 半音（厚重胸腔共鸣） | `pitch="-1.8st"` |
| 能量曲线 | 第一幕（起势）沉稳铺展 → 第二幕（转折）收紧增速 +6% → 第三幕（回望）降速 −8% 苍茫收束 | 仅在时代转折点提高胸腔厚度而不喊破音 |
| 年份锚点法 | 每个公元纪年/年号前停 300ms、报完再停 280ms | 年份单独作为微型字幕标题卡片出现 |
| 古今声调分层 | 叙述史实（低沉平推 −1.8st）；引述史料原句（略降速 −22%、略轻 −2 dB） | 清晰区分“史官评述”与“古籍原话” |

**标记语义**：`[ERA_STAMP_300MS]` 纪年坐标前后停顿锚点；`[CHRONICLE_QUOTE]` 史料/碑文引语专用低声缓读；`[TURNING_POINT_1400MS]` 历史大转折处的 1.4 秒管弦/钟声呼吸窗；`[LONG_VIEW_CLOSE]` 第三幕拉远至百年尺度时的缓沉收尾。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| Act 1 秩序初成 | 0–38s | 206 | 112–122 | 124 | 第一个纪年锚点 + 地理/制度底盘 |
| Act 2 裂缝与转折 | 38–82s | 218 | 134–146 | 132 | 危机叠起 + 史料引语 + `[TURNING_POINT_1400MS]` |
| Act 3 百年回望 | 82–120s | 194 | 96–108 | 116 | `[LONG_VIEW_CLOSE]` 留 5s 尾声余韵 |
| **合计** | 120s | 均值 207 | **342–376** | — | 留 ≈ 16.5s 纪年锚定与史诗留白 |

> 规则：全片最多设置 **4 个纪年锚点**（例如 713 / 755 / 763 / 百年后）；年份超过 5 个会让观众产生背历史题的疲惫感。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 纪年一 | 公元七百一十三年。长安朱雀大街晨鼓落尽，百余坊市同时开扉。 | The year 713. As dawn drums fade along Vermilion Bird Avenue, a hundred wards unbolt their gates. | `[ERA_STAMP_300MS]` |
| 2 | 00:14.0 | 盛世底盘 | 运河船帆连绵千里，丝路驼铃昼夜不绝，这曾是东亚最精密的贸易与礼法网络。 | Canal sails stretch a thousand li; Silk Road bells never sleep—East Asia's most intricate web of trade and law. | 稳推 206 CPM |
| 3 | 00:29.5 | 隐患埋笔 | 然而，帝国版图越向西延伸，边镇兵权与中枢财赋的裂隙就越深。 | Yet the farther the frontier stretched west, the wider the rift between border garrisons and the capital's purse. | `[PAUSE_750MS]` |
| 4 | 00:38.0 | 纪年二 | 公元七百五十五年冬。范阳铁骑南下，原本需要三月的路程，只走了三十日。 | Winter of 755. Iron cavalry marched south from Fanyang, crossing a three-month road in thirty days. | `[ERA_STAMP_300MS]` 增速 +6% |
| 5 | 00:53.0 | 史料引语 | 旧史只留下一句冷笔：烽火连天，驿道尽断。 | The old chronicle leaves one austere line: beacon fires joined the sky, and every post road broke. | `[CHRONICLE_QUOTE]` |
| 6 | 01:03.5 | 时代转折窗 | — | — | `[TURNING_POINT_1400MS]` 鼓乐骤收 |
| 7 | 01:05.0 | 转折判定 | 战火并非一夜摧毁繁华，它彻底改写的，是财政重心向江南迁徙的百年轨道。 | War did not erase splendor overnight; it bent the century-long gravity of wealth southward to Jiangnan. | 沉稳落锤 |
| 8 | 01:22.0 | 纪年三 | 八年之后，硝烟渐散，可昔日的府兵与均田制度，再未回到历史舞台。 | Eight years on, smoke cleared, yet the old militia and land-equalization system never returned. | `[ERA_STAMP_300MS]` |
| 9 | 01:38.0 | 百年回望 | 站在千年之外回望，盛世从不是一条笔直的线，而是危机与重塑交替的弧光。 | Seen across a millennium, golden ages are never straight lines, only arcs of crisis and reinvention. | `[LONG_VIEW_CLOSE]` |
| 10 | 01:54.5 | 历史标识 | — | — | 黑胶竖琴收束标识 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

史诗编年体依靠"短纪年碑刻 + 对仗铺陈长句 + 简短古籍引语"形成史书韵律：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 纪年锚点 | 6–9 字（公元某年冬） | 如石碑刻字确立坐标 | 否，前后各停 300ms |
| 盛世/格局铺陈 | 24–30 字 | 宽银幕宏大视野展开 | 逗号停 280ms |
| 史料引语 | 10–16 字 | 降声降温抽离叙述者 | 冒号后 280ms |
| 历史评断 | 22–28 字 | 因果凝练，给三幕定调 | 逗号停 340ms |

**禁忌**：用现代网络热梗解构历史严肃感；年份连续堆叠不给画面地图推拉留时间。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 纪年前后定锚 | 300ms | 6 | 1.80s |
| 常规句号沉停 | 650–800ms | 9 | ≈ 6.50s |
| 史料引语缓冲 | 450ms | 2 | 0.90s |
| 时代转折管弦窗 | 1400ms | 2 | 2.80s |
| 尾声黑胶余韵 | 4500ms | 1 | 4.50s |

与配乐对齐：贴合 `beatgrid_38` 90s 东方美学三幕网格（拉伸至 120s 三幕结构），在 1:03.5 `[TURNING_POINT_1400MS]` 让 `40_/bundle_02` 切入低音大鼓与深弦过渡。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 16:9 套用大唐史诗烫金大字样式（`preset_34`），单行 ≤ 18 汉字；纪年锚点同步在画面左上角或中央浮现大号碑刻年份（`713 AD`）。
2. `[CHRONICLE_QUOTE]` 史料引语使用斜体淡金双引号排版，视觉上与正文旁白区分。
3. `[TURNING_POINT_1400MS]` 期间清屏，让古地图红线推进或战火空镜独自占满视野。
4. 英文副字幕 ≤ 44 字符/行，历史专名规范拼写（`Chang'an`, `Jiangnan`, `Silk Road`）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_16_史诗大片预告人声槽混音_EpicTrailerVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_16_史诗大片预告成套配乐包_EpicTrailerKit.json`
- **四轨分轨（`dialogue_voice_pocket` 留恢弘弦乐低频）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json`
- **空间 IR（古宫庭院 2.90s，wet 0.14 营造历史空间厚重感）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_15_ancient_palace_courtyard_2.90s.wav`
- **环境底噪（旧书馆档案静谧空气 −36 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_24_vintage_bookstore_aisle_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_34_大唐史诗烫金大字_16x9.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_38_横屏九十秒三幕东方美学纪录_Guofeng3ActDocumentary_90s_16x9.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_38_历史档案暖黑胶竖琴收束_HistoricalArchiveWarmVinylHarpCadence.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_15_ancient_palace_courtyard_2.90s.wav" \
  -filter_complex "[0]highpass=f=75,equalizer=f=180:t=q:w=1.2:g=2[d];[d][1]afir=dry=10:wet=2[w];[d][w]amix=2:weights='1 0.14',loudnorm=I=-15.5:TP=-1.5:LRA=7" \
  vo_chronicle_3act.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-18%" pitch="-1.8st">公元七百一十三年。</prosody><break time="300ms"/>
<prosody rate="-17%" pitch="-1.8st">长安朱雀大街晨鼓落尽，<break time="280ms"/>百余坊市同时开扉。</prosody>
<break time="750ms"/><prosody rate="-22%" pitch="-2st" volume="-2dB">旧史只留下一句冷笔：<break time="280ms"/>烽火连天，驿道尽断。</prosody>
<break time="1400ms"/><prosody rate="-20%" pitch="-1.8st">盛世从不是一条笔直的线，<break time="340ms"/>而是危机与重塑交替的弧光。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 全片纪年锚点 ≤ 4 个，每个纪年前后留足 280–300ms 停顿
- [ ] 史料引语与史官正文在语速和音量上有可感知分层
- [ ] 第 63.5 秒时代转折窗留白 ≥ 1.4 秒，配乐自然顶起
- [ ] 人声积分响度 −15.5 LUFS ±0.8，180 Hz 胸腔暖度浑厚不浑浊
