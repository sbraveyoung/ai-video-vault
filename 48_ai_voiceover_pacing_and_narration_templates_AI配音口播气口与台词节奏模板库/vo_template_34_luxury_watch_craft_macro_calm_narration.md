# VO-34 高奢腕表与精密工艺微距冷静口播 / Luxury Horology & Precision Craft Macro Calm Narration

> **画幅** 9:16 · **时长** 60s · **整体语速** 170–198 CPM（中文字/分）/ 105–122 WPM（英文词/分）· **声线** 醇厚克制中性中低音，绝对干净无唇齿口水音（Anti-ASMR Hygiene），像博物馆策展人或独立制表师讲解
> **适用**：高奢腕表、机械结构微距、手工皮革/瓷器/光学镜头等高客单工艺短片。区别于促销带货，本模板刻意剔除感叹句与焦虑催单，用极稳的 6/8 拍留白托出微距材质与机械嘀嗒声。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 184 CPM | SSML `rate="-26%"`（以 250 CPM 为 100%） |
| 基础音高 | 比自然音域低 1.0 半音 | `pitch="-1st"` |
| 能量曲线 | 全片动态范围极窄（LRA 4–5 LU），如丝绸滑过无尖峰 | 严禁 `[EMPHASIS_UP]` 爆音，仅靠句前微停突出参数 |
| 唇齿与呼吸净化 | 高通 90 Hz + 唇齿瞬态抑制 + 呼吸声衰减 −18 dB | 绝对禁止刻意放大吞咽、咂嘴等伪 ASMR 杂音 |
| 句尾 | 柔和下沉 1 半音后迅速收气，给机械表摆轮声让位 | `<prosody pitch="-1st">` 柔收 |

**标记语义**：`[MACRO_HOLD_900MS]` 留给微距齿轮/倒角反光空镜的 900ms 静默；`[SPEC_CLEAN]` 报出数字/材质时的清晰慢读（语速再降 8%）；`[SILK_BREATH]` 无声换气位（320ms，门限彻底静音）；`[BRAND_RESTRAINT]` 收尾宣言不拉高音调，保持平视克制。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| M 质感起手 | 0.0–9.0s | 175 | 20–24 | 108 | 描写一个微观动作或光线反射 |
| C 核心工艺 | 9.0–24.0s | 188 | 38–43 | 116 | 拆解手工倒角/装配工序 |
| N 精密数字 | 24.0–38.0s | 180 | 34–38 | 110 | 仅放 2 个量化工艺参数 `[SPEC_CLEAN]` |
| T 时间哲学 | 38.0–51.0s | 185 | 32–36 | 114 | 从器物上升到耐力与秩序感 |
| S 克制落款 | 51.0–60.0s | 170 | 14–17 | 104 | 一句话落款 + 4 秒纯光影余韵 |
| **合计** | 60s | 均值 182 | **138–158** | — | 留 ≈ 12.5s 画面呼吸留白 |

> 规则：每 10 秒至少安排 1.8 秒完全无声区，让画面中的拉丝金属、蓝钢指针与低电平机芯音效自行说话；禁止使用"绝了/天花板/必须入手"等电商词。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 微距起手 | 光线掠过表桥时，没有一处多余的折角。 | When light crosses the bridge, no edge is wasted. | `[SILK_BREATH]` |
| 2 | 00:07.8 | 光影留白 | — | — | `[MACRO_HOLD_900MS]` |
| 3 | 00:09.0 | 工艺一 | 每一条四十五度手工倒角，都要用木条蘸膏反复推亮。 | Every forty-five-degree bevel is burnished by hand with pegwood. | 稳速 188 CPM |
| 4 | 00:17.2 | 工艺二 | 肉眼看不见的背面夹板，同样刻满日内瓦波纹。 | Even the hidden mainplate carries full Geneva stripes. | `[PAUSE_600MS]` |
| 5 | 00:24.0 | 参数一 | 三百一十二枚零件，公差控制在微米以内。 | Three hundred twelve parts, held within a single micron. | `[SPEC_CLEAN]` |
| 6 | 00:31.5 | 微距静默 | — | — | `[MACRO_HOLD_900MS]` |
| 7 | 00:32.8 | 参数二 | 每小时两万八千八百次摆动，只为把一秒切分得足够安静。 | Twenty-eight thousand eight hundred beats an hour, just to keep one second quiet. | `[SPEC_CLEAN]` |
| 8 | 00:40.5 | 哲学升华 | 真正经得起细看的造物，从不急着向谁证明自己。 | Craft built to endure never rushes to announce itself. | `[PAUSE_600MS]` |
| 9 | 00:47.5 | 留白过渡 | — | — | `[MACRO_HOLD_900MS]` |
| 10 | 00:51.0 | 克制落款 | 把时间交给精准，剩下的，交给岁月。 | Leave precision to the gears, and the rest to time. | `[BRAND_RESTRAINT]` |
| 11 | 00:56.5 | 奢品标识 | — | — | 香槟钢片琴标识进入 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

高奢工艺叙事依靠"均长稳态 + 偶发短停"建立高级秩序感：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 微距起手 | 14–18 字 | 建立视觉与触觉静气 | 逗号停 260ms |
| 工序展开 | 18–22 字 | 平铺直叙工匠动作 | 逗号停 240ms |
| 参数播报 | 14–20 字 | 数字与单位精准咬字 | 数字前微停 140ms |
| 哲学收束 | 16–20 字 | 情绪略暖但绝不煽情 | 逗号停 300ms |
| 落款句 | 12–15 字 | 对称工整收尾 | 逗号处 320ms |

**禁忌**：连续堆叠三个以上形容词；语速波动超过 ±10%；在微距切换瞬间抢拍开口（应等新画面稳住 300ms 再进声）。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 逗号轻停 | 240–300ms | 9 | ≈ 2.4s |
| 句号沉停 | 550–650ms | 6 | ≈ 3.6s |
| 微距空镜留白 | 900–1200ms | 3 | ≈ 3.1s |
| 尾声纯画面 | 3500ms | 1 | 3.5s |

与配乐对齐：使用 `beatgrid_29` 的 6/8 拍三连音律动，语音起句吸附每两小节的强拍后 120ms，形成从容拖拍的奢华呼吸感。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 9:16 采用极简细衬线白金字幕，字号较短视频常规款缩小 18%，单行 ≤ 12 汉字，不加厚重黑描边，改用极淡外阴影保通透感。
2. 字幕基线抬高至安全区中下部偏稳位，绝不遮挡画面中央的腕表/器物微距主体。
3. `[MACRO_HOLD_900MS]` 期间彻底隐藏字幕，让观众视线无障碍聚焦机械纹理。
4. 英文副字幕全小写或句首大写细体，≤ 36 字符/行，与中文行距保持 1.4 倍。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_10_高奢商业广告人声槽混音_LuxuryCommercialVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_10_高奢商业广告成套配乐包_LuxuryCommercialKit.json`
- **四轨分轨（`dialogue_voice_pocket` 留暖垫去高频打击）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_08_luxury_fashion_house.json`
- **空间 IR（木质书房 0.95s，wet 0.12 暖润不闷）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav`
- **环境底噪（红木书房极低底噪 −38 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_14_mahogany_study_library_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_35_极简奢品白金字幕_9x16.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_29_六八拍高奢棱镜时尚秀_Compound68LuxuryPrism_45s_9x16.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_41_香槟钢片琴奢华星光绽放_ChampagneCelestaSparklingLuxuryBloom.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav" \
  -filter_complex "[0]highpass=f=90,agate=threshold=-42dB:ratio=4:attack=5:release=60[g];[g][1]afir=dry=10:wet=2[w];[g][w]amix=2:weights='1 0.12',loudnorm=I=-16.0:TP=-1.5:LRA=5" \
  vo_luxury_calm.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-26%" pitch="-1st">光线掠过表桥时，<break time="260ms"/>没有一处多余的折角。</prosody>
<break time="900ms"/><prosody rate="-30%" pitch="-1st">三百一十二枚零件，<break time="220ms"/>公差控制在微米以内。</prosody>
<break time="900ms"/><prosody rate="-28%" pitch="-1st">把时间交给精准，<break time="320ms"/>剩下的，交给岁月。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 全片无明显吸气口水声与齿音炸裂，底噪门限干净（−42 dB 以下无残噪）
- [ ] 总留白时长 ≥ 11 秒，微距空镜出现时语音延迟 300ms 进入
- [ ] 人声积分响度 −16.0 LUFS ±0.8，LRA ≤ 6 LU，真峰值 ≤ −1.5 dBTP
- [ ] 全片零感叹号、零促销催单话术，数字读音清晰完整
