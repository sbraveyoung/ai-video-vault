# Pub Guide 11 — EBU R128 双遍响度（−14 / −16 LUFS）与真峰值（−1.5 dBTP）母带 SOP
## EBU R128 Dual-Pass Loudness & True-Peak Mastering SOP

> 自动化：`ai_multiplatform_transcoder.py`（双遍 `loudnorm` + 真峰值余量）· `ai_prepublish_qc_gate.py`（`ebur128=peak=true` 实测）。
> 相关素材：`28_` −20 LUFS 人声槽混音、`40_` 四轨分轨配乐、`33_` 爬升与打击乐、`02_` SFX。

---

## 1. 指标定义 / Metrics

| 指标 | 含义 | 测量 |
| --- | --- | --- |
| **Integrated Loudness (I)** | 全片门限积分响度，单位 LUFS | ITU-R BS.1770 K 加权，−70 LUFS 绝对门限 + 相对门限 |
| **True Peak (TP)** | 4× 过采样后的峰值，单位 dBTP | 捕捉采样点之间的峰值（inter-sample peak） |
| **Loudness Range (LRA)** | 响度动态范围，单位 LU | 短期响度 10%–95% 分位差 |
| Sample Peak | 采样点峰值 dBFS | `volumedetect` 的 `max_volume`，**不等于**真峰值 |

## 2. 本库目标矩阵 / Target Matrix

| 交付类型 | Profile | I 目标 | 容差 | TP 上限 | LRA 上限 |
| --- | --- | --- | --- | --- | --- |
| 竖屏短内容（抖音/快手/视频号竖屏/小红书/TikTok/Shorts） | 01–03, 05, 06, 09, 11, 12 | **−14 LUFS** | ±1 LU | −1.5 dBTP | 11 LU |
| YouTube 长视频 | 10 | −14 LUFS | ±1 LU | −1.5 dBTP | 11 LU |
| 横屏中长视频（视频号 16:9、B 站） | 04, 07, 08 | **−16 LUFS** | ±1 LU | −1.5 dBTP | 11 LU |
| 视频播客（语音主导） | 14 | −16 LUFS | ±1 LU | −1.5 dBTP | 9 LU |
| 电商主图视频 | 15 | −14 LUFS | ±1 LU | −1.5 dBTP | 8 LU |
| 院线感母版 / 归档母带 | 13, 16 | **−23 LUFS**（EBU R128 广播） | ±0.5 / ±1 LU | −1.0 dBTP | 18 / 20 LU |

**原则**：母版保留动态（−23），平台版由转码器按目标重新归一；不要把 −14 的平台版当母版二次加工。

## 3. 为什么必须双遍 / Why Dual-Pass

FFmpeg `loudnorm` 单遍模式是**动态**处理：边读边估计，前几秒增益会“找平衡”，且全程做动态压缩，听感上会有泵动。双遍流程：

1. **Pass 1 测量**：`loudnorm=I=-14:TP=-2.5:LRA=11:print_format=json`，输出 `input_i / input_tp / input_lra / input_thresh / target_offset`；
2. **Pass 2 应用**：把测量值回填，`linear=true` 请求**整段线性增益**（等同于一个固定推子），动态完全保留。

若线性增益会导致真峰值超标（例如需要 +3 dB 但原片峰值已到 −1 dBTP），`loudnorm` 会自动回退为动态模式（输出 JSON 中 `normalization_type: dynamic`），此时依靠内置真峰值限制器保证 TP。

```bash
# Pass 1
/opt/homebrew/bin/ffmpeg -i master.mp4 -map 0:a:0 \
  -af loudnorm=I=-14:TP=-2.5:LRA=11:print_format=json -f null - 2>&1 \
  | sed -n '/^{/,/^}/p'
# Pass 2（把上一步数值填入）
/opt/homebrew/bin/ffmpeg -i master.mp4 -c:v copy -af "loudnorm=I=-14:\
TP=-2.5:LRA=11:measured_I=-14.83:measured_TP=0.13:measured_LRA=6.40:\
measured_thresh=-25.04:offset=1.27:linear=true,aresample=48000" \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart out.mp4
```

`loudnorm` 内部以 192 kHz 处理，**必须**在后面接 `aresample=48000`，否则输出采样率会变成 192 kHz。

## 4. 真峰值余量 / True-Peak Headroom for AAC

**实测教训**：把 `TP` 直接设为 −1.5，AAC 编码后实测真峰值回弹到 −1.1 / −0.9 dBTP，闸门 FAIL。原因是有损编码丢弃高频与量化误差会重建出新的采样间峰值，通常回弹 0.3–0.8 dB。

转码器因此提供 `--tp-margin`（默认 1.0 dB）：

| 档案 TP 上限 | 实际 loudnorm TP | AAC 编码后实测 |
| --- | --- | --- |
| −1.5 dBTP | −2.5 dBTP | −2.0 / −1.9 dBTP ✅ |
| −1.0 dBTP（PCM 归档） | −1.2 dBTP（PCM 只留 0.2 dB） | 无回弹 |

## 5. 实测案例 / Case Study — `26_/renders/ai_cut_01.mp4`

| 阶段 | I (LUFS) | TP (dBTP) | LRA | 闸门 |
| --- | --- | --- | --- | --- |
| 渲染器原片 | −14.4 | **+0.1** | 6.2 | FAIL（true_peak） |
| 双遍 TP=−1.5（无余量） | −14.3 | −1.1 | 5.4 | FAIL |
| 双遍 + 1.0 dB 余量 → 01 档 | −14.4 | −2.0 | 5.5 | **PASS** |
| 双遍 + 余量 → 04 档（−16） | −16.2 | −1.9 | 5.5 | **PASS** |
| 13 档（−23 母版） | −22.6 | −8.1 | 6.2 | **PASS** |

## 6. 混音层级 / Mix Bus Levels Before Mastering

| 轨道 | 推荐电平 | 本库来源 |
| --- | --- | --- |
| 旁白 Voice | −6..−3 dB，单独归一 −14 LUFS 后入混 | AI TTS（外部） |
| 人声槽配乐 | 0.0 dB（已预挖 1–3.5 kHz −3.4 dB、−20 LUFS） | `28_/mix_*.wav` |
| BGM/Score | −20 dB | `02_/full_tracks`、`40_` |
| 环境 Ambience | −26 dB | `02_/ambience`、`36_` |
| SFX/Stinger | −10 dB，`align_peak` 对齐 | `02_/sfx`、`41_`、`33_` |
| 鼓组 Drums | −14 dB | `02_` 鼓组、`33_` 分轨 |

混音阶段不要用限制器把总线顶到 0 dBFS——那正是 `ai_cut_01` 出现 +0.1 dBTP 的原因。总线留 −3 dBFS 峰值余量，交给母带双遍处理。

## 7. 检测命令 / Measurement

```bash
/opt/homebrew/bin/ffmpeg -nostats -i out.mp4 -map 0:a:0 \
  -af ebur128=peak=true -f null - 2>&1 | tail -n 12
```

闸门检查项：`integrated_loudness`（FAIL）、`true_peak`（FAIL，允许 +0.05 dB 测量抖动）、`loudness_range`（WARN）、`audio_sample_rate`=48000、`audio_channels`=2。

## 8. 验收清单 / Acceptance

- [ ] I 在目标 ±容差内；TP ≤ 上限；LRA ≤ 上限。
- [ ] 输出 48 kHz 立体声（不是 192 kHz）。
- [ ] Pass 1 JSON 保存在转码结果 `loudnorm_pass1` 字段，随成片归档。
- [ ] 母版（−23）与平台版（−14/−16）分开命名、分开存放。
