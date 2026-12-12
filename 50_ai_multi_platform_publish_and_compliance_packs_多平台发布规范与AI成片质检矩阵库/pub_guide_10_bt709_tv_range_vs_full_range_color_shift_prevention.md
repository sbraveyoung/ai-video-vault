# Pub Guide 10 — BT.709 TV Range 与 Full Range 偏色防护 SOP
## BT.709 TV Range vs Full Range Color-Shift Prevention SOP

> 适用于本库全部交付档（`pub_profile_01..15` 均要求 `yuv420p` + BT.709 + TV range；`16` 归档档为 `yuv422p10le` + BT.709 + TV range）。
> 自动化工具：`ai_multiplatform_transcoder.py`（转换+标记）、`ai_prepublish_qc_gate.py`（检测）。

---

## 1. 问题本质 / The Problem

数字视频的 Y'CbCr 有两种量化范围：

| 范围 | 8-bit 亮度 Y | 8-bit 色度 Cb/Cr | 常见来源 |
| --- | --- | --- | --- |
| **TV / Limited / MPEG** | 16–235 | 16–240 | 广播、网络平台、几乎所有成片 |
| **PC / Full / JPEG** | 0–255 | 0–255 | 手机录屏、部分 AI 生视频输出、`yuvj420p`、PNG 序列直转 |

当**数据是一种范围、标记是另一种范围**，或**没有标记、播放器猜错**时，就出现经典偏色：

- Full 数据被当作 TV 播放 → 黑位被压死、高光过曝、对比过强；
- TV 数据被当作 Full 播放 → 画面**发灰、发雾**，黑色变成深灰（Y=16 显示为 16/255）。

此外色彩矩阵（BT.601 vs BT.709）错配会让肤色/天空发生轻微色相偏移：BT.601 解码 BT.709 数据时，红色偏橙、绿色偏黄。HD/竖屏 1080p 内容一律使用 **BT.709**。

## 2. 本库强制标准 / House Standard

| 字段 | 值 | ffmpeg 输出参数 |
| --- | --- | --- |
| `pix_fmt` | `yuv420p`（严禁 `yuvj420p`） | `-pix_fmt yuv420p` |
| `color_range` | `tv` | `-color_range tv` |
| `color_primaries` | `bt709` | `-color_primaries bt709` |
| `color_trc` | `bt709` | `-color_trc bt709` |
| `colorspace`（矩阵） | `bt709` | `-colorspace bt709` |

**关键坑（ffmpeg 7+/8）**：在使用 filtergraph 时，编码器会继承**帧上的颜色属性**；如果滤镜链输出帧的 primaries/trc 为 `unknown`，仅写输出端 `-color_primaries` 不一定生效。本库实测：只加输出参数时，成片 `color_primaries/color_transfer` 仍为 `unknown`；在滤镜链末尾追加

```
setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709
```

后四项标记全部正确写入。全部 16 个 `pub_profile_*.json` 的 `ffmpeg_vf_reference` 与转码器滤镜链都已内置该步骤。

## 3. 正确的转换链 / Correct Conversion Chain

**情况 A：源为 Full range（`yuvj420p` 或 `color_range=pc`）**

```bash
/opt/homebrew/bin/ffmpeg -i src_full.mp4 \
  -vf "scale=in_range=pc:out_range=tv:in_color_matrix=auto:\
out_color_matrix=bt709,format=yuv420p,setparams=range=tv:\
color_primaries=bt709:color_trc=bt709:colorspace=bt709" \
  -c:v libx264 -crf 18 -preset slow -c:a copy -movflags +faststart \
  fixed_tv.mp4
```

`scale` 负责**真正压缩数值范围**（0–255 → 16–235），`setparams` 只负责**写标记**。只写标记不转换数据 = 偏色依旧。

**情况 B：源为 TV range 但未标记** —— 数据正确，只需补标记：

```bash
/opt/homebrew/bin/ffmpeg -i src_untagged.mp4 -c copy \
  -bsf:v h264_metadata=video_full_range_flag=0:colour_primaries=1:\
transfer_characteristics=1:matrix_coefficients=1 tagged.mp4
```

`h264_metadata` 比特流过滤器可不重编码直接改写 SPS/VUI（HEVC 用 `hevc_metadata`）。数值 1 即 BT.709。

**情况 C：PNG/RGB 序列或 PIL 生成图** —— RGB 本身无范围概念，转 YUV 时由 `scale` 决定：

```bash
/opt/homebrew/bin/ffmpeg -framerate 30 -i frame_%04d.png \
  -vf "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p,\
setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" \
  -c:v libx264 -crf 18 seq.mp4
```

## 4. 自动化 / Automation

`ai_multiplatform_transcoder.py` 在探测阶段判断 `full_range = pix_fmt.startswith("yuvj") or color_range == "pc"`，据此设置 `in_range=pc|tv`，统一输出 `out_range=tv:out_color_matrix=bt709`，最后 `setparams` 标记。

`ai_prepublish_qc_gate.py` 的相关检查：

| 检查 ID | 级别 | 规则 |
| --- | --- | --- |
| `pix_fmt` | FAIL | 必须等于档案 `pix_fmt` |
| `no_full_range_yuvj` | FAIL | 不得为 `yuvj*` |
| `color_space` | FAIL | `bt709` |
| `color_range` | FAIL | `tv` |
| `color_primaries` | WARN | `bt709`；未标记时提示补标 |
| `color_trc` | WARN | `bt709` |

## 5. 实测数据 / Measured Evidence

| 文件 | range | space | primaries | trc | 结论 |
| --- | --- | --- | --- | --- | --- |
| `26_/renders/ai_cut_01.mp4` | tv | bt709 | unknown | unknown | 数据正确，标记不全（2× WARN） |
| 转码器输出（未加 setparams） | tv | bt709 | unknown | unknown | 输出参数被帧属性覆盖 |
| 转码器输出（加 setparams） | tv | bt709 | bt709 | bt709 | 四项全标 ✅ |
| 2.39 遮幅黑边 YAVG | — | — | — | — | 16.0，TV range 正确黑位 ✅ |

## 6. 如何目视自检 / Visual Self-Check

```bash
# 统计亮度范围：TV range 成片 YMIN≈16、YMAX≈235
/opt/homebrew/bin/ffmpeg -i out.mp4 -vf "signalstats,\
metadata=print:key=lavfi.signalstats.YMIN:key=lavfi.signalstats.YMAX" \
  -frames:v 120 -f null - 2>&1 | grep -E "YMIN|YMAX" | sort | uniq -c | head
```

- YMIN 长期 < 16 或 YMAX > 235 且画面看起来正常 → 源可能是 Full 数据被误标为 TV；
- 黑场 YAVG ≈ 16 → TV 范围黑位正确；黑场 YAVG ≈ 0 → Full 数据。

## 7. 与 LUT / 调色的关系 / LUTs & Grading

- `06_` 的 `.cube` LUT 均按 **TV range BT.709 Rec.709 显示**设计，`lut3d` 应在范围转换之后、`format=yuv420p` 之前应用。
- 不要在 Full range 数据上直接套 LUT 再转换，否则 LUT 的黑白点映射会错位一次。
- LOG 素材还原 LUT 需确认其输入为 Full 还是 Legal，按 LUT 文档设置 `scale=in_range`。

## 8. 验收清单 / Acceptance

- [ ] `ffprobe -show_streams` 中 `color_range=tv`、`color_space=bt709`、`color_primaries=bt709`、`color_transfer=bt709`。
- [ ] `pix_fmt` 为 `yuv420p`（归档档 `yuv422p10le`）。
- [ ] QC 闸门以上 6 项无 FAIL、无 WARN。
- [ ] 手机与 PC 两端对比播放无发灰/死黑差异（`pub_guide_18`）。
