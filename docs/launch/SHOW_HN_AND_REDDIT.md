# Show HN & Reddit Launch Copy Pack

Ready-to-post technical copy tailored to the exact culture and moderation rules of Hacker News and four target subreddits. Every claim is grounded in verified repository metrics.

- Official Website (with browser-local AI semantic search):
  https://sbraveyoung.github.io/ai-video-vault/
- GitHub Repository:
  https://github.com/sbraveyoung/ai-video-vault
- Releases (`v1.2.0` starter pack + 40 SHA-256 shards):
  https://github.com/sbraveyoung/ai-video-vault/releases

---

## 1. Hacker News — `Show HN`

### Title (76 chars — within HN 80-char limit)
```text
Show HN: AI Video Vault – 5,428 local video assets + stdlib MCP edit engine
```

### URL Field
```text
https://github.com/sbraveyoung/ai-video-vault
```

### First Comment (Post immediately after submitting; concise, engineering-first)
```text
Hi HN, I built AI Video Vault after repeatedly hitting the same wall when wiring coding agents (Claude Code, Cursor, Codex) to FFmpeg: agents can write filter_complex graphs, but they have no structured media library to pull from, constantly hallucinate file paths or blend modes, produce broken color spaces (yuvj420p), or fail platform loudness/safe-zone checks.

So I treated video production assets like a deterministic, queryable local database + rendering runtime:

- 50 contiguous categories (01_-50_), 5,428 primary assets, each paired 1:1 with a normalized `.meta.json` sidecar (10,856 files total). Sidecars declare exact `compositing.mode` (24 modes like `screen_blend`, `alpha_over`, `luma_matte`, `lut3d_grade`, `audio_bus`), measured `mean_luma`, `color_temp`, `visual_cut_peak_sec`, `sync_peak_sec`, `slot_bboxes_px`, `license_tier`, and `contains_people` / `contains_vocals` booleans.
- Lightweight Git + SHA-256 shards: cloning the repo is ~25 MB (all engines, MCP server, indexes, 5,428 sidecars, 130 `.cube` LUTs, 100 GLSL shaders, 160 offline HTML5/WebGL motion studios, ComfyUI JSONs). Heavy binaries (7.29 GB compressed / 7.68 GB unpacked across 40 shards) are fetched on demand with `scripts/fetch_media_shards.py` — or grab a ~100-140 MB `--preset starter` pack in ~30 seconds to render immediately.
- Zero-dependency Python stdlib MCP server (`mcp_server/ai_video_vault_mcp.py`): exposes 10 tools (`vault_doctor`, `search_assets`, `vault_neural_search`, `get_asset_sidecar`, `validate_timeline`, `render_timeline`, `compile_voice_timeline`, `export_nle_project`, `run_prepublish_qc`, `run_director_autopilot`) and 3 resources, with path confinement inside `AI_VIDEO_VAULT_ROOT`.
- Three ways to search, all local-first and zero-telemetry:
  1. `<50ms` offline hybrid SVD retrieval (`ai_semantic_index.npz` + 238 bilingual concept clusters).
  2. `<50ms` warm local ChromaDB + multilingual MiniLM neural search (isolated in `.venv`).
  3. Zero-install browser-local AI semantic search (`Transformers.js`) right on the GitHub Pages site: https://sbraveyoung.github.io/ai-video-vault/
- Multi-NLE handoff + QC: renders H.264 High `yuv420p` BT.709 TV + 48 kHz `-14 LUFS` EBU R128 masters with `.receipt.json` provenance receipts, runs a 24-profile pre-publish QC gate + visual anti-occlusion inspector, and losslessly exports to Jianying/CapCut, FCPXML 1.10, and OpenTimelineIO (`.otio`).

Licensing is explicit per file in `.meta.json`: MIT for all code/engines/shaders/workflows/studios/sidecars, CC0 1.0 for procedurally synthesized media/LUTs/SFX/transitions/3D props, and a clearly tagged `AI-Generated-NanoBanana3` tier for AI-generated still plates. Search defaults to `contains_people: false` and `contains_vocals: false`, and a strict `video-character-guard` rule forbids code-drawn characters.

Quick 30-second test:
  git clone https://github.com/sbraveyoung/ai-video-vault.git && cd ai-video-vault
  python3 scripts/fetch_media_shards.py --preset starter --pull
  python3 scripts/vault_doctor.py
  python3 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_asset_retriever.py --query "neon rain night" --aspect 9:16 --top-k 5

Happy to answer questions about the sidecar schema, FFmpeg filter_complex generation, Tar Slip / path confinement choices, or running Transformers.js indexing cleanly on static GitHub Pages.
```

---

## 2. `r/LocalLLaMA`

*Culture note: Loves 100% local-first engineering, zero telemetry, offline vector search, Apple Silicon / local GPU setups, and honest architectural trade-offs. Avoid marketing fluff.*

### Title
```text
Open-sourced a 100% local-first AI video asset vault & MCP editing engine (5,428 assets, offline SVD + ChromaDB + browser-local Transformers.js search, zero API keys)
```

### Body
```text
If you run local coding/agent stacks (or Apple Silicon ComfyUI workflows) and want agents to assemble, grade, mix, and QC real videos completely offline without cloud stock APIs or SaaS credit burn, I just open-sourced **AI Video Vault** (`v1.2.0`).

**GitHub**: https://github.com/sbraveyoung/ai-video-vault
**Try browser-local AI semantic search (Transformers.js, no install)**: https://sbraveyoung.github.io/ai-video-vault/

### What's actually inside (local-first, zero telemetry)
- **50 categories (`01_`–`50_`), 5,428 primary assets + 5,428 1:1 `.meta.json` sidecars** (10,856 files total): B-Roll, 60fps screen-blend & true-alpha `yuva420p` WebM transitions, 300+ SFX & Foley WAVs, 4-stem separated scores, convolution reverb IRs, 130 `33x33x33` `.cube` LUTs, 100 GLSL shaders, 160 zero-CDN HTML5/WebGL motion studios, 105 glTF `.glb` 3D props, 46 Mac MPS ComfyUI workflows, and 24 platform QC profiles.
- **No giant Git clone**: The Git repo itself is **~25 MB** (all code, engines, 5,428 sidecars, and search indexes). Heavy binaries (`7.29 GB` across 40 SHA-256 verified shards, `7.68 GB` unpacked) are pulled on demand via `scripts/fetch_media_shards.py`. A `--preset starter` flag pulls a **~100–140 MB** sample set in ~30 seconds so you can test the full render/QC/NLE pipeline immediately.
- **Dual offline search (<50ms)**:
  - Lightweight NumPy/SVD hybrid retriever (`ai_semantic_index.npz` + 238 bilingual concept clusters) with zero ML runtime needed (`<50ms`).
  - Optional isolated `.venv` ChromaDB + multilingual MiniLM neural search (`<50ms` warm via local `127.0.0.1:18920/api/neural_search`).
  - Plus static `Transformers.js` semantic search directly in the browser on GitHub Pages.
- **Zero-dependency stdlib MCP server**: 10 tools + 3 resources over stdio, path-confined to `AI_VIDEO_VAULT_ROOT`, defaulting to `no_people=true, no_vocals=true`. Works with any MCP client (Claude Code, Cursor, Codex, local agent runners).
- **Deterministic FFmpeg + NLE export**: Enforces H.264 High `yuv420p` BT.709 TV + `-14 LUFS` EBU R128 mastering, writes `.receipt.json` provenance receipts, and exports editable timelines to **FCPXML 1.10**, **OpenTimelineIO (`.otio`)**, and **Jianying/CapCut**.

### 30-second local spin-up
```bash
git clone https://github.com/sbraveyoung/ai-video-vault.git
cd ai-video-vault
python3 scripts/fetch_media_shards.py --preset starter --pull
python3 scripts/vault_doctor.py
```

Licensing is separated cleanly per sidecar (`MIT-Code-And-Docs`, `CC0-1.0-Procedural`, and clearly labeled `AI-Generated-NanoBanana3` still plates). Feedback on Linux/Windows portability and local LLM tool-calling reliability is very welcome.
```

---

## 3. `r/ClaudeAI`

*Culture note: Practical Claude Code / MCP workflows, clean JSON config snippets, real examples of how MCP tools + skills solve a concrete agent pain point.*

### Title
```text
I built a zero-dependency MCP server + 6 skills giving Claude Code 5,428 local video assets, deterministic FFmpeg rendering, QC, and FCPXML/OTIO/CapCut export
```

### Body
```text
One problem I kept running into with Claude Code on video tasks: Claude is great at reasoning about pacing and FFmpeg filter graphs, but when it has to inspect a messy folder of raw media it burns context window running `ls`/`ffprobe` and still guesses wrong on alpha channels, black-background screen blends, or subtitle safe zones.

To fix that, I built **AI Video Vault** — an open-source 50-category local asset library (`5,428` assets) where every file has a structured 1:1 `.meta.json` sidecar, exposed through a pure Python stdlib MCP server and 6 modular skills.

**Repo**: https://github.com/sbraveyoung/ai-video-vault
**Live Browser AI Search (Transformers.js)**: https://sbraveyoung.github.io/ai-video-vault/

### Why MCP + `.meta.json` sidecars work well with Claude
Instead of scanning directories or reading binary files, Claude calls **10 MCP tools** and **3 MCP resources** (`vault://manual/agents`, `vault://manual/spec`, `vault://index/router`):

1. `vault_doctor` — checks Python, FFmpeg/ffprobe filters, and index health.
2. `search_assets` — `<50ms` offline hybrid SVD search with filters for aspect (`9:16`, `16:9`, `3:4`, `1:1`), `mean_luma`, `color_temp`, BPM, `compositing_mode`, and room-pack multi-cam angles (defaults to `no_people=true, no_vocals=true`).
3. `vault_neural_search` — `<50ms` warm cross-lingual ChromaDB + MiniLM vector search.
4. `get_asset_sidecar` — path-confined lookup of exact `compositing.mode`, `visual_cut_peak_sec`, `sync_peak_sec`, `slot_bboxes_px`, and `license_tier`.
5. `validate_timeline` — verifies asset existence, safety flags, and FFmpeg graph dry-run before rendering.
6. `render_timeline` — renders BT.709 `yuv420p` H.264 + 48 kHz AAC + `.receipt.json` provenance receipt.
7. `compile_voice_timeline` — compiles voiceover audio + script (with optional `36_` convolution reverb IR) into `.edit.json` + `.ass`.
8. `export_nle_project` — exports editable Jianying/CapCut drafts, FCPXML 1.10, and OpenTimelineIO (`.otio`).
9. `run_prepublish_qc` — audits against 24 platform profiles + visual anti-occlusion check.
10. `run_director_autopilot` — generates a 5-artifact offline production bundle in one call.

### 30-second Claude Code setup
```bash
git clone https://github.com/sbraveyoung/ai-video-vault.git
cd ai-video-vault
python3 scripts/fetch_media_shards.py --preset starter --pull   # ~100-140 MB starter pack

claude mcp add ai-video-vault \
  -e AI_VIDEO_VAULT_ROOT="$PWD" \
  -- python3 -B "$PWD/mcp_server/ai_video_vault_mcp.py"
```

The core repo clone is only **~25 MB** (all 5,428 sidecars, 130 LUTs, 100 GLSL shaders, 160 offline HTML5 motion studios, MCP server, and 6 skills); the full 40-shard binary media vault (`7.29 GB` compressed / `7.68 GB` unpacked) is pulled selectively on demand with SHA-256 verification.

Curious how others are structuring MCP servers for multimedia pipelines — especially around keeping tool responses compact enough not to bloat Claude's context.
```

---

## 4. `r/comfyui`

*Culture note: Appreciates concrete workflows, Apple Silicon MPS compatibility, I2V/FL2V consistency assets, LUTs, and zero-bloat local tooling.*

### Title
```text
Open-sourced 46 Apple Silicon MPS ComfyUI workflows + 16 same-camera matched scene pairs (for I2V/FL2V) + 130 verified .cube LUTs in a 50-category local video vault
```

### Body
```text
While building local video pipelines on Apple Silicon (MPS), I kept needing two things alongside ComfyUI: clean reference plates for I2V/FL2V continuity (without random people or watermarks) and deterministic post-processing assets (LUTs, film grain, alpha transitions, Foley, and FFmpeg R128 mastering) to finish clips into real edits.

I packaged everything into an open-source repo (**AI Video Vault**, MIT + CC0-1.0 + tagged AI-generated plates):

- **GitHub**: https://github.com/sbraveyoung/ai-video-vault
- **Browse all 50 categories + browser-local AI search**: https://sbraveyoung.github.io/ai-video-vault/

### Parts most useful for ComfyUI users
- **`16_comfyui_and_automation_workflows/`**: 46 Mac MPS ComfyUI workflow JSONs + an MPS H3/ACE-Step preflight producer CLI (`comfyui_mps_h3_acestep_vault_producer.py`) that defaults to safe read-only `--dry-run --validate-against-8188` against your local ComfyUI instance.
- **`18_matched_scene_pairs/`**: 16 pixel-aligned same-camera scene pairs (32 PNGs — day/night, clear/rain, seasonal) designed specifically for I2V / First-Last-Frame (FL2V) transitions.
- **`01_images/` & `38_era_period_drama_sets/`**: 12 complete 4-angle multi-cam room packs (`room_01`–`room_12`, 8 modern + 4 period/classical) with `room_pack_id`, `camera_angle_role`, and `sibling_angle_paths` linked in `.meta.json` sidecars for multi-shot consistency.
- **`06_luts_and_templates/`**: 130 `33x33x33` `.cube` 3D LUTs (all verified via `ffmpeg lut3d`).
- **`34_ai_film_grain_halations_and_gate_weaves/` & `44_ai_optical_transitions_alpha_webm/`**: 65mm/35mm/16mm grain/halation overlays and 40 native `yuva420p` true-alpha transitions.
- **`02_audio/` & `08_broll_videos/`**: Includes 18 ACE-Step v1 3.5B instrumental scores (WAV+MP3) and 8 MPS MiniMax H3 B-Roll clips, all people-free and vocal-free by default.

### Pull only the categories you want (no need to download all 7.68 GB)
The Git clone is **~25 MB** (all ComfyUI JSONs, LUTs, shaders, and 5,428 `.meta.json` sidecars are already included). Pull just the binary shards you want with SHA-256 verification:

```bash
git clone https://github.com/sbraveyoung/ai-video-vault.git
cd ai-video-vault
python3 scripts/fetch_media_shards.py --preset starter --pull       # ~100-140 MB starter pack
python3 scripts/fetch_media_shards.py --category 18,34,44 --pull    # Or pick exact categories
```

If anyone wants to contribute tested CUDA or ComfyUI workflow JSONs or custom LUTs, there is a structured Asset Contribution template in the repo.
```

---

## 5. `r/videoediting`

*Culture note: Strictly skeptical of AI hype and spam. Respects editors' craft, clean technical specs (BT.709, true alpha, 48kHz WAV, EBU R128, FCPXML/OTIO/CapCut compatibility), and genuinely free CC0/MIT assets. Keep AI mentions strictly secondary and utilitarian.*

### Title
```text
[Resource] Open-source library of 130 verified .cube LUTs, 40 native alpha WebM transitions, 300+ 48kHz Foley/SFX, 100 GLSL shaders & FCPXML/OTIO/CapCut templates (MIT / CC0)
```

### Body
```text
Sharing an open-source production asset pack and FFmpeg/NLE utility kit I put together over the last several months. Even if you never touch automated scripting, a large chunk of the library is drop-in CC0 / MIT post-production material built to strict broadcast specs.

- **Browse & search in browser (no account/login, runs locally via WebAssembly)**: https://sbraveyoung.github.io/ai-video-vault/
- **GitHub Repository**: https://github.com/sbraveyoung/ai-video-vault

### Drop-in assets useful for Resolve / Premiere / FCP / CapCut editors
- **130 `33x33x33` `.cube` 3D LUTs** (`06_`): Cinematic looks and LOG conversion curves, every file verified against `ffmpeg lut3d` (CC0 1.0).
- **40 True-Alpha Optical & Matte Transitions** (`44_`): Native VP9 `yuva420p` alpha WebMs — direct overlay with no keying required, plus 80 screen-blend optical light leaks and 60 Luma matte wipes (`03_`, 60fps H.264 High `yuv420p` BT.709 TV).
- **Audio Library (`02_`, `28_`, `33_`, `36_`, `40_`, `41_`, `45_`)**: 48 kHz Stereo WAVs including 300+ SFX & prop Foley hits (with measured transient peak timestamps), 16 convolution reverb impulse responses (IR WAVs), 12 four-stem separated music packs, 32 `-20 LUFS` pre-carved voice-pocket music beds, tension risers, and 50 sonic logos.
- **160 Offline HTML5/WebGL Motion Graphic Studios (`17_`) + 100 GLSL Shaders (`25_`)**: Zero-CDN local browser tools that export WebM/PNG/WAV/SRT directly (lower thirds, data charts, HUDs, countdowns).
- **Platform Safe Zones & QC (`20_`, `21_`, `50_`)**: Calibration charts, cinema aspect mattes, 86 UI safe-zone overlays (9:16, 16:9, 3:4), and a CLI pre-publish QC checker for `-14 LUFS` / `-1.5 dBTP` EBU R128 loudness and codec compliance.
- **NLE Project Interop (`16_`, `26_`)**: Includes 54 Fusion macros, 46 NLE XMLs, 36 AE JSX scripts, and exporters for **FCPXML 1.10**, **OpenTimelineIO (`.otio`)**, and **Jianying/CapCut drafts**.

### Download only what you need
Cloning the repo (`~25 MB`) immediately gives you all 130 `.cube` LUTs, 100 GLSL shaders, 160 HTML5 studios, NLE macros/XML/JSX, and full metadata. Heavy binary media (`7.29 GB` compressed across 40 SHA-256 shards) is optional and downloaded per category:

```bash
git clone https://github.com/sbraveyoung/ai-video-vault.git
cd ai-video-vault
python3 scripts/fetch_media_shards.py --list
python3 scripts/fetch_media_shards.py --category 41,44 --pull   # e.g., only Foley WAVs + alpha transitions
```

**License transparency**: All code, shaders, studios, and docs are **MIT**. All procedurally generated LUTs, transitions, overlays, SVGs, 3D props, and audio are **CC0 1.0 Public Domain**. A subset of still background plates in categories `01_`, `18_`, `27_`, and `38_` are AI-generated and explicitly labeled `AI-Generated-NanoBanana3` in their `.meta.json` sidecars so you can easily filter them out if your workflow requires non-AI assets only.
```
