# Pub Guide 28 — 商业广电与 OTT 平台 EBU R128 / ITU-R BS.1770-4 真峰值合规 SOP
## Commercial Broadcast & OTT EBU R128 / ITU-R BS.1770-4 True-Peak Compliance SOP

> 对应机读档：`pub_profile_20_ott_apple_tv_4k24_bt709_master.json` / `pub_profile_13_cinema_master_239_16x9.json` / `pub_profile_16_archive_prores_hq_master.json`。
> 适用场景：商业广告贴片、卫视频道/IPTV、Apple TV / Netflix / Amazon Prime / 爱优腾芒 OTT 长片与 4K 纪录片交付。此类渠道执行**零容忍自动退片（Hard Automated Rejection）**——只要积分响度偏差 0.6 LU 或单个采样点真峰值超过 −1.0/−2.0 dBTP，整批母带直接打回。

---

## 1. 全球广电与 OTT 响度标准矩阵 / Broadcast & OTT Loudness Matrix

| 区域 / 平台标准 | 积分响度 Target (I) | 容差 Tolerance | 真峰值上限 True Peak | 短时响度 Max S (3s) | 动态范围 LRA | 适用场景 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **EBU R128（欧洲/广电/归档）** | **−23.0 LUFS** | ±0.5 LU | **≤ −1.0 dBTP**（有损流 ≤ −2.0） | ≤ −18 LUFS（广告） | 6–18 LU | 欧洲广电、影展母带、`profile 13/16` |
| **ATSC A/85 & Apple TV / OTT（北美）** | **−24.0 LKFS** | ±1.0 LU（严苛 ±0.5） | **≤ −2.0 dBTP** | ≤ −18 LKFS | 7–15 LU | Apple TV、北美 OTT、`profile 20` |
| **中国广电 GY/T 262-2012** | **−24.0 LKFS** | ±1.0 LU | **≤ −2.0 dBTP** | — | ≤ 15 LU | 央视/卫视/IPTV/国内长视频 OTT |
| **广告贴片短片（15s–60s）** | −23.0 / −24.0 | ±0.5 LU | **≤ −2.0 dBTP** | **≤ −18.0 LUFS** | **≤ 7 LU** | 禁止前 1 秒炸耳冲击广告 |

> **关键区别（Sample Peak vs True Peak）**：普通电平表只测数字离散采样点（dBFS），但经 DAC 数模转换或 AAC/AC-3 压缩后，两个相邻满幅采样点之间会产生**采样间过冲（Inter-Sample Peak）**，实测可高出 0.5–1.5 dB！ITU-R BS.1770-4 强制采用 **4× 过采样真峰值检测（dBTP）**，这也是普通限幅器过不了广电 QC 的头号原因。

## 2. 为什么单遍动态 `loudnorm` 严禁用于广电交付 / Why Single-Pass Fails

FFmpeg 单遍 `loudnorm` 是实时动态增益追踪模式，会扭曲片头片尾的自然动态（把开头渐强拉得发喘、把静音底噪抬起），且实测 LRA 与真峰值常出现 ±0.4 dB 漂移。广电与 OTT 交付必须执行 **两遍线性母带（Dual-Pass Linear Mastering）**：

1. **Pass 1（全片统计测量）**：扫描整片积分响度 `input_i`、真峰值 `input_tp`、动态范围 `input_lra` 与门限 `input_thresh`。
2. **Pass 2（线性应用 + 真峰值余量补偿）**：带入实测值加 `linear=true`，对全片施加恒定纯线性增益（零呼吸泵浦感），并将 AAC 有损输出的 `TP` 限值压低至目标值以下 **0.8–1.0 dB**（例如目标 ≤ −2.0 dBTP，则压制设为 `TP=-2.8`），消除 AAC 编码器回弹。

## 3. 广电/OTT 严格合规母带处理命令 / Broadcast-Compliant Two-Pass Commands

### 3.1 自动化脚本（推荐，自动双遍测量 + 线性写入 + 复检）

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库

# Apple TV / OTT 4K24 BT.709 母版（-24.0 LKFS / <= -2.0 dBTP）
$PY -B "$CAT/ai_multiplatform_transcoder.py" master_4k24.mov \
  --profile 20 --tp-margin 0.8 --qc --out-dir ./ott_delivery
```

### 3.2 纯 FFmpeg 独立双遍 + EBU R128 全维审计（含 Max Short-Term / Momentary）

```bash
# Step 1: 测量源片精准参数
/opt/homebrew/bin/ffmpeg -hide_banner -nostats -i master_mix.wav \
  -af "loudnorm=I=-24.0:TP=-2.8:LRA=12:print_format=json" -f null -

# Step 2: 填入实测值做线性母带（PCM 24-bit 归档或 AAC 320k OTT 轨）
/opt/homebrew/bin/ffmpeg -y -i master_mix.wav \
  -af "loudnorm=I=-24.0:TP=-2.8:LRA=12:measured_I=-21.4:measured_TP=-0.6:measured_LRA=9.2:measured_thresh=-31.8:offset=-0.2:linear=true,aresample=48000" \
  -c:a pcm_s24le -ar 48000 -ac 2 master_ott_24lkfs.wav

# Step 3: ITU-R BS.1770-4 / EBU R128 全项终检（核查 I / LRA / True Peak）
/opt/homebrew/bin/ffmpeg -hide_banner -nostats -i master_ott_24lkfs.wav \
  -af "ebur128=peak=true:framelog=quiet" -f null - 2>&1 | tail -n 22
```

## 4. 对话门限（Dialogue-Gated）与 M&E 分轨交付要求 / Dialogue Gating & M&E

部分国际 OTT（如 Netflix / Apple TV）对带对白长片采用 **Dialogue-Gated −24 LKFS ±2 LU**（以对白段均值作为基准，避免大段无声风光拉低全片积分导致对白过响）：
- 在本库混音结构中，始终确保**外部对白轨独立稳定在 −24 LKFS（广电母带）或 −15 LUFS（社媒母带）**，音乐与环境声按 `28_` / `40_` 人声槽配比退让，就能同时满足全片积分与对话门限两套考核！
- 广电/OTT 交付通常同步要求提供 **Full Mix（完整混音）+ M&E（仅音乐与音效，零对白）** 双轨 48 kHz 24-bit PCM，详见 `pub_guide_30`。

## 5. 广电音画同步与静音头尾红线 / Sync & Head/Tail Hygiene

| 核查项 | 广电/OTT 强制规范 | 测量方法 |
| --- | --- | --- |
| 音画同步偏差 | ≤ ±15 ms（理想 0 ms），禁止 AAC 编码器 priming 延迟偏移 | 用 `20_` 打板声画闪帧（2-pop）核验 |
| 头部静音与尾部静音 | 节目首尾需干净 0.5–1.0 s 静音缓冲（不含 2-pop 时） | `silencedetect=n=-60dB:d=0.2` |
| 直流偏置（DC Offset） | ≤ 0.001（零低频电流咔哒声） | `astats` 检查 `DC offset` |
| 立体声相位相关性 | 全片均值 ≥ +0.3，关键对白段 ≥ +0.85 | `aphasemeter` 严禁负相位反相 |

## 6. 交付前终检清单 / Broadcast Sign-Off Checklist

- [ ] `ebur128=peak=true` 确认积分响度落于目标容差内（如 −24.0 ± 0.5 LKFS）
- [ ] 最终封装成品（而非压缩前 WAV！）的真峰值严格 **≤ −2.0 dBTP**（或 EBU ≤ −1.0 dBTP）
- [ ] LRA 与最大 3 秒短时响度（Max S）均在频道交付规格上限内
- [ ] `ai_prepublish_qc_gate.py --profile 20` 返回 `PASS`
- [ ] 48 kHz 采样率、立体声相位相关性全程为正，首尾无爆音咔哒声

## 7. 常见坑 / Pitfalls

1. **只测 WAV 没测压完 AAC 后的最终 MP4/MOV**：WAV 压在 −2.0 dBTP，转完 AAC 后采样间峰值回弹到 −1.4 dBTP 直接被平台自动退片——**必须在最终交付容器上重跑 `ebur128=peak=true`**。
2. **用单遍 `loudnorm` 处理 15 秒商业广告**：单遍滤波器在前 3 秒尚未收敛，容易导致开场第 1 秒短时响度超 −18 LUFS 触发违规。
3. **混入 44.1 kHz 音效素材未重采样**：广播系统严禁非 48 kHz 音轨，滤镜链末尾必须显式加 `aresample=48000`。
