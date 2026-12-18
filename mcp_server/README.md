# AI Video Vault MCP Server (`ai-video-vault-mcp`)

Zero-dependency pure Python 3 stdlib **Model Context Protocol (JSON-RPC 2.0)** stdio server exposing the 50-category AI Video Vault (`01_`–`50_`, 5,370+ primary assets, 1:1 `.meta.json` sidecars) to **Claude Code**, **Cursor**, **Antigravity**, and **Codex**.

- **Protocol**: MCP `2024-11-05` over stdio; auto-detects both newline-delimited JSON lines and `Content-Length:` framed JSON-RPC headers.
- **Safety**: Strictly writes logs to `stderr`; confines `get_asset_sidecar` and `resources/read` inside `AI_VIDEO_VAULT_ROOT`; defaults `search_assets` and `vault_neural_search` to excluding people and vocals (`no_people=true, no_vocals=true` / `include_people=false, include_vocals=false`).
- **Dual-Venv Boundary**: Core MCP server & render/QC scripts run on ComfyUI's Python venv (`/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python`), while `vault_neural_search` uses the isolated vault-local `.venv` (ChromaDB + multilingual MiniLM) — accelerated `<100ms` via the warm `18920` `preview_hub/server.py` `/api/neural_search` stdio worker with automatic `.venv` fallback.
- **Dynamic Root**: Resolves `AI_VIDEO_VAULT_ROOT` env var first, falling back to `Path(__file__).resolve().parent.parent`.

---

## Exposed Tools & Resources

### 10 MCP Tools

| Tool | Purpose | Backing Script |
| :--- | :--- | :--- |
| `vault_doctor` | Runtime, FFmpeg, filter, ChromaDB `.venv` & 50-category health audit | `scripts/vault_doctor.py` or built-in |
| `search_assets` | `<50ms` multi-dimensional hybrid retrieval + optional sidecar hydration | `26_/ai_asset_retriever.py` |
| `vault_neural_search` | Cross-lingual ChromaDB + MiniLM neural search (`<100ms` warm via `18920` `/api/neural_search`, `.venv` fallback, default no-people/no-vocals + `category`/`aspect`/`asset_type`) | `preview_hub/server.py` / `scripts/chroma_search.py` |
| `get_asset_sidecar` | Confined fetch of sibling `<asset>.meta.json` by `asset_id` or path | Root catalog + `.meta.json` |
| `validate_timeline` | Asset existence + people/vocals safety audit + `dry_run=True` graph check | `26_/ai_timeline_renderer.py` |
| `render_timeline` | Broadcast BT.709 TV `yuv420p` H.264 + 48kHz AAC render + receipt | `26_/ai_timeline_renderer.py` |
| `compile_voice_timeline` | Audio-first voiceover + script -> `.edit.json` + `.ass` compiler | `26_/voice_to_timeline_compiler.py` |
| `export_nle_project` | Export `.edit.json` to Jianying, FCPXML 1.10, and/or `.otio` | `26_/ai_nle_project_exporter.py` |
| `run_prepublish_qc` | Strict pre-publish audit against `50_/pub_profile_*.json` | `50_/ai_prepublish_qc_gate.py` |
| `run_director_autopilot` | Turnkey 5-artifact offline bundle (timeline, R128 MP4, QC, NLE, cover) | `26_/ai_director_autopilot.py` |

### 3 MCP Resources

- `vault://manual/agents` — `AGENTS.md` (`text/markdown`), 50-category operating manual and CLI workflows
- `vault://manual/spec` — `AI_EDITOR_INTEGRATION_SPEC.md` (`text/markdown`), integration spec and 24 compositing modes
- `vault://index/router` — `ai_tag_router.json` (`application/json`), category aliases, folder counts, and tag router

---

## Client Configuration Snippets

Replace `<VAULT_ROOT>` with your repository path (e.g. `/Users/sbraveyoung/Downloads/AI/video`) and `<PYTHON_BIN>` with your Python 3.10+ interpreter (e.g. `/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python`). A ready JSON template is also in `mcp_server/mcp_config_example.json`.

### 1. Claude Code

Add via CLI or paste into `.mcp.json` / `~/.claude.json`:

```bash
claude mcp add ai-video-vault \
  -e AI_VIDEO_VAULT_ROOT=/Users/sbraveyoung/Downloads/AI/video \
  -- /Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python \
  -B /Users/sbraveyoung/Downloads/AI/video/mcp_server/ai_video_vault_mcp.py
```

```json
{
  "mcpServers": {
    "ai-video-vault": {
      "command": "/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python",
      "args": [
        "-B",
        "/Users/sbraveyoung/Downloads/AI/video/mcp_server/ai_video_vault_mcp.py"
      ],
      "env": {
        "AI_VIDEO_VAULT_ROOT": "/Users/sbraveyoung/Downloads/AI/video"
      }
    }
  }
}
```

### 2. Cursor

Add to `.cursor/mcp.json` (workspace) or `~/.cursor/mcp.json` (global):

```json
{
  "mcpServers": {
    "ai-video-vault": {
      "command": "/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python",
      "args": [
        "-B",
        "/Users/sbraveyoung/Downloads/AI/video/mcp_server/ai_video_vault_mcp.py"
      ],
      "env": {
        "AI_VIDEO_VAULT_ROOT": "/Users/sbraveyoung/Downloads/AI/video"
      }
    }
  }
}
```

### 3. Antigravity

Add to `~/.gemini/antigravity/mcp_config.json` (or workspace `.antigravity/mcp.json`):

```json
{
  "mcpServers": {
    "ai-video-vault": {
      "command": "/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python",
      "args": [
        "-B",
        "/Users/sbraveyoung/Downloads/AI/video/mcp_server/ai_video_vault_mcp.py"
      ],
      "env": {
        "AI_VIDEO_VAULT_ROOT": "/Users/sbraveyoung/Downloads/AI/video"
      }
    }
  }
}
```

### 4. OpenAI Codex CLI

Add to `~/.codex/config.toml`:

```toml
[mcp_servers.ai-video-vault]
command = "/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python"
args = [
  "-B",
  "/Users/sbraveyoung/Downloads/AI/video/mcp_server/ai_video_vault_mcp.py"
]

[mcp_servers.ai-video-vault.env]
AI_VIDEO_VAULT_ROOT = "/Users/sbraveyoung/Downloads/AI/video"
```

---

## Verification

Run the included end-to-end stdio smoke test (verifies both JSONL and `Content-Length:` framing, all **10 tools** including live `vault_neural_search` & `run_director_autopilot` dry-run, all 3 resources, path confinement, and `recipe_01.edit.json` dry-run validation), and the 14-check regression suite:

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
$PY -B mcp_server/test_mcp_stdio.py
$PY -B 47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py --quick
```

Local media, AI search (`/api/search`, `/api/neural_search`), and sidecar preview hub (when running `preview_hub/server.py`):
http://127.0.0.1:18920/
