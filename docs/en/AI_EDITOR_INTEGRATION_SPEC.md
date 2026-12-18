# AI Video Editing Agent Integration Specification (50-Category · 6-Layer Architecture)

**English** | [简体中文](../../AI_EDITOR_INTEGRATION_SPEC.md) | [Official Website](https://sbraveyoung.github.io/ai-video-vault/)

> **Repository Root**: `$AI_VIDEO_VAULT_ROOT` (defaults automatically to repository root `/path/to/ai-video-vault`)
> **Official Website**: https://sbraveyoung.github.io/ai-video-vault/ · **GitHub Repo**: https://github.com/sbraveyoung/ai-video-vault
> **Library Scale**: **50 Contiguous Categories** (`01_`–`50_`, 0 gaps) · **5,428 Primary Assets** (`01_`=292, `02_`=760, `07_`=38, `08_`=252, `12_`=117, `16_`=201, `21_`=86, `26_`=186, `38_`=56, `50_`=61) · **5,428 Slimmed `.meta.json` Sidecars** (100% 1:1 parity, 10,856 files, 7.68 GB, 0 duplicate `asset_id`)
> **Flagship Rehearsal**: [`examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md`](../../examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md) (`douyin_9x16` + `wechat_16x9` full 5-artifact bundles + `07_/demo_37` & `demo_38`)
> **Engine, Protocol & QA**: `mcp_server/` (**10 Tools** incl. `vault_neural_search` & `run_director_autopilot` + 3 Resources) · `skills/` (6 Modular Style Skills, 18 Global Symlinks) · `scripts/install_global_integration.py` (4 MCP Configs + Optional macOS `LaunchAgent` for local `preview_hub/server.py` `/api/search` & warm `/api/neural_search`) · `26_` (Hybrid Retriever + Voice Compiler + Renderer + Multi-NLE Exporter + `ai_director_autopilot.py` + 124 Recipes + 54 Proofs) · `.venv` + `.chroma/` (ChromaDB + Multilingual MiniLM isolated from core `.venv`) · `16_` (`comfyui_mps_h3_acestep_vault_producer.py`) · `47_` (**14-Check** Regression Suite) · `50_` (Visual Frame Inspector + Multi-Platform QC Gate)

---

## 1. Six-Layer Closed-Loop Production Architecture

1. **Slimmed Sidecar & Provenance Layer (`<filename>.meta.json` + `LICENSE`)**: All **5,428** primary assets across `01_`–`50_` carry 1:1 co-located slimmed sidecars normalized by `scripts/slim_and_normalize_sidecars.py`, uniformly tagged with `license_tier` (`CC0-1.0-Procedural` 3,836 / `MIT-Code-And-Docs` 1,309 / `AI-Generated-NanoBanana3` 276 / `Legacy-V1-Sample` 7) and structured `avoid_tags`. Twelve 4-angle multi-camera room packs (`room_01..08` + `eraroom_01..04`, 48 plates total) include top-level `room_pack_id`, `camera_angle_role` (`a1_wide_establishing` / `a2_ots_focus` / `a3_reverse_doorway` / `a4_detail_corner`), and `sibling_angle_paths`, gated with zero warnings by `16_.../tools/ai_meta_validator.py --strict`.
2. **Hybrid Semantic, Neural Vector, Multi-Angle & Optical Retrieval Layer**: `scripts/build_ai_catalog_index.py` builds the 5,428-line `ai_catalog_index.jsonl` and `ai_tag_router.json`; `scripts/build_semantic_search_index.py` builds the 128-d `float16` Truncated-SVD matrix `ai_semantic_index.npz` (3.45 MB); `26_.../ai_asset_retriever.py` blends exact tokens + 238 bilingual concept clusters + SVD (`<50ms`), supporting `--room-pack`, `--aspect 3:4`, `--exclude-tag`, `--luma-*`, and `--color-temp`. Separately, the repo-local `.venv` (isolated from the core Python environment) maintains `.chroma/` ChromaDB + multilingual MiniLM neural vector search (`scripts/build_chroma_index.py` / `scripts/chroma_search.py`, supporting `--top-k`, `--category`, `--aspect`, `--asset-type`, and default `--no-people`/`--no-vocals`). When `preview_hub/server.py` is running locally, `/api/search` and the lazy-loaded persistent `--stdio-worker` at `/api/neural_search` serve warm neural queries in `<100ms` (with automatic local `.venv` fallback).
3. **MCP Protocol, Global Integration & Modular Style Skills Layer**: The zero-dependency JSON-RPC 2.0 stdio server `mcp_server/ai_video_vault_mcp.py` exposes **10 Tools** (`vault_doctor`, `search_assets`, `vault_neural_search`, `get_asset_sidecar`, `validate_timeline`, `render_timeline`, `compile_voice_timeline`, `export_nle_project`, `run_prepublish_qc`, `run_director_autopilot`) and **3 Resources** (`vault://manual/agents`, `vault://manual/spec`, `vault://index/router`). The optional macOS installer `scripts/install_global_integration.py` (`--apply` / `--verify` / `--json`) idempotently deploys 18 global skill symlinks (`skills/*/SKILL.md` -> `~/.agents/skills`, `~/.gemini/skills`, `~/.claude/skills`), 4 global MCP client configs, and an optional background preview `LaunchAgent`.
4. **Turnkey Director Autopilot, Voice Compiler & Declarative Renderer**: `26_.../ai_director_autopilot.py` (and MCP tool `run_director_autopilot`) orchestrates 100% offline 5-artifact bundles for `douyin_9x16`, `xiaohongshu_3x4`, `wechat_16x9`, and `bilibili_16x9` (`timeline.edit.json` + `subtitles.ass`, EBU R128 `final_master.mp4` + `.receipt.json`, `qc_report.json` + `visual_contact_sheet.png`, `nle_handoff/` Jianying/FCPXML/OTIO, `platform_cover.png`, and `bundle_manifest.json`) with zero external image/video API calls. `26_.../voice_to_timeline_compiler.py` compiles Tier A/B/C voiceovers with `36_` `afir` convolution reverb IRs, and `26_.../ai_timeline_renderer.py` automatically writes `<out>.receipt.json`.
5. **Lossless Multi-NLE Exporter & Apple Silicon MPS Producer**: `26_.../ai_nle_project_exporter.py` (and `16_.../tools/auto_jianying_draft_builder.py --from-edit-json`) hydrates sidecars with zero `ffprobe` overhead to export **Jianying Pro / CapCut drafts**, **FCPXML 1.10**, and **OpenTimelineIO `.otio`**. `16_.../tools/comfyui_mps_h3_acestep_vault_producer.py` prepares 8 Apple Silicon MPS MiniMax H3 shots (`snap17` 17k+5 / 32-multiple dimensions / relative cost `< 3.0x`) + 12 ACE-Step v1 3.5B pure-instrumental tracks, defaulting strictly to read-only `--dry-run --validate-against-8188` and gating live `/prompt` submission behind `--execute-approved` with `concurrency=1`.
6. **Visual Anti-Occlusion QC, Preflight & Open-Source Shards**: `50_.../ai_visual_frame_inspector.py` (integrated via `ai_prepublish_qc_gate.py --visual-inspect`) samples up to 9 frames into a 3×3 contact sheet to detect highlight clipping (`Y > 250`), dead black frames, platform UI / center-prop safe-zone occlusion, and cut-to-cut luminance jumps. `scripts/vault_doctor.py` performs cross-platform diagnostics, while `scripts/export_opensource_release.py` + `media_shards_manifest.json` + `scripts/fetch_media_shards.py` decouple the lightweight Git codebase from 40 SHA-256 verified binary media shards on GitHub Releases `v1.1.0`.

---

## 2. Hybrid Retrieval, Voice Compiler & Multi-NLE CLI

```bash
export ROOT="${AI_VIDEO_VAULT_ROOT:-$PWD}"
export PY="${PYTHON_BIN:-python3}"
export ENG="$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"

# Hybrid semantic search + 4-angle room pack + native 3:4 + luma/color-temp filters (excludes people & vocals by default)
$PY -B "$ENG/ai_asset_retriever.py" --room-pack room_01 --with-meta
$PY -B "$ENG/ai_asset_retriever.py" --aspect 3:4 --luma-min 150 --top-k 8
$PY -B "$ENG/ai_asset_retriever.py" --category 38 --query "ancient tavern" \
  --color-temp warm --luma-min 40 --luma-max 160 --top-k 5 --with-meta
$PY -B "$ENG/ai_asset_retriever.py" --category 02,41 --query "thunder" \
  --exclude-tag "循环铺底" --top-k 5

# Audio-first voiceover compiler (supports --voice + --script / --whisper-json / --prosody-profile)
$PY -B "$ENG/voice_to_timeline_compiler.py" \
  --prosody-profile 48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_01_urban_suspense_twist_9x16.json \
  --room-ir 36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav \
  --out /tmp/vo_compiled.edit.json --out-ass /tmp/vo_compiled.ass

# Turnkey Director Autopilot 5-artifact bundle (douyin_9x16 / xiaohongshu_3x4 / wechat_16x9 / bilibili_16x9)
$PY -B "$ENG/ai_director_autopilot.py" --platform douyin_9x16 --room-pack room_01 \
  --title "Midnight Boardroom" --out-dir /tmp/autopilot_bundle --dry-run

# Apple Silicon MPS MiniMax H3 + ACE-Step 20-item read-only preflight (live run requires --execute-approved)
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/comfyui_mps_h3_acestep_vault_producer.py" \
  --dry-run --validate-against-8188 --json

# Lossless multi-NLE export: Jianying draft / FCPXML 1.10 / OTIO
$PY -B "$ENG/ai_nle_project_exporter.py" "$ENG/recipes/recipe_01.edit.json" \
  --format all --out-dir /tmp/nle_export
```

---

## 3. Complete `compositing.mode` Dispatch Table (24 Modes · 5,428 Assets)

| `compositing.mode` | Count | Typical Categories | FFmpeg / Engine Dispatch Rule |
| :--- | ---: | :--- | :--- |
| `direct_track` | 918 | `01_`, `05_` preview, `08_`, `09_`, `18_`, `19_`, `20_`, `26_`, `27_`, `30_`, `35_`, `38_` | Main video track; auto Ken Burns for stills; `scale=increase+crop` (never stretch) |
| `screen_blend` | 535 | `03_`, `04_`, `11_`, `13_`, `22_`, `23_`, `24_`, `29_`, `31_`, `32_`, `34_`, `37_`, `42_` | Black-background VFX/HUD/flares/transitions; blend in RGB `format=gbrp` `screen` (never lift blacks in YUV) |
| `alpha_over` | 926 | `01_` UI, `04_`/`11_`/`13_`/`22_`/`23_`/`24_`/`29_`/`30_`/`32_`/`35_`/`37_`/`42_`/`44_`/`46_` WebM, `14_`/`49_` SVG, `20_`/`21_`/`34_` PNG | Native alpha overlay; **always pass `-c:v libvpx-vp9` before `-i` for VP9 `.webm`** |
| `luma_matte` | 133 | `03_`, `10_`, `39_` | Grayscale luma matte; apply `alphamerge` onto Shot B, then `overlay` onto Shot A |
| `lut3d_grade` | 130 | `06_` `.cube` | `lut3d=file=...` blended at `recommended_intensity` (default `0.55–0.85`) |
| `overlay_blend` / `multiply_blend` | 41 | `10_`, `34_` | Film grain & surface textures; low-opacity `0.2–0.35` blend in `gbrp` |
| `chroma_key` | 2 | `04_` green screen | Key out green background with `colorkey` / `chromakey` prior to compositing |
| `audio_bus` | 1030 | `02_`, `33_`, `36_`, `40_`, `41_`, `45_` | Route 4 buses using `recommended_gain_db` (BGM `-20` / ambience `-26` / drums `-14` / SFX `-10` dB) |
| `audio_bed_voice_pocket` | 32 | `28_` voice-pocket mixes | Pre-carved `1000–3500 Hz -3.4 dB`, mastered to `-20 LUFS`; place at `0.0 dB` under voiceover |
| `convolution_ir_wav` | 16 | `36_` spatial IR WAVs | Apply realistic room acoustics via FFmpeg `afir=dry=10:wet=6` to `audio.voiceover` / Foley |
| `beat_sync_grid_json` / `beat_grid_recipe_json` | 40 | `31_` beat grids | Parse `beats_sec` / `cut_points_sec` / `drop_sec` to drive beat-synced cuts |
| `camera_curve_json` | 24 | `32_` camera curves | Map per-frame `dx`/`dy`/`zoom`/`roll` to `crop`/`zoompan`/`rotate` |
| `subtitle_burn_in` / `subtitle_preset_spec` | 116 | `12_` `.ass`/`.srt`/`.json` | Auto-detect `libass`; seamlessly fall back to antialiased Pillow RGBA overlays when absent |
| `manifest_recipe_json` | 149 | `15_`, `26_` synonyms, `28_`, `40_`, `43_`, `47_`, `48_`, `49_`, `50_` | Synonym banks, stem mixes, script cues, SSML pacing, Lottie specs, publish profiles & benchmarks |
| `pipeline_tool` | 335 | `16_`, `26_`, `47_`, `50_` | ComfyUI MPS JSONs, Python CLIs (Autopilot & MPS preflight), NLE exporters/macros, `.edit.json` recipes |
| `3d_scene_import` | 315 | `05_` `.glb`/`.obj`/`.mtl` | Import into Blender / Three.js / Cinema 4D / After Effects |
| `browser_render_export` | 160 | `17_` zero-CDN HTML5 studios | Offline browser parameter tuning & export to WebM / PNG / WAV / SRT |
| `shader_post_fx` / `cli_filter_chain` | 176 | `25_`, `34_` `.glsl`/`.sh` | GLSL ES 3.00 fragment shaders & executable FFmpeg filter shell recipes |
| `reference_or_tool` / `reference_only` | 350 | `01_`, `06_`, `07_`, `12_`, `14_`, `15_`, `16_`, `25_`, `26_`, `43_`, `48_`, `50_` | Showcase benchmarks, scripts/pacing blueprints, publish SOPs & reference docs |

---

## 4. Provenance Receipts, Visual QC & Broadcast Standards

1. **Frame-Accurate Sync & Safe Viewports**: Align optical transitions on `visual_cut_peak_sec` ($t_{\text{start}}=\max(0, t_{\text{cut}}-\text{peak})$) and audio impacts on `sync_peak_sec`; keep subjects and subtitles strictly inside `transparent_viewport_bbox`, `slot_bboxes_px`, `text_safe_bbox_px`, and `endcard_slot_bboxes_px`.
2. **Render Provenance Receipt (`<out>.receipt.json`)**: Every non-`dry_run` render outside `01_`–`50_` (controllable via `--receipt-out` / `--no-receipt`) automatically logs `timeline_sha256`, `output_sha256`, `cut_points_sec`, `ffmpeg_cmd`, and every referenced asset's `asset_id`, `sha256_head64k`, `license_tier`, and `timeline_window_sec`.
3. **Visual Frame Inspector (`50_/ai_visual_frame_inspector.py`)**: Extracts up to 9 representative frames to audit highlight clipping (BT.709 `Y > 250`), interior dead-black frames (`mean_luma < 3.5`), platform UI danger-zone & `27_` clue-prop center occlusion, and cut-to-cut luminance jumps, emitting an annotated 3×3 contact sheet PNG via `ai_prepublish_qc_gate.py --visual-inspect` or `ai_timeline_renderer.py --inspect-frames`.
4. **Broadcast Output Standards**: `libx264` High (`Level 4.1`), `yuv420p`, `BT.709` TV, CFR, `-movflags +faststart`; 48 kHz Stereo AAC 192 kbps (`loudnorm -14 LUFS`, `-1.5 dBTP` + `alimiter`); automatic Pillow RGBA subtitle fallback when `libass` is absent.

---

## 5. End-to-End Verification & Rebuild Pipeline

```bash
export ROOT="${AI_VIDEO_VAULT_ROOT:-$PWD}"
export PY="${PYTHON_BIN:-python3}"

# Portable diagnostics (incl. chroma_neural_index) + integration verify + strict sidecar check + full verification + 14-check regression + MCP 10-tool test
$PY -B "$ROOT/scripts/vault_doctor.py"
$PY -B "$ROOT/scripts/install_global_integration.py" --verify --json
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" --strict
$PY -B "$ROOT/scripts/verify_assets.py"
$PY -B "$ROOT/47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py" --quick
$PY -B "$ROOT/mcp_server/test_mcp_stdio.py"
"$ROOT/.venv/bin/python" -B "$ROOT/scripts/chroma_search.py" "neon rain night" --aspect 9:16 --top-k 5 --json
```

For interactive local media preview, 3D `.glb` viewing, `.meta.json` inspection, and warm `/api/neural_search`, start `python3 preview_hub/server.py` locally (or via the optional macOS `LaunchAgent` in `scripts/install_global_integration.py`) and open `http://127.0.0.1:18920` in your browser (local-only after starting the server).
