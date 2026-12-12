# Vault 88 — `40_` 四轨全编制自适应配乐状态机与动态人声槽混音手册
# Category 40 Four-Stem Adaptive Scoring & Dynamic Voice-Pocket Ducking

> **适用域与合规红线 / Scope & Guardrails**：传统单轨立体声 BGM 一旦遇上密集口播，剪辑师只能粗暴整体拉低音量，结果情绪瞬间垮塌、鼓点律动全失；而一旦推高音量，主旋律又在 `1–4 kHz` 频段与人声激烈打架。本库 `40_ai_multitrack_score_stems_全编制四轨分轨配乐库` 提供 **12 套工业级同采样对齐四轨分轨配乐（`bundle_01..12_*.json` + 48 支 `48kHz Stereo WAV` 分轨，共 60 项零人声资产）**，让 AI 剪辑引擎在逐镜头级别像电影配乐混音师一样实时重构编曲层次。

---

## 一、四轨分轨物理频段分工与出厂校准协议

`40_` 内每一套配乐的四条分轨（`drums` / `bass` / `harmony_pad` / `lead_melody`）均严格做到 **采样帧数 100% 一致（`num_frames = 1440000` @ `30.0s / 48kHz`）**、**环形无缝循环（`loopable_circular_tail: true`）**、**1:1 线性求和峰值 `<= -1.0 dBFS` 零削波**：

| 分轨槽位 (Stem) | 物理核心频段 | 叙事与情绪职责 | 对白窗口 (`dialogue_voice_pocket`) 策略 |
| :--- | :--- | :--- | :--- |
| **`_drums.wav`** | `40 Hz – 14 kHz`（`450 Hz` 预挖凹口） | 驱动剪辑心跳、卡点推进与张力加速 | 微降 `-3.5 dB`，保持前进脉冲而不盖齿音 |
| **`_bass.wav`** | `30 Hz – 360 Hz` | 支撑大银幕低频重量与和声根音锚点 | 微降 `-2.0 dB`，稳住画面厚重感且零干涉人声基频 |
| **`_harmony_pad.wav`** | `165 Hz – 5.8 kHz`（`2.2 kHz` 柔挖） | 渲染空间色彩、时代氛围与情感底色 | 压低 `-4.0 dB` 并叠合窗口斜坡 `ramp_sec: 0.25` |
| **`_lead_melody.wav`** | `260 Hz – 8.5 kHz` | 承担主题旋律钩子与高潮爆发记忆点 | **彻底静音（`-96.0 dB` / `volume=0`）**，100% 腾空 `1–4 kHz` 人声黄金清晰带 |

---

## 二、五态叙事状态机增益矩阵（5-State Adaptive Score FSM）

每份 `40_/bundle_*.json` 均内置以下 5 组可编程 `section_states`，在 `43_` 剧本的 `audio_architecture.stem_state_timeline` 中按镜头秒级切换：

| 状态 ID (`state_id`) | 对应剧情节点 | `drums` | `bass` | `harmony_pad` | `lead_melody` | 听觉效果 |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **`intro_hook`** | 黄金 3 秒片头钩子 | `-8.0 dB` | `-4.0 dB` | `-1.0 dB` | `-1.5 dB` | 器乐主题率先抓住耳朵，留足加速余地 |
| **`dialogue_voice_pocket`** | 密集口播 / 线索推理 | `-3.5 dB` | `-2.0 dB` | `-4.0 dB` | **`-96.0 dB` (MUTE)** | 零旋律抢词，保留节奏脉搏与温暖底衬 |
| **`tension_build`** | 冲突升级 / 悬念堆叠 | `0.0 dB` | `0.0 dB` | `-1.5 dB` | `-5.5 dB` | 鼓组与贝斯满推，主旋律若隐若现蓄势 |
| **`climax_drop`** | 反转揭晓 / 高潮爆发 | `0.0 dB` | `0.0 dB` | `0.0 dB` | `0.0 dB` | 四轨满编制全开，`alimiter=limit=0.92` 护峰 |
| **`outro_resolve`** | 尾声余韵 / 品牌落版 | **`-96.0 dB` (MUTE)** | `-5.0 dB` | `-1.0 dB` | `-2.5 dB` | 瞬间撤去打击乐，靠和声与柔美旋律优雅收尾 |

---

## 三、`40_` 12 套全编制四轨配乐题材路由总表

| 编号与题材 | BPM / 调性 | 实盘机器配置 JSON (`40_`) | 典型匹配场景 |
| :--- | :---: | :--- | :--- |
| **01 都市悬疑暗黑** | `96 BPM / Dm` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_01_urban_suspense_noir.json` | 密室电梯、雨夜案卷、古玩赝品追踪 |
| **02 历史宫廷权谋** | `80 BPM / Am` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_02_historical_palace_drama.json` | 深宫走马灯密信、朱墙雨夜、民国年代剧 |
| **03 赛博霓虹驱动** | `120 BPM / Fm` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_03_cyberpunk_neon_drive.json` | 科幻警戒实验室、全息数据追踪、未来城市 |
| **04 情感钢琴弦乐** | `75 BPM / C` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` | 深夜药房温情反转、古建匠心与岁月回望 |
| **05 财经资讯脉冲** | `112 BPM / Gm` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json` | 海底光缆地缘政治、城市热岛与宏观数据科普 |
| **06 治愈木吉他原声** | `90 BPM / G` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_06_cozy_acoustic_healing.json` | 榫卯木作散文、四季节气空镜、手冲咖啡 |
| **07 武侠史诗交锋** | `128 BPM / Em` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_07_wuxia_epic_battle.json` | 江湖绝壁兵刃、快节奏预告高潮切镜 |
| **08 高奢时尚美学** | `120 BPM / Cm` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_08_luxury_fashion_house.json` | 精密制表展示、玄武岩香氛高定发布片 |
| **09 刑侦纪实探案** | `100 BPM / F#m` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_09_true_crime_investigation.json` | 冷案卷宗时间轴、午夜档案室单元悬疑 |
| **10 科技发布创新** | `116 BPM / D` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json` | EUV 光刻光学拆解、AI 50 类目自动剪辑演示 |
| **11 电影辽阔地平线** | `104 BPM / F` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_11_cinematic_travel_horizon.json` | 音乐厅声学纪录片、自然地理航拍、年度宣言 |
| **12 轻快拨弦科普** | `110 BPM / A` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_12_lighthearted_pizzicato_explainer.json` | 趣味冷知识拆解、结构对比与快剪图解 |

---

## 四、实测 FFmpeg 时间轴级动态状态切换（分段线性包络）

在 `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py` 之外，若需用纯 FFmpeg 直接把四轨按时间段动态切换（`0–5s intro_hook` → `5–20s dialogue_voice_pocket` → `20–26s climax_drop` → `26–30s outro_resolve`），可使用 `volume` 分段表达式（`eval=frame`）：

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export FFMPEG=/opt/homebrew/bin/ffmpeg
export S40="$ROOT/40_ai_multitrack_score_stems_全编制四轨分轨配乐库"

# 四轨动态状态机一次性合成 30s 自适应母带配乐（零抽吸、平滑斜坡）
$FFMPEG -y \
  -i "$S40/score_01_urban_suspense_noir_96bpm_Dm_drums.wav" \
  -i "$S40/score_01_urban_suspense_noir_96bpm_Dm_bass.wav" \
  -i "$S40/score_01_urban_suspense_noir_96bpm_Dm_harmony_pad.wav" \
  -i "$S40/score_01_urban_suspense_noir_96bpm_Dm_lead_melody.wav" \
  -filter_complex "\
    [0:a]volume='if(lt(t,5),0.40,if(lt(t,20),0.67,if(lt(t,26),1.0,0.0)))':eval=frame[d];\
    [1:a]volume='if(lt(t,5),0.63,if(lt(t,20),0.79,if(lt(t,26),1.0,0.56)))':eval=frame[b];\
    [2:a]volume='if(lt(t,5),0.89,if(lt(t,20),0.63,if(lt(t,26),1.0,0.89)))':eval=frame[h];\
    [3:a]volume='if(lt(t,5),0.84,if(lt(t,20),0.0,if(lt(t,26),1.0,0.75)))':eval=frame[l];\
    [d][b][h][l]amix=inputs=4:duration=first:normalize=0,alimiter=limit=0.92,\
    loudnorm=I=-18:TP=-1.5:LRA=9[aout]" \
  -map "[aout]" -ar 48000 -ac 2 -c:a pcm_s16le /tmp/adaptive_4stem_30s.wav
```
