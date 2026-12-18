# AGENTS.md — AI 视频素材库操作总手册（中文文档镜像）

**简体中文（`docs/zh-CN` 镜像）** | [简体中文（仓库根入口）](../../AGENTS.md) | [English](../en/AGENTS.md) | [官方网站](https://sbraveyoung.github.io/ai-video-vault/)

> 本文件与仓库根手册 [`AGENTS.md`](../../AGENTS.md) 保持内容一致，为 `docs/zh-CN/` 与 [`docs/en/`](../en/AGENTS.md) 提供对称文档目录结构。
> **Root**: `$AI_VIDEO_VAULT_ROOT`（默认当前仓库根）· **Scale**: **50 Categories** (`01_`–`50_`, 0 gaps) · **5,428 Assets** · **5,428 `.meta.json`** (1:1, 10,856 files, 7.68 GB)
> **Website**: https://sbraveyoung.github.io/ai-video-vault/ · **Repo**: https://github.com/sbraveyoung/ai-video-vault

---

## 1. 30 秒接手与文档导航

**第一铁律**：**严禁 `glob` 扫盘；严禁 `read_file` 二进制媒体（`.png`/`.jpg`/`.mp4`/`.webm`/`.wav`/`.mp3`/`.glb`）。** 统一通过 MCP 工具或 `26_/ai_asset_retriever.py` 检索，并只读命中素材对应的 `<filename>.meta.json` 侧车。

- 根操作总手册（含完整 50 大类速查表，`< 15 KB`）：[`AGENTS.md`](../../AGENTS.md)
- 英文完整操作手册：[`docs/en/AGENTS.md`](../en/AGENTS.md)
- 项目总览 README：[`README.zh-CN.md`](../../README.zh-CN.md) · [`README.md`](../../README.md)
- Claude Code 极速桥接：[`CLAUDE.md`](../../CLAUDE.md) · [`docs/en/CLAUDE.md`](../en/CLAUDE.md)
- 引擎接入与 24 种合成模式技术规范：[`AI_EDITOR_INTEGRATION_SPEC.md`](../../AI_EDITOR_INTEGRATION_SPEC.md) · [`docs/en/AI_EDITOR_INTEGRATION_SPEC.md`](../en/AI_EDITOR_INTEGRATION_SPEC.md)
- MCP Server 10 工具配置指南：[`mcp_server/README.zh-CN.md`](../../mcp_server/README.zh-CN.md) · [`mcp_server/README.md`](../../mcp_server/README.md)
- 旗舰离线全自动出片演练报告：[`examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md`](../../examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md)

---

## 2. 核心能力与运行时规范

1. **MCP 协议与 6 套技能**：`mcp_server/ai_video_vault_mcp.py` 暴露 **10 Tools**（`vault_doctor`、`search_assets`、`vault_neural_search`、`get_asset_sidecar`、`validate_timeline`、`render_timeline`、`compile_voice_timeline`、`export_nle_project`、`run_prepublish_qc`、`run_director_autopilot`）与 **3 Resources**；可选 macOS 安装器 `scripts/install_global_integration.py` 支持部署 18 条全局技能软链、4 份 MCP 客户端配置与可选本地后台预览 `LaunchAgent`。
2. **双路检索**：`26_/ai_asset_retriever.py`（`<50ms`，238 词簇 + 128 维离线 SVD `ai_semantic_index.npz`）与独立 `$ROOT/.venv/bin/python` 维护的 `.chroma/` ChromaDB + 多语言 MiniLM 神经检索（`scripts/chroma_search.py`，本地热守护 `<100ms`）；均默认过滤含人物与含人声素材。
3. **一键导演与多 NLE 导出**：`26_/ai_director_autopilot.py` 全本地生成 `douyin_9x16` / `xiaohongshu_3x4` / `wechat_16x9` / `bilibili_16x9` 五产物交付套件；`26_/ai_nle_project_exporter.py` 无损导出剪映草稿、FCPXML 1.10 与 `.otio`。
4. **本地预览中心**：运行 `python3 preview_hub/server.py` 启动后，在本机浏览器打开 `http://127.0.0.1:18920`（仅限启动本机服务后访问，支持 HTTP 206 Range、3D `.glb` 交互预览、`.meta.json` 侧车透视、`/api/search` 与 `/api/neural_search`）。

---

## 3. 便携 CLI 工作流与入库校验闭环

```bash
export ROOT="${AI_VIDEO_VAULT_ROOT:-$PWD}"
export PY="${PYTHON_BIN:-python3}"
export ENG="$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"
export C50="$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库"

# 1) 轻仓按需拉取媒体分片 & 环境自检
$PY -B "$ROOT/scripts/fetch_media_shards.py" --list
$PY -B "$ROOT/scripts/vault_doctor.py"

# 2) 混合语义 / 多机位 / 3:4 检索 & 一键导演预演
$PY -B "$ENG/ai_asset_retriever.py" --room-pack room_01 --with-meta
$PY -B "$ENG/ai_director_autopilot.py" --platform douyin_9x16 --room-pack room_01 --title "午夜密会" --out-dir /tmp/ap_out --dry-run

# 3) 14 项全链路回归 + MCP 10 工具冒烟 + 全库资产校验
$PY -B "$ROOT/47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py" --quick
$PY -B "$ROOT/mcp_server/test_mcp_stdio.py"
$PY -B "$ROOT/scripts/verify_assets.py"
```

### 硬性红线（零例外）

1. **零代码画人（`video-character-guard`）**：严禁用 PIL/SVG/Canvas/HTML/Three.js/Manim/Remotion 画真人、五官或卡通/动物角色。
2. **强制广播编码规范**：H.264 High `yuv420p` BT.709 TV `+faststart`（禁 `yuvj420p`）；解码 VP9 透明 WebM 必在 `-i` 前加 `-c:v libvpx-vp9`；黑底滤色用 `format=gbrp` `screen`；音频 48 kHz Stereo `-14 LUFS` / `-1.5 dBTP`。
3. **只读保护**：普通剪辑勿改 `01_`–`50_` 既有资产，临时文件统一落盘至 `/tmp/`。
