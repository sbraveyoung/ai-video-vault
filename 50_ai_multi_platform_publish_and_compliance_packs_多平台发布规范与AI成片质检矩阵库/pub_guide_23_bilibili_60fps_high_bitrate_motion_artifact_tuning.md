# Pub Guide 23 — B 站 60fps 高动态画面码率与压缩伪影调优手册
## Bilibili 60fps High-Bitrate Motion Artifact & Banding Tuning Guide

> 对应机读档：`pub_profile_07_bilibili_16x9_1080p60.json` / `pub_profile_08_bilibili_16x9_4k60.json` / `pub_profile_23_bilibili_4k30_hevc_10bit_archive_master.json`。
> 适用场景：高速运镜、粒子雨雪（`04_`）、水面波光、赛博霓虹夜景、3D 渲染与游戏实录等极易在 B 站二压下产生**块效应（Macroblocking）、暗部色带（Banding）与高频蚊噪（Mosquito Noise）**的高熵内容。

---

## 1. 60fps 高动态内容为什么在 B 站容易糊 / Why High-Motion 60fps Degrades

B 站对上传源会按分辨率档位分配服务端二压码率上限（1080p60 与 1080p 高码率通常压在 4–6 Mbps，4K60 HEVC 档码率余量显著更高）。当画面同时出现**全屏落雪/暴雨 + 快速推拉 + 暗部渐变**时：
1. **单帧比特预算减半**：60fps 比 30fps 每秒帧数翻倍，若上传源本身就充满压缩块与高频细噪，服务端二次编码器会把宝贵码率全部浪费在“编码噪点”上，导致真正的主体轮廓糊成马赛克。
2. **8-bit 暗部渐变断层**：暗夜蓝紫渐变经过 8-bit 一次压 + 服务端二次压，极易出现阶梯状等高线色带。
3. **对策核心**：**用 4K/10-bit 洁净高码母版喂给平台高档位 + 针对性调优 `aq-mode / deblock / psy-rd` + 源端抑制无效高频噪点**。

## 2. 编码器细粒度抗伪影参数矩阵 / Anti-Artifact Encoder Matrix

| 伪影类型 Artifact | 诱因场景 | libx264（1080p60）调优 | libx265（4K 8-bit/10-bit）调优 |
| --- | --- | --- | --- |
| 暗部色带 Banding | 雨夜霓虹、渐变背景、黑金片头 | `-aq-mode 3 -aq-strength 0.85`（强化暗部码率分配） | `aq-mode=3:aq-strength=0.9` + 优先 `yuv420p10le` |
| 粒子/水面块效应 | `04_` 樱花/雪花/火星全屏飞舞 | `-crf 16 -maxrate 28000k -g 60`（1s 短 GOP） | `crf=17:psy-rd=2.0:psy-rdoq=1.2:sao=0` |
| 轮廓涂抹/发糊 | 快速甩镜、3D 精密线条、文字 HUD | `-deblock -1:-1 -psy-rd 1.0:0.15` | `deblock=-1,-1:sao=0:strong-intra-smoothing=0` |
| 静止文字蚊噪 | 科普终端界面、代码/数据看板 | `-tune animation` 慎用；常规 `-crf 17 -bf 3` | `aq-mode=2:rdoq-level=2` |

> **关键说明：`sao=0`（关闭 Sample Adaptive Offset）** 是 HEVC 压制高锐度渲染画面、文字与微距纹理的黄金参数——SAO 默认会轻微磨平高频细节以降低低码率块效应，但在 30–60 Mbps 高码母版下反而让画面发软；关闭 `sao=0` 可显著保住锐度。

## 3. 1080p60 源升频至 4K 拿高码率档的边界规则 / 4K Upscale Trade-Off

若成片原始素材为 1080p60 高动态粒子，是否应升频 4K 上传 B 站以换取 4K 码率池？

| 条件 | 建议 | 做法 |
| --- | --- | --- |
| 原生 4K 3D / 相机素材 | **必出 4K** | 用 `pub_profile_08`（4K60）或 `pub_profile_23`（4K30 10-bit） |
| 1080p60 暗部高熵粒子/特效 | **可 Lanczos 精准 2× 升频至 4K** | 仅在细节清晰时升频，加极微 `unsharp=3:3:0.25` 禁过度锐化 |
| 1080p 已有轻微模糊/低清素材 | **保持 1080p60 高码** | 用 `pub_profile_07`（18–24 Mbps），强行升 4K 只会放大瑕疵 |

## 4. 实战 FFmpeg 抗伪影压制命令 / Ready-to-Run Tuning Commands

### 4.1 1080p60 极限运动/粒子防糊档（libx264 `aq-mode 3` + 1s GOP）

```bash
/opt/homebrew/bin/ffmpeg -y -i master_1080p60.mov \
  -vf "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,\
setsar=1,fps=60,format=yuv420p,\
setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" \
  -af "loudnorm=I=-16.0:TP=-2.5:LRA=11,aresample=48000" \
  -c:v libx264 -profile:v high -level:v 4.2 -preset slow -crf 16 \
  -maxrate 28000k -bufsize 56000k -g 60 -keyint_min 30 -bf 2 -flags +cgop \
  -x264-params "aq-mode=3:aq-strength=0.85:deblock=-1,-1:psy-rd=1.0,0.15" \
  -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart \
  bili_1080p60_antiartifact.mp4
```

### 4.2 4K30 HEVC 10-bit 暗部防断层档（对应 `pub_profile_23`）

```bash
/opt/homebrew/bin/ffmpeg -y -i master_4k30.mov \
  -vf "scale=3840:2160:force_original_aspect_ratio=increase:flags=lanczos,crop=3840:2160,\
setsar=1,fps=30,format=yuv420p10le,\
setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" \
  -af "loudnorm=I=-16.0:TP=-2.5:LRA=11,aresample=48000" \
  -c:v libx265 -profile:v main10 -preset medium -crf 17 \
  -maxrate 48000k -bufsize 96000k -tag:v hvc1 \
  -x265-params "keyint=60:min-keyint=30:bframes=4:aq-mode=3:aq-strength=0.9:sao=0:deblock=-1,-1:strong-intra-smoothing=0:colorprim=bt709:transfer=bt709:colormatrix=bt709:range=limited:log-level=error" \
  -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart \
  bili_4k30_10bit_master.mp4
```

## 5. 上线前 10 秒高熵切片预检法 / 10-Second Stress-Slice Verification

全片 4K60 压制耗时较长，必须先抽取全片**最复杂 10 秒（粒子最密或夜景渐变最暗片段）**试压并测 VMAF / SSIM：

```bash
# 抽取第 35–45 秒高熵片段试编，确认码率峰值与画质无块效应
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
$PY -B "$CAT/ai_multiplatform_transcoder.py" master_4k30.mov \
  --profile 23 --start 35 --duration 10 --qc --out-dir ./slice_test
```

## 6. 弹幕安全区与章节协同 / Danmaku & Chapter Synergy

- B 站高动态画面常伴随密集弹幕吐槽，正片内所有重要 HUD 数据与标注框避开顶部 17% 弹幕走廊（4K 下 `y >= 376 px`）与底部 13% 进度条（`y <= 1880 px`）。
- 60fps 长片务必在稿件后台填入 `ai_chapter_metadata_packager.py` 导出的分节时间轴，方便观众拖拽回看高能特效段落。

## 7. 验收清单 / QA Checklist

- [ ] 抽取高熵 10 秒片段放大至 200% 检视：暗部无阶梯色带、粒子周边无方块蚊噪
- [ ] `ai_prepublish_qc_gate.py --profile 07` 或 `--profile 23` 返回 `PASS`
- [ ] HEVC 文件带 `-tag:v hvc1`（确保 Safari / macOS / iOS 硬解兼容）且 `moov` 前置
- [ ] 音频 48 kHz 320 kbps AAC，响度 −16.0 ± 1.0 LUFS，真峰值 ≤ −1.5 dBTP

## 8. 常见坑 / Pitfalls

1. **给 30fps 素材硬插帧到 60fps**：光流插帧在字幕与细栅栏处会产生果冻伪影，且让二压码率负担加倍——原生 30fps 宁可走 `pub_profile_23`（4K30 10-bit）。
2. **叠加过重胶片颗粒（Film Grain）**：细密高频伪颗粒会瞬间吃爆 B 站服务端码率，把原本清晰的边缘压糊；若需胶片感，颗粒叠加强度（`10_` 底纹）控制在 ≤ 0.15。
3. **忘记关闭 `sao=0` 导致文字与细线发雾**：特别是科技评测终端界面和建筑细线条场景，对比开/关 `sao` 肉眼差异极明显。
