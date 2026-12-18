---
name: ai-video-vault-core
description: Core operating protocol for the 50-category AI Video Vault (01_-50_, 5,372 assets, 1:1 .meta.json sidecars) over 10 MCP stdio tools (including warm ChromaDB neural search & director autopilot). Use as the entry skill for any AI video retrieval, compositing, timeline rendering, or QC workflow.
---

# AI Video Vault Core Protocol / 50 大类 AI 视频素材库核心总控规范

## 1. Ironclad Guardrails / 四条硬性红线

1. **Zero Binary Reads / 禁止扫盘与读二进制**：Never `glob` thousands of media files into context and never read binary media (`.mp4`, `.webm`, `.png`, `.jpg`, `.wav`, `.mp3`, `.glb`). Always query via MCP `search_assets` (`< 50ms` hybrid) or `vault_neural_search` (`< 100ms` warm ChromaDB cross-lingual neural search via `18920` `/api/neural_search`, with `.venv` fallback isolated from ComfyUI `.venv`) and inspect metadata via `get_asset_sidecar`.
2. **Default Safety Filters / 默认零人物零人声**：Always keep `no_people: true` and `no_vocals: true` in `search_assets` (and `include_people: false` / `include_vocals: false` in `vault_neural_search`) unless the user explicitly overrides them.
3. **Zero Code-Drawn Characters (`video-character-guard`) / 严禁代码绘制人物或卡通角色**：Never draw human figures, faces, silhouettes, animals, mascots, or cartoon characters via PIL, SVG, Canvas, HTML/CSS, Three.js primitives, Manim, or Remotion. Use image/video generation models for characters and keep this vault + FFmpeg strictly for non-human B-Roll, props, optical VFX, data graphics, subtitles, and mastering.
4. **Sidecar-First Dispatch / 先读侧车再合成**：Never guess compositing mode, peak alignment, or safe margins from filenames. Hydrate `<asset>.meta.json` (`compositing.mode`, `measured_tech`, `transparent_viewport_bbox`, `slot_bboxes_px`) before building any timeline.

---

## 2. Standard 6-Step MCP Production Loop (10 Tools + 3 Resources) / 标准六步闭环

1. **Preflight Health Check**: Call `vault_doctor` (`{}`, verifies FFmpeg, 50 categories, and dual-venv `.venv` + `.chroma/` neural index separation from ComfyUI `.venv`) and optionally read `vault://index/router` or `vault://manual/spec`.
2. **Fast Hybrid or Cross-Lingual Neural Search**:
   - Call `search_assets` (`< 50ms` hybrid SVD + 238 clusters) with `category`, `aspect`, `query`, `mood`, `scene`, `compositing_mode`, `has_alpha`, `min_dur`/`max_dur`, `bpm`, `color_temp`, `luma_min`/`luma_max`, `exclude_tags`, and `with_meta: true`.
   - Call `vault_neural_search` (ChromaDB + multilingual MiniLM, `< 100ms` warm via `18920` `/api/neural_search`, auto-fallback to vault `.venv`) for fuzzy ZH/EN cross-lingual matching with optional `category`, `aspect`, `asset_type`, `include_people` (`false`), `include_vocals` (`false`).
3. **Sidecar Inspection**: Call `get_asset_sidecar` (`asset_id` or `relative_path`) to verify `compositing.mode`, `visual_cut_peak_sec`, `sync_peak_sec`, `recommended_gain_db`, `recommended_intensity`, and bbox safe zones.
4. **Timeline Authoring, Voice Compilation, or Turnkey Autopilot**:
   - Build a `timeline_edit_schema.json` v1.0 `.edit.json` (or adapt `26_/recipes/recipe_01..124.edit.json`), OR
   - Call `compile_voice_timeline` when starting from external voiceover audio + script, OR
   - Call `run_director_autopilot` for a turnkey 5-artifact offline platform bundle (`douyin_9x16`, `xiaohongshu_3x4`, `wechat_16x9`, `bilibili_16x9`).
5. **Pre-Render Validation & Broadcast Render**:
   - Call `validate_timeline` first (verifies every asset on disk, audits `contains_people`/`contains_vocals`, runs `dry_run=True` FFmpeg graph check).
   - Call `render_timeline` (`emit_receipt: true`, `inspect_frames: true`, `out_path` under `/tmp/` or target delivery folder; never write renders inside `01_`–`50_`).
6. **Pre-Publish QC, NLE Handoff & 14-Check Regression**:
   - Call `run_prepublish_qc` against a `50_/pub_profile_*.json` (`deep: true`, `visual_inspect: true`).
   - Optionally call `export_nle_project` (`fmt: "all"`) for Jianying, FCPXML 1.10, and `.otio`; verify end-to-end health with `47_/run_ai_editor_regression.py --quick` (14 checks).

```json
// Example MCP tool calls (JSON arguments)
// 1) Health check
{"name": "vault_doctor", "arguments": {}}

// 2) Retrieve 9:16 non-human B-Roll with hydrated sidecars
{"name": "search_assets", "arguments": {
  "category": "08", "aspect": "9:16", "query": "rain neon",
  "no_people": true, "no_vocals": true, "top_k": 5, "with_meta": true
}}

// 3) Cross-lingual ChromaDB neural search (warm via 18920 /api/neural_search)
{"name": "vault_neural_search", "arguments": {
  "query": "雨夜霓虹", "aspect": "9:16", "limit": 5
}}

// 4) Inspect exact sidecar by asset_id
{"name": "get_asset_sidecar", "arguments": {"asset_id": "08_broll_01"}}

// 5) Validate before rendering
{"name": "validate_timeline", "arguments": {
  "timeline_path": "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes/recipe_01.edit.json"
}}
```

---

## 3. Compositing & Encoding Rules / 核心合成与母带硬规范

| `compositing.mode` | Key Categories | Mandatory FFmpeg / Engine Rule |
| :--- | :--- | :--- |
| `direct_track` | `01_`, `08_`, `09_`, `18_`, `19_`, `27_`, `35_`, `38_` | Cover-crop only (`scale=W:H:force_original_aspect_ratio=increase,crop=W:H`); never stretch; apply Ken Burns to stills. |
| `screen_blend` | `03_`, `04_`, `11_`, `13_`, `22_`, `23_`, `24_`, `31_`, `34_`, `37_`, `42_` | Convert both streams to **`format=gbrp`** RGB before `blend=all_mode=screen`; never blend in YUV (causes lifted gray blacks). |
| `alpha_over` | `01_`UI, `04_`/`11_`/`13_`/`22_`/`24_`/`30_`/`35_`/`37_`/`42_`/`44_`/`46_` WebM, `14_`/`49_` SVG, `20_`/`21_`/`23_`/`34_` PNG | **Always place `-c:v libvpx-vp9` BEFORE `-i` for `.webm`** so `yuva420p` alpha is decoded; never use default decoder. |
| `luma_matte` | `03_`, `10_`, `39_` | Normalize matte to `format=gray`, `alphamerge` onto Shot B, then `overlay` onto Shot A. |
| `lut3d_grade` | `06_` `.cube` | Apply `lut3d` in `format=gbrp` blended at `measured_tech.recommended_intensity` (`0.55–0.85`); grade pre-overlays to keep UI crisp. |
| `overlay_blend` / `multiply_blend` | `10_`, `34_` | Apply film grain/paper textures in `gbrp` at `0.20–0.35` opacity. |
| `audio_bus` | `02_`, `33_`, `36_`, `40_`, `41_`, `45_` | 4-bus gain staging (BGM `-20 dB`, ambience `-26 dB`, drums `-14 dB`, SFX/foley `-10 dB`) using `recommended_gain_db`. |
| `audio_bed_voice_pocket` | `28_` | Pre-carved `1000–3500 Hz -3.4 dB` at `-20 LUFS`; place directly at `0.0 dB` under voiceover. |
| `convolution_ir_wav` | `36_` | Apply `afir=dry=10:wet=3..6` for authentic architectural space reverb on VO/foley. |

### Frame-Accurate Timing & Broadcast Output
- **Transition Cut Peak**: `t_start = max(0.0, t_cut - visual_cut_peak_sec)` (`03_`, `31_`, `44_`).
- **SFX / Foley Transient**: Set `"align_peak": true` so `sync_peak_sec` locks onto the exact cut frame (`02_`, `31_`, `33_`, `41_`, `45_`).
- **Video Master**: H.264 High (`Level 4.1`), `yuv420p` (never `yuvj420p`), BT.709 TV (`colorspace/primaries/trc=bt709`, `color_range=tv`), CFR, `-movflags +faststart`.
- **Audio Master**: 48 kHz Stereo AAC `192k`, EBU R128 `-14.0 LUFS` / `-1.5 dBTP`.
- **FFmpeg 9.0.1 Subtitles**: If `libass` is absent, `26_/ai_renderer_audio_subs.py` automatically renders anti-aliased Pillow RGBA overlays from `.ass` `[V4+ Styles]`.

---

## 4. 50-Category Quick Router / 50 大类速查分组

- **Primary Visuals & Plates**: `01_` Images/UI · `08_` B-Roll · `09_` Loop Backgrounds · `18_` Day/Night Matched Pairs · `19_` Virtual Sets & Flat-Lay Plates · `27_` Story Clue Inserts · `38_` Period/Era Sets.
- **Transitions, Optical VFX & Grade**: `03_` Transitions · `04_` VFX Animations · `06_` 3D LUTs · `10_` Textures/Mattes · `20_` Color Charts & Aspect Mattes · `23_` Foreground Bokeh/Lens · `25_` GLSL & FFmpeg Filters · `32_` Camera Curves · `34_` Film Grain/Halation/Gates · `39_` Split Mattes · `44_` True-Alpha VP9 WebM Transitions.
- **Audio, Music, Foley & Voice Pacing**: `02_` Core Audio/BGM/SFX · `28_` Voice-Pocket Sound Kits · `31_` Beat Grids & AV Cuts · `33_` Tension Risers & Drums · `36_` Roomtones & Convolution IRs · `40_` 4-Stem Scores · `41_` Drama Prop Foley · `45_` Sonic Logos · `48_` VO Prosody & Pacing Blueprints.
- **Graphics, Data, 3D & Packaging**: `05_` 3D Models · `11_` Motion Graphics · `12_` Subtitle Styles · `13_` 3D Turntables · `14_` Static Vector SVGs · `17_` Offline HTML5/WebGL Studios · `21_` Covers & Safe Zones · `22_` Infographic Data Videos · `24_` Callout Cards · `29_` Multi-Screen/PiP Rigs · `30_` Endcards & Bumpers · `35_` 3s Hook Openers · `37_` Tech/Detective HUDs · `42_` Broadcast Lower Thirds · `46_` Non-Human Caption Boxes · `49_` Animated SMIL SVGs & Lottie Specs.
- **Automation, Scripts, Benchmarks & QC**: `07_` Showcase Demos · `15_` Prompt/Storyboard Vault · `16_` ComfyUI MPS & NLE Tools · `26_` Auto-Edit Engine & 120 Recipes · `43_` 100+ Shooting Scripts & Cue Packs · `47_` Regression Benchmarks · `50_` Multi-Platform QC & Delivery Profiles.

Local interactive media and sidecar preview hub:
http://127.0.0.1:18920/
