# VO-46 多章节系统课程模块衔接口播 / Multi-Chapter Course Module Transition Blueprint (16:9)

> **画幅** 16:9 · **时长** 90s（标准课节切换与核心概念过渡单元）· **整体语速** 228–252 CPM（中文字/分）/ 138–152 WPM（英文词/分）· **声线** 清晰亲和导师中音，条理分明、绝不催赶，在“回顾上一节 → 切入章节过场卡 → 锚定本节目标 → 布置微练习”四步间给出稳定认知呼吸
> **适用**：系列在线课程、企业技术培训、工具实操多集教程的章节衔接段落（可直连 `30_` 章节过场卡）。本模板解决系列课普遍存在的 **“上下文断层、知识点粘连无边界、听完记不住本节目标”** 痛点。

---

## 1. 声线 DNA / Prosody DNA

| 维度 | 设定 | TTS / 配音员落地 |
| :--- | :--- | :--- |
| 基础语速 | 240 CPM | SSML `rate="-4%"`（以 250 CPM 为 100%） |
| 基础音高 | 自然原调（目标锚定句微提 +0.5st，练习提示平和稳定） | `pitch="+0st"` 基准 |
| 能量曲线 | 上节回收稳 → 过场卡静默 1.8s → 新章开启清亮 → 步骤拆解均匀 → 实操留白收口 | 声学上用 1.8s 章节卡 + 木琴三音标定知识边界 |
| 清晰度控制 | 专有名词与快捷键/命令词降速 10% | 干声录音棚感（wet 0.06），防长时间听课疲劳 |
| 句尾 | 每条学习目标干脆降调收尾，不拖长音“啊/呢” | 严禁课堂口癖废词 |

**标记语义**：`[RECAP_ANCHOR]` 一句话回收上一模块核心产出；`[CHAPTER_BUMPER_1800MS]` 插入 `30_` 章节过场卡与木琴三音分隔标识的 1.8 秒语音停顿；`[OBJECTIVE_PIN]` 本章三大交付目标逐项慢报；`[ACTION_PROMPT]` 结尾引导暂停视频动手实操的 1.0 秒停顿。

---

## 2. 语速预算 / Speed Budget

| 段落 | 时间窗 | 目标 CPM | 可用汉字 | 英文 WPM | 说明 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| R 上节回收 | 0.0–14.0s | 238 | 46–52 | 144 | `[RECAP_ANCHOR]` 确认前置条件已齐备 |
| B 章节过场卡 | 14.0–16.0s | 0 | 0 | 0 | `[CHAPTER_BUMPER_1800MS]` 零语音切章 |
| O 本章目标 | 16.0–32.0s | 232 | 52–58 | 140 | `[OBJECTIVE_PIN]` 交代学完能做出什么 |
| C 核心框架 | 32.0–70.0s | 244 | 130–142 | 148 | 三步概念拆解，每步间留 650ms 笔记缝 |
| A 课后微任务 | 70.0–90.0s | 228 | 60–68 | 138 | `[ACTION_PROMPT]` + 下节预告钩子 |
| **合计** | 90s | 均值 238 | **288–320** | — | 留 ≈ 10.2s 切章与记笔记呼吸缝 |

> 规则：每个教学模块严守 **“3 条以内子目标”** 原则；章节过场卡出现期间必须完全静音，绝不一边出大标题卡一边赶着念正文。

---

## 3. 逐拍台词结构 / Beat-by-Beat Narration Map

| # | 时间码 | 拍点 | 原创占位台词（中） | English skeleton | 标记 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 00:00.0 | 上节回收 | 上一节，我们已经跑通了基础目录结构，并拿到了第一份校验通过的配置文件。 | Last module, we wired the folder layout and produced our first validated config. | `[RECAP_ANCHOR]` |
| 2 | 00:08.5 | 过渡引子 | 现在，进入第二章：把单次手工操作，升级成可复用的批处理流水线。 | Now for Chapter Two: upgrading one-off manual runs into a reusable batch pipeline. | `[PAUSE_400MS]` |
| 3 | 00:14.0 | 章节卡静默 | — | — | `[CHAPTER_BUMPER_1800MS]` 木琴三音 |
| 4 | 00:16.0 | 目标一二三 | 这一节只解决三件事：参数抽离、异常拦截，以及失败后的安全回滚。 | This section solves just three things: parameter extraction, error gating, and safe rollback. | `[OBJECTIVE_PIN]` |
| 5 | 00:26.0 | 进度锚点 | 跟着屏幕右侧的大纲条，我们先看第一步。 | Follow the outline on the right as we start step one. | `[PAUSE_650MS]` |
| 6 | 00:32.0 | 概念一 | 第一步，把路径、码率和目标分辨率从脚本里抽出来，放进独立清单。 | Step one: pull paths, bitrates, and resolutions out of code into a standalone manifest. | 稳速 242 CPM |
| 7 | 00:44.5 | 概念二 | 第二步，在真正写入磁盘前加一道预检，空文件或格式不符立刻终止。 | Step two: add a preflight check before writing to disk so empty or malformed inputs halt early. | `[PAUSE_650MS]` |
| 8 | 00:57.5 | 概念三 | 第三步，给每次运行加上版本号目录，出错时只需切回上一版。 | Step three: version each output folder so recovery is a single pointer flip. | `[PAUSE_650MS]` |
| 9 | 01:10.0 | 微实践任务 | 现在可以按一下暂停，试着用示例配置跑一遍预检命令，观察终端返回码。 | Pause here and run the preflight check on the sample config to inspect the exit code. | `[ACTION_PROMPT]` |
| 10 | 01:21.5 | 下节钩子 | 下一节，我们把这条流水线接进自动化质检报告。 | Next module, we connect this pipeline straight into automated QC reporting. | 暖明收尾 |
| 11 | 01:27.5 | 章节标识 | — | — | 木琴三音分隔标识 |

---

## 4. 句长节奏表 / Sentence-Length Rhythm

教学课程模块采用“清晰路标短句 + 均匀操作中句 + 笔记停顿”的可预测节拍：

| 序列位置 | 字数区间 | 节奏功能 | 允许连读 |
| :--- | :--- | :--- | :--- |
| 回顾/承接 | 18–24 字 | 激活前序记忆 | 逗号停 220ms |
| 章节目标 | 20–26 字（三项并列） | 建立学习地图 | 顿号停 160ms |
| 核心步骤 | 20–26 字 | 单步单一动作 | 步后留 650ms 笔记缝 |
| 行动号召 | 18–24 字 | 触发动手实操 | 逗号停 240ms |

**禁忌**：在单个 90 秒模块里临时发散讲无关背景故事；使用“很简单/显而易见”等容易挫伤初学者的居高临下措辞。

---

## 5. 气口与停顿预算 / Pause Budget

| 类型 | 时长 | 次数 | 合计 |
| :--- | ---: | ---: | ---: |
| 顿号列举停 | 160ms | 6 | 0.96s |
| 句间清晰换气 | 380–450ms | 8 | ≈ 3.30s |
| 步骤笔记缓冲 | 650ms | 4 | 2.60s |
| 章节过场卡静默 | 1800ms | 1 | 1.80s |
| 暂停实操留白 | 1500ms | 1 | 1.50s |

与配乐对齐：贴合 `beatgrid_36` 90 秒三幕深度科普网格；背景音乐整体保持在 −23 LUFS 以下（较娱乐短视频更轻 3 dB），避免长课程听觉疲劳。

---

## 6. 字幕切分规则 / Subtitle Split Rules

1. 16:9 套用极简知识黑底白字卡片样式（`preset_04`），单行 ≤ 20 汉字；高对比黑底白字确保在浅色 PPT/代码界面上同样清晰。
2. 命令行参数、文件名或快捷键在字幕中加等宽代码反显色（如 `--dry-run`），与屏幕上高光框同步。
3. `[CHAPTER_BUMPER_1800MS]` 期间彻底清屏，交由 `30_` 全屏章节卡片展示章号与小节名。
4. 英文副字幕 ≤ 44 字符/行，技术名词保持原词不生硬直译。

---

## 7. 实盘配对资产 / Disk-Verified Pairings

- **人声槽铺底（−20 LUFS，实混可再压 −3 dB）**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_08_科技硬件发布人声槽混音_TechKeynoteVoiceBed_60s.wav`
- **配套音效清单**：`28_genre_sound_kits_and_mixes_分题材成套配乐混音包/kit_08_科技硬件发布成套配乐包_TechKeynoteKit.json`
- **四轨分轨（`dialogue_voice_pocket` 留极简拨弦律动）**：`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_12_lighthearted_pizzicato_explainer.json`
- **空间 IR（干爽录播室 0.50s，wet 0.06）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`
- **环境底噪（午后大学教室微空气感 −42 dB）**：`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_11_university_classroom_sunset_30s.wav`
- **字幕样式**：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_04_视频号极简知识黑底白字卡片_16x9.ass`
- **节拍网格**：`31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/beatgrid_36_微信中视频九十秒三幕深度科普_WeChatMidVideo3ActExplainer_90s_16x9.json`
- **章节分隔标识**：`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_37_播报章节木琴三音分隔_BroadcastChapterDividerWoodenMarimbaTriad.wav`

```bash
ffmpeg -i vo_dry.wav \
  -i "$ROOT/36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav" \
  -filter_complex "[0]highpass=f=85,equalizer=f=2400:t=q:w=1.4:g=1.5[e];[e][1]afir=dry=10:wet=2[w];[e][w]amix=2:weights='1 0.06',loudnorm=I=-15.5:TP=-1.5:LRA=5" \
  vo_course_module.wav
```

---

## 8. SSML 片段 / SSML Sample

```xml
<speak><prosody rate="-4%" pitch="+0st">上一节，我们已经跑通了基础目录结构。</prosody>
<break time="1800ms"/><prosody rate="-6%" pitch="+0.5st">这一节只解决三件事：<break time="220ms"/>参数抽离、<break time="160ms"/>异常拦截，<break time="160ms"/>以及失败后的安全回滚。</prosody>
<break time="650ms"/><prosody rate="-4%" pitch="+0st">现在可以按一下暂停，试着用示例配置跑一遍预检命令。</prosody></speak>
```

## 9. 验收清单 / QA

- [ ] 章节过场卡 1.8s 内无重叠旁白，木琴三音标识完整清晰
- [ ] 每个教学子步骤间留足 ≥ 650ms 认知消化停顿
- [ ] BGM 实混电平 ≤ −23 LUFS，连续听 15 分钟无听觉压迫
- [ ] 人声积分响度 −15.5 LUFS ±0.8，真峰值 ≤ −1.5 dBTP
