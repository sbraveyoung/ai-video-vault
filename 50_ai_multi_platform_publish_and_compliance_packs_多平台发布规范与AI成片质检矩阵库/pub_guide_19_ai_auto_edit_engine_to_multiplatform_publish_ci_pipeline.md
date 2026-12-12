# Pub Guide 19 — AI 自动剪辑引擎（26_）到多平台发布的端到端 CI 流水线
## AI Auto-Edit Engine (26_) to Multi-Platform Publish End-to-End CI Pipeline

> 串联：`26_/ai_asset_retriever.py` → `26_/ai_timeline_renderer.py` → 本类目 4 个 CLI → 人工评审 → 发布。
> 目标：一条 `.edit.json` 或 `43_` 剧本包输入，自动产出“可直接上传”的多平台交付包，任何一步失败即中断。

---

## 1. 流水线总览 / Pipeline Overview

```
 ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────────┐
 │ S0 Validate  │──►│ S1 Render    │──►│ S2 Master QC │──►│ S3 Transcode ×N  │
 │ meta+recipe  │   │ 26_ renderer │   │ (report-only)│   │ dual-pass + QC   │
 └──────────────┘   └──────────────┘   └──────────────┘   └────────┬─────────┘
                                                                   ▼
 ┌──────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────────┐
 │ S7 Publish   │◄──│ S6 Human gate│◄──│ S5 Metadata  │◄──│ S4 Covers A/B    │
 │ (manual)     │   │ devgate QA   │   │ chapters     │   │ + safe-zone grid │
 └──────────────┘   └──────────────┘   └──────────────┘   └──────────────────┘
```

| 阶段 | 工具 | 失败条件 | 退出码 |
| --- | --- | --- | --- |
| S0 校验 | `16_/tools/ai_meta_validator.py --strict`；renderer `--dry-run` | 侧车缺失、路径不存在 | ≠0 |
| S1 渲染 | `26_/ai_timeline_renderer.py` | ffmpeg 错误 | ≠0 |
| S2 母版审计 | `ai_prepublish_qc_gate.py --report-only` | 仅记录，不阻断 | 0 |
| S3 转码+QC | `ai_multiplatform_transcoder.py --qc` | 任一档 QC FAIL | 2 |
| S4 封面 | `ai_cover_ab_pack_exporter.py` | 任一变体 FAIL | 2 |
| S5 元数据 | `ai_chapter_metadata_packager.py` | 源 JSON 无效 | 1 |
| S6 人工闸门 | `pub_guide_18` + `pub_guide_16` | 评审不通过 | — |
| S7 发布 | 人工上传 | — | — |

**S2 为什么是 report-only？** 渲染器产出的母版不是交付物，真峰值超限等问题会在 S3 被双遍 loudnorm 修正；S2 报告用于追踪渲染器本身的质量趋势（例如 `ai_cut_01` 原片 TP +0.1 dBTP，说明渲染器总线限制器需要调整）。

## 2. 参考脚本 / Reference Runner

```bash
#!/usr/bin/env bash
set -euo pipefail
ROOT=/Users/sbraveyoung/Downloads/AI/video
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
ENG="$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"
CAT="$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库"
RECIPE="$1"; OUT="${2:-/tmp/cat50_ci}"; PROFILES="${3:-01,03,05,10}"
mkdir -p "$OUT"
# S0
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" \
  --category 26 --strict
$PY -B "$ENG/ai_timeline_renderer.py" "$RECIPE" --out "$OUT/master.mp4" --dry-run
# S1
$PY -B "$ENG/ai_timeline_renderer.py" "$RECIPE" --out "$OUT/master.mp4"
# S2
$PY -B "$CAT/ai_prepublish_qc_gate.py" "$OUT/master.mp4" \
  --profile "$CAT/pub_profile_13_cinema_master_239_16x9.json" \
  --report-only --out "$OUT/master.qc.json"
# S3
$PY -B "$CAT/ai_multiplatform_transcoder.py" "$OUT/master.mp4" \
  --profile "$PROFILES" --qc --out-dir "$OUT/pub"
# S4
IFS=',' read -rA P <<< "$PROFILES"
for p in "${P[@]}"; do
  $PY -B "$CAT/ai_cover_ab_pack_exporter.py" "$OUT/master.mp4" \
    --profile "$p" --out-dir "$OUT/covers"
done
# S5
$PY -B "$CAT/ai_chapter_metadata_packager.py" "$RECIPE" --out-dir "$OUT/meta"
echo "CI PASS -> $OUT (awaiting S6 human review)"
```

（zsh 下 `read -rA`；bash 用 `read -ra`。）`set -e` 保证 S3/S4 的退出码 2 直接中断流水线。

## 3. 实测串联 / Measured End-to-End Run

以 `26_/recipes/recipe_01.edit.json` 及其已渲染样片 `26_/renders/ai_cut_01.mp4` 为输入：

| 阶段 | 结果 | 关键数据 |
| --- | --- | --- |
| S2 母版审计（01 档） | FAIL（report-only 记录） | I −14.4 LUFS，TP **+0.1 dBTP**，primaries/trc 未标 |
| S3 转码 01/04/05/13 | 4/4 **PASS** | TP −2.0/−1.9/−2.0/−8.1 dBTP；四项色彩标记齐全 |
| S4 封面 01/10/05/15 | 16/16 变体 **PASS** | 抖音档对比度 3.78–8.06 |
| S5 元数据 | exit 0 | 14 s 片 `youtube_valid=false`（正确拒绝） |
| S5 剧本包 01 | 4 集 exit 0 | 每集 4–5 条有效 YouTube 章节 |

## 4. 产物契约 / Artifact Contract

每次 CI 运行的输出目录必须包含：

```
$OUT/
├── master.mp4 / master.qc.json
├── pub/      <stem>__<NN_profile>.mp4 + .qc.json   (每档一对)
├── covers/   <stem>__<NN_profile>__cover_{A..D}.jpg, __safezone_grid.png, __cover_ab_manifest.json
└── meta/     <id>__chapters_youtube.txt, __chapters_bilibili.txt, __timeline_wechat.txt,
              __publish_metadata.md, __tech_manifest.json
```

下游（发布 Agent 或人工）只读取这些 JSON，不重新探测媒体文件。

## 5. Agent 编排要点 / Agent Orchestration Notes

1. **检索阶段**严格使用 `ai_asset_retriever.py --no-people --no-vocals`，不要 glob 媒体目录。
2. **渲染前**必须 `--dry-run` 校验路径与滤镜图（秒级），失败不进入正式渲染。
3. **并行度**：转码器对每个档案串行执行；多集并行时按 CPU 核数分批（Apple Silicon 上 libx264 `slow` 单任务即可占满 6–8 核，建议同时 ≤ 2 个任务）。
4. **幂等性**：同一输入重复运行产出同名文件，覆盖前将旧 `.qc.json` 重命名为 `.qc.prev.json`。
5. **临时文件**：试验产物放 `/tmp/cat50_*`，运行结束 `rm -rf` 清理；正式交付写入用户指定目录。
6. **人工闸门不可跳过**：S6 是用户全局规则要求的验收环节，CI 只能把状态推进到 `awaiting_review`。

## 6. 失败分诊 / Failure Triage

| 失败点 | 首查 | 常见根因 |
| --- | --- | --- |
| S0 validator | 报告第一条 error | 新增素材未补侧车 |
| S1 renderer | ffmpeg stderr 尾部 | 素材路径改名、WebM 未指定 libvpx 解码 |
| S3 `true_peak` | `loudnorm_pass1.normalization_type` | 余量不足：`--tp-margin 1.5` |
| S3 `resolution` | 档案 `active_image_bbox_px` | 自定义档案尺寸写错 |
| S3 `keyframe_interval` WARN | 档案 `-g` | 渲染器母版 GOP 长，平台版已修正（仅 WARN） |
| S4 FAIL | grid PNG 中青框位置 | 标题过长 → 缩短或加 `｜` 断行 |

## 7. 验收清单 / Acceptance

- [ ] 流水线脚本 `set -euo pipefail`，任何阶段非零退出即停止。
- [ ] 产物目录结构符合 §4 契约。
- [ ] 每个平台版 `.qc.json` `verdict = PASS`，封面 `all_pass = true`。
- [ ] 状态停在 `awaiting_review`，由用户在手机端完成 S6 验收后再发布。
