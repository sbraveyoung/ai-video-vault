# Vault 72 — AI 视频自动剪辑管线自动化回归测试与 SLA 性能基准指南（`47_` + `26_`）
# Automated Regression Testing & SLA Benchmarking for AI Video Pipelines

> **适用域与合规红线 / Scope & Guardrails**：当 AI 视频素材库扩张至 **50 个编号类目、近 5,000 项跨模态资产与 100 套声明式镜头配方（`26_/recipes/recipe_01..100.edit.json`）** 时，任何一次脚本重构、目录改名或元数据字段变动都可能引发连锁崩溃。本手册详解 `47_` **8 套基准回归清单（`bench_01..08.json`）与总控测试引擎（`run_ai_editor_regression.py`）** 如何与 `26_` 检索/渲染引擎、`16_/tools/ai_meta_validator.py` 协同构筑零回归、可量化的 CI/CD 质量护城河。

---

## 一、八维回归测试架构与硬性 SLA 指标矩阵（`47_` Benchmark Suite）

`47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/` 定义了从毫秒检索到全量 100 配方干跑（Dry-Run）的 8 大基准维度，每项均具备明确通过阈值：

| 基准编号与实盘路径 (`47_`) | 覆盖核心能力域 | 硬性 SLA / 通过判定阈值 | 拦截的典型线上事故 |
| :--- | :--- | :--- | :--- |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/bench_01_retrieval_latency_sla.json` | `26_/ai_asset_retriever.py` 语义检索与硬过滤 | 单次检索 P95 `< 50 ms`；默认 `--no-people` / `--no-vocals` 零泄漏 | 索引退化、扫描磁盘拖慢 Agent 响应、人物素材误召回 |
| `47_.../bench_02_vertical_9x16_douyin_pipeline.json` | 竖屏 `1080x1920` 短剧多轨渲染 | 输出 H.264 High `yuv420p` BT.709 TV `+faststart`；时长误差 `<= 0.05 s` | 竖屏裁切拉伸变形、色彩范围误标 `pc/yuvj420p` |
| `47_.../bench_03_widescreen_16x9_wechat_pipeline.json` | 横屏 `1920x1080` 科普/中视频管线 | 字幕安全区合规、双轨音画对齐误差 `< 20 ms` | 横屏 ASS 字体错位、章节卡帧率漂移 |
| `47_.../bench_04_vp9_alpha_compositing_matrix.json` | `44_` / `46_` / `42_` / `35_` VP9 真透明层合成 | 前置 `-c:v libvpx-vp9` 解码校验；`eof_action=pass` 无静帧冻结 | 忘记指定 VP9 解码器导致全屏黑底盖死底画 |
| `47_.../bench_05_four_bus_audio_r128_matrix.json` | 四轨混音（BGM/Ambience/SFX/Riser）与 R128 响度 | `48 kHz Stereo`；积分响度 `-14.0 ± 1.0 LUFS`；真峰值 `<= -1.0 dBTP` | `amix` 默认归一化压爆音量、0 dBFS 数字削波 |
| `47_.../bench_06_luma_matte_and_gbrp_screen_matrix.json` | `39_` 亮度遮罩与 `03_`/`04_` `gbrp` 滤色合成 | 滤色前必转 `format=gbrp`；黑场亮度抬升 `delta_Y <= 1` | YUV 空间直接 `screen` 导致暗部发灰抬黑 |
| `47_.../bench_07_period_and_modern_drama_continuity.json` | `38_` 年代剧 + `01_/set_*` + `36_` 声画联动校验 | 跨类目路径 100% 磁盘存在（`0 broken refs`） | 场景换名后连续性矩阵出现死链 |
| `47_.../bench_08_full_100_recipe_dryrun_manifest.json` | 全量 `26_/recipes/recipe_01..100.edit.json` 批量预检 | `100/100` 配方 `--dry-run` 退出码均为 `0`、侧车水合完整 | Schema 演进破坏旧版镜头配方 |

---

## 二、两级回归执行模式：`--quick` 秒级日常闸门 vs `--full` 全库发布闸门

在开发新素材类目、升级 `26_/ai_timeline_renderer.py` 或批量扩充 `15_` 宝典后，按改动影响半径执行对应回归档位：

1. **日常极速回归（`--quick`，约 5–15 秒）**：抽样验证代表性 9:16 与 16:9 配方、检查检索 P95 延迟，并对 `26_` 与 `47_` 执行严格侧车审计。适合高频迭代期每次提交前必跑。
2. **全量发版回归（`--full`）**：遍历全部 100 份 `.edit.json` 配方干跑校验，执行全库 `01_`–`50_` 1:1 侧车严格校验、字节数一致性和零断链核查，并输出可归档 JSON 报告供 CI 流水线留痕。

---

## 三、实测 CLI 命令：回归总检、单配方 Dry-Run、Schema 校验与检索 SLA 压测

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python

# 1. 运行 47_ 极速回归测试并打印结构化 JSON 报告
$PY -B "$ROOT/47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py" \
  --quick --json

# 2. 对指定 26_ 配方执行秒级 --dry-run 校验（路径存在性 + 侧车水合 + 滤镜图合法性）
$PY -B "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py" \
  "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes/recipe_01.edit.json" \
  --out /tmp/dryrun_r01.mp4 --dry-run

# 3. 检索 SLA 基准压测（核验 < 50ms 与默认 --no-people / --no-vocals）
$PY -B "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_asset_retriever.py" \
  --category 38 --aspect 9:16 --query "民国 雨夜" --top-k 5 --with-meta

# 4. 目标类目严格侧车与字节数一致性审计（必须 errors=0, warnings=0）
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" \
  --category 15,26,47 --strict
```

---

## 四、将 `26_` `timeline_edit_schema.json` 与回归门禁嵌入 AI Agent 自愈循环

当自主剪辑 Agent 动态拼装一份新的 `.edit.json` 时间线时，**严禁直接启动耗时数十秒的正式 FFmpeg 渲染**，必须执行三步防呆自愈闭环：
1. **Schema 结构预审**：对照 `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/schemas/timeline_edit_schema.json` 检查必填字段（`output.width/height/fps`、`video_tracks`、`audio_tracks`、`transitions`）。
2. **`--dry-run` 零渲染秒检**：运行 `ai_timeline_renderer.py <plan.edit.json> --out /tmp/check.mp4 --dry-run`。若返回非零码（如缺失 `visual_cut_peak_sec`、错误文件路径或非法合成模式），解析错误行自动替换资产后复测，直至退出码 `0`。
3. **成片物理验签**：正式渲染完成后立即接管至 `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_prepublish_qc_gate.py --deep`，确保每条自动交付成片 100% 满足广电与平台物理指标，彻底杜绝“假成功、废成片”。
