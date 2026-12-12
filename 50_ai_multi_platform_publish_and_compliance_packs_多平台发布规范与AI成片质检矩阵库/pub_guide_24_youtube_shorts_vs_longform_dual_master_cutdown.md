# Pub Guide 24 — YouTube Shorts 与长视频双母版联动剪辑及引流矩阵
## YouTube Shorts vs Longform Dual-Master Cutdown & Funnel SOP

> 对应机读档：`pub_profile_09_youtube_shorts_9x16.json`（Shorts）/ `pub_profile_10_youtube_longform_16x9.json`（Longform）。
> 核心目标：把 1 条 16:9 深度长片（6–15 分钟）以最低返工成本拆解出 3–4 条 9:16 高完播 Shorts（28–55 秒），实现**单源双母版一致画质、差异化响度分流、Related Video 精准引流**。

---

## 1. 双母版技术规格对照 / Dual-Master Spec Comparison

| 参数 Parameter | YouTube Longform（Profile 10） | YouTube Shorts（Profile 09） | 差异原因 |
| --- | --- | --- | --- |
| 画幅与分辨率 | 1920×1080（或 3840×2160）16:9 | 1080×1920 9:16（严格竖屏） | 信息流满屏沉浸与桌面端横屏分流 |
| 目标响度 | **−14.0 LUFS**（±1 LU，上限不抬高） | **−14.0 LUFS**（但 LRA 收紧至 ≤ 8 LU） | Shorts 在手机嘈杂环境外放需更紧致中频 |
| 真峰值上限 | ≤ −1.0 dBTP（按 −2.0 dBTP 限幅） | ≤ −1.5 dBTP（按 −2.5 dBTP 限幅） | Shorts 重编码压缩更狠，多留 0.5 dB 余量 |
| 字幕策略 | **软字幕 SRT/VTT 主导**（多语种翻译） | **硬烧大字 ASS 主导**（居中偏下避开底部按钮） | Shorts 竖屏多为静音起播，软字幕易与 UI 重叠 |
| 钩子窗口 | 前 15–30 秒建立宏大议题与承诺 | **前 1.8 秒直接进高能结论或视觉反差** | Shorts 划走决策在 2 秒内完成 |
| 章节与导流 | 简介 `00:00` 起 ≥ 3 条章节 | 挂载 **Related Video** 直链长片，禁说“点简介链接” | Shorts 界面简介折叠深，必须口播指向屏幕下方关联条 |

## 2. 从 16:9 长片拆出 3 条 9:16 Shorts 的选段矩阵 / Cutdown Selection Matrix

切忌把长片开头 60 秒直接生切当 Shorts（节奏太慢、缺少独立闭环）。每条长片在撰写 `.edit.json` 阶段就应标记 3 个独立切片点：

| 切片类型 | 取材自长片位置 | 目标时长 | 剪辑改写要点 | 引流出口 |
| --- | --- | ---: | --- | --- |
| **切片 A：反直觉真相** | 长片中段最强数据/反转点 | 32–42 s | 删去前情铺垫，首句直抛反转数字，结尾留“完整推导见下方长片” | Related Video 指向长片正文 |
| **切片 B：视觉奇观/对比** | 长片最精良的 A/B 对比或 3D 镜头 | 25–35 s | 用上下双分屏（`29_` / `safe_17`）把 16:9 左右对比改为 9:16 上下对比 | 无缝循环首尾接句拉高复看率 |
| **切片 C：工具/结论清单** | 长片结尾三大核心法则 | 45–55 s | 快节奏三连点（每点 12s），高对比硬烧编号卡片 | 引导订阅 + Related Video 深入看案例 |

## 3. 16:9 → 9:16 无损构图重构三种模式 / Three Reframing Modes

直接简单居中裁剪（Center Crop）会把 16:9 里的双栏图表和宽银幕空镜切得残缺不全，按镜头类型分流处理：

1. **主体居中空镜（风景、单一产品）**：`--fit crop` 满屏裁切（1920×1080 → 高度保 1080 居中切 608 宽，或从 **4K 3840×2160 母版**原生裁出 **1215×2160** 再缩放至 1080×1920，**零清晰度损失！**）。
2. **宽屏图表/双栏画面**：**绝对禁止粗暴居中裁**！使用上下双窗重构（上窗放标题与核心曲线局部放大，下窗放完整缩略图或对比画面），参考 `21_/safe_17_竖屏双分屏50比50上下对照参考线_DualSplitVertical_9x16.png`。
3. **带背景氛围的横屏片断**：`--fit blur_pad`（`ai_multiplatform_transcoder.py` 内置高斯模糊暗底填充），并在上下黑/糊区放置超大章节标题与硬烧双语字幕。

> **4K 拍摄/渲染铁律**：只要 16:9 主母版以 **4K（3840×2160）** 渲染，纵向裁切 9:16 就能获得原生 1215×2160 像素（高于 1080×1920），一条母版同时保证横竖双端真 1080p 锐度！

## 4. 一键双母版转码与质检命令 / Dual-Master Transcode & QC Commands

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库

# ① 长片 16:9 母版交付 + QC + 章节简介包
$PY -B "$CAT/ai_multiplatform_transcoder.py" ep01_long_4k.mp4 \
  --profile 10 --qc --out-dir ./yt_release/longform

# ② 从 4K 长片直接截取 02:15 起 38 秒高能段，原生无损裁出 9:16 Shorts + QC
$PY -B "$CAT/ai_multiplatform_transcoder.py" ep01_long_4k.mp4 \
  --profile 09 --start 135 --duration 38 --fit crop --qc \
  --out-dir ./yt_release/shorts

# ③ 为长片生成 4 版高点击 16:9 缩略图 A/B 包（避开右下角时长标）
$PY -B "$CAT/ai_cover_ab_pack_exporter.py" ep01_long_4k.mp4 \
  --profile 10 --title "Why 90% of AI Video Pipelines Fail at QC" \
  --out-dir ./yt_release/thumbs
```

## 5. 发布节奏与同源视觉规范 / Release Cadence & Visual Consistency

| 发布节点 | 动作 | 目标 |
| --- | --- | --- |
| T+0 h | 上线 16:9 长片 + 上传多语种 SRT 软字幕 + 3 组缩略图 A/B 测试 | 吃透首波订阅者与首页推荐流量 |
| T+12 h | 发布切片 A（反直觉真相），挂 Related Video 指向长片 | 将 Shorts 公域泛流量导向长片 |
| T+48 h | 发布切片 B（视觉对比循环版），挂同一 Related Video | 二次拉动长片长尾曲线 |
| T+96 h | 发布切片 C（结论清单），并在长片置顶评论呼应 | 完成单条长片的 7 天长尾收割 |

**视觉同源**：3 条 Shorts 的主标题色板与字体必须与长片缩略图保持一致（同套 `21_` 主题色框），确保点击 Related Video 跳转后观众瞬间确认“没走错片场”。

## 6. 验收清单 / Pre-Publish Checklist

- [ ] Longform（`profile 10`）与全部 Shorts（`profile 09`）均通过 `ai_prepublish_qc_gate.py --deep`
- [ ] Shorts 时长严格 ≤ 59.0 秒（留 1 秒防帧率舍入误判为普通竖屏视频）
- [ ] Shorts 硬烧字幕避开右侧互动栏（`x <= 880`）与底部 Related Video 按钮区（`y <= 1460`）
- [ ] Longform 简介首条章节为 `00:00`，且至少包含 3 个 ≥ 10 秒的章节节点
- [ ] Shorts 与 Longform 均勾选 YouTube Studio「Altered or synthetic content」披露选项（如适用）

## 7. 常见坑 / Pitfalls

1. **把 60.2 秒视频当 Shorts 上传**：超过 60 秒（或早期旧规则边界）易错配推荐流；若做短爆款引流，锁定 **30–55 秒**最稳妥。
2. **Shorts 结尾留 3 秒长片 Subscribe 片尾卡**：观众在 0.3 秒内看到片尾卡就会立刻划走拉低完播率；Shorts 结尾必须在最后一句话说完后 0.2 秒干脆切回首帧或硬切结束。
3. **长片与 Shorts 共用同一条无压缩宽动态音频（LRA 16 LU）**：长片在客厅/耳机听着舒服，Shorts 在地铁手机外放会完全听不清轻声段；Shorts 导出时务必收紧动态至 `LRA <= 8 LU`。
