# VO-42 三十秒新品宣言重锤节奏 / 30s Product Launch Manifesto Punch Cadence

> **画幅** 9:16 · **时长** 30s · **整体语速** 260–295 CPM（中文字/分）/ 156–178 WPM（英文词/分）· **声线** 极具穿透力的干脆宣言中音，不嘶吼不油腻，靠“三连短句排比 + 渐快节拍调制 + 第 24 秒骤停落标”在 30 秒内完成品牌心智重击
> **适用**：硬件新品预告、开源工具发布宣言、设计理念 30s 快剪宣传片。区别于长篇 Keynote 演讲，本模板是 30 秒全速高压压缩版，禁止废话铺垫与冗长参数清单。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 275 CPM（随节拍从 250 逐段加速至 295 CPM） | SSML `rate="+0%"` → `"+10%"` → `"+18%"` |
| 基础音高 | 原调略沉，排比递增每句微升 +0.5st | `pitch="-0.5st"` → `"+0.5st"`，Slogan 沉回 `"-1st"` |
| 能量曲线 | 0–6s 破旧立新 → 6–15s 极短排比加速 → 15–23s 渐强攀峰 → 23–24s 绝对断气 → 24–30s 宣言定锚 | 与 `beatgrid_24` 90→140 BPM 渐快严格锁定 |
| 混响干度 | 极干贴面（`ir_01_tight_closet_0.35s.wav` wet 0.06） | 保证高速吐字零泥泞 |
| 句尾 | 短促如鼓点，句末零拖尾 | 排比末字干脆切断 |

**标记语义**：`[PUNCH_BEAT]` 单句 ≤ 6 字的重锤排比；`[ACCEL_STEP]` 语速递增 +6% 的加速台阶；`[DROP_VACUUM_850MS]` Slogan 落地前 850ms 全频抽空静默（切掉全部鼓点与合成器）；`[SLOGAN_ANCHOR]` 第 24.5 秒降速 20% 沉稳落锤的品牌宣言。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| B 打破旧范式 | 0.0–6.0s | 252 | 20–24 | 150 | 一句话否定行业旧妥协 |
| R1 三连排比 | 6.0–14.0s | 278 | 28–33 | 168 | `[PUNCH_BEAT]` 三句递增动作 |
| R2 高速冲刺 | 14.0–23.0s | 295 | 36–42 | 178 | `[ACCEL_STEP]` 密集场景快切 |
| V 抽空悬停 | 23.0–24.0s | 0 | 0 | 0 | `[DROP_VACUUM_850MS]` 绝对真空 |
| S 宣言定锚 | 24.0–30.0s | 205 | 12–16 | 122 | `[SLOGAN_ANCHOR]` + 能量标识 |
| **合计** | 30s | 均值 264 | **96–115** | — | 留 ≈ 3.4s 精准气口与真空 |

> 规则：30 秒总字数严控 ≤ 115 字；若文案出现任何“支持某某协议/长达某某小时”的说明书式长句，立即重写为“动词 + 结果”短语。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 破题宣言 | 工具不该让你等待，它该跟上你的直觉。 | Tools should not make you wait; they should move at the speed of instinct. | `rate="+0%"` |
| 2 | 00:06.0 | 排比一 | 砍掉冗长设置。 | Cut the clutter. | `[PUNCH_BEAT]` |
| 3 | 00:08.5 | 排比二 | 压缩每一次加载。 | Shrink every load. | `[PUNCH_BEAT]` +0.5st |
| 4 | 00:11.2 | 排比三 | 把算力塞进掌心。 | Put raw compute in your palm. | `[PUNCH_BEAT]` +1.0st |
| 5 | 00:14.2 | 高速冲刺一 | 从草图到渲染，零等待直出。 | From rough sketch to render, straight out with zero wait. | `[ACCEL_STEP]` +12% |
| 6 | 00:18.6 | 高速冲刺二 | 无论在书桌、机舱还是深夜街头，灵感落地只需一秒。 | Desk, cabin, or midnight street—one second from spark to frame. | `[ACCEL_STEP]` +18% |
| 7 | 00:23.0 | 真空骤停 | — | — | `[DROP_VACUUM_850MS]` |
| 8 | 00:24.0 | 宣言定锚 | 少一点摩擦，多一百倍创造。 | Less friction. A hundred times more creation. | `[SLOGAN_ANCHOR]` |
| 9 | 00:27.8 | 能量标识 | — | — | 全息能量绽放标识 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

30 秒宣言遵循"中句开刃 → 极短三连槌 → 长冲刺 → 真空 → 极简对仗 Slogan"：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 破题句 | 14–18 字 | 建立态度立场 | 逗号停 180ms |
| 排比短槌 | 5–8 字/句 | 像鼓点一样连砸三下 | 否，每句后停 220ms |
| 冲刺句 | 12–20 字 | 配合 0.5s 快切画面拉满肾上腺素 | 顿号仅停 80ms |
| 定锚宣言 | 10–14 字 | 对仗收尾、易记忆 | 逗号停 300ms |

**禁忌**：排比超过四句导致审美疲劳；第 23 秒抽空时还拖着长尾混响或 BGM 延音（必须用硬包络 40ms 干脆切断）。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 冲刺短顿号 | 80–120ms | 4 | ≈ 0.4s |
| 排比槌间空 | 220–260ms | 4 | ≈ 0.96s |
| 破题后转拍 | 320ms | 1 | 0.32s |
| 宣言前绝对真空 | 850ms | 1 | 0.85s |
| 标识留尾 | 900ms | 1 | 0.90s |

与配乐对齐：严格绑定 `beatgrid_24`（90 BPM 加速至 140 BPM），排比三连槌精准对齐小节一拍，真空骤停落在 23.0s 强拍断点，24.0s `[SLOGAN_ANCHOR]` 重音与低频 Sub Drop 同步。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 9:16 套用科幻全息青光扫描样式（`preset_37`），排比短槌采用居中超大单行字（≤ 8 字/屏），一屏一句瞬切。
2. `[DROP_VACUUM_850MS]` 期间彻底黑屏或仅留产品轮廓微光，无任何字幕。
3. `[SLOGAN_ANCHOR]` 使用双行居中大标题排版，保持静止 3.5 秒供截图传播。
4. 英文副字幕 ≤ 32 字符/行，全大写或强粗体短语保持海报张力。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_08_科技硬件发布人声槽混音_TechKeynoteVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`
- **四轨分轨（`dialogue_voice_pocket` 冲刺段恢复脉冲鼓）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json`
- **空间 IR（极干小空间 0.35s，wet 0.06 保证 295 CPM 不糊）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_01_tight_closet_0.35s.wav`
- **环境底噪（极简科技建筑静谧声场 −42 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_29_modern_elevator_lobby_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_37_科幻全息青光扫描_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_24_渐快节拍调制高潮_Accelerando90to140Climax_30s_9x16.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_04_未来全息能量绽放_FuturisticHologramPowerBloom.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_01_tight_closet_0.35s.wav" \
  -filter_complex "[0]highpass=f=95,acompressor=threshold=-16dB:ratio=4:attack=5:release=90[c];[c][1]afir=dry=10:wet=2[w];[c][w]amix=2:weights='1 0.06',loudnorm=I=-14.0:TP=-1.5:LRA=5" \
  vo_manifesto_30s.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="+10%" pitch="+0st">砍掉冗长设置。</prosody><break time="220ms"/>
<prosody rate="+12%" pitch="+0.5st">压缩每一次加载。</prosody><break time="220ms"/>
<prosody rate="+15%" pitch="+1st">把算力塞进掌心。</prosody>
<break time="850ms"/><prosody rate="-18%" pitch="-1st" volume="+1dB">少一点摩擦，<break time="300ms"/>多一百倍创造。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 30 秒内呈现清晰三段提速阶梯（252 → 278 → 295 CPM）与 Slogan 骤降（205 CPM）
- [ ] 第 23.0s 真空断气干脆利落，无音乐尾音泄露
- [ ] 全片总字数 ≤ 115 字，人声积分响度 −14.0 LUFS ±0.8，冲击力饱满不削波
- [ ] 排比短槌单屏 ≤ 8 汉字，Slogan 静止停留 ≥ 3.2 秒
