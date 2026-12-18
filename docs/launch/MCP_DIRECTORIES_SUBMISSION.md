# MCP Directories & Registry Submission Pack

Ready-to-paste pull request entries, JSON/YAML manifests, tags, descriptions, and direct submission links for the six primary MCP directories. Every entry uses portable paths (no machine-specific directories) and verified metrics.

- Official Website (with browser-local AI semantic search):
  https://sbraveyoung.github.io/ai-video-vault/
- GitHub Repository:
  https://github.com/sbraveyoung/ai-video-vault
- MCP Server Source:
  https://github.com/sbraveyoung/ai-video-vault/blob/main/mcp_server/ai_video_vault_mcp.py
- MCP Server Setup Guide:
  https://github.com/sbraveyoung/ai-video-vault/blob/main/mcp_server/README.md

---

## Shared Canonical Metadata (Use Across All Directories)

- **Server Name**: `ai-video-vault` (internal `SERVER_NAME`: `ai-video-vault-mcp`)
- **One-Line Summary (<= 120 chars)**:
  `Local-first MCP server for 5,428 video production assets, offline semantic search, FFmpeg rendering, QC & NLE export.`
- **Short Description (2–3 sentences)**:
  `Zero-dependency Python stdlib MCP server exposing a 50-category, 5,428-asset local video production library (with 1:1 .meta.json sidecars), dual offline semantic search (<50ms SVD + <50ms warm ChromaDB), deterministic BT.709 / -14 LUFS FFmpeg rendering, 24-profile pre-publish QC, and lossless Jianying/CapCut, FCPXML 1.10, and OpenTimelineIO (.otio) export. 100% local-first, zero telemetry, path-confined to AI_VIDEO_VAULT_ROOT, with default no-people/no-vocals safety filtering.`
- **Runtime Requirements**: Python `3.10+`, `ffmpeg` & `ffprobe` (optional `.venv` for ChromaDB neural search)
- **Transport**: `stdio` (MCP `2024-11-05`, auto-detects NDJSON and `Content-Length` framing)
- **Tools Exposed (10)**: `vault_doctor`, `search_assets`, `vault_neural_search`, `get_asset_sidecar`, `validate_timeline`, `render_timeline`, `compile_voice_timeline`, `export_nle_project`, `run_prepublish_qc`, `run_director_autopilot`
- **Resources Exposed (3)**: `vault://manual/agents`, `vault://manual/spec`, `vault://index/router`
- **License**: `MIT` (code, MCP server, workflows, shaders, studios, docs, sidecars) + `CC0-1.0` (procedural media) + tagged `AI-Generated-NanoBanana3` plates
- **Recommended Tags**: `video-editing`, `ffmpeg`, `media-assets`, `local-first`, `semantic-search`, `fcpxml`, `opentimelineio`, `capcut`, `comfyui`, `python`, `zero-dependency`

### Portable Standard MCP Client JSON Snippet
```json
{
  "mcpServers": {
    "ai-video-vault": {
      "command": "python3",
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

---

## 1. `modelcontextprotocol/servers` (Official Community Servers Listing)

- Submission Repository:
  https://github.com/modelcontextprotocol/servers
- Target File: `README.md` -> **Community Servers** section (alphabetical order under `A`)

### Exact Markdown Entry to Insert
```markdown
- **[AI Video Vault](https://github.com/sbraveyoung/ai-video-vault)** - Local-first, zero-dependency Python stdlib MCP server for a 50-category, 5,428-asset video production vault with 1:1 `.meta.json` sidecars, dual offline semantic search (`<50ms` SVD & ChromaDB), deterministic FFmpeg BT.709/`-14 LUFS` rendering, 24-profile QC, and lossless FCPXML/OTIO/Jianying export.
```

### Pull Request Title & Body
```text
Title: Add AI Video Vault to Community Servers

Body:
Adds **AI Video Vault** (`ai-video-vault-mcp`) to the Community Servers section in alphabetical order.

- **Repository**: https://github.com/sbraveyoung/ai-video-vault
- **MCP Server**: `mcp_server/ai_video_vault_mcp.py` (pure Python 3 stdlib, MCP `2024-11-05` stdio, zero external telemetry)
- **Capabilities**: 10 tools (`vault_doctor`, `search_assets`, `vault_neural_search`, `get_asset_sidecar`, `validate_timeline`, `render_timeline`, `compile_voice_timeline`, `export_nle_project`, `run_prepublish_qc`, `run_director_autopilot`) + 3 resources (`vault://manual/agents`, `vault://manual/spec`, `vault://index/router`)
- **Security**: Path-confined reads inside `AI_VIDEO_VAULT_ROOT`, SHA-256 + Tar Slip verified media shards, default `no_people=true` / `no_vocals=true` retrieval filter.
- **Automated Test**: `python3 mcp_server/test_mcp_stdio.py`
```

---

## 2. `punkpeye/awesome-mcp-servers`

- Submission Repository:
  https://github.com/punkpeye/awesome-mcp-servers
- Target File: `README.md` -> **Art & Culture** or **Multimedia / Video / Audio** category (match existing emoji legend in repo: `🐍` Python, `🏠` Local Service, `🍎` macOS / `🐧` Linux / `🪟` Windows)

### Exact Markdown Entry to Insert
```markdown
- [sbraveyoung/ai-video-vault](https://github.com/sbraveyoung/ai-video-vault) 🐍 🏠 - Zero-dependency Python stdlib MCP server exposing 50 categories (5,428 local video/audio/LUT/3D assets with 1:1 `.meta.json` sidecars), dual offline semantic search (`<50ms`), deterministic FFmpeg rendering & 24-profile QC, and FCPXML 1.10 / OpenTimelineIO / Jianying NLE export.
```

### Pull Request Title & Body
```text
Title: Add sbraveyoung/ai-video-vault

Body:
Adds `sbraveyoung/ai-video-vault` under the appropriate multimedia/creative category.

- Pure Python 3 stdlib MCP stdio server (`mcp_server/ai_video_vault_mcp.py`)
- 10 tools + 3 resources + 6 modular agent skills
- Lightweight `~25 MB` Git clone + `~100-140 MB` `--preset starter` pack + 40 SHA-256 verified Release shards (`7.29 GB` compressed)
- 100% local-first, zero telemetry, MIT + CC0-1.0 licensing
```

---

## 3. `mcp.so`

- Submission Portal:
  https://mcp.so/submit
- Directory Home:
  https://mcp.so/

### Ready-to-Paste Form Fields

- **Name**: `AI Video Vault`
- **GitHub URL**: `https://github.com/sbraveyoung/ai-video-vault`
- **Homepage / Demo URL**: `https://sbraveyoung.github.io/ai-video-vault/`
- **Category**: `Media & Video` / `Developer Tools`
- **Short Description**:
  `Local-first zero-dependency Python MCP server for 5,428 video production assets (50 categories, 1:1 .meta.json sidecars), <50ms offline semantic search, deterministic FFmpeg rendering, 24-profile QC, and FCPXML/OTIO/CapCut NLE export.`
- **Tags**: `video`, `ffmpeg`, `mcp`, `local-first`, `semantic-search`, `fcpxml`, `opentimelineio`, `python`, `assets`
- **Installation / Config Snippet**: Use the **Portable Standard MCP Client JSON Snippet** above, plus:
  ```bash
  git clone https://github.com/sbraveyoung/ai-video-vault.git
  cd ai-video-vault
  python3 scripts/fetch_media_shards.py --preset starter --pull
  ```

---

## 4. `smithery.ai`

- Submission Portal:
  https://smithery.ai/new
- Directory Home:
  https://smithery.ai/

### Listing Metadata
- **Repository**: `https://github.com/sbraveyoung/ai-video-vault`
- **Display Name**: `AI Video Vault MCP`
- **Description**: `10-tool zero-dependency local Python MCP server for 5,428 video production assets (50 categories), dual offline semantic search, FFmpeg BT.709/-14 LUFS rendering, pre-publish QC, and FCPXML/OTIO/Jianying export.`
- **Deployment Mode**: Local (`stdio`)

### Optional `smithery.yaml` Reference (if adding Smithery local manifest later)
```yaml
startCommand:
  type: stdio
  configSchema:
    type: object
    required:
      - vaultRoot
    properties:
      vaultRoot:
        type: string
        description: Absolute path to your local clone of sbraveyoung/ai-video-vault
      pythonBin:
        type: string
        default: python3
        description: Python 3.10+ interpreter path
  commandFunction: |-
    (config) => ({
      command: config.pythonBin || 'python3',
      args: ['-B', `${config.vaultRoot}/mcp_server/ai_video_vault_mcp.py`],
      env: { AI_VIDEO_VAULT_ROOT: config.vaultRoot }
    })
```

---

## 5. `glama.ai`

- Submission Portal:
  https://glama.ai/mcp/servers/add
- Directory Home:
  https://glama.ai/mcp/servers

### Ready-to-Paste Form Fields & Metadata
- **GitHub Repository URL**: `https://github.com/sbraveyoung/ai-video-vault`
- **Server Entry Point**: `mcp_server/ai_video_vault_mcp.py`
- **Language / Runtime**: `Python 3.10+ (stdlib only)`
- **License**: `MIT` (code & MCP server) / `CC0-1.0` (procedural media)
- **Summary**:
  `Zero-dependency local MCP server providing AI agents with 5,428 structured video production assets across 50 categories, <50ms hybrid SVD + warm ChromaDB search, deterministic FFmpeg rendering, 24-profile QC, and lossless FCPXML/OTIO/Jianying project export.`
- **Security & Privacy Highlights** (for Glama inspection checklist):
  - Zero telemetry, zero outbound API keys required
  - Strict path confinement (`_resolve_confined()`) inside `AI_VIDEO_VAULT_ROOT`
  - SHA-256 + `tree_sha256` shard verification with Tar Slip extraction protection
  - Default `no_people=true, no_vocals=true` content safety filter
  - Automated stdio test suite (`python3 mcp_server/test_mcp_stdio.py`)

---

## 6. Cursor Directory

- Submission Portal:
  https://cursor.directory/mcp/new
- Directory Home:
  https://cursor.directory/mcp

### Ready-to-Paste Directory Card Copy
- **Name**: `AI Video Vault`
- **Slug**: `ai-video-vault`
- **Website**: `https://sbraveyoung.github.io/ai-video-vault/`
- **GitHub**: `https://github.com/sbraveyoung/ai-video-vault`
- **Description**:
  `Give Cursor Agents a complete 50-category, 5,428-asset local video production vault with 1:1 .meta.json sidecars, <50ms offline semantic search, deterministic FFmpeg rendering (BT.709 / -14 LUFS), 24-profile QC, and lossless FCPXML 1.10 / OpenTimelineIO / Jianying export. Pure Python stdlib, ~25 MB Git clone, 30-second starter pack.`
- **Cursor `.cursor/mcp.json` Configuration**:
```json
{
  "mcpServers": {
    "ai-video-vault": {
      "command": "python3",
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

### Quick Verification Checklist Before Clicking Submit
- [ ] Confirm `v1.2.0` release tag and `--preset starter` shard are live on GitHub Releases.
- [ ] Confirm `https://sbraveyoung.github.io/ai-video-vault/` loads cleanly and browser-local `Transformers.js` search works.
- [ ] Confirm `python3 mcp_server/test_mcp_stdio.py` passes on `main`.
- [ ] Track all 6 submissions in a single GitHub tracking checklist until every listing is live.
