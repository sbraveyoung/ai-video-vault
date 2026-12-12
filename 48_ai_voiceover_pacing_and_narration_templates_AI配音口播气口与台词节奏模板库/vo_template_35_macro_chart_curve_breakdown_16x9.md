# VO-35 16:9 宏观图表曲线逐帧拆解口播 / Macroeconomics Chart Curve Breakdown Narration (16:9)

> **画幅** 16:9 · **时长** 90s · **整体语速** 235–262 CPM（中文字/分）/ 142–158 WPM（英文词/分）· **声线** 沉稳理性财经分析声线，吐字干脆、数字咬字零含糊，像数据新闻主播带看大屏图表
> **适用**：利率曲线、通胀剪刀差、汇率走势、产能周期等配动态折线/柱状图（`22_` 数据动效视频）的 16:9 中视频。核心解决**“先指坐标、再读拐点、停顿让观众看清曲线”**的声画同步难题。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 248 CPM | SSML `rate="-1%"`（以 250 CPM 为 100%） |
| 基础音高 | 比自然音域低 0.5 半音 | `pitch="-0.5st"` |
| 能量曲线 | 坐标定锚平稳 → 拐点/剪刀差略提清亮 → 机制结论沉降落锤 | 仅在拐点年份与百分比用 `[DATA_PIN]` |
| 数字读法 | 百分比、基点、小数点一律放慢 12% 并前后各留 120ms 气口 | `<say-as interpret-as="cardinal">` 或中文逐位校准 |
| 句尾 | 分析段平收，结论段降调 −1.5st 锁定观点 | 禁用反问连珠炮，维持客观克制 |

**标记语义**：`[AXIS_LOCK_250MS]` 报完横纵坐标后停 250ms，让观众视线完成坐标锚定；`[DATA_PIN]` 曲线拐点/极值高亮时刻，与动效标点帧误差 ≤ 80ms；`[CURVE_HOLD_700MS]` 两条曲线交叉动画播放时的 700ms 语音留白；`[TAKEAWAY_DROP]` 结尾结论降速 10% 沉稳落锤。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| H 异常抛出 | 0.0–10.0s | 255 | 38–42 | 154 | 抛出一条反直觉的数据背离 |
| A 坐标锚定 | 10.0–24.0s | 235 | 48–54 | 142 | 先说清横轴时间与纵轴单位 `[AXIS_LOCK_250MS]` |
| P1 拐点拆解 | 24.0–48.0s | 250 | 88–96 | 150 | 按时间轴依次点亮 3 个关键拐点 |
| P2 剪刀差对照 | 48.0–72.0s | 245 | 86–94 | 148 | 叠入第二条参考曲线并留 `[CURVE_HOLD_700MS]` |
| C 结论收敛 | 72.0–90.0s | 230 | 56–62 | 138 | 一句话归纳底层传导机制 `[TAKEAWAY_DROP]` |
| **合计** | 90s | 均值 244 | **316–348** | — | 留 ≈ 8.8s 读图停顿 |

> 规则：同一句话里最多出现 **2 个数字**；若图表同时展示三组数据，必须拆成三句逐一高亮，严禁一口气连报四五个小数点导致听觉过载。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 反常钩子 | 当两条一向同向波动的曲线突然劈叉，市场往往已经在提前定价。 | When two aligned curves suddenly split, the market is already pricing ahead. | 稳起无寒暄 |
| 2 | 00:06.5 | 图表切入 | 先看这张跨越十年的双轴图。 | Start with this ten-year dual-axis chart. | `[PAUSE_400MS]` |
| 3 | 00:10.0 | 坐标锚定 | 横轴是二零一六到二零二六的季度窗口，蓝线代表名义增速，金线代表实际融资成本。 | The horizontal axis spans 2016 to 2026; blue is nominal growth, gold is real funding cost. | `[AXIS_LOCK_250MS]` |
| 4 | 00:24.0 | 拐点一 | 注意第一个拐点：第三年第四季度，蓝线回落一点八个百分点，金线却横盘不动。 | Watch the first inflection: in Q4 of year three, blue drops 1.8 points while gold stays flat. | `[DATA_PIN]` 一点八个百分点 |
| 5 | 00:35.0 | 拐点二 | 真正的分水岭出现在第六年，两条线首次形成倒挂。 | The real watershed arrives in year six, as the two curves invert for the first time. | `[CURVE_HOLD_700MS]` |
| 6 | 00:48.0 | 第二曲线 | 现在把库存周期叠加进来，你会看到滞后大约两个季度的镜像回声。 | Overlay the inventory cycle, and a mirror echo appears roughly two quarters later. | `[AXIS_LOCK_250MS]` |
| 7 | 00:59.0 | 对比量化 | 峰值区间内，两者利差扩大到二百四十个基点，创下十年新高。 | At peak divergence, the spread widens to 240 basis points, a ten-year high. | `[DATA_PIN]` 二百四十个基点 |
| 8 | 01:12.0 | 机制归因 | 换句话说，价格信号先走一步，实体出清永远慢半拍。 | In short, price signals move first; real-economy clearing always lags behind. | `[PAUSE_500MS]` |
| 9 | 01:20.0 | 收敛落锤 | 读懂宏观周期，看单点涨跌没用，看两条曲线何时重新收口。 | To read macro cycles, ignore single ticks; watch when the two lines converge again. | `[TAKEAWAY_DROP]` |
| 10 | 01:27.5 | 尾声标识 | — | — | 金融开市钟标识进入 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

图表解说采用"导视短句 → 坐标长句 → 拐点短句 → 归因中句"的四段交替：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 导视指令 | 8–12 字 | 指挥观众视线看向图左/图右 | 否，句后 350ms |
| 坐标定义 | 22–28 字 | 一次性交代轴与图例颜色 | 分号/逗号停 220ms |
| 拐点读数 | 16–22 字 | 绑定曲线高亮圆点 | 数字前后各 120ms |
| 机制总结 | 18–24 字 | 提炼可复述的因果金句 | 逗号停 260ms |

**禁忌**：屏幕还未画出折线就提前说出结论；读图时使用"上面那个/这里那里"等模糊指代词，必须说出颜色与线型（"蓝线/虚线/柱体"）。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 数字前后气口 | 120ms | 10 | 1.2s |
| 坐标锁定停顿 | 250ms | 4 | 1.0s |
| 句间换气 | 380–450ms | 9 | ≈ 3.8s |
| 曲线交叉留白 | 700ms | 2 | 1.4s |
| 段落切屏 | 650ms | 2 | 1.3s |

与配乐对齐：读取 `beatgrid_18` 105 BPM 精密时钟网格，每个 `[DATA_PIN]` 贴合 4 拍强拍，让数据跳动与低频时钟脉冲严丝合缝。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 16:9 双色重点字幕（`preset_36`），单行 ≤ 20 汉字，严禁压住图表底部 X 轴年份刻度（须为坐标轴预留底边或将图表抬升 110px）。
2. 数字与单位强制使用阿拉伯数字并加金色高亮（如 `1.8%`、`240 bps`），与语音中文读法同步出现。
3. `[CURVE_HOLD_700MS]` 期间字幕短退 0.5 秒，避免文字与动画标注打架。
4. 英文副字幕 ≤ 44 字符/行，缩写规范统一（`Q4`、`bps`、`YoY`）。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_07_财经深度科普人声槽混音_FinanceExplainerVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_07_财经深度科普成套配乐包_FinanceExplainerKit.json`
- **四轨分轨（`dialogue_voice_pocket` 保持精密脉冲不抢数字）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json`
- **空间 IR（干爽木质录音间 0.50s，wet 0.08 极近演播室质感）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **环境底噪（董事会议室极微空气感 −40 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_05_executive_boardroom_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_36_宏观财经双色重点_16x9.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_18_财经科普105BPM精密数据时钟_Finance105ClockGrid_60s_16x9.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_32_金融开市钟与暖电钢和弦_FinancialMarketBellWarmRhodesChord.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav" \
  -filter_complex "[0]highpass=f=85,equalizer=f=2800:t=q:w=1.4:g=2[e];[e][1]afir=dry=10:wet=2[w];[e][w]amix=2:weights='1 0.08',loudnorm=I=-15.0:TP=-1.5:LRA=6" \
  vo_macro_chart.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-1%" pitch="-0.5st">蓝线代表名义增速，金线代表实际融资成本。</prosody>
<break time="250ms"/><prosody rate="-1%" pitch="-0.5st">注意第一个拐点：<break time="120ms"/><prosody rate="-12%">一点八个百分点</prosody><break time="120ms"/>的回落，金线却横盘不动。</prosody>
<break time="700ms"/><prosody rate="-10%" pitch="-1.5st">看单点涨跌没用，看两条曲线何时重新收口。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 每个图表拐点读数与画面高亮标注点时间偏差 ≤ 80ms
- [ ] 单句数字数量 ≤ 2 个，百分比与基点读速较基准低 10–12%
- [ ] 16:9 字幕未遮挡横轴年份与图例说明
- [ ] 人声积分响度 −15.0 LUFS ±0.8，2.8 kHz 清晰度激励自然无毛刺
