# Pub Guide 13 — 单母版多平台自动重构图（16:9 ⇄ 9:16 ⇄ 3:4）SOP
## Multi-Platform Single-Master Auto-Reframing SOP

> 工具：`ai_multiplatform_transcoder.py --fit {blur_pad|crop|pad_black}`；`pub_profile_13` 的 `active_image_bbox_px` 用于 2.39:1 遮幅。
> 关联素材：`20_` 电影遮幅、`29_` 多屏/画中画、`23_` 前景虚化。

---

## 1. 单母版原则 / One Master, Many Deliverables

**只维护一个高质量母版**（推荐 ProRes HQ 或 CRF ≤ 16 的 H.264，见 `pub_profile_16`），所有平台版都从母版派生。禁止从“抖音版”再转“B 站版”——每多一次有损转码就多一代画质损失，且响度会被重复处理。

```
                  ┌─► 01 抖音 9:16 1080p30
                  ├─► 03 视频号 9:16
 master (16:9) ───┼─► 04 视频号 16:9
   −23 LUFS       ├─► 05 小红书 3:4
                  ├─► 10 YouTube 16:9
                  └─► 13 院线 2.39 遮幅
```

## 2. 三种适配模式 / Three Fit Modes

| 模式 | 算法 | 适合 | 不适合 |
| --- | --- | --- | --- |
| `crop` | `scale=...:force_original_aspect_ratio=increase,crop=W:H` 居中裁切 | 主体居中、比例差小（9:16→3:4 只裁 25%） | 16:9→9:16（裁掉 68% 画面） |
| `blur_pad`（默认） | 背景层：缩至 1/4 → 裁满 → `boxblur` → 放大 → 压暗 `eq=brightness=-0.05:saturation=0.85`；前景层：完整缩放居中 `overlay` | 16:9 ⇄ 9:16、信息不可丢失的图表/字幕 | 极简黑底风格作品 |
| `pad_black` | `scale=...decrease,pad=W:H:(ow-iw)/2:(oh-ih)/2:black` | 院线质感、刻意留黑 | 信息流（黑边显得廉价） |

### blur_pad 性能设计

在 1080×1920 全尺寸上做高斯模糊非常慢。转码器先把背景层缩到 **1/4 尺寸**（例如 270×480）再 `boxblur=luma_radius=10:luma_power=2`，然后放大回全尺寸——等效于全尺寸半径 ~40 px 的模糊，耗时只有约 1/16。实测 `ai_cut_01`（14 s，9:16→16:9）`veryfast` 预设编码 1.7 s。

## 3. 比例换算表 / Aspect Math

| 源 → 目标 | crop 保留比例 | blur_pad 前景尺寸 | 推荐 |
| --- | --- | --- | --- |
| 16:9 (1920×1080) → 9:16 (1080×1920) | 31.6% | 1080×608 居中 | `blur_pad` 或人工重构图 |
| 16:9 → 3:4 (1080×1440) | 42.2% | 1080×608 | `blur_pad` |
| 16:9 → 1:1 (1080×1080) | 56.3% | 1080×608 | `crop`（主体居中时） |
| 9:16 → 16:9 | 31.6% | 608×1080 居中 | `blur_pad` |
| 9:16 → 3:4 | 75.0% | 810×1440 | `crop` 首选 |
| 3:4 → 9:16 | 75.0% | 1080×1440 | `blur_pad` 或 `crop` |
| 16:9 → 2.39 遮幅（16:9 画布） | 有效区 1920×804 | — | `active_image_bbox_px=[0,138,1920,804]` |

## 4. 2.39:1 遮幅的实现 / Scope Matte

`pub_profile_13_cinema_master_239_16x9.json` 定义 `active_image_bbox_px: [0, 138, 1920, 804]`。转码器检测到该字段后：

1. 先把母版按 `fit` 模式适配到 **1920×804** 有效区；
2. 再 `pad=1920:1080:0:138:black` 补上下 138 px 黑边（TV 黑 Y=16，实测 YAVG 16.0）；
3. 安全区 `ui_safe_bbox_px = [96, 186, 1728, 708]` 位于有效区内；字幕可放在下黑边 y≈1010。

## 5. 何时必须人工重构图 / When to Reframe Manually

自动适配无法理解画面语义。以下情况必须在剪辑阶段做**专门的竖屏/横屏版本**：

- 关键道具位于画面边缘（`crop` 会裁掉，`blur_pad` 会太小）；
- 横屏双主体分列左右（竖屏版应改为上下 `29_` 双拼分屏）；
- 文字/图表在横屏中横向排布（竖屏需重排为纵向卡片，`24_` 信息卡有 9:16 版本）；
- 院线 2.39 构图的大远景（竖屏建议改用 `08_` 竖版空镜重剪）。

可借助 `26_` 渲染器：同一 `.edit.json` 改 `canvas` 为 1080×1920 并替换为 `_9x16` 素材路径，重新渲染竖屏母版，再走转码器。

## 6. 命令 / Commands

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
# 一个 16:9 母版 → 6 个平台版，全部 QC
$PY -B $CAT/ai_multiplatform_transcoder.py master_16x9.mp4 \
  --profile 01,03,04,05,10,13 --fit blur_pad --qc --out-dir ./out_all
# 先 dry-run 查看每档滤镜图
$PY -B $CAT/ai_multiplatform_transcoder.py master_16x9.mp4 \
  --profile 01,05 --dry-run | grep filter_complex -A1
```

实测（源 `ai_cut_01` 9:16）：01/04/05/13 四档全部 QC PASS。

## 7. 安全区换算 / Safe-Area Translation

重构图后**字幕和标题的位置必须按目标档重新校验**：9:16 版的字幕基线 y=1180，转到 16:9 `blur_pad` 后前景只有 608×1080，原字幕会缩小到约 34 px，低于可读下限。正确流程：

1. 母版保持**无字幕（textless）**；
2. 各平台版转码后再烧录对应档的 ASS（字号按 `subtitle_policy.font_px`）；
3. 用 `ai_cover_ab_pack_exporter.py` 校验封面在 secondary crops 内完整。

## 8. 验收清单 / Acceptance

- [ ] 所有平台版均从同一母版派生，命名带 profile 编号。
- [ ] `blur_pad` 背景无明显块效应、亮度不抢主体（YAVG 背景 ≤ 前景）。
- [ ] 2.39 版黑边 YAVG ≈ 16。
- [ ] 每个平台版字幕按目标档重新烧录并 QC PASS。
