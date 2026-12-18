# Contributing to AI Video Vault

**English** | [简体中文](./docs/zh-CN/CONTRIBUTING.md)

Thank you for contributing to **AI Video Vault** — a 50-category (`01_`–`50_`), 5,428-asset, AI-native video production asset library, offline FFmpeg rendering engine, and zero-dependency MCP server.

This guide defines the technical contracts, licensing rules, validation gates, and pull request workflow required for all code, documentation, and asset contributions.

- Official Website (with browser-local AI semantic search):
  https://sbraveyoung.github.io/ai-video-vault/
- GitHub Repository:
  https://github.com/sbraveyoung/ai-video-vault
- Media Shard Releases:
  https://github.com/sbraveyoung/ai-video-vault/releases

---

## 1. Repository Architecture & Storage Boundary

AI Video Vault separates lightweight code/metadata in Git from heavy binary media in SHA-256 verified Release shards:

- **Committed directly in Git (`~25 MB` clone)**:
  - Python editing engine (`26_/`), QC & publishing CLIs (`50_/`), MCP server (`mcp_server/`), preview hub (`preview_hub/`), maintenance scripts (`scripts/`), and modular skills (`skills/`).
  - All `5,428` 1:1 `*.meta.json` sidecar files and root search/routing indexes (`ai_catalog_index.jsonl`, `ai_tag_router.json`, `ai_semantic_index.npz`, `manifest.json`, `media_shards_manifest.json`).
  - Lightweight text/code assets: `.cube` LUTs, `.glsl` shaders, `.sh` FFmpeg filter scripts, `.svg` vectors, `.ass`/`.srt`/`.json` subtitle & recipe specs, `.html` offline motion studios, ComfyUI workflow JSONs, `.md` production playbooks, and lightweight NLE project exports.
- **Distributed via GitHub Releases (40 compressed shards, `7.29 GB` compressed / `7.68 GB` unpacked)**:
  - Heavy binary media: `.mp4`, `.webm`, `.wav`, `.mp3`, `.png`, `.jpg`, `.glb`, `.obj`/`.mtl`.
  - **Never commit heavy binary media files directly to Git.** Use the **Asset Contribution** issue template to submit binary assets for shard packaging, or submit text/code-based assets (LUTs, GLSL shaders, FFmpeg filters, ComfyUI JSONs, subtitle presets, SVG diagrams, recipes) directly via PR.

---

## 2. Hard Redlines (Non-Negotiable)

Every contribution MUST satisfy all five repository invariants:

1. **Zero Code-Drawn Characters (`video-character-guard`)**:
   - Never contribute Pillow, SVG, Canvas, HTML/CSS, Three.js, Manim, or Remotion code that draws human figures, faces, eyes, or cartoon/animal characters.
2. **Default No-People / No-Vocals Safety Gate**:
   - All newly contributed media and templates must be people-free and vocal-free (`"contains_people": false`, `"contains_vocals": false`) so automated editing pipelines remain safe by default.
3. **Strict Broadcast Encoding & Technical Contracts** (for media submissions):
   - **Video (MP4)**: H.264 High profile, `yuv420p` (never `yuvj420p`), BT.709 TV range (`tv`), `+faststart`.
   - **Transparent Video (WebM)**: VP9 `yuva420p` true alpha channel (decoded with `-c:v libvpx-vp9` before `-i`).
   - **Screen-Blend Overlays**: True `#000000` black background, intended for `format=gbrp` `screen` compositing.
   - **Audio**: 48 kHz Stereo WAV/MP3; finished mixes mastered to `-14 LUFS` / `-1.5 dBTP` (voice-pocket music beds at `-20 LUFS`).
   - **3D LUTs**: Standard `33x33x33` `.cube` format verified via `ffmpeg -vf lut3d`.
4. **Zero Personal Paths or Secrets**:
   - Never commit machine-specific paths (e.g., `/Users/<username>`, `C:\Users\<username>`), private Tailnet URLs, API tokens, or `.env` files. Always resolve paths dynamically via `AI_VIDEO_VAULT_ROOT` or `Path(__file__).resolve()`.
5. **1:1 `.meta.json` Sidecar Parity & Clean Licensing**:
   - Every primary asset under `01_`–`50_` MUST have a sibling `<filename>.meta.json` declaring an explicit `license_tier`, `avoid_tags`, `compositing.mode`, and `contains_people`/`contains_vocals` booleans.

---

## 3. Licensing Rules for Contributions

By opening a pull request or submitting an asset, you confirm that you have the legal right to contribute the work under the repository's licensing tiers (see [`LICENSE`](./LICENSE)):

| Contribution Type | Required `license_tier` | License Terms |
| :--- | :--- | :--- |
| Code, MCP tools, scripts, shaders, ComfyUI JSONs, HTML5 studios, docs, sidecars | `MIT-Code-And-Docs` | MIT License |
| Procedurally generated media, LUTs, SVGs, SFX, transitions, 3D props | `CC0-1.0-Procedural` | CC0 1.0 Universal (Public Domain) |
| AI-generated still plates (only with clear model provenance) | Explicit model tier (e.g. `AI-Generated-*`) | Must declare `source_model` and comply with upstream model terms |

Do **not** submit third-party stock footage, copyrighted music/SFX, scraped assets, or watermarked media.

---

## 4. Local Development Setup

```bash
# 1) Fork & clone the lightweight core repo (~25 MB)
git clone https://github.com/<your-username>/ai-video-vault.git
cd ai-video-vault

# 2) Optional: pull the 30-second starter pack (~100-140 MB, v1.2.0) for local render tests
python3 scripts/fetch_media_shards.py --preset starter --pull

# 3) Verify local runtime (Python 3.10+, FFmpeg/ffprobe, filters, indexes)
python3 scripts/vault_doctor.py
```

If you work on cross-lingual neural search (`vault_neural_search` / `scripts/chroma_search.py`), keep ChromaDB and Sentence-Transformers isolated in the repo-local `.venv` (separate from the core Python runtime).

---

## 5. Mandatory Verification Loop Before Opening a PR

Run the full verification loop from the repository root and confirm every command exits with code `0`:

```bash
export PY="${PYTHON_BIN:-python3}"

# 1) Normalize & strictly validate all 5,428+ sidecars
$PY -B scripts/slim_and_normalize_sidecars.py --apply
$PY -B 16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py --strict

# 2) Rebuild catalog, SVD semantic index, shard manifest & gallery metadata (when assets/sidecars change)
$PY -B scripts/build_ai_catalog_index.py
$PY -B scripts/build_semantic_search_index.py
$PY -B scripts/export_opensource_release.py --manifest-only
$PY -B scripts/build_final_manifest_and_gallery.py

# 3) Full asset & integrity verification
$PY -B scripts/verify_assets.py

# 4) Quick 14-check end-to-end regression suite & MCP 10-tool stdio self-test
$PY -B 47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py --quick
$PY -B mcp_server/test_mcp_stdio.py
```

If you only modify documentation, governance files, or MCP server logic without changing `01_`–`50_` assets, run at minimum:

```bash
python3 scripts/vault_doctor.py
python3 mcp_server/test_mcp_stdio.py
```

---

## 6. Submitting Changes

1. Create a focused branch from `main` (e.g., `feat/glsl-film-halation`, `fix/mcp-sidecar-path`, `docs/zh-contributing`).
2. Keep PRs scoped to a single concern; avoid unrelated formatting diffs.
3. Follow Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`).
4. Complete every applicable item in `.github/PULL_REQUEST_TEMPLATE.md` and paste the command outputs from your verification run.
5. Maintain bilingual parity when updating user-facing root documentation (`README.md` / `README.zh-CN.md`, `CONTRIBUTING.md` / `docs/zh-CN/CONTRIBUTING.md`).

---

## 7. Community Standards

All contributors and maintainers agree to follow our [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md). For security vulnerabilities, **do not** open a public issue — follow [`SECURITY.md`](./SECURITY.md).
