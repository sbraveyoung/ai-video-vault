# Vault 17 — EBU R128 响度标准化与四轨混音母带 SOP
# EBU R128 Loudness Normalization (`-14 LUFS`, `-1.0 dBTP`) & 4-Track Non-Vocal Mixing Mastering SOP

> **定位 / Scope**：多轨素材直接混缩导出时，极易出现“手机外放炸音、耳机听感发闷、不同集数音量忽大忽小、上传后被平台算法粗暴压扁”四大通病。本手册确立基于 **ITU-R BS.1770-4 / EBU R128** 的工程化母带标准，提供**纯器乐与空镜四轨母线架构、频段雕刻 EQ 避让表、侧链闪避（Sidechain Ducking）起释参数、抖音/视频号/B站响度合规表**以及 **FFmpeg 两遍精确线性 `loudnorm`** 工业脚本。

---

## 一、全平台响度合规红线表（Platform Loudness Compliance Matrix）

所有平台在转码入库时都会运行自动响度标准化：若母带过响（例如 `-8 LUFS`），平台会直接整体压低增益并破坏瞬态冲击；若峰值超标（`> -0.3 dBTP`），AAC/Opus 有损编码将触发 **Inter-Sample Peak（采样间削波失真）**。

| 目标发布平台 / Platform | 目标积分响度 (Integrated LUFS) | 真峰值上限 (True Peak dBTP) | 响度范围 (LRA) | 交付采样率与编码规格 | 混音工程备注 |
|---|---|---|---|---|---|
| **抖音 Douyin / 快手** | **`-14.0 LUFS`** (`±0.5`) | **`-1.0 dBTP`** | `6–9 LU` | `48 kHz / 24-bit WAV` → `AAC 256 kbps` | 手机单扬声器占比高，重点保证 `250Hz–4kHz` 清晰穿透力 |
| **微信视频号 WeChat** | **`-14.5 ~ -15.0 LUFS`** | **`-1.2 dBTP`** | `7–11 LU` | `48 kHz / 24-bit WAV` → `AAC 256 kbps` | 兼顾耳机沉浸感，动态余量（Headroom）比抖音宽 `1–2 LU` |
| **Bilibili / YouTube** | **`-14.0 LUFS`**（不自动抬升） | **`-1.0 dBTP`** | `8–12 LU` | `48 kHz / 24-bit WAV` → `AAC 320 kbps` | 低于 `-14 LUFS` 不会被抬高，切忌导出过小声（如 `-22 LUFS`） |
| **广电/院线归档母版** | **`-23.0 LUFS`** (`EBU R128`) | **`-1.0 dBTP`** | `10–15 LU` | `48 kHz / 24-bit PCM WAV` | 仅限电视播出或独立分轨归档（Stems Archive） |

---

## 二、纯器乐与空镜短片「四轨混音母线架构」（4-Track Bus Topology）

在剪映专业版、DaVinci Fairlight 或 Premiere Pro 中，将所有非人声素材归集到 **4 条职责分明的母线（Sub-Buses）**，每条母线先独立完成 EQ、动态与电平校准，再汇总进 `MASTER_BUS`：

| 母线编号 | 母线命名 / Bus Role | 对应本库素材目录 | 目标子轨响度 (Short-Term) | 立体声像策略 (Stereo Field) |
|---|---|---|---|---|
| **Bus 1** | `BUS_FOLEY_LEAD`（核心微观拟音与视觉点位） | `sfx_167..240`（水滴、钟表、印章、玻璃、数据滴音） | `-12 ~ -16 LUFS`（峰值 `-6 dBFS`） | 主体居中 `±15%`，按画面左右物位做精细声像定位 |
| **Bus 2** | `BUS_STINGER_TRANS`（转场挥风与冲击重锤） | `sfx_01..166`, `sfx_191..200`（Braam、808、Whoosh、Riser） | 峰值 `-3 ~ -6 dBFS`（短瞬态） | 极宽立体声 `100%` 扫相（`L→R` 匹配镜头甩动方向） |
| **Bus 3** | `BUS_BGM_BED`（主配乐 FullMix / 铺底 Underbed） | `bgm_01..80`（尤其 `bgm_69..80` 双轨组） | 高潮 `-16 LUFS` / 叙事 `-22 LUFS` | Mid/Side 处理：低频 `<120Hz` 单声道收紧，高频舒展 |
| **Bus 4** | `BUS_AMB_SPACE`（空间环境底噪床） | `amb_01..70`（雨声、机房、高铁站、茶室、风铃） | `-26 ~ -32 LUFS`（可感不吵） | `85%–100%` 宽声场包裹，切镜做 `300–600ms` 恒定功率交叉淡化 |

---

## 三、四轨频段雕刻 EQ 避让表（Frequency Carving EQ Pockets）

混音发闷发糊的本质是 **四条轨道都在同一频段打架**。按下方参数逐轨“挖槽让位”，无需拉高音量也能让声音清澈如水晶：

| 频段区间 / Frequency Band | 声学物理属性 | `BUS_FOLEY_LEAD` | `BUS_STINGER_TRANS` | `BUS_BGM_BED` | `BUS_AMB_SPACE` |
|---|---|---|---|---|---|
| **20–75 Hz (Sub Bass)** | 地震感、808 冲击底盘 | **HPF 100Hz 切净** | 保留 `40–65Hz` 核心冲击 | `35Hz` 陡切防浑浊 | **HPF 110Hz 切净** |
| **80–250 Hz (Warmth/Mud)** | 房间共振、浑浊高发区 | 轻微削减 `-2 dB @ 200Hz` | 动态控制防轰鸣 | 削 `-2.5 dB @ 180Hz` | 削 `-4 dB @ 160Hz` |
| **300–1200 Hz (Body)** | 乐器主干、木质/金属共鸣 | 保留主体纹理 | 略压 `-1.5 dB` 避免臃肿 | 叙事段削 `-2 dB @ 600Hz` | 压低 `-3 dB` 保持退后感 |
| **1.5–4.5 kHz (Presence)** | **人耳最敏感信息清晰区** | **`+1.5 ~ +2.5 dB` 提亮** | 瞬态穿透不刺耳 | **宽 Q 挖槽 `-3 dB @ 2.5kHz`** | 削 `-2.5 dB` 避让主角 |
| **8–16 kHz (Air/Sparkle)** | 空气感、水雾与金属光泽 | `+1.5 dB` 高架柔和提亮 | 瞬态空气感扫频 | 平直或 `-1 dB` 柔化 | 保持自然高频空气沙沙感 |

---

## 四、侧链动态闪避起释参数表（Sidechain Ducking Attack / Release Matrix）

用 **侧链压缩（Sidechain Compressor）** 替代繁琐的手动画音量关键帧：当 `BUS_STINGER_TRANS` 或 `BUS_FOLEY_LEAD` 触发瞬态冲击时，自动、顺滑地压低 `BUS_BGM_BED` 与 `BUS_AMB_SPACE` 的电平，冲击结束后立刻自然回弹。

| 触发源 (Key Input) | 被压制目标轨 (Target Bus) | 阈值 Threshold | 压缩比 Ratio | 启动 Attack | 释放 Release | 压低量 (GR) | 听觉效果 |
|---|---|---|---|---|---|---|---|
| **重锤 / 转场 (`BUS_STINGER`)** | `BUS_BGM_BED` | `-26 dB` | `4.5 : 1` | **`6 ms`**（瞬时让位） | **`260 ms`** | `-4.5 ~ -6.0 dB` | 冲击点刀锋般干脆，绝不与底鼓互撞 |
| **高频拟音 (`BUS_FOLEY`)** | `BUS_BGM_BED`（动态 EQ `1.5–4kHz`） | `-24 dB` | `2.8 : 1` | **`12 ms`** | **`180 ms`** | `-2.5 ~ -3.5 dB` | 滴水/钟表/印章细节晶莹浮现，音乐不断档 |
| **高潮静音前奏 Riser** | `BUS_AMB_SPACE` | `-28 dB` | `6.0 : 1` | **`15 ms`** | **`320 ms`** | `-6.0 ~ -9.0 dB` | 制造真空吸气张力，强化切镜爆发落差 |
| **科普图表提示音 (`sfx_231..239`)** | `BUS_BGM_BED` (`Underbed`) | `-22 dB` | `2.5 : 1` | **`10 ms`** | **`150 ms`** | `-2.0 ~ -3.0 dB` | 节奏干脆轻盈，无生硬“呼吸抽吸感” |

---

## 五、FFmpeg 两遍精确线性 EBU R128 母带脚本（Two-Pass Loudnorm SOP）

> **严禁单遍动态 `loudnorm` 用于终版母带！** 单遍模式为实时动态处理，容易拉高安静段底噪；**必须使用两遍精确测量 + `linear=true` 线性增益模式**，完整保留混音师精心塑造的情绪动态曲线。

### Step 1：第一遍扫描全片精确响度与真峰值（Measure Pass）
```bash
/opt/homebrew/bin/ffmpeg -hide_banner -i rough_4track_mix.wav \
  -af "loudnorm=I=-14:TP=-1.0:LRA=9:print_format=json" \
  -f null -
```
记录控制台 JSON 输出的四个实测值：`input_i`、`input_tp`、`input_lra`、`input_thresh` 及 `target_offset`。

### Step 2：第二遍线性无损母带校准（Linear Render Pass）
```bash
# 将 Step 1 实测数值填入下方 measured_* 字段，输出 48kHz 24-bit 无损母带
/opt/homebrew/bin/ffmpeg -hide_banner -i rough_4track_mix.wav \
  -af "loudnorm=I=-14:TP=-1.0:LRA=9:measured_I=-17.42:measured_LRA=8.10:measured_TP=-3.25:measured_thresh=-28.10:offset=0.18:linear=true:print_format=summary" \
  -ar 48000 -ac 2 -c:a pcm_s24le final_master_ebu128_14lufs.wav
```

### Step 3：四轨同步混音 + 一键压制直出视频母带参考链
```bash
/opt/homebrew/bin/ffmpeg \
  -i foley_bus.wav -i stinger_bus.wav -i bgm_bus.wav -i amb_bus.wav \
  -filter_complex "\
[0:a]highpass=f=100,volume=0dB[f];\
[1:a]volume=-2dB[s];\
[2:a]highpass=f=35,equalizer=f=2500:t=q:w=1.2:g=-3,volume=-4dB[b];\
[3:a]highpass=f=110,volume=-14dB[a];\
[b][s]sidechaincompress=threshold=0.05:ratio=4.5:attack=6:release=260[b_duck];\
[f][s][b_duck][a]amix=inputs=4:duration=longest:normalize=0,alimiter=limit=0.891:attack=2:release=50[mix]" \
  -map "[mix]" -ar 48000 -c:a pcm_s24le rough_4track_mix.wav
```

> **终检验收底线**：导出后再次运行 `ebur128` 仪表检测，确认 `Integrated Loudness` 严格位于 **`-14.0 ± 0.5 LUFS`**、`True Peak <= -1.0 dBTP`、且全片单声道兼容检查（Mono Fold-Down）无相位抵消。
