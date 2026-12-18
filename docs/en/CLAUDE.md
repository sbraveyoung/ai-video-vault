# CLAUDE.md — AI Video Vault Quick Bridge (English)

**English** | [简体中文](../../CLAUDE.md) | [Official Website](https://sbraveyoung.github.io/ai-video-vault/)

> **FIRST**: Read the full operating manual [`docs/en/AGENTS.md`](./AGENTS.md) (Chinese root manual: [`AGENTS.md`](../../AGENTS.md); 6-layer architecture & 24 compositing modes: [`docs/en/AI_EDITOR_INTEGRATION_SPEC.md`](./AI_EDITOR_INTEGRATION_SPEC.md)).
> **Scale**: **50 contiguous categories** (`01_`–`50_`, 0 gaps) · **5,428** primary assets (`01_`=292, `02_`=760, `07_`=38, `08_`=252, `12_`=117, `16_`=201, `21_`=86, `26_`=186, `38_`=56, `50_`=61) · **5,428** slimmed `.meta.json` sidecars (**10,856** files, **7.68 GB**, incl. 12 4-angle multi-cam sets + 72 native `3:4` assets).
> **Website**: https://sbraveyoung.github.io/ai-video-vault/ · **GitHub**: https://github.com/sbraveyoung/ai-video-vault · **Flagship Rehearsal**: [`examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md`](../../examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md)

## 1. Prefer MCP Tools & Modular Skills

- **Zero-Dependency Local MCP Server** (`mcp_server/ai_video_vault_mcp.py`, setup guide [`mcp_server/README.md`](../../mcp_server/README.md)):
  - **10 Tools**: `vault_doctor`, `search_assets`, `vault_neural_search` (ChromaDB + multilingual MiniLM cross-lingual search, excludes people/vocals by default, uses warm local `/api/neural_search` `<100ms` with automatic `.venv` fallback), `get_asset_sidecar`, `validate_timeline`, `render_timeline`, `compile_voice_timeline`, `export_nle_project`, `run_prepublish_qc`, `run_director_autopilot`.
  - **3 Resources**: `vault://manual/agents`, `vault://manual/spec`, `vault://index/router`.
- **Optional Global Integration & Background Preview** (`scripts/install_global_integration.py` with `--apply` / `--verify` / `--json`):
  - **18 Global Skill Symlinks**: Links all 6 `skills/*/SKILL.md` skills into `~/.agents/skills`, `~/.gemini/skills`, and `~/.claude/skills`.
  - **4 Global MCP Client Configs**: Idempotently registers `ai-video-vault` in `~/.gemini/config/mcp_config.json`, `~/.gemini/settings.json`, `~/.claude.json`, and `~/.codex/config.toml`.
  - **Optional macOS `LaunchAgent`**: Keeps local `preview_hub/server.py` running on `127.0.0.1:18920` (or run `python3 preview_hub/server.py` directly on any OS).
- **Turnkey Director Autopilot & Apple Silicon MPS Preflight Producer**:
  - `26_/ai_director_autopilot.py` (and MCP `run_director_autopilot`) produces complete 5-artifact offline bundles for `douyin_9x16`, `xiaohongshu_3x4`, `wechat_16x9`, and `bilibili_16x9` (`timeline.edit.json` + `subtitles.ass`, R128 `final_master.mp4` + `.receipt.json`, `qc_report.json` + contact sheet, `nle_handoff/` Jianying/FCPXML/OTIO, `platform_cover.png`, and `bundle_manifest.json`).
  - `16_/tools/comfyui_mps_h3_acestep_vault_producer.py` targets Apple Silicon MPS MiniMax H3 + ACE-Step v1 3.5B, defaulting strictly to read-only `--dry-run --validate-against-8188`; live `/prompt` dispatch requires explicit `--execute-approved`.
- **Portable Paths & Open-Source Media Shards**: All tools resolve `$AI_VIDEO_VAULT_ROOT` and discover `ffmpeg`/`ffprobe`/`node` via `PATH` and `/opt/homebrew/bin`. On a fresh clone, run `python3 scripts/vault_doctor.py` and pull binary media shards on demand with `python3 scripts/fetch_media_shards.py --category all --pull` (or `--category 01,08,27 --pull`) from GitHub Releases `v1.1.0`.
- **Flagship Offline Rehearsal**: [`examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md`](../../examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md) archives full `douyin_9x16` + `wechat_16x9` autopilot outputs alongside `07_/demo_37` and `demo_38`.

## 2. Recommended Runtime Environment

- **Dual Python Venv Boundary**:
  - **Core / MPS Venv** (PIL/NumPy/SciPy/optional PyTorch): `$PYTHON_BIN` (e.g. `/path/to/python3`, Python 3.10+).
  - **Neural Search Venv** (ChromaDB + sentence-transformers MiniLM): `$ROOT/.venv/bin/python` (used by `scripts/build_chroma_index.py`, `scripts/chroma_search.py`, and the warm `preview_hub` worker; kept isolated from the core environment).
- **FFmpeg / FFprobe / Node.js**: Auto-detected from `PATH` and `/opt/homebrew/bin` (FFmpeg 8+/9+ and Node.js 18+ recommended).
  - If `libass` is unavailable, `26_.../ai_renderer_audio_subs.py` seamlessly falls back to antialiased Pillow RGBA subtitle overlays.
  - Two-pass loudness mastering uses `16_.../tools/auto_episode_loudness_master_r128.py` (`-14 LUFS`, video `-c:v copy`).
- **CJK Fonts**: macOS defaults to `/System/Library/Fonts/STHeiti Medium.ttc`, `Hiragino Sans GB.ttc`, `Supplemental/Songti.ttc` (automatic CJK font fallback on Linux/Windows).
- **Local Preview Hub & Warm Neural Search**: Run `python3 preview_hub/server.py` locally (or start via optional macOS `LaunchAgent` `scripts/install_global_integration.py`), then open `http://127.0.0.1:18920` in your browser (local-only after starting the server; supports HTTP 206 Range, 3D `.glb`, `.meta.json` inspector, `/api/search`, and warm `/api/neural_search`).

## 3. High-Frequency CLI Cheat Sheet

```bash
export ROOT="${AI_VIDEO_VAULT_ROOT:-$PWD}"
export PY="${PYTHON_BIN:-python3}"
export ENG="$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"

# 1) Diagnostics, global integration check & hybrid semantic / multi-angle / 3:4 / optical retrieval
$PY -B "$ROOT/scripts/vault_doctor.py"
$PY -B "$ROOT/scripts/install_global_integration.py" --verify --json
$PY -B "$ENG/ai_asset_retriever.py" --room-pack room_01 --with-meta
$PY -B "$ENG/ai_asset_retriever.py" --aspect 3:4 --luma-min 150 --top-k 8
$PY -B "$ENG/ai_asset_retriever.py" --category 38 --query "ancient tavern" \
  --color-temp warm --luma-min 40 --luma-max 160 --top-k 5 --with-meta
$PY -B "$ENG/ai_asset_retriever.py" --category 02,41 --query "thunder" \
  --exclude-tag "循环铺底" --top-k 5

# 2) Turnkey Director Autopilot 5-artifact bundle / MPS preflight / voiceover compiler
$PY -B "$ENG/ai_director_autopilot.py" --platform douyin_9x16 --room-pack room_01 \
  --title "Midnight Boardroom" --out-dir /tmp/autopilot_bundle --dry-run
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/comfyui_mps_h3_acestep_vault_producer.py" \
  --dry-run --validate-against-8188 --json
$PY -B "$ENG/voice_to_timeline_compiler.py" \
  --prosody-profile 48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_01_urban_suspense_twist_9x16.json \
  --out /tmp/vo_compile.edit.json --out-ass /tmp/vo_compile.ass

# 3) Declarative render (auto-writes <out>.receipt.json) & lossless multi-NLE export (Jianying/FCPXML/OTIO)
$PY -B "$ENG/ai_timeline_renderer.py" "$ENG/recipes/recipe_01.edit.json" \
  --out /tmp/ai_preview.mp4 --dry-run
$PY -B "$ENG/ai_nle_project_exporter.py" "$ENG/recipes/recipe_01.edit.json" \
  --format all --out-dir /tmp/nle_export
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_jianying_draft_builder.py" \
  --from-edit-json "$ENG/recipes/recipe_01.edit.json" --out-dir /tmp/jy_draft

# 4) 14-check regression suite (incl. ChromaDB neural smoke) + visual QC + pre-publish gate + MCP 10-tool test
$PY -B "$ROOT/47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py" --quick
"$ROOT/.venv/bin/python" -B "$ROOT/scripts/chroma_search.py" "neon rain night" --aspect 9:16 --top-k 5 --json
$PY -B "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_visual_frame_inspector.py" \
  "$ENG/renders/ai_cut_01.mp4" --contact-sheet-out /tmp/qc_sheet.png
$PY -B "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_prepublish_qc_gate.py" \
  /tmp/ai_preview.mp4 --deep --visual-inspect \
  --profile "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json"
$PY -B "$ROOT/mcp_server/test_mcp_stdio.py"
```

## 4. Non-Negotiable Red Lines

1. **Never Glob or Read Raw Binary Media**: Query via MCP `search_assets`/`get_asset_sidecar` or `ai_asset_retriever.py`, and read only the matched `<filename>.meta.json` sidecar.
2. **Zero Code-Drawn Characters (`video-character-guard`)**: Never use PIL/SVG/Canvas/HTML/Three.js/Manim/Remotion to draw humans, faces, or cartoon/animal characters.
3. **Honor `.meta.json` Contracts**: Strictly apply `compositing.mode`, `avoid_tags`, `license_tier`, `visual_cut_peak_sec`, `sync_peak_sec`, `transparent_viewport_bbox`, `slot_bboxes_px`, `text_safe_bbox_px`, and `recommended_gain_db`.
4. **Broadcast Encoding**: H.264 High `yuv420p` BT.709 TV `+faststart` (never `yuvj420p`); always specify `-c:v libvpx-vp9` before `-i` for alpha WebM; use RGB `format=gbrp` `screen` for black-background screen blends; audio 48 kHz `-14 LUFS`.
5. **Read-Only Vault Protection**: Never edit existing media inside `01_`–`50_`; write all temporary files to `/tmp/`.
