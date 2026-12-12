# VO-48 双声部「主旁白 + 犀利评论员」时间网格 / Dual-Voiceover Narrator + Commentator Timing Grid (16:9)

> **画幅** 16:9 · **时长** 90s · **整体语速** 主旁白（Track A）238 CPM / 评论员（Track B）278 CPM（英文 144 / 168 WPM）· **声线设计** Track A 为一本正经、低沉克制的纪录片主旁白（左偏 −12% 声像）；Track B 为轻快敏捷、略带冷幽默的拆台评论员（右偏 +12% 声像、音高 +2st）；**均为外部独立 TTS 声线位，严禁克隆真实人物**
> **适用**：商业奇闻复盘、影视/设计神逻辑拆解、反常识科普。区别于两人平权闲聊的播客模板，本模板是 **80% 正经主叙述 + 20% 精准冷吐槽插刀** 的非对称双声部时间网格，重点解决“抢话撞音、节奏失控、吐槽过密变吵闹”三大工程问题。

---

## 1. 双声部声学分层 DNA / Dual-Voice Acoustic DNA

| 维度 | Track A（冷静主旁白） | Track B（犀利评论员） |
| :--- | :--- | :--- |
| 占片时长比 | 75%–80% | 15%–20%（全片严格 5 次精准插评） |
| 基础语速 | 238 CPM（SSML `rate="-5%"`） | 278 CPM（SSML `rate="+11%"`） |
| 基础音高 | `pitch="-1.5st"`（权威沉稳） | `pitch="+1.5st"`（轻快灵动） |
| 立体声像（Pan） | 左偏 12%（`pan=stereo|c0=0.56*c0|c1=0.44*c0`） | 右偏 12%（`pan=stereo|c0=0.44*c0|c1=0.56*c0`） |
| EQ 避让 | 200 Hz 暖厚 +1.5 dB，3 kHz 平直 | 140 Hz 高通收紧，3.2 kHz 亮感 +2 dB |
| 混响干度 | 木质录音室 wet 0.08 | 极干贴耳 wet 0.03（像直接凑到耳边补刀） |

**标记语义**：`[GUARD_180MS]` 主旁白收尾后强制留出的 180ms 防撞音切入保护垫（绝不硬抢叠音导致听不清）；`[QUIP_STING]` Track B 短促插评（≤ 12 汉字、≤ 2.6 秒），入场同时伴随清脆响指/拨弦点缀且 BGM 瞬降 −14 dB；`[DEADPAN_RESUME]` Track A 假装没听见、隔 260ms 继续一本正经往下讲的冷面喜剧拍。

---

## 2. 双声部语速与占比预算 / Dual-Track Speed Budget

| 段落 | 时间窗 | Track A 汉字 | Track B 汉字 | 插评次数 | 喜剧/信息结构 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| S1 正经开场 | 0–18s | 56–62 | 9–12 | 1 | 严肃建局 → 第一次轻刺破防 |
| S2 规则展开 | 18–46s | 88–96 | 18–24 | 2 | 宏大叙事与现实细节形成反差 |
| S3 高潮反转 | 46–72s | 78–86 | 16–22 | 2 | 揭示底层真相 + 最狠一记补刀 |
| S4 共识落幕 | 72–90s | 46–52 | 8–10 | 1 | 唯一一次双声部达成统一收尾 |
| **合计** | 90s | **268–296** | **51–68** | **6 次** | 防撞保护 + 换气 ≈ 8.4s |

> 规则：**Track B 每次发言绝对不能超过 14 个汉字（英文 ≤ 9 词）**；超过 3 秒就会从“点睛评论员”退化成“抢戏话痨”。

---

## 3. 逐拍双轨交接网格 / Beat-by-Beat Dual-Voice Grid

| # | 时间码 | 声部 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | **A 主旁白** | 这座耗资三亿的新地标，号称能抵御百年一遇的台风。 | This three-hundred-million landmark claimed to withstand a century storm. | `-1.5st` 庄重 |
| 2 | 00:07.8 | **B 评论员** | 结果剪彩当天，它先输给了一阵微风。 | Then on opening day, it lost to a light breeze. | `[GUARD_180MS]` + `[QUIP_STING]` |
| 3 | 00:11.0 | **A 主旁白** | 原因并不复杂。设计团队把百分之八十的预算，都花在了外立面曲面玻璃上。 | The cause was simple: eighty percent of the budget went into curved facade glass. | `[DEADPAN_RESUME]` |
| 4 | 00:20.5 | **B 评论员** | 翻译一下：好看排第一，排水管排最后。 | Translation: looks came first, drains came last. | `[QUIP_STING]` |
| 5 | 00:24.2 | **A 主旁白** | 更精妙的是，为了保证外观极简，设计师取消了全部外露检修口。 | Even more ingeniously, every exterior access hatch was erased for minimalism. | 严肃平推 238 CPM |
| 6 | 00:34.0 | **B 评论员** | 只要坏一颗灯泡，就得请高空蜘蛛人加班。 | One dead bulb, and you summon high-altitude riggers. | `[QUIP_STING]` |
| 7 | 00:38.2 | **A 主旁白** | 事实上，类似“为了视觉纯净牺牲维护成本”的案例，在工业史上反复上演。 | In truth, trading maintainability for visual purity repeats across industrial history. | 转入理性分析 |
| 8 | 00:50.0 | **A 主旁白** | 验收当天，所有指标在干燥晴朗的展厅里都拿了满分。 | On sign-off day, every metric scored perfection inside a dry sunny showroom. | 铺垫反差 |
| 9 | 00:58.2 | **B 评论员** | 唯一忘了测试的变量，叫“真实世界”。 | The only untested variable was called reality. | `[QUIP_STING]` 全片最狠 |
| 10 | 01:02.0 | **A 主旁白** | 半年后的二次改造，只花了原预算的百分之三，却彻底解决了渗水与检修难题。 | Six months later, a retrofit costing three percent solved leaks and access for good. | `[DEADPAN_RESUME]` |
| 11 | 01:14.0 | **A 主旁白** | 真正经得起时间检验的好设计，从来不在效果图里，而在雨季的第三年。 | Design that endures never lives in renders; it lives in its third rainy season. | 沉稳升华 |
| 12 | 01:22.2 | **B 评论员** | 还有，记得给排水管留条活路。 | Also, leave the drainpipes a way out. | 轻收 + 响指标识 |

---

## 4. 防撞音与交接时间标尺 / Anti-Collision Handoff Rules

| 交接方向 | 保护间隙 | 声学处理 | 效果 |
| :--- | ---: | :--- | :--- |
| A 结束 → B 切入 | 180ms（精确） | BGM 瞬闪 −14 dB，插清脆响指 | 利落接梗不踩字尾 |
| B 结束 → A 恢复 | 260–320ms | BGM 250ms 缓升回 −20 dB | 留给观众发笑半拍，A 冷面重启 |
| A 连续段内换气 | 380–450ms | 无额外 SFX | 维持权威纪录片质感 |
| 结尾双声落幕 | 350ms | B 收尾后 400ms 进响时钟音 | 轻巧留白结束 |

**禁忌**：Track B 还没说完 Track A 就抢回话筒（导致双音轨中频打架）；Track B 超过 2 句连续发言抢走主叙事权。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| A→B 防撞垫 | 180ms | 5 | 0.90s |
| B→A 冷面回拍 | 280ms | 5 | 1.40s |
| A 句间常规停 | 380–440ms | 10 | ≈ 4.10s |
| 结尾标识缓冲 | 2000ms | 1 | 2.00s |

与配乐对齐：贴合 `beatgrid_40` 5/4 拍非对称快门纪实网格，Track B 的每次插评刚好落在非对称第 5 拍的俏皮反拍上，增强冷幽默错位感。

---

## 6. 双声部字幕区分规则 / Dual-Voice Subtitle Rules

1. 16:9 套用纪录片极简细体双语样式（`preset_12`）作为 Track A 主字幕（象牙白，居中偏下）；Track B 插评触发 **琥珀黄胶囊小框 + 轻右偏对齐**，让静音观众也能一眼识别“哪句是吐槽”。
2. 单行限制：Track A ≤ 20 汉字；Track B 强制单行 ≤ 12 汉字，不折两行。
3. 英文副字幕 ≤ 42 字符/行，Track B 英文加方括号或斜体（`[Translation: looks first, drains last.]`）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_11_轻喜剧综艺快剪人声槽混音_ComedyFastCutVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_11_轻喜剧综艺快剪成套配乐包_ComedyFastCutKit.json`
- **四轨分轨（Track B 出现时静音 `pad` 仅留 `bass/pizzicato` 留白）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_12_lighthearted_pizzicato_explainer.json`
- **空间 IR（木质录音间 0.50s，Track A 湿比 0.08 / Track B 湿比 0.03）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **环境底噪（复古餐馆轻微氛围 −38 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_22_retro_diner_booth_night_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_40_横屏五四拍非对称快门纪实_Asymmetric54ShutterMontage_45s_16x9.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_48_杂志大片清脆响指与钟音_EditorialMagazineCrispFingerSnapChime.wav`

```bash
# 双声部声像分离与响度对齐混流（Track A 左偏12%，Track B 右偏12%）
ffmpeg -i track_a_narrator.wav -i track_b_commentator.wav \
  -filter_complex "[0]highpass=f=80,equalizer=f=200:t=q:w=1.2:g=1.5,pan=stereo|c0=0.56*c0|c1=0.44*c0[a];[1]highpass=f=140,equalizer=f=3200:t=q:w=1.3:g=2.0,pan=stereo|c0=0.44*c0|c1=0.56*c0[b];[a][b]amix=2:normalize=0,loudnorm=I=-15.0:TP=-1.5:LRA=6" \
  dual_narrator_commentator.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-5%" pitch="-1.5st">这座耗资三亿的新地标，号称能抵御百年一遇的台风。</prosody>
<break time="180ms"/><prosody rate="+11%" pitch="+1.5st">结果剪彩当天，它先输给了一阵微风。</prosody>
<break time="280ms"/><prosody rate="-5%" pitch="-1.5st">原因并不复杂。设计团队把百分之八十的预算，都花在了外立面曲面玻璃上。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] A→B 交接处保护间隙严格在 160–220ms，零叠字撞音
- [ ] Track B 全片插评 5–6 次，单次 ≤ 14 字且立体声像右偏 +12%
- [ ] 双声部在字幕颜色与对齐位置上清晰可辨，静音观看零混淆
- [ ] 合并人声轨积分响度 −15.0 LUFS ±0.8，真峰值 ≤ −1.5 dBTP
