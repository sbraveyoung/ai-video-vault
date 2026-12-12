# Pub Guide 12 — VP9 Alpha 与 ProRes 4444 透明素材交付规范
## VP9 Alpha & ProRes 4444 Transparent Asset Delivery Spec

> 关联素材：`04_`/`11_`/`13_`/`22_`/`23_`/`24_`/`29_`/`30_`/`37_`/`42_`/`44_`/`46_` 中的 `*.webm` 透明组件（侧车 `compositing.mode = alpha_over`）。
> 关联档案：`pub_profile_16_archive_prores_hq_master.json`（不透明归档）；本手册规定**带 Alpha 的中间件**如何交付与交换。

---

## 1. 三种透明容器对比 / Alpha Format Matrix

| 格式 | 编码器 | 像素格式 | 典型码率（1080p30） | 优点 | 缺点 |
| --- | --- | --- | --- | --- | --- |
| **VP9 + Alpha (WebM)** | `libvpx-vp9` | `yuva420p` | 2–8 Mbps | 体积小、浏览器原生支持、本库标准 | 编码慢；解码必须指定 libvpx |
| **ProRes 4444 (MOV)** | `prores_ks -profile:v 4` | `yuva444p10le` | ≈ 330 Mb/s | NLE 通吃、无损级、剪辑流畅 | 体积巨大 |
| HEVC + Alpha (MOV) | `hevc_videotoolbox` | `bgra` 输入 | 5–15 Mbps | Apple 生态/Safari 原生 | 仅 Apple 硬件编码，跨平台差 |
| PNG 序列 | `png` | `rgba` | 极大 | 绝对无损、逐帧可改 | 文件数爆炸，无音频 |

**本库约定**：库内交付用 VP9 WebM；交给外部剪辑师/调色师用 ProRes 4444；Apple 设备网页预览可额外导出 HEVC Alpha。

## 2. VP9 Alpha 编码参数 / VP9 Alpha Encode

```bash
/opt/homebrew/bin/ffmpeg -framerate 30 -i comp_%04d.png \
  -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 28 \
  -deadline good -cpu-used 2 -row-mt 1 -tile-columns 2 \
  -auto-alt-ref 0 -g 60 -metadata:s:v:0 alpha_mode=1 \
  -an out_alpha.webm
```

| 参数 | 作用 |
| --- | --- |
| `-pix_fmt yuva420p` | 4:2:0 + 8-bit Alpha 平面 |
| `-b:v 0 -crf 28` | 恒定质量模式（VP9 需要 `-b:v 0` 才是真 CRF）；文字/线条组件可降至 24 |
| `-auto-alt-ref 0` | **必须**：libvpx 在 alt-ref 帧开启时不支持 Alpha |
| `-metadata:s:v:0 alpha_mode=1` | 标记 Alpha 存在（新版 ffmpeg 会自动写，显式写更稳） |
| `-row-mt 1 -tile-columns 2` | 多线程加速 |
| `-an` | 透明组件默认不带音频；需要音效时另附 `.wav` 并在侧车 `sync_peak_sec` 标注 |

## 3. VP9 Alpha 解码铁律 / Decode Rule

FFmpeg 内置的 `vp9` 解码器**会丢弃 Alpha**（Alpha 存在 Matroska BlockAdditional 中，只有 libvpx 解码器读取）。因此：

```bash
# ✅ 正确：-c:v libvpx-vp9 写在 -i 之前
/opt/homebrew/bin/ffmpeg -i bg.mp4 -c:v libvpx-vp9 -i overlay_alpha.webm \
  -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p" \
  -c:v libx264 -crf 18 out.mp4
# ❌ 错误：不指定解码器 → 透明区变成黑底
/opt/homebrew/bin/ffmpeg -i bg.mp4 -i overlay_alpha.webm -filter_complex overlay out.mp4
```

验证 Alpha 是否被读到：

```bash
/opt/homebrew/bin/ffprobe -v error -c:v libvpx-vp9 -i overlay_alpha.webm \
  -select_streams v:0 -show_entries stream=pix_fmt -of csv=p=0
# 期望输出 yuva420p
```

## 4. ProRes 4444 交换参数 / ProRes 4444 Interchange

```bash
/opt/homebrew/bin/ffmpeg -c:v libvpx-vp9 -i overlay_alpha.webm \
  -c:v prores_ks -profile:v 4 -vendor apl0 -pix_fmt yuva444p10le \
  -alpha_bits 16 -color_primaries bt709 -color_trc bt709 \
  -colorspace bt709 -color_range tv overlay_4444.mov
```

| 参数 | 说明 |
| --- | --- |
| `-profile:v 4` | ProRes 4444（`5` 为 4444 XQ） |
| `-pix_fmt yuva444p10le` | 10-bit 4:4:4 + Alpha |
| `-alpha_bits 16` | Alpha 平面 16-bit 精度（可选 8） |
| `-vendor apl0` | 写入 Apple 厂商标识，部分 NLE 据此识别 |

体积预估：1080p30 ProRes 4444 ≈ 330 Mb/s ≈ 2.5 GB/分钟。10 秒组件约 400 MB。

## 5. 预乘与直通 Alpha / Straight vs Premultiplied

- 本库 WebM 与 PNG 均为 **Straight（直通）Alpha**。
- `overlay` 滤镜默认按直通 Alpha 合成；若素材来自 AE/Nuke 的预乘输出，需先 `unpremultiply=inplace=1`，否则边缘出现黑/白描边。
- 发光、光斑类组件（`04_` 光束、`23_` 光学层）推荐 `screen_blend` 模式而非 Alpha，见各侧车 `compositing.mode`。

## 6. 半透明边缘质检 / Edge QA

1. **黑边检查**：把组件叠到纯白底上（`color=white:s=1080x1920`），放大边缘看是否有暗晕——有则说明 Alpha 被预乘两次或丢失。
2. **棋盘格检查**：叠到 `22_` 或任意灰色棋盘底，确认半透明区（阴影、玻璃）层次连续。
3. **时长与循环**：`loopable: true` 的组件首尾帧需一致，`-stream_loop -1` 叠加不出现跳帧。

```bash
/opt/homebrew/bin/ffmpeg -f lavfi -i color=white:s=1080x1920:d=3 \
  -c:v libvpx-vp9 -i overlay_alpha.webm \
  -filter_complex "[0:v][1:v]overlay=shortest=1" -frames:v 1 /tmp/edge_qa.png
```

检查完删除 `/tmp/edge_qa.png`。

## 7. 交付清单 / Deliverables per Transparent Asset

| 文件 | 必须 | 说明 |
| --- | --- | --- |
| `xxx.webm` | ✅ | VP9 `yuva420p`，库内标准 |
| `xxx.webm.meta.json` | ✅ | `compositing.mode=alpha_over`、`has_alpha=true`、`ffmpeg_snippet` 含 `-c:v libvpx-vp9` |
| `xxx_4444.mov` | 按需 | 外部交换时临时导出，不入库（避免体积膨胀） |
| `xxx_preview.mp4` | 可选 | 叠在中灰底上的不透明预览，供手机快速浏览 |

## 8. 成片阶段 / Final Delivery

所有平台交付档（`pub_profile_01..15`）都**不支持透明**：Alpha 组件必须在成片渲染阶段合成到底图上，最终输出 `yuv420p`。闸门 `pix_fmt` 检查会拦截误传的 `yuva420p` 文件。

## 9. 验收清单 / Acceptance

- [ ] `ffprobe -c:v libvpx-vp9` 读出 `yuva420p`。
- [ ] 白底/棋盘底边缘无暗晕。
- [ ] 侧车 `has_alpha: true`，`ffmpeg_snippet` 已含解码器前置参数。
- [ ] 成片中 Alpha 组件已合成，闸门 PASS。
