# Vault 71 — 多平台转码交付、响度质检闸门与 A/B 封面自动化系统（`50_` + `21_`）
# Multi-Platform Transcoding, Loudness QC Gate & A/B Cover Automation

> **适用域与合规红线 / Scope & Guardrails**：一次高质量渲染出母版后，如何零手工重剪、自动派生出 **抖音 9:16、微信视频号 9:16 / 16:9、小红书 3:4、B 站 1080p60 / 4K60、YouTube、TikTok 与 ProRes 归档母带**？本手册系统编排 `50_` **16 套发布配置文件（`pub_profile_01..16.json`）+ 4 个生产级 CLI 工具 + 20 份平台规范指南（`pub_guide_01..20.md`）** 与 `21_` **50 套封面画框（`cover_01..50`）+ 20 张平台安全区遮罩（`safe_01..20`）**，建立“单一母版 → 全网合规分发”的无人值守交付工厂。

---

## 一、全平台编码、响度与安全区红线总控矩阵（`50_` + `21_`）

不同内容平台的转码服务器会对不合规视频进行暴力二次压缩（导致色偏发灰、音频被压瘪、封面关键标题被 UI 按钮盖死）。本库 `50_` 已将 16 个核心交付规格参数固化为机器可读 JSON：

| 平台交付配置 (`50_`) | 分辨率 / 帧率 | 目标响度 / 真峰值 | 对应 `21_` 安全区遮罩 | 对应 `50_` 规范指南 |
| :--- | :---: | :---: | :--- | :--- |
| `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json` | `1080x1920 @ 30fps` | `-14.0 LUFS` / `-1.5 dBTP` | `21_cover_and_thumbnail_templates_高点击率封面模板与安全区/safe_01_抖音9比16全屏UI安全区遮罩_Douyin_9x16.png` · `safe_02_抖音个人主页3比4封面居中裁切框_DouyinProfileCrop_9x16.png` | `50_.../pub_guide_01_douyin_9x16_short_drama_encoding_safezone.md` |
| `50_.../pub_profile_03_wechat_channels_9x16.json` · `pub_profile_04_wechat_channels_16x9.json` | `1080x1920` / `1920x1080` | `-14.0` / `-16.0 LUFS` | `21_.../safe_03_微信视频号9比16全屏安全区_WeChatChannels_9x16.png` · `safe_05_微信视频号16比9横屏安全区_WeChatChannels_16x9.png` | `50_.../pub_guide_02_wechat_channels_9x16_vertical_delivery.md` · `pub_guide_03_wechat_channels_16x9_mid_video_high_bitrate.md` |
| `50_.../pub_profile_05_xiaohongshu_3x4.json` · `pub_profile_06_xiaohongshu_9x16.json` | `1080x1440` / `1080x1920` | `-14.0 LUFS` / `-1.5 dBTP` | `21_.../safe_07_小红书3比4封面黄金安全区_Xiaohongshu_3x4.png` · `safe_08_小红书9比16全屏笔记安全区_Xiaohongshu_9x16.png` | `50_.../pub_guide_04_xiaohongshu_3x4_9x16_editorial_cover_feed.md` |
| `50_.../pub_profile_07_bilibili_16x9_1080p60.json` · `pub_profile_08_bilibili_16x9_4k60.json` | `1920x1080` / `3840x2160 @ 60fps` | `-16.0 LUFS` / `-1.5 dBTP` | `21_.../safe_09_B站16比9封面时长角标避让安全区_Bilibili_16x9.png` | `50_.../pub_guide_05_bilibili_16x9_1080p60_4k_bitrate_chapters.md` |
| `50_.../pub_profile_09_youtube_shorts_9x16.json` · `pub_profile_10_youtube_longform_16x9.json` | `1080x1920` / `1920x1080` | `-14.0 LUFS` / `-1.0 dBTP` | `21_.../safe_10_YouTube与通用16比9缩略图安全区_YouTubeThumb_16x9.png` | `50_.../pub_guide_06_youtube_shorts_9x16_loudness_retention.md` · `pub_guide_07_youtube_longform_16x9_master_chapters.md` |
| `50_.../pub_profile_13_cinema_master_239_16x9.json` · `pub_profile_16_archive_prores_hq_master.json` | `1920x1080` ProRes / 2.39 | `-23.0 LUFS` (EBU R128 广电) | `21_.../safe_16_宽银幕235比1遮幅与构图安全线_Scope235Guide_16x9.png` | `50_.../pub_guide_10_bt709_tv_range_vs_full_range_color_shift_prevention.md` |

---

## 二、四大自动化工具协同流水线（Single Master → Multi-Platform Pack）

`50_` 内置 4 套经过实盘验证的纯 Python + FFmpeg 交付工具，按固定顺序串联即可完成端到端发布打包：

1. **一键跨平台转码（`ai_multiplatform_transcoder.py`）**：
   - 自动读取 `pub_profile_*.json`，强制注入 **BT.709 TV Range**（严禁 `yuvj420p` 灰片），自动完成横竖画幅自适应（`--fit blur_pad` 毛玻璃背景延展 / `crop` 居中裁切 / `pad_black` 遮幅），执行 **双遍 EBU R128 `loudnorm`** 精确对齐平台响度，并附带 `--qc` 自动触发质检。
2. **严格发布前 QC 闸门（`ai_prepublish_qc_gate.py`）**：
   - 逐项审计视频编码 Profile、像素格式、色域/色深/色彩范围、CFR 帧率、`+faststart` `moov` 前置、音频采样率/声道数、实测积分响度偏差、真峰值上限；启用 `--deep` 额外扫描**前 3 秒是否存在黑场帧或静音故障**，输出机器可判定 `PASS/FAIL` JSON。
3. **3–4 变体 A/B 封面批产与安全区叠加验收（`ai_cover_ab_pack_exporter.py`）**：
   - 自动从成片抽取高清晰度高对比关键帧，套用 `21_` 不同主题封面画框（如 `cover_28_短剧高能爆款鎏金双层角标框_ShortDramaGold_9x16.png`、`cover_37_财经深蓝鎏金顶栏边框_FinanceNavyGold_9x16.png`），排版 CJK 标题与副标题，并自动输出叠合 `safe_01..10` 校验网格的核查图，确保抖音主页 3:4 裁切与信息流 6:7 裁切均不截字。
4. **章节时间戳与双语发布元数据打包（`ai_chapter_metadata_packager.py`）**：
   - 直接解析 `26_` `.edit.json` 或 `43_` `script_pack_*.json`，自动生成 B 站/YouTube 章节列表、双语简介与技术清单。

---

## 三、实测端到端一键交付脚本（全部 `--dry-run` 与实跑命令均经 `--help` 核验）

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
export PUB="$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库"
export SAMPLE="$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/renders/ai_cut_17.mp4"

# 1. 从单一母版一次性转码为 抖音9x16 + 视频号9x16 + 小红书3x4 三平台合规成片（并串联 QC）
$PY -B "$PUB/ai_multiplatform_transcoder.py" "$SAMPLE" \
  --profile 01,03,05 \
  --fit blur_pad \
  --out-dir /tmp/pub_out --qc --dry-run

# 2. 对单条待发布视频执行深度发布前 QC（含前 3s 黑帧与静音审计）
$PY -B "$PUB/ai_prepublish_qc_gate.py" "$SAMPLE" \
  --profile "$PUB/pub_profile_01_douyin_9x16_1080p30.json" \
  --deep --out /tmp/qc_douyin_report.json

# 3. 批量生成 4 套 A/B 高点击率测试封面 + 安全区核查网格
$PY -B "$PUB/ai_cover_ab_pack_exporter.py" "$SAMPLE" \
  --profile 01 \
  --title "三分钟拆解背后真相" \
  --subtitle "全流程声画复盘" \
  --variants 4 \
  --templates "$ROOT/21_cover_and_thumbnail_templates_高点击率封面模板与安全区/cover_28_短剧高能爆款鎏金双层角标框_ShortDramaGold_9x16.png,$ROOT/21_cover_and_thumbnail_templates_高点击率封面模板与安全区/cover_31_悬疑红警胶片边框_SuspenseRedAlert_9x16.png" \
  --out-dir /tmp/ab_covers --dry-run

# 4. 从 26_ 镜头配方导出章节时间戳与双语发布文案包
$PY -B "$PUB/ai_chapter_metadata_packager.py" \
  "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes/recipe_01.edit.json" \
  --out-dir /tmp/chapters_pkg --dry-run
```

---

## 四、高转化封面 A/B 测试与防二次压坏铁律

1. **三变量独立测试**：每次 A/B 封面实验只改变一个变量——**底图情绪焦段（空镜全景 vs `27_` 微距道具特写）**、**色系对比（`cover_31` 悬疑红警 vs `cover_28` 鎏金爆款）**或**字号层级（3 字超短痛点词 vs 双行悬念句）**，便于在 `pub_guide_20_post_publish_analytics_iteration_feedback_loop.md` 闭环中准确定位 CTR 提升因子。
2. **规避平台强转码阈值**：严格按 `pub_profile_*.json` 控制码率与 GOP（关键帧间隔 2 秒、CFR 恒定帧率），防止平台检测超高码率后触发低质量快速重压。
3. **BT.709 全程贯通**：交付前确认 `ffprobe` 返回 `pix_fmt=yuv420p`、`color_space=bt709`、`color_range=tv`，零容忍 `yuvj420p` 混入（详见 `50_/pub_guide_10_bt709_tv_range_vs_full_range_color_shift_prevention.md`）。
