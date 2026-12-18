# Security Policy

## 1. Local-First Security Architecture

**AI Video Vault** is engineered as a **100% local-first, zero-telemetry** asset library, offline rendering toolchain, and Model Context Protocol (MCP) server:

- **Zero Telemetry & Zero External Tracking**:
  - None of the CLI engines (`26_/`, `50_/`, `scripts/`), MCP server (`mcp_server/ai_video_vault_mcp.py`), local preview hub (`preview_hub/server.py`), or 160 offline HTML5/WebGL studios (`17_/`) send analytics, usage beacons, or asset metadata to external servers.
  - Network access occurs **only** when explicitly invoked by the user (e.g., running `scripts/fetch_media_shards.py --pull` to download SHA-256 verified Release shards, or downloading open-source model weights for optional browser-local `Transformers.js` / local `.venv` ChromaDB neural indexing).
- **MCP Server Path Confinement (`mcp_server/ai_video_vault_mcp.py`)**:
  - Read operations for repository assets and manuals (`get_asset_sidecar` and `resources/read`) strictly resolve and validate paths through `_resolve_confined()` / `_is_within(cand, REPO_ROOT)` so symlinks and `..` traversal cannot escape `AI_VIDEO_VAULT_ROOT`.
  - Pure JSON-RPC 2.0 frames are emitted on `stdout`; all diagnostic logs are isolated to `stderr`.
  - Asset search tools (`search_assets`, `vault_neural_search`) default to excluding people and vocals (`no_people=true, no_vocals=true` / `include_people=false, include_vocals=false`).
- **Media Shard Supply-Chain Integrity (`scripts/fetch_media_shards.py`)**:
  - Every binary media shard is verified against `media_shards_manifest.json` using per-file SHA-256 checksums and shard-level `tree_sha256` hashes.
  - Archive extraction (`safe_extract_tar_gz`) explicitly blocks symlinks, hardlinks, device nodes, absolute paths, and `..` path traversal (Tar Slip protection).
- **Local-Only Preview Hub (`preview_hub/server.py`)**:
  - Binds exclusively to loopback (`127.0.0.1:18920`) by default and is never intended for public internet exposure.
- **Explicit Execution Guard for Local GPU Generation (`16_/tools/comfyui_mps_h3_acestep_vault_producer.py`)**:
  - Defaults to read-only `--dry-run --validate-against-8188`; live generation requires an explicit `--execute-approved` flag.

---

## 2. Supported Versions

Security fixes are applied to the active `main` branch and the latest release tag:

| Version / Branch | Supported |
| :--- | :--- |
| `main` (HEAD) | Yes |
| `v1.2.x` (latest starter-pack release) | Yes |
| `v1.1.x` (40-shard media baseline) | Security backports for critical issues only |
| `< v1.1.0` | No |

---

## 3. Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub Issues or Pull Requests.**

Use **GitHub Private Vulnerability Reporting (Security Advisories)** so we can investigate, patch, and coordinate disclosure safely:

- GitHub Security Advisories (Private Report):
  https://github.com/sbraveyoung/ai-video-vault/security/advisories/new
- Repository Security Overview:
  https://github.com/sbraveyoung/ai-video-vault/security

### What to Include in Your Report

To help us reproduce and triage rapidly, please provide:

1. **Affected Component**: e.g., `mcp_server/ai_video_vault_mcp.py`, `scripts/fetch_media_shards.py`, `preview_hub/server.py`, `26_/ai_timeline_renderer.py`, or a specific HTML5/shell asset.
2. **Vulnerability Class**: e.g., path traversal, command/argument injection into `ffmpeg`/`ffprobe` invocations, unsafe archive extraction, XSS in `preview_hub` or `site/`, or supply-chain/checksum bypass.
3. **Minimal Reproduction Steps**: Exact CLI command, JSON-RPC payload, or crafted `.edit.json`/`.meta.json` input.
4. **Environment Details**: OS, Python version, FFmpeg version, and commit SHA (`git rev-parse HEAD`).
5. **Impact Assessment**: What boundary is crossed (e.g., read/write outside `AI_VIDEO_VAULT_ROOT`, arbitrary code execution).

---

## 4. Disclosure & Response Timeline

- **Acknowledgment**: Within **48 hours** of submission via GitHub Security Advisories.
- **Triage & Severity Assessment**: Within **5 business days**, with an initial remediation plan.
- **Patch & Verification**: Target fix within **14 days** for High/Critical issues and **30 days** for Medium/Low issues, accompanied by regression tests in `mcp_server/test_mcp_stdio.py` or `47_/run_ai_editor_regression.py`.
- **Coordinated Public Disclosure**: Published via a GitHub Security Advisory after the fix lands on `main` (with credit to the reporter unless anonymity is requested).

---

## 5. Out-of-Scope Notes

- **Intentional Local CLI Capabilities**: `render_timeline`, `compile_voice_timeline`, `export_nle_project`, and `run_director_autopilot` intentionally invoke local `ffmpeg`/`ffprobe` and write user-specified output files (e.g., `/tmp/` or `--out-dir`). Only report cases where untrusted input escapes expected arguments, injects shell/filter expressions, or overwrites unintended paths.
- **Third-Party Upstream Models & Runtimes**: Vulnerabilities inside FFmpeg, ComfyUI, ChromaDB, or browser runtimes should be reported to their respective upstream maintainers unless caused by how AI Video Vault invokes them.
