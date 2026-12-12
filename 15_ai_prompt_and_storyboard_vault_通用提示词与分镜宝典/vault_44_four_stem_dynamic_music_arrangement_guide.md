# Vault 44 — `40_` 四轨分轨配乐（鼓/贝斯/和声/主旋律）随剧情情绪动态推拉与人声避让手册
# Dynamic Four-Stem Music Arrangement (`40_`): Emotional Fader Automation & Vocal Pocket Carving

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`40_ai_multitrack_score_stems_全编制四轨分轨配乐库`**（共 12 套全编制题材包 = 48 轨相位锁定无损 PCM `48kHz/16-bit` 分轨 WAV + 12 份编排 JSON 配方）。相比成品混缩 BGM 只能整体压低音量导致节奏感坍塌，四轨分轨允许 AI 剪辑代理按剧情情绪独立推拉 **`drums`（打击乐）、`bass`（低音）、`harmony_pad`（和声铺底）、`lead_melody`（主旋律）**，彻底解决口播中频打架与情绪平直痛点。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、`40_` 12 套全编制四轨配乐总控表（实盘校验）

全库所有四轨均采用 **Circular Tail（循环尾音无缝回卷）** 技术渲染，四轨 `0.0 dB` 直接相加的峰值严格标定为 `suite_4stem_sum_peak_db = -2.0 dBTP`（零削波、零相位漂移）：

| 编号 | 配方 JSON 路径 (`40_ai_multitrack_score_stems_全编制四轨分轨配乐库/...`) | 题材风格 | 速度 / 调式 | 循环小节 & 时长 | 核心适配场景 |
| :---: | :--- | :--- | :---: | :---: | :--- |
| `01` | `bundle_01_urban_suspense_noir.json` | 都市悬疑暗黑 | `96 BPM` / `Dm` | `12 bars` / `30.0s` | 刑侦、审讯、商业阴谋 |
| `02` | `bundle_02_historical_palace_drama.json` | 宫廷古风权谋 | `80 BPM` / `Am pent.` | `10 bars` / `30.0s` | 宫斗、古风世家、历史秘闻 |
| `03` | `bundle_03_cyberpunk_neon_drive.json` | 赛博霓虹驱动 | `124 BPM` | `30s+` | 暗夜追逐、未来科技、AI 算力 |
| `04` | `bundle_04_emotional_piano_strings.json` | 钢琴弦乐深情 | `75 BPM` / `C` | `10 bars` / `32.0s` | 年代温情、人物独白、收尾升华 |
| `05` | `bundle_05_financial_news_pulse.json` | 财经资讯脉冲 | `112 BPM` / `Gm` | `14 bars` / `30.0s` | 宏观经济、商业财报、资本拆解 |
| `06` | `bundle_06_cozy_acoustic_healing.json` | 温暖木吉他治愈 | `88 BPM` | `30s+` | 慢生活、手作、茶室空间 |
| `07` | `bundle_07_wuxia_epic_battle.json` | 武侠史诗决战 | `128 BPM` / `Em pent.` | `16 bars` / `30.0s` | 动作高潮、快剪反转、燃向预告 |
| `08` | `bundle_08_luxury_fashion_house.json` | 高奢时尚深屋 | `120 BPM` / `Cm` | `16 bars` / `32.0s` | 电商珠宝、美妆香氛、高定展台 |
| `09` | `bundle_09_true_crime_investigation.json` | 罪案调查纪实 | `92 BPM` | `30s+` | 案件复盘、卷宗线索梳理 |
| `10` | `bundle_10_tech_keynote_innovation.json` | 科技发布创新 | `116 BPM` / `D` | `14 bars` / `28.97s` | 硬件发布、工程科普、数据可视化 |
| `11` | `bundle_11_cinematic_travel_horizon.json` | 史诗旅拍远景 | `104 BPM` / `F` | `13 bars` / `30.0s` | 山海风光、延时摄影、地理纪录 |
| `12` | `bundle_12_lighthearted_pizzicato_explainer.json` | 轻快拨弦科普 | `110 BPM` | `30s+` | 轻松科普、清单攻略、冷知识 |

---

## 二、五级情绪状态机（5-State Emotional Stem Matrix）与人声避让规则

每套 `bundle_*.json` 内置 5 种标准情绪编排状态。当外部接入人类旁白或口播音轨（标定 `-14` 至 `-16 LUFS`）时，**绝不粗暴将整首配乐静音**，而是利用四轨天然频段分工实现“乐器让位”：

| 剧情状态 | `drums` 电平 | `bass` 电平 | `harmony_pad` 电平 | `lead_melody` 电平 | 声学与人声避让原理 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **S1 静谧悬念 / 空间建立** | `OFF` (`-inf`) | `-10 dB` | `-6 dB` | `OFF` (`-inf`) | 去除瞬态打击与主旋律，仅留宽广和声垫底，与 `36_` 环境底噪无缝融合 |
| **S2 密集口播 / 论点拆解** | `-8 dB` | `-6 dB` | `-9 dB` + `1.8kHz -3.5dB` | **`-22 dB` 或 `OFF`** | **黄金法则**：口播期间关掉与人声基频/泛音冲突最重的 `lead_melody`，保留 `drums`+`bass` 推进节奏 |
| **S3 线索递进 / 紧张爬升** | `-3 dB` | `-4 dB` | `-6 dB` | `-12 dB` | 逐步推起打击乐与低音驱动感，引导观众进入悬念反转前奏 |
| **S4 无台词高潮 / 闪切爆发** | **`0 dB`** | **`-1 dB`** | **`-3 dB`** | **`0 dB`** | 四轨全开释放完整编制张力，配合 `31_` 或 `44_` 视觉切镜形成峰值能量 |
| **S5 急刹反转 / 尾声留白** | `0.2s` 急切静音 | `-6 dB` 延音 | `-4 dB` | `-8 dB` 独奏 | 抽走鼓组制造失重感，为 `45_` 声音标识或最后一句反转台词留出呼吸空间 |

---

## 三、小节对齐与循环拼接工程规范（Bar-Locked Seamless Looping）

直接对 30 秒音频做任意时刻硬切会产生节奏断层与咔哒爆音（Clicks/Pops）。因 `40_` 全库均为精确整数小节循环体（如 `score_01` 精确为 `12 bars × 2.5s = 30.000s = 1,440,000 samples @ 48kHz`），工程自动化必须遵守：

1. **无缝延长**：使用 FFmpeg `-stream_loop -1`（或 `aloop=loop=-1:size=1440000`）按精确采样帧循环，确保小节节拍零漂移。
2. **推子变化必须落于小节线（Bar Boundary）**：例如 `score_01` (`96 BPM`, `bar_duration_sec = 2.5s`)，推入或淡出 `lead_melody` 应发生在 `t = 2.5s, 5.0s, 7.5s, 10.0s, ...`，淡变时长 `0.4s–0.8s`（半拍至一拍）。
3. **口播频段动态挖槽（Midrange Vocal Pocket）**：对叠加后的四轨总线挂接两段参数均衡 `equalizer=f=1800:t=q:w=1.2:g=-3.5,equalizer=f=3200:t=q:w=1.4:g=-2.5`，可在不损失低频澎湃感的前提下让人声清晰度提升显著。

---

## 四、实测 FFmpeg 四轨动态推拉与人声槽混音管线

以下命令以 `score_01_urban_suspense_noir`（`96 BPM`, `Dm`）四轨 WAV 为例，演示 `0–10s`（S2 口播压制主旋律）→ `10–20s`（S3 递进爬升）→ `20–30s`（S4 四轨全开高潮）的自动化音量表达式合成：

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_drums.wav" \
  -i "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_bass.wav" \
  -i "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_harmony_pad.wav" \
  -i "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_01_urban_suspense_noir_96bpm_Dm_lead_melody.wav" \
  -filter_complex "\
    [0:a]volume='if(lt(t,10),0.40,if(lt(t,20),0.72,1.00))':eval=frame[s_drums];\
    [1:a]volume='if(lt(t,10),0.55,if(lt(t,20),0.78,0.92))':eval=frame[s_bass];\
    [2:a]volume='if(lt(t,10),0.42,if(lt(t,20),0.65,0.75))':eval=frame,equalizer=f=1800:t=q:w=1.2:g=-3.5[s_pad];\
    [3:a]volume='if(lt(t,10),0.00,if(lt(t,20),0.32,1.00))':eval=frame,afade=t=in:st=10.0:d=0.6[s_lead];\
    [s_drums][s_bass][s_pad][s_lead]amix=inputs=4:duration=first:normalize=0,\
      highpass=f=32,loudnorm=I=-18:TP=-2.0:LRA=8[score_bus]" \
  -map "[score_bus]" -c:a pcm_s16le -ar 48000 /tmp/score01_dynamic_30s.wav
```

### 交互式可视化试听与 NLE 工程导出
- **浏览器实时试听推拉四轨并导出 WAV**：打开离线工作室 `17_html5_webgl_motion_templates_交互式动态视觉模板/studio_89_four_stem_score_arranger_wav.html`（零外链，支持直接导出分轨混缩）。
- **外部口播自动闪避（Sidechain Ducking）**：配合 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/smart_bgm_sfx_autoducker.py` 或载入 DaVinci/Premiere 骨架 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_20_横屏纪录片四轨分轨配乐动态闪避_Documentary4StemScoreDuck.xml`。

---

## 五、四轨配乐质检与避坑清单（QA Gate）

1. **禁止 `amix` 默认归一化**：在 FFmpeg 中拼接四轨时必须加 `normalize=0`，否则 `amix` 会自动除以 `4`（下降 `-12 dB`）破坏预标定的四轨平衡比例。
2. **禁止跨套混用不同调式与 BPM 的分轨**：同镜头段必须锁定同一 `score_suite_id`（例如全部取自 `score_07_wuxia_epic_battle_128bpm_Em_*`），换曲时需用 `33_` Riser 或 `45_` 听觉锤桥接。
3. **电平预留规范**：若四轨输出作为口播铺底轨（Music Bus），建议先母带至 `-18 LUFS`（与 `-14 LUFS` 总成片中的人声形成 `6–8 dB` 清晰电平差）；若为纯空镜无旁白高潮段，可直接母带至 `-14.0 LUFS / -1.5 dBTP`。
