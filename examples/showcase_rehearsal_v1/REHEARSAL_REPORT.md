# Flagship End-to-End Production Rehearsal Report (v1)
# 旗舰级全自动离线出片演练报告：《深夜霓虹·算力暗流》

[English README](../../README.md) | [简体中文 README](../../README.zh-CN.md) | [Official Website](https://sbraveyoung.github.io/ai-video-vault/)

> **Rehearsal ID**: `showcase_rehearsal_v1` · **Engine**: `26_/ai_director_autopilot.py` v1.0.0 · **Date**: 2026-12-18 (UTC)
> **Zero External APIs · Zero Human Faces (`contains_people=false`) · Zero Vocals (`contains_vocals=false`) · 100% Reproducible Offline**
> **Official Website**: https://sbraveyoung.github.io/ai-video-vault/ · **Repository**: https://github.com/sbraveyoung/ai-video-vault

---

## 1. 交付总览 / Executive Summary

本次实景演练基于 [script_brief.md](./script_brief.md) 四幕分镜脚本，零人工干预运行本库 `ai_director_autopilot.py`，在本地完成**双平台母带实渲染、双遍 EBU R128 响度母带、50_ 深度视觉防遮挡质检、剪映 / FCPXML / OTIO 多 NLE 工程导出**，并将成片样片与轻量化工程凭证分别归档至 `07_showcase_demo_成片样片/` 与 `examples/showcase_rehearsal_v1/`。

| 维度 / Metric | Flagship 1 (`douyin_9x16`) | Flagship 2 (`wechat_16x9`) |
| :--- | :--- | :--- |
| 目标平台 / Platform | 抖音 / 视频号 竖屏 (`pub_profile_01`) | 微信视频号 / B站 横屏 (`pub_profile_04`) |
| 选片策略 / Selection | `--room-pack room_01` 四机位连贯 (`a1→a4`) | `--prompt` 混合语义检索 + 22_ 数据图表叠层 |
| 题材配方 / Genre | `suspense` (悬疑冷调黑帮风) | `tech_explainer` (科技科普青蓝风) |
| 画幅与编码 / Video | `1080×1920` (9:16) · 30fps · H.264 High `yuv420p` | `1920×1080` (16:9) · 30fps · H.264 High `yuv420p` |
| 成片时长 / Duration | `12.00s` (4 镜 × 3.0s) | `12.00s` (4 镜 × 3.0s) |
| 文件体积 / Size | `9,206,573 bytes` (`8.78 MB`) | `10,516,595 bytes` (`10.03 MB`) |
| 综合响度 / Loudness | `-14.0 LUFS` (目标 `-14.0`) · LRA `2.1 LU` | `-16.3 LUFS` (目标 `-16.0`) · LRA `3.3 LU` |
| 真峰值 / True Peak | `-2.7 dBTP` (上限 `-1.5 dBTP`) | `-3.9 dBTP` (上限 `-1.5 dBTP`) |
| 深度视觉质检 / QC | **PASS** (`26 PASS` / `4 WARN` / `0 FAIL`) | **PASS** (`26 PASS` / `4 WARN` / `0 FAIL`) |
| 资产安全审计 / Audit | 14 项已验证 · 0 人物 · 0 人声 | 15 项已验证 · 0 人物 · 0 人声 |
| 归档成片 / Master | `07_/demo_37_autopilot_rehearsal_9x16_midnight_neon.mp4` | `07_/demo_38_autopilot_rehearsal_16x9_midnight_neon.mp4` |

---

## 2. 一键复现命令 / Exact CLI Reproduction Commands

在仓库根目录（`$AI_VIDEO_VAULT_ROOT`）下执行以下命令即可 100% 复现完整 5 产物套件（时间轴与字幕、R128 成片与溯源凭证、QC 报告与 3×3 联系表、NLE 移交包、平台封面图与总清单）：

### Flagship 1 — 抖音 9:16 竖屏母带 (`douyin_9x16`)

```bash
PY="${PYTHON_BIN:-python3}"
ENG="26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"
C50="50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库"

$PY -B "$ENG/ai_director_autopilot.py" \
  --platform douyin_9x16 \
  --room-pack room_01 \
  --genre suspense \
  --script examples/showcase_rehearsal_v1/script_brief.md \
  --title "深夜霓虹·算力暗流" \
  --subtitle "AI 零人工选片全自动成片演练" \
  --out-dir /tmp/rehearsal_build/douyin_9x16

$PY -B "$C50/ai_prepublish_qc_gate.py" \
  /tmp/rehearsal_build/douyin_9x16/final_master.mp4 \
  --deep --visual-inspect \
  --profile "$C50/pub_profile_01_douyin_9x16_1080p30.json" \
  --timeline /tmp/rehearsal_build/douyin_9x16/timeline.edit.json \
  --out /tmp/rehearsal_build/douyin_9x16/qc_report.json
```

### Flagship 2 — 微信视频号 / B站 16:9 横屏母带 (`wechat_16x9`)

```bash
$PY -B "$ENG/ai_director_autopilot.py" \
  --platform wechat_16x9 \
  --genre tech_explainer \
  --prompt "深夜霓虹都市数据中心算力暗流悬疑科技" \
  --script examples/showcase_rehearsal_v1/script_brief.md \
  --title "深夜霓虹·算力暗流" \
  --subtitle "全本地离线导演引擎 16:9 母带实测" \
  --out-dir /tmp/rehearsal_build/wechat_16x9

$PY -B "$C50/ai_prepublish_qc_gate.py" \
  /tmp/rehearsal_build/wechat_16x9/final_master.mp4 \
  --deep --visual-inspect \
  --profile "$C50/pub_profile_04_wechat_channels_16x9.json" \
  --timeline /tmp/rehearsal_build/wechat_16x9/timeline.edit.json \
  --out /tmp/rehearsal_build/wechat_16x9/qc_report.json
```

---

## 3. 逐镜时间轴拆解 / Shot-by-Shot Timeline Breakdown

### 3.1 Flagship 1: `douyin_9x16` (`demo_37_autopilot_rehearsal_9x16_midnight_neon.mp4`)

- **全局调色 LUT**：`06_/luts_电影感调色CUBE/lut_03_悬疑冷调高反差_ThrillerColdNoir.cube`（`intensity: 0.45`，`pre_overlays`）
- **字幕模板**：`12_/preset_01_抖音高能爆款黄白粗体描边_9x16.ass`（安全区抬升避让底部 420px 栏与右侧操作列）
- **声音设计**：
  - BGM：`28_/mix_02_法庭庭审悬疑人声槽混音_CourtroomTensionVoiceBed_60s.mp3`（`0.0 dB`）
  - 环境底噪：`36_/scape_07_rainy_night_bedroom_30s.wav`（`-26.0 dB`）
  - 切点音效：`02_/sting_23_心跳骤停反抽重击` (`cut:1`) · `02_/sfx_35_低音下潜震动冲击` (`cut:2`) · `02_/sfx_85_深邃低音轰鸣冲击` (`cut:3`)，均开启 `align_peak=true`

| 镜号 | 时间窗 | 素材路径与机位 (`room_01`) | 运镜 | 出场转场 (`03_`) | 安全区字幕 (`subtitles.ass`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `s01` | `0.0–3.0s` | `01_/room_01_ceo_penthouse_office_a1_wide_9x16.png` (`a1_wide`) | `zoom_in` (9%) | `trans_127_霓虹赛博故障RGB爆闪_9x16.mp4` | 凌晨两点，/ 算力警报悄然拉响 |
| `s02` | `3.0–6.0s` | `01_/room_01_ceo_penthouse_office_a2_ots_focus_9x16.png` (`a2_ots`) | `pan_right` (9%) | `trans_121_柯达绯红胶片烧灼闪白_9x16.mp4` | 摩天落地窗外，/ 霓虹暗流涌动 |
| `s03` | `6.0–9.0s` | `01_/room_01_ceo_penthouse_office_a3_reverse_door_9x16.png` (`a3_reverse`) | `zoom_out` (9%) | `trans_52_高能分形闪电劈落闪白_9x16_60fps.mp4` | 四机位无缝切换，/ 锁定核心异常 |
| `s04` | `9.0–12.0s` | `01_/room_01_ceo_penthouse_office_a4_detail_corner_9x16.png` (`a4_detail`) | `pan_left` (9%) | —（`fade_out: 0.30s`） | 深夜霓虹·算力暗流，/ 真相浮现 |

### 3.2 Flagship 2: `wechat_16x9` (`demo_38_autopilot_rehearsal_16x9_midnight_neon.mp4`)

- **全局调色 LUT**：`06_/luts_电影感调色CUBE/lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube`（`intensity: 0.35`，`pre_overlays`）
- **透明数据叠层**：`22_/info_01_霓虹青蓝递增柱状图_RisingBarChart_16x9_5s.webm`（`alpha_over`，`3.35–7.55s`，坐标 `(972, 200, 704×344)`，严格位于安全区内且零遮挡）
- **字幕模板**：`12_/preset_04_视频号极简知识黑底白字卡片_16x9.ass`
- **声音设计**：
  - BGM：`28_/mix_07_财经深度科普人声槽混音_FinanceExplainerVoiceBed_60s.wav`（`0.0 dB`）
  - 环境底噪：`36_/scape_12_chemistry_research_lab_30s.wav`（`-26.0 dB`）
  - 切点音效：`41_/foley_69_机械键盘疾速敲击簇` (`cut:1`) · `02_/sfx_189_轻盈弹窗滑入提示` (`cut:2`) · `02_/sfx_278_老式相机机械快门` (`cut:3`)

| 镜号 | 时间窗 | 语义检索素材路径 (`08_` / `01_`) | 动态方式 | 出场转场 (`03_`) | 安全区字幕 (`subtitles.ass`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `s01` | `0.0–3.0s` | `08_/broll_239_现代通透玻璃中庭科技总部缓推空镜_16x9_6s.mp4` | 原生实拍动态 | `trans_24_霓虹激光网格扫描_1080p60.mp4` | 凌晨两点，算力警报悄然拉响 |
| `s02` | `3.0–6.0s` | `01_/nat_33_赛博纯白未来实验室走廊_16x9.png` | `pan_right` (9%) | `trans_44_霓虹线框扫描推进擦除_16x9_60fps.mp4` | 摩天落地窗外，霓虹暗流涌动 |
| `s03` | `6.0–9.0s` | `08_/broll_214_未来实验室白昼转赛博警戒暗夜延时_16x9_6s.mp4` | 原生延时动态 | `trans_76_全息数据流横向扫描_16x9_60fps.mp4` | 四机位无缝切换，锁定核心异常 |
| `s04` | `9.0–12.0s` | `08_/broll_115_双屏对比自然林海赛博都市_16x9_6s.mp4` | 原生分屏动态 | —（`fade_out: 0.30s`） | 深夜霓虹·算力暗流，真相浮现 |

---

## 4. 响度与深度视觉质检明细 / Loudness & Deep Visual QC Audit

两条母带均通过 `50_/ai_prepublish_qc_gate.py --deep --visual-inspect` 完整 30 项检测（容器与 `+faststart` 原子顺序、视频码率、色域、首部 3 秒黑帧/静音扫描、EBU R128 响度、3×3 视觉帧高光截断/死黑帧/安全区防遮挡/镜间亮度连贯性）：

| 检测项 / QC Check | Flagship 1 (`douyin_9x16`) | Flagship 2 (`wechat_16x9`) | 状态 / Verdict |
| :--- | :--- | :--- | :--- |
| `faststart_moov_before_mdat` | `moov=32 < mdat=14348` | `moov=32 < mdat=14500` | PASS |
| `video_bitrate` | `5,981 kbps` (`2000–16200`) | `6,827 kbps` (`2000–16200`) | PASS |
| `head_scan` (前 3 秒黑帧/静音) | `0` black / `0` silence | `0` black / `0` silence | PASS |
| `integrated_loudness` | `-14.0 LUFS` (`-14.0 ±1.0`) | `-16.3 LUFS` (`-16.0 ±1.0`) | PASS |
| `true_peak` | `-2.7 dBTP` (`<= -1.5`) | `-3.9 dBTP` (`<= -1.5`) | PASS |
| `visual_highlight_clipping` | `max_clip_pct = 0.43%` (`< 18%`) | `max_clip_pct = 0.43%` (`< 18%`) | PASS |
| `visual_dead_black_frames` | `0` frames | `0` frames | PASS |
| `visual_safe_zone_occlusion` | `0` issues · `0.0%` overlap | `0` issues · `0.0%` overlap | PASS |
| `visual_luma_continuity` | `max_delta = 21.33` (`<= 110`) | `max_delta = 98.35` (`<= 110`) | PASS |
| **总计 / Total** | **26 PASS · 4 WARN · 0 FAIL** | **26 PASS · 4 WARN · 0 FAIL** | **PASS** |

> **关于 4 项提示性 WARN 的说明 / Advisory WARN Notes**：
> 1. `color_primaries` / `color_trc`：H.264 码流已显式标记 `color_space=bt709` 与 `color_range=tv`，主流播放器对 HD 视频默认套用 BT.709 传输与原色特性。
> 2. `keyframe_interval`：4 镜每镜 3.0s 对应自然场景切点 GOP（`3.0s` / `3.1s`），略高于 `2.15s` 提示线但不触发失败。
> 3. `sidecar_present`：质检在临时目录 `/tmp/rehearsal_build/` 执行时尚未落库 `07_`；成片归档至 `07_showcase_demo_成片样片/` 后已补全严格 1:1 `.meta.json` 侧车并通过 `ai_meta_validator.py --category 07 --strict`（`38/38`，0 error，0 warning）。

---

## 5. 溯源凭证摘要 / Provenance Receipt Summary

- **Flagship 1 (`douyin_9x16/final_master.mp4.receipt.json`)**
  - `timeline_sha256`: `f7bffd70b3ab62338d79e647bb19f7995ea408063af14abb53670237d71f45cd`
  - `output_sha256`: `665b86aa5af5d53626535f229eb7e06963cad1b1685ea6db86317069b1c15cb7`
  - `r128_master`: `pre_master_measured_i = -12.90 LUFS` → mastered to `-14.0 LUFS` (`video_stream_copied: true`)
  - 资产追踪：`14` 项库内资产均带 `sha256_head64k`、`license_tier` 与 `contains_people=false` / `contains_vocals=false` 校验。
- **Flagship 2 (`wechat_16x9/final_master.mp4.receipt.json`)**
  - `timeline_sha256`: `3101e0552ca5ac2b63e52e315120e59d3c717bb03e1ebbe2848136915bda5f31`
  - `output_sha256`: `fbc71c8612798cf5deca51f8a35e4a5735fd224934f38ffe1445bfbebf02842a`
  - `r128_master`: `pre_master_measured_i = -14.21 LUFS` → mastered to `-16.3 LUFS` (`video_stream_copied: true`)
  - 资产追踪：`15` 项库内资产均带 `sha256_head64k`、`license_tier` 与 `contains_people=false` / `contains_vocals=false` 校验。

---

## 6. NLE 无损工程移交指南 / NLE Handoff Import Instructions

本演练包已内置可直接二次精剪的多 NLE 工程文件（纯轻量 JSON/XML/OTIO，不包含任何大体积媒体副本）：

1. **剪映专业版 / Jianying Pro (CapCut Desktop)**
   - 将 `douyin_9x16/nle_handoff/jianying_autopilot_douyin_9x16_room_01/` 或 `wechat_16x9/nle_handoff/jianying_autopilot_wechat_16x9_tech_explainer/` 整个目录拷贝至剪映草稿箱目录（macOS 默认位于 `~/Movies/JianyingPro/User Data/Projects/com.lveditor.draft/`）。
   - 重启剪映专业版即可打开完整多轨时间轴（主视频轨、转场/数据叠层轨、LUT 滤镜轨、中文字幕轨、BGM/环境底噪/SFX 三音频轨）。
2. **Final Cut Pro / DaVinci Resolve (FCPXML 1.10)**
   - 在 Final Cut Pro 中选择 `File → Import → XML...`，或在 DaVinci Resolve 中选择 `File → Import → Timeline...`，导入：
     - 9:16：`examples/showcase_rehearsal_v1/douyin_9x16/nle_handoff/autopilot_douyin_9x16_room_01.fcpxml`
     - 16:9：`examples/showcase_rehearsal_v1/wechat_16x9/nle_handoff/autopilot_wechat_16x9_tech_explainer.fcpxml`
3. **OpenTimelineIO (`.otio`)**
   - 适用于 Pixar OTIO、Nuke Studio、Kdenlive、Premiere 插件及自研管线二次解析：
     - 9:16：`examples/showcase_rehearsal_v1/douyin_9x16/nle_handoff/autopilot_douyin_9x16_room_01.otio`
     - 16:9：`examples/showcase_rehearsal_v1/wechat_16x9/nle_handoff/autopilot_wechat_16x9_tech_explainer.otio`

---

## 7. 仓库文件索引 / Repository File Map

### 成片母带与侧车 (`07_showcase_demo_成片样片/`, MP4 由媒体分片分发，`.meta.json` 入 Git)
- `07_showcase_demo_成片样片/demo_37_autopilot_rehearsal_9x16_midnight_neon.mp4`
- `07_showcase_demo_成片样片/demo_37_autopilot_rehearsal_9x16_midnight_neon.mp4.meta.json`
- `07_showcase_demo_成片样片/demo_38_autopilot_rehearsal_16x9_midnight_neon.mp4`
- `07_showcase_demo_成片样片/demo_38_autopilot_rehearsal_16x9_midnight_neon.mp4.meta.json`

### 轻量可复现工程包 (`examples/showcase_rehearsal_v1/`)
- `examples/showcase_rehearsal_v1/script_brief.md` — 四幕双语分镜脚本与安全区字幕台词源
- `examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md` — 本演练报告
- `examples/showcase_rehearsal_v1/douyin_9x16/`
  - `timeline.edit.json` / `subtitles.ass` / `final_master.mp4.receipt.json` / `qc_report.json` / `bundle_manifest.json`
  - `nle_handoff/jianying_autopilot_douyin_9x16_room_01/draft_content.json` & `draft_meta_info.json`
  - `nle_handoff/autopilot_douyin_9x16_room_01.fcpxml` & `autopilot_douyin_9x16_room_01.otio`
- `examples/showcase_rehearsal_v1/wechat_16x9/`
  - `timeline.edit.json` / `subtitles.ass` / `final_master.mp4.receipt.json` / `qc_report.json` / `bundle_manifest.json`
  - `nle_handoff/jianying_autopilot_wechat_16x9_tech_explainer/draft_content.json` & `draft_meta_info.json`
  - `nle_handoff/autopilot_wechat_16x9_tech_explainer.fcpxml` & `autopilot_wechat_16x9_tech_explainer.otio`
