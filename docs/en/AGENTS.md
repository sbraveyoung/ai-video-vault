# AGENTS.md — AI Video Vault Operating Manual (English)

**English** | [简体中文 (Root)](../../AGENTS.md) | [简体中文 (Mirror)](../zh-CN/AGENTS.md) | [Official Website](https://sbraveyoung.github.io/ai-video-vault/)

> **Root**: `$AI_VIDEO_VAULT_ROOT` (defaults to repository root `/path/to/ai-video-vault`) · **Scale**: **50 Categories** (`01_`–`50_`, 0 gaps) · **5,428 Assets** · **5,428 `.meta.json`** (1:1, 10,856 files, 7.68 GB)
> **Website**: https://sbraveyoung.github.io/ai-video-vault/ · **Repo**: https://github.com/sbraveyoung/ai-video-vault
> **For**: Antigravity · Claude Code · Codex · Cursor · Windsurf · OpenCode · Herdr · Cline · MCP Clients · Python Editing Pipelines

---

## 1. 30-Second Onboarding & Core Capabilities

**Rule #1**: **NEVER `glob` scan media folders; NEVER `read_file` binary media (`.png`/`.jpg`/`.mp4`/`.webm`/`.wav`/`.mp3`/`.glb`).** Always query via MCP tools or `26_/ai_asset_retriever.py` and inspect only the matched `<filename>.meta.json` sidecars.

1. **MCP & Global Integration**: `mcp_server/ai_video_vault_mcp.py` exposes **10 Tools** (`vault_doctor`, `search_assets`, `vault_neural_search`, `get_asset_sidecar`, `validate_timeline`, `render_timeline`, `compile_voice_timeline`, `export_nle_project`, `run_prepublish_qc`, `run_director_autopilot`) and **3 Resources** (`vault://manual/agents`, `vault://manual/spec`, `vault://index/router`); optional macOS installer `scripts/install_global_integration.py` manages 18 global skill symlinks, 4 MCP client configs, and an optional local preview `LaunchAgent`.
2. **Dual Semantic & Neural Retrieval**: `26_/ai_asset_retriever.py` (`<50ms`, 238 concept clusters + 128-d SVD `ai_semantic_index.npz`, supporting `--room-pack`, `--aspect 3:4`, `--exclude-tag`, `--luma-*`, `--color-temp`); `vault_neural_search` / `scripts/chroma_search.py` (`.chroma/` ChromaDB + multilingual MiniLM, hitting local `/api/neural_search` warm daemon `<100ms` with automatic `.venv` fallback); both exclude people and vocals by default.
3. **Director Autopilot & Voice Compiler**: `26_/ai_director_autopilot.py` generates a complete 5-artifact offline bundle for `douyin_9x16`, `xiaohongshu_3x4`, `wechat_16x9`, and `bilibili_16x9`; `26_/voice_to_timeline_compiler.py` compiles audio-first voiceovers with `36_` `afir` convolution reverb IRs.
4. **Visual QC & Apple Silicon MPS**: `26_/ai_timeline_renderer.py` writes `.receipt.json` provenance receipts; `50_/ai_visual_frame_inspector.py` integrates into pre-publish QC; `16_/tools/comfyui_mps_h3_acestep_vault_producer.py` defaults to read-only `--dry-run --validate-against-8188` and requires explicit `--execute-approved` to dispatch jobs.
5. **NLE Handoff, Rehearsal & Lightweight Repo**: `26_/ai_nle_project_exporter.py` exports Jianying/CapCut drafts, FCPXML 1.10, and `.otio`; see `examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md` for full offline rehearsal bundles; run `scripts/vault_doctor.py` for diagnostics and `scripts/fetch_media_shards.py --pull` to download 40 SHA-256 verified binary shards from GitHub Releases `v1.1.0`.

---

## 2. Runtime Environment & FFmpeg Toolchain

- **Dual-Venv Isolation** (use `-B` to avoid bytecode clutter):
  - **Core / Render / MPS Venv**: Python 3.10+ (`$PYTHON_BIN`, e.g. `/path/to/python3`) with Pillow, NumPy, SciPy (and PyTorch if running local MPS workflows).
  - **Neural Search Venv**: Isolated repo-local `$ROOT/.venv/bin/python` (ChromaDB + sentence-transformers MiniLM), kept strictly separate from the core environment.
- **Media Toolchain**: `ffmpeg` (**8.x/9.x**) · `ffprobe` · `node` (auto-detected from `PATH` and `/opt/homebrew/bin`). If host FFmpeg lacks `libass`, subtitle rendering automatically falls back to antialiased Pillow RGBA overlays. Two-pass loudness mastering uses `16_/tools/auto_episode_loudness_master_r128.py` (`-14 LUFS`, `-c:v copy`).
- **CJK Fonts**: macOS defaults to `STHeiti Medium.ttc`, `Hiragino Sans GB.ttc`, `Songti.ttc` (`/System/Library/Fonts/`), with system CJK font fallback on Linux/Windows.
- **Local Preview Hub & Warm Search**: Start `python3 preview_hub/server.py` locally (or configure via optional macOS LaunchAgent `scripts/install_global_integration.py`), then open `http://127.0.0.1:18920` in your browser (local-only after starting the server; supports HTTP 206 Range streaming, 3D `.glb` orbit preview, `.meta.json` inspection, `/api/search`, and warm `/api/neural_search`).

---

## 3. Complete 50-Category Architecture (`01_`–`50_`, 0 Gaps)

> Every count matches `ai_tag_router.json["folder_counts"]` 1:1 (**5,428** primary assets + **5,428** slimmed sidecars).

| Category Directory | Count | Asset Contents | Primary `compositing.mode` |
| :--- | ---: | :--- | :--- |
| `01_images_图片素材` | 292 | 92 nature + 32 everyday + 32 4-angle (8 rooms) + 16 daylight + 32 native 3:4 + 80 UI + 8 V1 | `direct_track` / `alpha_over` |
| `02_audio_音频素材` | 760 | 80 60s scores + 160 BGM + 36 ACE-Step instrumentals + 50 drums + 60 stingers + 70 ambiences + 300 SFX + 4 VO | `audio_bus` |
| `03_transitions_视频转场` | 140 | 80 screen-blend light leaks + 60 LumaMatte 60fps MP4s | `screen_blend` / `luma_matte` |
| `04_animations_动画特效` | 170 | 130 particle/weather VFX MP4s + 40 alpha WebMs | `screen_blend` / `alpha_over` |
| `05_3d_models_3D模型` | 420 | 105 glTF 2.0 `.glb`/`.obj`/`.mtl` + preview PNG sets | `3d_scene_import` / `direct_track` |
| `06_luts_and_templates_调色预设与分镜脚本` | 140 | 130 `.cube` 3D LUTs + 10 production playbooks | `lut3d_grade` / `reference_only` |
| `07_showcase_demo_成片样片` | 38 | 36 showcase demos + 2 flagship rehearsal masters (`demo_37`/`38`) MP4 | `reference_or_tool` |
| `08_broll_videos_动态自然空镜视频` | 252 | 244 nature/urban/native-3:4 B-Roll + 8 MPS MiniMax H3 MP4s | `direct_track` |
| `09_motion_backgrounds_动态循环背景视频` | 64 | 6s seamlessly looping abstract/cyber/ink-wash background MP4s | `direct_track` |
| `10_textures_and_mattes_质感底纹与遮罩` | 70 | 46 surface textures + 24 Luma matte PNGs | `luma_matte` / `overlay_blend` |
| `11_motion_graphics_动态包装与片头组件` | 52 | 36 broadcast package MP4s + 16 alpha WebMs | `screen_blend` / `alpha_over` |
| `12_subtitle_styles_and_presets_字幕样式与剪辑预设` | 117 | 49 `.ass` + 17 `.srt` + 50 `.json` (incl. 3:4 Xiaohongshu) + 1 MD | `subtitle_burn_in` / `subtitle_preset_spec` |
| `13_3d_turntables_3D模型动态旋转视频` | 64 | 48 360° prop turntable MP4s + 16 alpha WebMs | `screen_blend` / `alpha_over` |
| `14_vector_svg_and_icons_矢量装饰与图标组件` | 301 | 300 lossless ornament/HUD/chart SVGs + 1 overview PNG | `alpha_over` |
| `15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典` | 109 | 96 bilingual production playbooks (MD) + 13 JSON banks | `reference_only` / `manifest_recipe_json` |
| `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化` | 201 | 46 MPS JSON + 17 Py CLI + 54 Fusion + 46 XML + 36 JSX + 2 MD | `pipeline_tool` |
| `17_html5_webgl_motion_templates_交互式动态视觉模板` | 160 | 160 zero-CDN offline HTML5/WebGL export studios | `browser_render_export` |
| `18_matched_scene_pairs_同机位昼夜气象对照场景` | 32 | 16 pixel-aligned day/night/weather/season pairs (PNG) | `direct_track` |
| `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面` | 52 | 36 flat-lay/studio plates (PNG) + 16 looping studio MP4s | `direct_track` |
| `20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库` | 32 | 6 calibration charts + 2 sync leaders + 24 RGBA cinema mattes | `alpha_over` / `direct_track` |
| `21_cover_and_thumbnail_templates_高点击率封面模板与安全区` | 86 | Platform UI safe-zone masks + high-CTR cover RGBA PNGs (incl. 3:4) | `alpha_over` |
| `22_infographic_and_data_videos_数据图表与科普动效视频` | 84 | 56 explainer/finance data motion MP4s + 28 alpha WebMs | `screen_blend` / `alpha_over` |
| `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层` | 80 | 52 foreground bokeh PNGs + 12 MP4s + 16 alpha WebMs | `alpha_over` / `screen_blend` |
| `24_callout_and_kinetic_cards_动态信息卡与标注贴片` | 40 | 28 kinetic callout MP4s with synced SFX + 12 alpha WebMs | `screen_blend` / `alpha_over` |
| `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库` | 170 | 100 GLSL ES 3.00 shaders + 68 FFmpeg SH scripts + 2 indexes | `shader_post_fx` / `cli_filter_chain` |
| `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库` | 186 | 6 engine Py + 1 Schema + 1 synonym JSON + 124 recipes + 54 proofs | `pipeline_tool` / `direct_track` |
| `27_story_clue_inserts_短剧关键线索道具特写` | 32 | 32 short-drama clue/prop macro insert PNGs (9:16 & 16:9) | `direct_track` |
| `28_genre_sound_kits_and_mixes_分题材成套配乐混音包` | 48 | 16 kit manifests (JSON) + 32 `-20 LUFS` voice-pocket mixes | `audio_bed_voice_pocket` / `manifest_recipe_json` |
| `29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板` | 36 | 24 multi-screen/PiP frame MP4s + 12 alpha WebMs | `screen_blend` / `alpha_over` |
| `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡` | 32 | 19 chapter bumpers + 5 dual endcards + 8 alpha WebMs | `direct_track` / `alpha_over` |
| `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件` | 80 | 40 beat-grid JSONs + 40 audio-visual beat-sync transition MP4s | `screen_blend` / `beat_grid_recipe_json` / `beat_sync_grid_json` |
| `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设` | 48 | 24 camera/shake curve JSONs + 16 MP4s + 8 alpha WebMs | `camera_curve_json` / `screen_blend` / `alpha_over` |
| `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件` | 60 | 25 tension risers + 35 percussion loop stem WAVs | `audio_bus` |
| `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库` | 44 | 20 film grain/halation MP4s + 16 gate RGBA PNGs + 8 grade SHs | `alpha_over` / `overlay_blend` / `screen_blend` |
| `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包` | 44 | 28 golden 3s hook opener MP4s + 16 alpha countdown WebMs | `direct_track` / `alpha_over` |
| `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场` | 48 | 32 multi-space roomtones + 16 convolution reverb IR WAVs | `audio_bus` / `convolution_ir_wav` |
| `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层` | 44 | 24 sci-fi/tactical HUD MP4s + 20 alpha WebMs | `screen_blend` / `alpha_over` |
| `38_era_period_drama_sets_年代剧与民国古风实景空镜` | 56 | 24 period plates + 16 period 4-angle (4 rooms) PNGs + 16 B-Roll MP4s | `direct_track` |
| `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库` | 48 | 32 animated geometric wipe matte MP4s + 16 static matte PNGs | `luma_matte` |
| `40_ai_multitrack_score_stems_全编制四轨分轨配乐库` | 60 | 12 4-stem separated score packs (48 WAVs + 12 JSON manifests) | `audio_bus` / `manifest_recipe_json` |
| `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库` | 80 | 80 short-drama prop/door/teaware/action Foley WAVs | `audio_bus` |
| `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库` | 44 | 24 alpha lower-third WebMs + 20 screen-blend title plate MP4s | `alpha_over` / `screen_blend` |
| `43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库` | 140 | 112 standardized storyboard scripts (MD) + 28 shot-cue JSONs | `reference_only` / `manifest_recipe_json` |
| `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库` | 40 | 40 native `yuva420p` true-alpha optical/matte transition WebMs | `alpha_over` |
| `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库` | 50 | 50 sonic logos & channel mnemonic stinger WAVs | `audio_bus` |
| `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库` | 48 | 28 caption box RGBA PNGs + 20 animated alpha WebMs | `alpha_over` |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件` | 9 | 1 end-to-end regression CLI + 8 SLA/video/audio benchmark JSONs | `manifest_recipe_json` / `pipeline_tool` |
| `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库` | 72 | 48 voiceover pacing blueprints (MD) + 24 SSML prosody JSONs | `reference_only` / `manifest_recipe_json` |
| `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库` | 92 | 64 animated vector diagram SVGs + 28 Lottie keyframe JSONs | `alpha_over` / `manifest_recipe_json` |
| `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库` | 61 | 32 publish SOP MDs + 24 platform JSONs + 5 QC/inspect/transcode Py | `reference_only` / `manifest_recipe_json` / `pipeline_tool` |

---

## 4. Sidecar Contract & High-Frequency CLI Workflows

- **5,428 Slimmed Sidecars**: Deduplicated `path`/`semantic` fields, uniformly enriched with `license_tier`, `avoid_tags`, `mean_luma`, `color_temp`, `room_pack_id`/`camera_angle_role`/`sibling_angle_paths` (12 4-angle rooms), 24 `compositing.mode` values, `visual_cut_peak_sec`, `sync_peak_sec`, and safe viewports; `contains_people` (2) and `contains_vocals` (6) are filtered out by default.

```bash
export ROOT="${AI_VIDEO_VAULT_ROOT:-$PWD}"
export PY="${PYTHON_BIN:-python3}"
export ENG="$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"
export C50="$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库"

# 1) Portable health check, integration verify & hybrid semantic / multi-angle / 3:4 retrieval
$PY -B "$ROOT/scripts/vault_doctor.py"
$PY -B "$ROOT/scripts/install_global_integration.py" --verify
$PY -B "$ENG/ai_asset_retriever.py" --room-pack room_01 --with-meta
$PY -B "$ENG/ai_asset_retriever.py" --aspect 3:4 --luma-min 150 --top-k 8

# 2) Turnkey Director Autopilot 5-artifact bundle / MPS preflight / declarative render & NLE export
$PY -B "$ENG/ai_director_autopilot.py" --platform douyin_9x16 --room-pack room_01 --title "Midnight Briefing" --out-dir /tmp/ap_out --dry-run
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/comfyui_mps_h3_acestep_vault_producer.py" --dry-run --validate-against-8188
$PY -B "$ENG/ai_timeline_renderer.py" "$ENG/recipes/recipe_01.edit.json" --out /tmp/ai_final.mp4 --inspect-frames
$PY -B "$ENG/ai_nle_project_exporter.py" "$ENG/recipes/recipe_01.edit.json" --format all --out-dir /tmp/nle_out

# 3) 14-check regression suite (incl. ChromaDB neural smoke) + visual anti-occlusion QC + MCP 10-tool smoke test
$PY -B "$ROOT/47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py" --quick
$PY -B "$C50/ai_prepublish_qc_gate.py" /tmp/ai_final.mp4 --deep --visual-inspect --profile "$C50/pub_profile_01_douyin_9x16_1080p30.json"
$PY -B "$ROOT/mcp_server/test_mcp_stdio.py"
"$ROOT/.venv/bin/python" -B "$ROOT/scripts/chroma_search.py" "neon rain night" --aspect 9:16 --top-k 5 --json
```

---

## 5. Hard Rules & Asset Ingestion Verification Loop

1. **Zero Code-Drawn Characters (`video-character-guard`)**: Never use PIL/SVG/Canvas/HTML/Three.js/Manim/Remotion to draw humans, faces, or cartoon/animal characters.
2. **Mandatory Broadcast Encoding**: H.264 High `yuv420p` BT.709 TV `+faststart` (never `yuvj420p`); always place `-c:v libvpx-vp9` before `-i` when decoding alpha WebM; use `format=gbrp` `screen` for black-background screen blends; audio 48 kHz Stereo `-14 LUFS` / `-1.5 dBTP`.
3. **Read-Only Protection**: Never modify existing assets inside `01_`–`50_` during normal editing; write temporary outputs to `/tmp/`.
4. **Asset Ingestion Verification Loop (every step must exit `0`)**:

```bash
$PY -B "$ROOT/scripts/slim_and_normalize_sidecars.py" --apply
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" --strict
$PY -B "$ROOT/scripts/build_ai_catalog_index.py"
$PY -B "$ROOT/scripts/build_semantic_search_index.py"
"$ROOT/.venv/bin/python" -B "$ROOT/scripts/build_chroma_index.py"   # optional neural vector index for vault_neural_search
$PY -B "$ROOT/scripts/export_opensource_release.py" --manifest-only
$PY -B "$ROOT/scripts/build_final_manifest_and_gallery.py"
$PY -B "$ROOT/scripts/verify_assets.py"
```
