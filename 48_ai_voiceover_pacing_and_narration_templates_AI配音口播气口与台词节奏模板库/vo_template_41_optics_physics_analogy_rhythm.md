# VO-41 物理与光学现象类比推导节奏 / Science Optics & Physics Analogy Rhythm (16:9)

> **画幅** 16:9 · **时长** 90s · **整体语速** 225–252 CPM（中文字/分）/ 136–152 WPM（英文词/分）· **声线** 清透带好奇心的科普讲解中音，像黑板前的启发式导师，破除直觉时略带悬念、类比落实时温和明朗
> **适用**：折射/干涉/偏振、流体力学、热力学与信号处理等需要“打破直觉 → 建立日常类比 → 实验反证 → 一句话机制收敛”的 16:9 硬核科普片。核心是给观众大脑留出 **推理消化停顿**。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 238 CPM | SSML `rate="-5%"`（以 250 CPM 为 100%） |
| 基础音高 | 自然音域原调（类比段 +0.5st，原理收敛段 −0.5st） | `pitch="+0st"` 基准微调 |
| 能量曲线 | 直觉发问上扬 → 类比画面展开轻快 → 反证转折收紧 → 原理落点澄澈 | 禁止居高临下背诵百科词条腔 |
| 术语处理 | 首次出现物理名词降速 12%，前后各停 140ms | 用日常意象先行，术语滞后 1 句再命名 |
| 句尾 | 疑问钩子上扬 +1.5st，规律定论平缓下沉 | 每完成一次因果推导强制 550ms 留白 |

**标记语义**：`[INTUITION_BREAK]` 推翻常识错觉后的 450ms 停顿；`[ANALOGY_SHIFT]` 切入日常类比（如斜跑进浅水区、两把梳子交错）时的明朗语调；`[EXPERIMENT_HOLD_800MS]` 等待激光/波纹/光栅动画演示完毕的 800ms 观察窗；`[LAW_CRYSTALLIZE]` 最终收敛到核心物理原理的清晰慢读。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| Q 直觉错觉 | 0.0–12.0s | 245 | 40–46 | 148 | 抛出一个反常识的光学/物理现象 |
| A1 日常类比 | 12.0–36.0s | 240 | 82–90 | 144 | `[ANALOGY_SHIFT]` 零公式建立直观图像 |
| E 实验演示 | 36.0–62.0s | 228 | 80–88 | 138 | 配合演示动画预留 2 次 `[EXPERIMENT_HOLD_800MS]` |
| L 机制命名 | 62.0–78.0s | 232 | 52–58 | 140 | 此时才点出专业术语与定量关系 |
| C 延伸闭环 | 78.0–90.0s | 225 | 34–38 | 136 | 把原理映射回镜头镀膜/天空颜色等日常 |
| **合计** | 90s | 均值 235 | **288–320** | — | 留 ≈ 10.5s 思考与观察停顿 |

> 规则：**绝不在前 30 秒甩出专业术语或拉丁字母公式**；先让观众脑中形成动态模型，再在第 62 秒把模型“贴上名字”。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 反常识发问 | 透明的玻璃本来就能透光，为什么再镀上一层膜，反而透得更多？ | Clear glass already lets light through—why does adding a coating let even more pass? | 尾音上扬 +1.5st |
| 2 | 00:07.8 | 直觉落差 | 按直觉，多一层材料，不是应该挡住更多光线吗？ | Intuitively, another layer should block more light, shouldn't it? | `[INTUITION_BREAK]` |
| 3 | 00:13.0 | 类比切入 | 别急着算方程，先想象两列迎面撞上的水波。 | Skip the equations; picture two water ripples colliding head-on. | `[ANALOGY_SHIFT]` |
| 4 | 00:21.0 | 波形对消 | 当第一列波的波峰，刚好对齐第二列波的波谷，水面会在交汇处归于平直。 | When one crest meets the other's trough, the surface flattens out. | 慢读“波峰/波谷” |
| 5 | 00:32.0 | 演示观察窗 | — | — | `[EXPERIMENT_HOLD_800MS]` |
| 6 | 00:36.0 | 回到镀膜 | 光线打在镜头镀膜上，其实发生了两次反射：一次在膜表面，一次在玻璃表面。 | Light on a lens coating reflects twice: once at the top face, once at the glass. | 稳速 228 CPM |
| 7 | 00:48.5 | 厚度条件 | 如果膜厚正好控制到四分之一波长，两束反射光就会步调完全相反。 | At exactly one quarter wavelength thick, the two reflections fall out of step. | 慢读“四分之一波长” |
| 8 | 00:58.0 | 相消动画 | — | — | `[EXPERIMENT_HOLD_800MS]` |
| 9 | 01:02.0 | 术语命名 | 反射光彼此抵消，物理学上称作“相消干涉”；能量不会消失，它全部向前穿过了玻璃。 | The reflections cancel—destructive interference—so that energy goes forward through the glass. | `[LAW_CRYSTALLIZE]` |
| 10 | 01:18.0 | 日常回收 | 下次在镜片上看到淡淡紫绿反光，那正是未被完全抵消的边缘波段。 | That faint purple-green sheen on a lens is simply the edge band left uncanceled. | 温和明朗收尾 |
| 11 | 01:27.5 | 科学标识 | — | — | 科学频道泛音音阶 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

启发式科普依赖"短问句 → 形象类比中句 → 因果反转长句 → 精炼定理句"的阶梯：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 悬念发问 | 16–24 字 | 制造认知失调 | 逗号停 220ms |
| 类比指令 | 14–20 字 | 切换思维画面 | 逗号停 200ms |
| 机制拆解 | 22–28 字 | 交代两个变量关系 | 冒号/分号停 260ms |
| 定律收敛 | 18–24 字 | 命名并锁定能量守恒 | 术语前后各 140ms |

**禁忌**：一连串堆砌“因为…所以…因此…从而…”学术连接词；动画关键演示帧没有停顿就抢先说完结论。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 术语前后缓冲 | 140ms | 6 | 0.84s |
| 直觉破除停顿 | 450ms | 2 | 0.90s |
| 常规句末思考 | 480–580ms | 9 | ≈ 4.80s |
| 动画演示观察窗 | 800–1200ms | 3 | ≈ 3.10s |
| 尾声余白 | 900ms | 1 | 0.90s |

与配乐对齐：贴合 `beatgrid_36` 90 秒三幕科普网格（0–30s 提出问题、30–60s 模型演示、60–90s 定律揭示），在 62s `[LAW_CRYSTALLIZE]` 处切回主旋律泛音层。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 16:9 套用中英双语双行科普样式（`preset_26`），单行 ≤ 19 汉字；核心物理术语（如“相消干涉 / Destructive Interference”）在首次出现时于右上角弹出术语小卡片。
2. `[EXPERIMENT_HOLD_800MS]` 期间字幕短退，避免挡住干涉条纹或光路箭头标注。
3. 英文副字幕 ≤ 44 字符/行，科学名词拼写严格按 SI/光学标准规范。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_13_星际宇宙科幻人声槽混音_CosmicSciFiVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_13_星际宇宙科幻成套配乐包_CosmicSciFiKit.json`
- **四轨分轨（`dialogue_voice_pocket` 留晶透合成垫）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json`
- **空间 IR（干爽木质播音室 0.50s，wet 0.08）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **环境底噪（科研实验室极微空调白噪 −40 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_12_chemistry_research_lab_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_26_中英双语双行科普_16x9.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_36_微信中视频九十秒三幕深度科普_WeChatMidVideo3ActExplainer_90s_16x9.json`
- **片尾声音标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_34_科学频道晶透泛音音阶_ScienceChannelCrystallineHarmonicLadder.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav" \
  -filter_complex "[0]highpass=f=85,equalizer=f=3000:t=q:w=1.4:g=1.8[e];[e][1]afir=dry=10:wet=2[w];[e][w]amix=2:weights='1 0.08',loudnorm=I=-15.0:TP=-1.5:LRA=6" \
  vo_optics_analogy.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-3%" pitch="+0.5st">透明的玻璃本来就能透光，<break time="220ms"/>为什么再镀上一层膜，反而透得更多？</prosody>
<break time="450ms"/><prosody rate="-5%" pitch="+0.5st">别急着算方程，<break time="200ms"/>先想象两列迎面撞上的水波。</prosody>
<break time="800ms"/><prosody rate="-12%" pitch="-0.5st">反射光彼此抵消，物理学上称作<break time="140ms"/>相消干涉。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 前 30 秒内零生僻学术名词堆砌，完成直观日常类比建模
- [ ] 关键演示动画均有 ≥ 800ms 语音留白观察窗
- [ ] 核心术语首次命名降速 10–12%，配双语术语锁定
- [ ] 人声积分响度 −15.0 LUFS ±0.8，真峰值 ≤ −1.5 dBTP
