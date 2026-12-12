# Vault 96 — `47_` 自动化回归测试套件与 AI 剪辑引擎 SLA 性能调优手册
# Category 47 Automated Regression Testing & AI Editor Benchmark Tuning

> **适用域与合规红线 / Scope & Guardrails**：当一座素材库膨胀至 **50 个类目、5,000+ 跨模态资产、100+ 声明式配方与 140+ 剧本资产** 时，任何一次随手改名、漏建 `.meta.json`、错编像素格式或升版 FFmpeg 滤镜，都可能让自主剪辑 Agent 在半夜批产中静默翻车。本手册全面解析 `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件`（**8 份机器可读 SLA 基准矩阵 `bench_01..08_*.json` + 1 份一体化回归总控脚本 `run_ai_editor_regression.py`**），为日常开发、入库验收与性能压测提供“一条命令定生死”的工程守门员机制。

---

## 一、`47_` 八大端到端基准矩阵（`bench_01..08`）与 SLA 红线

| 基准模块 (`47_`) | 覆盖测试域 | 硬性 SLA / 验收红线 | 失败时的首要排查定位 |
| :--- | :--- | :--- | :--- |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/bench_01_retrieval_latency_sla.json` | `26_/ai_asset_retriever.py` 语义与过滤检索 | 单次查询 `< 200 ms`（目标 `< 50 ms`）；索引加载 `< 1500 ms`；默认开启 `no_people`/`no_vocals` | 检查 `ai_catalog_index.jsonl` 是否最新、是否误扫全盘磁盘 |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/bench_02_vertical_9x16_douyin_pipeline.json` | 抖音 `9:16` 竖屏端到端渲染管线 | `1080×1920` `30fps` BT.709 TV + `-14 LUFS` + 黄金 3 秒叠层 0 错位 | 校验竖屏 LUT、`35_` 钩子与 `12_` ASS 坐标安全区 |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/bench_03_widescreen_16x9_wechat_pipeline.json` | 视频号 / B 站 `16:9` 中视频管线 | `1920×1080` `30fps` + 数据图表/章节卡对齐 + 双遍响度 | 检查 `22_` 图表缩放比例与 `30_` 章节文字安全框 |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/bench_04_vp9_alpha_compositing_matrix.json` | `44_` / `42_` / `46_` 真透明 VP9 合成 | 解码显式 `-c:v libvpx-vp9` 探出 `yuva420p`，严禁黑底替代 | 排查输入端是否遗漏 `-c:v libvpx-vp9` 强制解码声明 |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/bench_05_four_bus_audio_r128_matrix.json` | `40_` 四轨配乐 + `36_` `afir` 卷积 + R128 | 四轨合轨零削波（`alimiter`），True Peak `<= -1.5 dBTP`，`48kHz Stereo` | 检查 `amix` 是否误开 `normalize=1` 导致电平骤降 |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/bench_06_luma_matte_and_gbrp_screen_matrix.json` | `03_` / `39_` 亮度遮罩与黑底 `screen` 混合 | 必须在 `format=gbrp` RGB 平面执行 `blend=all_mode=screen`，禁 YUV 抬黑 | 核查滤镜链 `format=gbrp` 是否在 `blend` 之前插入 |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/bench_07_period_and_modern_drama_continuity.json` | `38_` 年代景与 `01_` 现代景声画连戏 | `27_` 线索特写与实景同 LUT、同空间 IR、0 死链 | 核查 `vault_json_08` 与 `vault_json_10` 映射表路径 |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/bench_08_full_100_recipe_dryrun_manifest.json` | `26_/recipes/recipe_*.edit.json` 全量预检 | **100% 配方 `--dry-run` 退出码 `0` + 0 broken refs** | 按报错路径定位缺失侧车或拼写错误的相对路径 |

---

## 二、AI 剪辑引擎四大高频性能瓶颈与调优配方

1. **检索启动开销调优（`< 50 ms` 秘诀）**：批量规划一季 10 集短剧时，严禁在循环内每镜 `subprocess` 重启一次 `ai_asset_retriever.py`（反复解析数千行 JSONL）；应在同一 Python 进程中实例化一次 `AssetRetriever(repo_root=ROOT)` 驻留内存，连续百次检索总耗时可压低至 `< 30 ms`。
2. **`--dry-run` 先行防空耗**：正式 H.264 渲染一条 60 秒多轨成片需 `25–55 s`；在提交正式渲染前强制用 `ai_timeline_renderer.py <recipe> --out /tmp/dry.mp4 --dry-run` 仅耗时 `~80 ms` 即可校验全部文件路径、侧车水合、滤镜图语法与音频峰值对齐。
3. **FFmpeg 滤镜色域最小化往返**：多次 `yuv420p <-> gbrp <-> rgba` 来回像素转换不仅吃满 CPU，还会带来 8-bit 舍入 banding；应把连续的 `screen_blend` / `lut3d` 尽量合并在一次 `gbrp` 段内，把连续的 `alpha_over` 合并在一次 `rgba` 段内，最后统一一次转回 `yuv420p` BT.709 TV 输出。
4. **严格侧车预检前置 CI**：每次扩库后先跑 `ai_meta_validator.py --category <changed> --strict` 确认 `errors=0, warnings=0` 与精确 `file_size_bytes`，再重建全库索引，防止脏数据污染 `ai_catalog_index.jsonl`。

---

## 三、实测 CLI：快速回归、全量 JSON 报告与单类目严格审计

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python

# 1. 快速回归门禁（~5秒：抽检 20+ 配方 dry-run + 检索 SLA + FFmpeg 五大能力探针 + 26,47 严格校验）
$PY -B "$ROOT/47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py" --quick

# 2. 全量回归并导出机器可读 JSON 审计报告（发布版本/大扩库前必跑）
$PY -B "$ROOT/47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py" --full --json \
  > /tmp/cat47_full_regression_report.json

# 3. 联动 16_ 元数据审计器与 50_ 发布前深度质检，完成全链路零回归签收
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" \
  --category 15,43,47 --strict
```
