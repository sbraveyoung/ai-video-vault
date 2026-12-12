# Pub Guide 05 — B 站 16:9 1080p60 / 4K 码率与章节规范
## Bilibili 16:9 1080p60 / 4K Bitrate & Chapter Spec

> 机读档：`pub_profile_07_bilibili_16x9_1080p60.json`、`pub_profile_08_bilibili_16x9_4k60.json` · 安全区：`21_/safe_09_B站16比9封面时长角标避让安全区`。
> B 站投稿规则以创作中心实时说明为准；本档为本库内部交付基线（2026-12 复核）。

---

## 1. B 站的观看环境 / Viewing Context

- **弹幕**：顶部约 1/6 画面是弹幕密集走廊，关键文字放在这里会被“糊住”。
- **大屏比例高**：PC 与电视端占比显著，1080p60 与 4K 的画质差异肉眼可见，高码率源更有价值。
- **章节文化**：知识区、科技区观众习惯按章节跳转，稿件编辑页支持逐条添加视频章节。

## 2. 两档参数 / Two Profiles

| 项目 | 07 · 1080p60 | 08 · 4K60 |
| --- | --- | --- |
| 分辨率 | 1920×1080 | 3840×2160 |
| 帧率 | 60 fps CFR | 60 fps CFR |
| 编码 | H.264 High@4.2 · CRF 18 · slow | **HEVC Main（libx265）** · CRF 20 · medium · `-tag:v hvc1` |
| 码率 | ≈ 12 Mbps · max 20000k · buf 40000k | ≈ 40 Mbps · max 60000k · buf 120000k |
| GOP | `-g 120 -keyint_min 60`（2 s） | `keyint=120:min-keyint=60:bframes=4` |
| 像素/色彩 | `yuv420p` · BT.709 · TV | `yuv420p` 8-bit · BT.709 · TV（x265 params 内写 `range=limited`） |
| 音频 | AAC 320 kbps · 48 kHz · Stereo | 同左 |
| 响度 | −16 LUFS ±1 · TP ≤ −1.5 · LRA ≤ 11 | 同左 |
| 时长基线 | 3–14400 s | 3–14400 s |
| 文件基线 | ≤ 8192 MB | ≤ 8192 MB |
| QC 码率上限 | ≤ 27 000 kbps | ≤ 81 000 kbps |

**为什么 4K 用 HEVC？** 同画质下 HEVC 码率约为 H.264 的 55–65%，4K60 用 H.264 需要 70–80 Mbps 才能压住风光空镜细节，文件体积与上传时间都不划算。`hvc1` 标签保证 Apple 生态与主流播放器正确识别。

**音乐/MAD 类内容**：若为纯音乐卡点作品，可把目标改为 −14 LUFS（复制 07 档改 `target_lufs`），知识/解说类保持 −16。

## 3. 安全区 / Safe Zones

**1080p（1920×1080）**

| 区域 | `[x, y, w, h]` |
| --- | --- |
| 实测核心区（`safe_09`） | `[100, 188, 1720, 732]` |
| 顶部弹幕走廊 | `[0, 0, 1920, 180]` |
| 底部进度条 | `[0, 940, 1920, 140]` |
| 封面时长角标（避让） | `[1640, 960, 280, 120]` |

**4K（3840×2160）**：所有坐标 ×2，核心区 `[200, 376, 3440, 1464]`。

## 4. 章节规范 / Chapters

| 规则 | 值 |
| --- | --- |
| 首条 | `00:00` |
| 每段最短 | 10 秒（本库基线） |
| 最少条数 | 2 条 |
| 格式 | `MM:SS 标题`（≥ 1 小时用 `H:MM:SS`） |
| 标题长度 | 建议 ≤ 16 字 |

导出命令：

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
$PY -B $CAT/ai_chapter_metadata_packager.py \
  43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_pack_06_finance_explainer.json \
  --episode 1 --out-dir ./meta_bili
```

输出 `<id>__chapters_bilibili.txt`，逐行粘贴到「视频章节」或置顶评论：

```
00:00 为什么经济数据还在探底
00:19 第一层闸门是基础货币
00:30 但仅仅印钱并不会立刻推高实体通胀
```

## 5. 转码命令 / Transcode

```bash
# 1080p60（素材为原生 60fps 时）
$PY -B $CAT/ai_multiplatform_transcoder.py master_1080p60.mp4 \
  --profile 07 --qc --out-dir ./out_bili
# 4K60：先切 10 秒试编，确认画质与耗时
$PY -B $CAT/ai_multiplatform_transcoder.py master_4k60.mov \
  --profile 08 --start 30 --duration 10 --qc --out-dir ./trial_4k
# 确认后全片
$PY -B $CAT/ai_multiplatform_transcoder.py master_4k60.mov \
  --profile 08 --qc --out-dir ./out_bili_4k
```

4K x265 `medium` 在 Apple Silicon 上约为实时的 0.3–0.6 倍速，批量出片请用 `--start/--duration` 抽样评估后再排队。

## 6. 30fps 素材怎么办？/ 30fps Sources

本库多数 `08_` 空镜与 `26_` 成片为 30fps。**不要**把 30fps 硬转 60fps 上传 07 档——闸门的 fps 检查会 PASS，但画面只是重复帧，码率浪费。正确做法：复制 07 档为 `bilibili_16x9_1080p30` 自定义档（`fps: 30`、`-g 60`、`maxrate 16000k`），或直接使用 `pub_profile_10_youtube_longform_16x9.json`（1080p30，编码参数兼容 B 站）。

## 7. 封面 / Cover

- 1920×1080 JPG ≤ 2 MB；右下角 280×120 px 时长角标区不放标题（工具以 `duration_badge_avoid` 检查重叠）。
- 标题放在核心区上半部，避开顶部 180 px。
- 系列化：`21_/cover_32/36/44` 横版边框三选一，保持栏目统一。

## 8. 验收清单 / Acceptance

- [ ] QC PASS（4K 档 `video_codec = hevc`、`codec_profile = main`）。
- [ ] 章节首条 `00:00`，每段 ≥ 10 s。
- [ ] 弹幕走廊内无关键字幕；封面时长角标区留空。
- [ ] 简介附 AI 生成与零真人声明；分区与标签选择准确。
