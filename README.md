# AI Video Vault — 50-Category AI-Native Video Production Asset Library

**English** | [简体中文](./README.zh-CN.md) | [Official Website & Live AI Search](https://sbraveyoung.github.io/ai-video-vault/)

> Strict zero-code-drawn characters (`video-character-guard`), default no-people / no-vocals safety gate, 100% deterministic verification: **50 contiguous categories (`01_`–`50_`, 0 gaps) · 5,428 primary assets + 5,428 1:1 `.meta.json` sidecars (10,856 files total · 7.68 GB)**.
> Built for **AI Editing Agents (Antigravity / Claude Code / Codex / Cursor) · Jianying (CapCut) · Premiere Pro · Final Cut Pro · DaVinci Resolve · After Effects · Blender · ComfyUI (Apple Silicon MPS) · OBS · Seedance · Veo · MiniMax H3 · LTX-2.5**.

- Official Website & Browser-Local 5,428-Asset AI Semantic Search (GitHub Pages):
  https://sbraveyoung.github.io/ai-video-vault/
- GitHub Repository:
  https://github.com/sbraveyoung/ai-video-vault
- GitHub Releases `v1.2.0` (`85.8 MiB` Starter Pack & 1080p Launch Teasers):
  https://github.com/sbraveyoung/ai-video-vault/releases/tag/v1.2.0
- GitHub Releases `v1.1.0` (40 SHA-256 verified full-category binary media shards):
  https://github.com/sbraveyoung/ai-video-vault/releases/tag/v1.1.0

![AI Video Vault 15s Workflow Demo](./docs/assets/demo_preview.gif)

![50-Category AI Video Vault Overview](./preview_hub/overview.png)

## Try Live Browser-Local AI Semantic Search (Zero Setup)

Search all **5,428 assets** directly in your browser with zero backend and zero API keys on the live GitHub Pages app:

- Live Interactive Explorer & Semantic Search:
  https://sbraveyoung.github.io/ai-video-vault/

Powered by **Instant Hybrid Search** (bilingual token + 238 concept clusters + aspect/category/compositing filters) and optional **Browser-Local Neural Search** (Transformers.js multilingual MiniLM + 2.0 MB int8 quantized vector matrix `neural_embeddings_q8.bin` running 100% client-side).

## Quick Start (30 Seconds with 85.8 MiB Starter Pack)

This Git repository uses a **lightweight code + sidecar + semantic index architecture** (`< 45 MB` clone includes all engines, recipes, documentation, and all `5,428` `.meta.json` sidecars). Start in **30 seconds** with the **`85.8 MiB` Starter Pack (`52` curated assets across `13` categories, `v1.2.0`)**, or pull workflow presets and full category shards (`40` SHA-256 verified shards on `v1.1.0`) on demand:

```bash
# 1) Clone the lightweight core repository (~40 MB, incl. all 5,428 sidecars, indexes, MCP server & editing engine)
git clone https://github.com/sbraveyoung/ai-video-vault.git
cd ai-video-vault

# 2) #1 Recommended: Pull the 85.8 MiB Starter Pack (52 curated assets, 30-second onboarding, v1.2.0)
python3 scripts/fetch_media_shards.py --preset starter --pull

# Or pull curated workflow bundles / all 40 full-category shards (~7.7 GB, v1.1.0) on demand:
python3 scripts/fetch_media_shards.py --list
python3 scripts/fetch_media_shards.py --preset drama9x16 --pull      # 9:16 vertical short-drama & suspense pack
python3 scripts/fetch_media_shards.py --preset xhs34 --pull          # 3:4 Xiaohongshu lifestyle & product pack
python3 scripts/fetch_media_shards.py --preset explainer16x9 --pull  # 16:9 explainer, chart & documentary pack
python3 scripts/fetch_media_shards.py --category all --pull          # Full 40-shard media vault (~7.7 GB)

# 3) Run environment diagnostics & hybrid semantic search
python3 scripts/vault_doctor.py
python3 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_asset_retriever.py --query "neon rain night" --aspect 9:16 --top-k 5
```

## 3 Integration Pathways

1. **MCP Protocol & Modular Skills (Recommended for AI Agents)**:
   - Zero-dependency JSON-RPC 2.0 stdio server: `mcp_server/ai_video_vault_mcp.py` (see [`mcp_server/README.md`](./mcp_server/README.md) and `mcp_server/mcp_config_example.json`), exposing **10 Tools** (`vault_doctor`, `search_assets`, `vault_neural_search`, `get_asset_sidecar`, `validate_timeline`, `render_timeline`, `compile_voice_timeline`, `export_nle_project`, `run_prepublish_qc`, `run_director_autopilot`) and **3 Resources** (`vault://manual/agents`, `vault://manual/spec`, `vault://index/router`).
   - 6 modular production style skills (`skills/*/SKILL.md`) plus an optional macOS installer (`scripts/install_global_integration.py`) for global skill symlinks, MCP client configs, and an optional background preview LaunchAgent.
2. **CLI Engine, Dual Semantic Search & Director Autopilot (Python Pipelines)**:
   - **Dual Retrieval**: `26_/ai_asset_retriever.py` (exact terms + 238 bilingual concept clusters + 128-d offline SVD `ai_semantic_index.npz`, `<50ms`) paired with an isolated repo-local `.venv` ChromaDB + multilingual MiniLM cross-lingual neural index (`scripts/chroma_search.py`, `<100ms` via warm local `/api/neural_search` worker with automatic `.venv` fallback).
   - **Turnkey Director Autopilot**: `26_/ai_director_autopilot.py` generates a complete 5-artifact offline bundle for `douyin_9x16`, `xiaohongshu_3x4`, `wechat_16x9`, and `bilibili_16x9` (timeline + subtitles, EBU R128 master + `.receipt.json` provenance receipt, `50_` visual anti-occlusion QC report, multi-NLE handoff projects, and platform cover + manifest).
3. **Multi-NLE Handoff (Professional Editors & Teams)**:
   - `26_/ai_nle_project_exporter.py` and `16_/tools/auto_jianying_draft_builder.py --from-edit-json` losslessly export **Jianying Pro / CapCut drafts** (`draft_content.json`), **FCPXML 1.10**, and **OpenTimelineIO (`.otio`)** projects hydrated directly from `.meta.json` sidecars.

## Local Preview Hub (Optional Local Server)

Start the zero-dependency local interactive preview, 3D `.glb` viewer, `.meta.json` sidecar inspector, and search server on your machine:

```bash
python3 preview_hub/server.py
```

Once the server is running locally, open `http://127.0.0.1:18920` in your browser (local-only after starting `preview_hub/server.py`; supports HTTP 206 Range media streaming, 3D orbit controls, `/api/search`, and warm `/api/neural_search`).

## Flagship Offline Production Rehearsal

- Full Rehearsal Report & exact reproduction commands: [`examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md`](./examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md)
- Four-Act Storyboard Brief: [`examples/showcase_rehearsal_v1/script_brief.md`](./examples/showcase_rehearsal_v1/script_brief.md)
- Archived Dual-Platform Masters (`07_showcase_demo_成片样片/`): `demo_37_autopilot_rehearsal_9x16_midnight_neon.mp4` (Douyin 9:16, `-14.0 LUFS`, 26 PASS / 0 FAIL) and `demo_38_autopilot_rehearsal_16x9_midnight_neon.mp4` (WeChat Channels / Bilibili 16:9, `-16.3 LUFS`, 26 PASS / 0 FAIL), with all lightweight timelines, subtitles, QC reports, `.receipt.json` provenance receipts, and Jianying/FCPXML/OTIO handoff projects committed directly in Git.

## Bilingual Documentation, Contributing & Launch Kit

- **README**: English ([`README.md`](./README.md)) · 简体中文 ([`README.zh-CN.md`](./README.zh-CN.md))
- **AI Agent Operating Manual**: English ([`docs/en/AGENTS.md`](./docs/en/AGENTS.md)) · 简体中文 ([`AGENTS.md`](./AGENTS.md) / [`docs/zh-CN/AGENTS.md`](./docs/zh-CN/AGENTS.md))
- **Claude Code Quick Bridge**: English ([`docs/en/CLAUDE.md`](./docs/en/CLAUDE.md)) · 简体中文 ([`CLAUDE.md`](./CLAUDE.md))
- **Integration & Compositing Spec**: English ([`docs/en/AI_EDITOR_INTEGRATION_SPEC.md`](./docs/en/AI_EDITOR_INTEGRATION_SPEC.md)) · 简体中文 ([`AI_EDITOR_INTEGRATION_SPEC.md`](./AI_EDITOR_INTEGRATION_SPEC.md))
- **MCP Server Setup Guide**: English ([`mcp_server/README.md`](./mcp_server/README.md)) · 简体中文 ([`mcp_server/README.zh-CN.md`](./mcp_server/README.zh-CN.md))
- **Community & Governance**: [`CONTRIBUTING.md`](./CONTRIBUTING.md) · [`docs/zh-CN/CONTRIBUTING.md`](./docs/zh-CN/CONTRIBUTING.md) · [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md) · [`SECURITY.md`](./SECURITY.md)
- **Open-Source Launch Playbook**: [`docs/launch/LAUNCH_PLAYBOOK.md`](./docs/launch/LAUNCH_PLAYBOOK.md)
- **License & Core Indexes**: [`LICENSE`](./LICENSE) · `starter_pack_manifest.json` · `media_shards_manifest.json` · `ai_catalog_index.jsonl` (5,428 lines) · `ai_tag_router.json` · `ai_semantic_index.npz` (128-d SVD) · `.chroma/` (neural vector index)

## Complete 50-Category Asset Index (`01_`–`50_`)

| Category Directory | Primary Assets | Core Contents & Highlights |
| :--- | ---: | :--- |
| `01_images_图片素材/` | **292** | 92 people-free nature plates + 32 everyday drama sets + 32 modern 4-angle multi-cam sets (8 rooms) + 16 bright daylight sets + 32 native 3:4 Xiaohongshu plates + 80 RGBA transparent UI overlays + 8 V1 |
| `02_audio_音频素材/` | **760** | 80 60s full-length scores (WAV+MP3) + 160 looping BGM tracks (WAV+MP3) + 36 ACE-Step v1 3.5B instrumental scores (18 tracks WAV+MP3) + 50 beat-sync drum loops + 60 stingers/logos + 70 ambiences + 300 SFX + 4 VO |
| `03_transitions_视频转场/` | **140** | 80 screen-blend optical light leaks + 60 LumaMatte wipe transitions (60fps H.264, with measured `visual_cut_peak_sec`) |
| `04_animations_动画特效/` | **170** | 130 60fps snow/rain/sakura/light-beam/particle/fire VFX MP4s + 40 native `yuva420p` alpha WebMs |
| `05_3d_models_3D模型/` | **420** | 105 complete glTF 2.0 `.glb` + `.obj`/`.mtl` + HD `_preview.png` props (built-in 360° interactive preview) |
| `06_luts_and_templates_调色预设与分镜脚本/` | **140** | 130 `33×33×33` `.cube` cinematic & LOG-conversion 3D LUTs (all verified via `ffmpeg lut3d`) + 10 production playbooks |
| `07_showcase_demo_成片样片/` | **38** | 36 9:16 & 16:9 assembled showcase demos + 2 Autopilot flagship rehearsal masters (`demo_37`/`demo_38`, 48kHz R128 mastered) |
| `08_broll_videos_动态自然空镜视频/` | **252** | 244 nature/timelapse/urban/everyday/native-3:4 stereo B-Roll clips + 8 Apple Silicon MPS MiniMax H3 B-Roll clips (zero people, zero vocals) |
| `09_motion_backgrounds_动态循环背景视频/` | **64** | 64 6s seamlessly looping abstract/ink-wash/cyberpunk/nebula motion background MP4s |
| `10_textures_and_mattes_质感底纹与遮罩/` | **70** | 46 film-grain/paper/metallic surface textures + 24 split-screen/ink-reveal Luma matte PNGs |
| `11_motion_graphics_动态包装与片头组件/` | **52** | 36 countdown/lower-third/spectrum/HUD broadcast motion graphic MP4s + 16 native alpha WebMs |
| `12_subtitle_styles_and_presets_字幕样式与剪辑预设/` | **117** | 49 `.ass` + 17 `.srt` + 50 `.json` Douyin/period/cyber/finance/documentary & native 3:4 Xiaohongshu subtitle presets |
| `13_3d_turntables_3D模型动态旋转视频/` | **64** | 48 1080×1080 360° floating prop seamless turntable MP4s + 16 native alpha WebMs |
| `14_vector_svg_and_icons_矢量装饰与图标组件/` | **301** | 300 lossless vector ornament/HUD/chart/map/badge SVGs + 1 contact-sheet overview PNG |
| `15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典/` | **109** | 96 bilingual AI prompt & storyboard playbooks (MD) + 13 structured JSON asset banks (incl. 100-episode blueprints) |
| `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/` | **201** | 46 Mac MPS ComfyUI JSONs + 17 Python CLIs (incl. MPS H3/ACE-Step preflight producer) + 54 Fusion macros + 46 XMLs + 36 AE JSX + 2 guides |
| `17_html5_webgl_motion_templates_交互式动态视觉模板/` | **160** | 160 zero-CDN offline HTML5/WebGL/Canvas motion studios (live tuning & WebM/PNG/WAV/SRT export) |
| `18_matched_scene_pairs_同机位昼夜气象对照场景/` | **32** | 16 pixel-aligned same-camera day/night, weather & seasonal matched scene pairs (32 PNGs, for I2V/FL2V) |
| `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/` | **52** | 36 PBR tabletop flat-lay & virtual studio plates (PNG) + 16 6s looping virtual studio MP4s |
| `20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库/` | **32** | 6 color/sharpness calibration charts + 2 1kHz sync countdown leader MP4s + 24 cinema aspect-ratio matte RGBA PNGs |
| `21_cover_and_thumbnail_templates_高点击率封面模板与安全区/` | **86** | 86 Douyin/WeChat Channels/Xiaohongshu (incl. native 3:4)/Bilibili platform UI safe-zone masks & high-CTR cover templates (RGBA PNG) |
| `22_infographic_and_data_videos_数据图表与科普动效视频/` | **84** | 56 bar/line/ring/route/countdown explainer & finance infographic MP4s + 28 native alpha WebMs |
| `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/` | **80** | 52 foreground bamboo/sakura/bokeh framing RGBA PNGs + 12 MP4s + 16 alpha WebM optical lens layers |
| `24_callout_and_kinetic_cards_动态信息卡与标注贴片/` | **40** | 28 step/rating/CTA kinetic callout card MP4s with synced UI SFX + 12 alpha WebMs |
| `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/` | **170** | 100 GLSL ES 3.00 fragment shaders + 68 macOS-ready FFmpeg filter shell scripts + 2 indexes |
| `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/` | **186** | 6 Python engine CLIs (`ai_director_autopilot`, retriever, renderer, voice compiler, multi-NLE exporter) + 1 Schema + 1 synonym bank + 124 recipes + 54 rendered proofs |
| `27_story_clue_inserts_短剧关键线索道具特写/` | **32** | 32 short-drama key evidence/clue/prop macro insert PNGs (9:16 & 16:9, zero people) |
| `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/` | **48** | 16 genre-matched sound kit manifests (JSON) + 32 `-20 LUFS` pre-carved voice-pocket music beds (WAV+MP3) |
| `29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板/` | **36** | 24 dual/triple/quad multi-screen & PiP frame MP4s + 12 alpha WebMs (with exact `slot_bboxes_px`) |
| `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/` | **32** | 19 chapter bumper cards + 5 dual-window endcards (MP4) + 8 alpha WebMs (with `text_safe_bbox_px`) |
| `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/` | **80** | 40 BPM beat-sync cut-point grid JSONs + 40 audio-visual beat-synced transition kit MP4s |
| `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/` | **48** | 24 camera movement & handheld shake curve JSONs + 16 motion reference MP4s + 8 alpha WebMs |
| `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/` | **60** | 25 tension riser WAVs + 35 percussion loop stem WAVs (48kHz stereo) |
| `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/` | **44** | 20 65mm/35mm/16mm film grain & halation MP4s + 16 film gate weave RGBA PNGs + 8 grading shell scripts |
| `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/` | **44** | 28 golden 3-second hook opener MP4s + 16 native alpha countdown WebMs |
| `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/` | **48** | 32 multi-space indoor/outdoor roomtone soundscapes + 16 convolution reverb impulse response (IR) WAVs (for `afir`) |
| `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/` | **44** | 24 sci-fi/tactical HUD reticle & timeline overlay MP4s + 20 alpha WebMs |
| `38_era_period_drama_sets_年代剧与民国古风实景空镜/` | **56** | 24 Republican-era/period/classical Eastern real-scene plates + 16 period 4-angle multi-cam PNGs (4 rooms) + 16 period drama B-Roll MP4s |
| `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/` | **48** | 32 animated geometric split-screen & wipe matte MP4s + 16 static Luma matte PNGs |
| `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/` | **60** | 12 full-arrangement 4-stem separated score packs (48 stem WAVs + 12 mix manifest JSONs) |
| `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/` | **80** | 80 high-frequency short-drama prop/door/teaware/footstep/action Foley WAVs (with `sync_peak_sec`) |
| `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/` | **44** | 24 native alpha broadcast lower-third WebMs + 20 screen-blend title plate MP4s |
| `43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/` | **140** | 112 standardized short-drama & mid-form explainer storyboard scripts (MD) + 28 structured shot-cue JSONs |
| `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/` | **40** | 40 native `yuva420p` true-alpha optical & matte transition WebMs (direct alpha overlay, zero keying) |
| `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/` | **50** | 50 sonic logos & channel mnemonic stinger WAVs (48kHz stereo) |
| `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/` | **48** | 28 people-free info bubble & pull-quote card RGBA PNGs + 20 animated alpha WebMs |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/` | **9** | 1 end-to-end AI editor regression suite CLI + 8 retrieval SLA/video/audio/continuity benchmark JSONs |
| `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/` | **72** | 48 voiceover pacing & breath-pause blueprint MDs + 24 SSML prosody cue JSONs |
| `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/` | **92** | 64 animated vector explainer diagram SVGs + 28 Lottie keyframe spec JSONs |
| `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/` | **61** | 32 multi-platform publish SOP MDs + 24 `pub_profile_*.json` delivery specs + 5 QC/visual-inspector/transcode/cover CLIs |

## Offline Studios, Shaders & End-to-End Regression Suite

- **Offline HTML5 Studios & Shaders**: `17_` ships 160 zero-CDN offline HTML5/WebGL studios with live browser tuning and WebM/PNG/WAV/SRT export; `25_` ships 100 GLSL ES 3.00 fragment shaders and 68 executable FFmpeg filter scripts; all `.meta.json` sidecars are normalized with `license_tier` and `avoid_tags`.
- **14-Check Deterministic Regression & QC**: Run `47_/run_ai_editor_regression.py --quick`, `50_/ai_prepublish_qc_gate.py --deep --visual-inspect`, `scripts/verify_assets.py`, and `mcp_server/test_mcp_stdio.py` to validate full pipeline integrity.
