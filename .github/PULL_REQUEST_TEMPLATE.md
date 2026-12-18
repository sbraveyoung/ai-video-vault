## Summary

<!-- Describe what this PR changes, why it is needed, and link any related Issue (`Closes #123`). -->

## Type of Change

- [ ] Bug fix (non-breaking fix)
- [ ] New feature (MCP tool, engine CLI, QC check, NLE export, or site capability)
- [ ] Lightweight asset addition (`.cube` LUT, `.glsl` shader, `.sh` filter, ComfyUI JSON, `.svg`, `.html` studio, preset, or recipe + `.meta.json` sidecar)
- [ ] Documentation / bilingual parity / governance update
- [ ] Refactor / performance improvement / test coverage

## Mandatory Pre-Merge Checklist

### 1. Storage, Privacy & Safety Hygiene
- [ ] **Zero heavy binaries committed to Git**: No `.mp4`, `.webm`, `.wav`, `.mp3`, `.png`, `.jpg`, `.glb`, `.obj`/`.mtl` added directly to Git history (heavy media belongs in GitHub Release shards).
- [ ] **Zero personal paths or secrets**: No `/Users/...`, `C:\Users\...`, private hostnames, local tunnel URLs, or API credentials anywhere in code, configs, or docs.
- [ ] **Zero code-drawn characters (`video-character-guard`)**: No Pillow/SVG/Canvas/HTML/Three.js/Manim/Remotion code drawing humans, faces, or cartoon/animal characters.
- [ ] **Default no-people / no-vocals safety gate preserved**: Any new asset/sidecar sets `"contains_people": false`, `"contains_vocals": false`, and an accurate `license_tier` (`MIT-Code-And-Docs` or `CC0-1.0-Procedural`).
- [ ] **No URLs inside Markdown tables**: All documentation links outside table cells to prevent terminal/editor wrapping breakage.

### 2. Automated Validation Gates (All Exit Code `0`)
- [ ] `python3 -B 16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py --strict` (required if any asset or `.meta.json` changed)
- [ ] `python3 -B scripts/verify_assets.py` (required if any asset, sidecar, or index changed)
- [ ] `python3 -B scripts/vault_doctor.py`
- [ ] `python3 -B mcp_server/test_mcp_stdio.py` (required if `mcp_server/` or retrieval/rendering logic changed)
- [ ] `python3 -B 47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py --quick` (required if engine/QC/index changed)

### 3. Bilingual & Index Consistency
- [ ] Rebuilt indexes (`build_ai_catalog_index.py`, `build_semantic_search_index.py`, `export_opensource_release.py --manifest-only`, `build_final_manifest_and_gallery.py`) if assets or sidecars changed.
- [ ] Updated bilingual counterparts (`README.md` / `README.zh-CN.md`, `CONTRIBUTING.md` / `docs/zh-CN/CONTRIBUTING.md`, etc.) where applicable.

## Verification Evidence

<!-- Paste the exact commands run and condensed pass summaries below. -->

```text
# Paste verification outputs here
```
