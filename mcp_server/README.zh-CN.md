# AI Video Vault MCP Server（`ai-video-vault-mcp`）配置与使用指南

[English](./README.md) | **简体中文** | [官方网站](https://sbraveyoung.github.io/ai-video-vault/)

基于纯 Python 3 标准库实现、零第三方依赖的 **Model Context Protocol (JSON-RPC 2.0)** stdio 服务端，将 50 大类 AI 视频素材库（`01_`–`50_`，5,428 项主资产与 1:1 `.meta.json` 侧车）完整暴露给 **Claude Code**、**Cursor**、**Antigravity** 与 **OpenAI Codex CLI**。

- **官方网站**：https://sbraveyoung.github.io/ai-video-vault/
- **开源仓库**：https://github.com/sbraveyoung/ai-video-vault
- **协议兼容**：MCP `2024-11-05` over stdio，自动兼容换行分隔 JSONL 与 `Content-Length:` 帧头两种通信模式。
- **安全边界**：所有诊断日志严格写入 `stderr`；`get_asset_sidecar` 与 `resources/read` 路径严格限制在 `AI_VIDEO_VAULT_ROOT` 内；`search_assets` 与 `vault_neural_search` 默认排除含人物与含人声素材（`no_people=true, no_vocals=true` / `include_people=false, include_vocals=false`）。
- **双 Venv 隔离架构**：核心 MCP Server 与渲染/质检脚本运行在主 Python 3.10+ 环境（`/path/to/python3`）；`vault_neural_search` 使用独立仓内 `.venv`（ChromaDB + 多语言 MiniLM），在本地 `preview_hub/server.py` 运行时自动命中 `/api/neural_search` 热守护（`<100ms`），未启动时自动回退至 `.venv`。
- **动态根目录**：优先读取 `AI_VIDEO_VAULT_ROOT` 环境变量，未设置时自动回退至 `Path(__file__).resolve().parent.parent`。

---

## 暴露的工具与资源

### 10 个 MCP 工具（Tools）

| 工具名 | 核心能力 | 底层实现脚本 |
| :--- | :--- | :--- |
| `vault_doctor` | 检查运行时、FFmpeg、滤镜、ChromaDB `.venv` 与 50 大类健康度 | `scripts/vault_doctor.py` 或内置模块 |
| `search_assets` | `<50ms` 多维混合语义检索（支持多机位、3:4、色温/亮度过滤与侧车水合） | `26_/ai_asset_retriever.py` |
| `vault_neural_search` | 跨语言 ChromaDB + MiniLM 神经检索（优先命中本地 `/api/neural_search` `<100ms`，支持 `category`/`aspect`/`asset_type` 且默认无人物无人声） | `preview_hub/server.py` / `scripts/chroma_search.py` |
| `get_asset_sidecar` | 按 `asset_id` 或相对路径安全读取同目录 `<asset>.meta.json` 侧车 | 根索引 + `.meta.json` |
| `validate_timeline` | 校验素材存在性、人物/人声安全红线并执行 `dry_run=True` 滤镜图预检 | `26_/ai_timeline_renderer.py` |
| `render_timeline` | 按广播级 BT.709 TV `yuv420p` H.264 + 48kHz AAC 渲染并生成溯源凭证 | `26_/ai_timeline_renderer.py` |
| `compile_voice_timeline` | 音频优先口播 + 台词脚本编译为 `.edit.json` 与 `.ass` 字幕 | `26_/voice_to_timeline_compiler.py` |
| `export_nle_project` | 将 `.edit.json` 无损导出为剪映草稿、FCPXML 1.10 与/或 `.otio` 工程 | `26_/ai_nle_project_exporter.py` |
| `run_prepublish_qc` | 对照 `50_/pub_profile_*.json` 执行多平台发片前严格质检与视觉巡检 | `50_/ai_prepublish_qc_gate.py` |
| `run_director_autopilot` | 一键全本地生成 5 产物出片套件（时间轴、R128 成片、QC、NLE、封面） | `26_/ai_director_autopilot.py` |

### 3 个 MCP 资源（Resources）

- `vault://manual/agents` — `AGENTS.md`（`text/markdown`），50 大类操作总手册与 CLI 工作流
- `vault://manual/spec` — `AI_EDITOR_INTEGRATION_SPEC.md`（`text/markdown`），架构接入规范与 24 种合成模式
- `vault://index/router` — `ai_tag_router.json`（`application/json`），类目别名、资产计数与标签路由

---

## 客户端配置示例

请将下方配置中的 `/path/to/ai-video-vault` 替换为你的本地仓库路径，将 `/path/to/python3` 替换为已安装 Pillow、NumPy、SciPy 的 Python 3.10+ 解释器路径。也可直接参考 [`mcp_config_example.json`](./mcp_config_example.json)。

### 1. Claude Code

通过 CLI 注册，或写入项目 `.mcp.json` / 全局 `~/.claude.json`：

```bash
claude mcp add ai-video-vault \
  -e AI_VIDEO_VAULT_ROOT=/path/to/ai-video-vault \
  -- /path/to/python3 \
  -B /path/to/ai-video-vault/mcp_server/ai_video_vault_mcp.py
```

```json
{
  "mcpServers": {
    "ai-video-vault": {
      "command": "/path/to/python3",
      "args": [
        "-B",
        "/path/to/ai-video-vault/mcp_server/ai_video_vault_mcp.py"
      ],
      "env": {
        "AI_VIDEO_VAULT_ROOT": "/path/to/ai-video-vault"
      }
    }
  }
}
```

### 2. Cursor

写入工作区 `.cursor/mcp.json` 或全局 `~/.cursor/mcp.json`：

```json
{
  "mcpServers": {
    "ai-video-vault": {
      "command": "/path/to/python3",
      "args": [
        "-B",
        "/path/to/ai-video-vault/mcp_server/ai_video_vault_mcp.py"
      ],
      "env": {
        "AI_VIDEO_VAULT_ROOT": "/path/to/ai-video-vault"
      }
    }
  }
}
```

### 3. Antigravity

写入 `~/.gemini/antigravity/mcp_config.json`（或工作区 `.antigravity/mcp.json`）：

```json
{
  "mcpServers": {
    "ai-video-vault": {
      "command": "/path/to/python3",
      "args": [
        "-B",
        "/path/to/ai-video-vault/mcp_server/ai_video_vault_mcp.py"
      ],
      "env": {
        "AI_VIDEO_VAULT_ROOT": "/path/to/ai-video-vault"
      }
    }
  }
}
```

### 4. OpenAI Codex CLI

写入 `~/.codex/config.toml`：

```toml
[mcp_servers.ai-video-vault]
command = "/path/to/python3"
args = [
  "-B",
  "/path/to/ai-video-vault/mcp_server/ai_video_vault_mcp.py"
]

[mcp_servers.ai-video-vault.env]
AI_VIDEO_VAULT_ROOT = "/path/to/ai-video-vault"
```

---

## 端到端自检与本地预览服务

运行内置的 stdio 冒烟测试（验证 JSONL 与 `Content-Length:` 双帧模式、全部 **10 个工具** 含实时 `vault_neural_search` 与 `run_director_autopilot` dry-run、3 个资源、路径沙盒与 `recipe_01.edit.json` 预检）及 14 项全链路回归套件：

```bash
export PY="${PYTHON_BIN:-python3}"
$PY -B mcp_server/test_mcp_stdio.py
$PY -B 47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py --quick
```

如需启用本地交互媒体预览、3D `.glb` 查看、`.meta.json` 侧车透视与 `/api/neural_search` 热守护，请在本地运行 `python3 preview_hub/server.py`（或使用可选 macOS `LaunchAgent` 安装脚本 `scripts/install_global_integration.py`），启动后在浏览器打开 `http://127.0.0.1:18920`（仅限启动本机服务后本地访问）。
