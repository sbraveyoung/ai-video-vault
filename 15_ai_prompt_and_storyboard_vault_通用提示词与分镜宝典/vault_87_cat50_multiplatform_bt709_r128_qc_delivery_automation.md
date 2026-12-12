# Vault 87 — `50_` 多平台 BT.709 / R128 自动化质检与一键分发工程手册
# Category 50 Multi-Platform BT.709/R128 QC Gate & Delivery Automation

> **适用域与合规红线 / Scope & Guardrails**：剪完母版远不等于可以安全发布——色彩灰蒙（`yuvj420p` 误打 Full Range）、平台二次压响导致爆音失真（True Peak `> -1.0 dBTP`）、竖屏按钮遮挡字幕、封面头图被强裁，是 AI 视频流量断崖的四大头号杀手。本手册全面解析 `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库`（60 项资产：24 份平台 JSON 规范 + 32 份发布指南 + 4 套 Python 生产级工具），建立 **“单一高规母版 → 多平台无损派生 → 物理硬质检闸门 → A/B 封面与章节元数据打包”** 全自动零失误交付流水线。

---

## 一、`50_` 四大核心自动化交付引擎总览

| 自动化工具 (`50_`) | 核心职责 | 关键输入 / 输出 | 必过硬性阈值 |
| :--- | :--- | :--- | :--- |
| `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_multiplatform_transcoder.py` | 读取 `pub_profile_01..24_*.json` 批量派生多平台专属码率/帧率/响度成片 | 输入高规 MP4 母版 → 输出各平台子目录 MP4 + 转码报告 | 严格锁定 `yuv420p` + `bt709` + `tv` + `+faststart` |
| `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_prepublish_qc_gate.py` | 发射前深度物理质检（色域、黑帧/静音检测、双遍响度、真峰值、流封装） | `--deep` 扫描单文件或整批目录 → 返回退出码 `0` (`PASS`) 或 `1` (`FAIL`) | 黑场 `<= 1.5s`，True Peak `<= -1.0 dBTP`，无 `yuvj420p` |
| `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_cover_ab_pack_exporter.py` | 自动合成 4 变体 A/B 高点击率封面并叠加 `21_` 平台安全区审计框 | 输入静帧/视频关键帧 + 标题文案 → 4 套 PNG 封面 + 对比拼图 | 标题文字 100% 落在 `transparent_viewport_bbox` 内 |
| `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_chapter_metadata_packager.py` | 从分镜时间轴抽取章节时间戳、SEO 描述与多平台发布清单 | 输入 `.edit.json` / 剧本包 → 产出 B站/YouTube 章节文本 + JSON 归档包 | 章节时间单调递增，首章强制 `00:00` 起点 |

---

## 二、主流平台编码、响度与安全区硬指标矩阵（`pub_profile_01..24`）

| 目标平台与画幅 | `50_` 规范配置文件 | 分辨率 & 帧率 | 视频码率 / CRF | EBU R128 目标响度 | 对应深度指南 (`50_`) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **抖音 9:16 短剧标清高流** | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json` | `1080×1920` `30fps` | `8–12 Mbps` (`CRF 18`) | `-14.0 LUFS` / `-1.5 dBTP` | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_guide_01_douyin_9x16_short_drama_encoding_safezone.md` |
| **微信视频号 16:9 中视频** | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_04_wechat_channels_16x9.json` | `1920×1080` `30fps` | `12–16 Mbps` (`CRF 17`) | `-14.0 LUFS` / `-1.5 dBTP` | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_guide_03_wechat_channels_16x9_mid_video_high_bitrate.md` |
| **小红书 3:4 杂志级精装** | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_17_xiaohongshu_3x4_high_detail_1080x1440.json` | `1080×1440` `30fps` | `10–14 Mbps` (`CRF 17`) | `-14.0 LUFS` / `-1.5 dBTP` | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_guide_04_xiaohongshu_3x4_9x16_editorial_cover_feed.md` |
| **B 站 16:9 1080p60 科普** | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_07_bilibili_16x9_1080p60.json` | `1920×1080` `60fps` | `14–20 Mbps` (`CRF 17`) | `-14.0 LUFS` / `-1.5 dBTP` | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_guide_05_bilibili_16x9_1080p60_4k_bitrate_chapters.md` |
| **YouTube 长视频母带** | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_10_youtube_longform_16x9.json` | `1920×1080` `30fps` | `15–22 Mbps` (`CRF 16`) | `-14.0 LUFS` / `-1.0 dBTP` | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_guide_07_youtube_longform_16x9_master_chapters.md` |
| **TikTok 9:16 国际分发** | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_11_tiktok_9x16.json` | `1080×1920` `30fps` | `10–14 Mbps` (`CRF 18`) | `-14.0 LUFS` / `-1.5 dBTP` | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_guide_08_tiktok_9x16_global_delivery_safezone.md` |
| **院线 2.39 & ProRes 归档** | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_13_cinema_master_239_16x9.json` · `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_16_archive_prores_hq_master.json` | `1920×1080` `24/30fps` | `ProRes 422 HQ` / `CRF 15` | `-16.0 LUFS` / `-1.5 dBTP` | `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_guide_28_commercial_broadcast_r128_bs1770_4_true_peak_sop.md` |

---

## 三、BT.709 TV Range 防色偏与双遍 EBU R128 死线原理

1. **杜绝 `yuvj420p` 发灰/黑场压缩**：PNG/JPG 静帧进入 FFmpeg 后若直接编码，默认携带 `pc`（Full `0–255`）标记，上传抖音或微信视频号后常被转码器当成 TV Range 再次截断，导致阴影发灰或暗部死黑。务必在滤镜末尾显式加入 `scale=in_range=auto:out_range=tv:out_color_matrix=bt709,format=yuv420p`，并在编码参数打齐四枚 VUI 标签：`-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv`（详见 `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_guide_10_bt709_tv_range_vs_full_range_color_shift_prevention.md`）。
2. **双遍（2-Pass）线性响度校准**：单遍 `loudnorm` 在动态变化大的短剧片头会产生泵浦呼吸效应；生产级发布必须调用 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_episode_loudness_master_r128.py` 先测出 `measured_I / measured_TP / measured_LRA / measured_thresh`，再在第二遍以 `linear=true` 执行零动态失真增益平移（详见 `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_guide_11_ebu_r128_dual_pass_loudness_true_peak_mastering.md`）。

---

## 四、实测一键转码、深度 QC 与元数据打包命令链

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python

# 1. 从单一母版一键派生抖音 + 视频号 + TikTok 三个平台成片并自动触发 QC（--dry-run 预演）
$PY -B "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_multiplatform_transcoder.py" \
  "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/renders/ai_cut_17.mp4" \
  --profile 01,03,11 --qc --out-dir /tmp/deliverables_ep01 --dry-run

# 2. 对成片执行发布前深度物理质检（BT.709 VUI + R128 响度 + True Peak + 黑场/静音探针）
$PY -B "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_prepublish_qc_gate.py" \
  "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/renders/ai_cut_17.mp4" \
  --profile "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json" \
  --deep

# 3. 批量导出 4 套安全区合规 A/B 封面预演与章节发布包
$PY -B "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_cover_ab_pack_exporter.py" \
  --help
$PY -B "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_chapter_metadata_packager.py" \
  --help
```
