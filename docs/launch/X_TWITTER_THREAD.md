# X (Twitter) Visual Launch Thread + Chinese Summary Post

A 6-post visual engineering thread in English plus an optional standalone Chinese summary post. Every post specifies its exact media attachment from the repository release assets.

- Official Website (with browser-local AI semantic search):
  https://sbraveyoung.github.io/ai-video-vault/
- GitHub Repository:
  https://github.com/sbraveyoung/ai-video-vault
- Releases (`v1.2.0` starter pack + 40 SHA-256 shards):
  https://github.com/sbraveyoung/ai-video-vault/releases

---

## English 6-Post Visual Thread

### Post 1 / 6 — Hook + Core Architecture
**Attach media**: `ai_video_vault_launch_teaser_16x9_1080p.mp4` (auto-playing 16:9 teaser video)

```text
Coding agents can write FFmpeg commands, but they still fail at real video editing: no structured asset library, hallucinated paths, broken color spaces, and zero QC.

Today I'm open-sourcing AI Video Vault (v1.2.0):
- 50 categories, 5,428 local assets + 1:1 .meta.json sidecars
- Zero-dependency Python stdlib MCP server (10 tools, 3 resources, 6 skills)
- 100% local-first, zero telemetry

Thread on how it works 🧵👇
```

### Post 2 / 6 — Why 1:1 `.meta.json` Sidecars Beat Raw Folders
**Attach media**: `preview_hub/overview.png` (50-category visual panorama contact sheet)

```text
2/ Why raw media folders break AI editors:

An agent shouldn't burn tokens running ffprobe or guessing blend modes. Every single one of the 5,428 assets ships with a strict `.meta.json` sidecar declaring:
- exact `compositing.mode` (24 modes: screen_blend, alpha_over, luma_matte, lut3d_grade...)
- measured `mean_luma`, `color_temp`, `visual_cut_peak_sec`, `sync_peak_sec`
- `slot_bboxes_px` & platform UI safe zones
- `contains_people: false` / `contains_vocals: false` default safety gate
- per-file `license_tier` (MIT / CC0-1.0 / tagged AI-Generated)
```

### Post 3 / 6 — Triple Local-First Semantic Search (Including Browser-Local AI!)
**Attach media**: High-DPI screenshot of browser-local AI semantic search (`Transformers.js`) running on `https://sbraveyoung.github.io/ai-video-vault/`

```text
3/ Three ways to search 5,428 assets — zero API keys, zero cloud calls:

1. Offline hybrid SVD (`<50ms`, 238 bilingual clusters + 128-d `.npz`, pure NumPy)
2. Warm local ChromaDB + multilingual MiniLM (`<50ms` via local `127.0.0.1:18920`)
3. Browser-local AI semantic search (`Transformers.js`) right on GitHub Pages — test ZH/EN queries before cloning a single file:

https://sbraveyoung.github.io/ai-video-vault/
```

### Post 4 / 6 — Zero-Dependency MCP Server + End-to-End Pipeline
**Attach media**: `docs/assets/demo_preview.gif` (live terminal/MCP search + render + QC GIF)

```text
4/ Plugs directly into Claude Code, Cursor, Codex, and Antigravity via a pure Python stdlib MCP server (`mcp_server/ai_video_vault_mcp.py`, path-confined to repo root):

search_assets -> get_asset_sidecar -> validate_timeline -> render_timeline -> run_prepublish_qc -> export_nle_project

It enforces H.264 High yuv420p BT.709 TV, -14 LUFS EBU R128 loudness, writes `.receipt.json` provenance receipts, and exports editable Jianying/CapCut, FCPXML 1.10 & OpenTimelineIO (.otio) projects.
```

### Post 5 / 6 — Lightweight Git + 30-Second Starter Pack
**Attach media**: Clean terminal card screenshot showing `git clone` (`~25 MB`) + `fetch_media_shards.py --preset starter --pull` (`~100–140 MB`) + `vault_doctor.py` PASS

```text
5/ No 8 GB Git nightmare.

- `git clone` is only ~25 MB (all engines, MCP server, 5,428 sidecars, 130 .cube LUTs, 100 GLSL shaders, 160 offline HTML5/WebGL studios, 46 Mac MPS ComfyUI JSONs).
- Pull a ~100-140 MB `--preset starter` pack in 30 seconds to render immediately, or fetch any of the 40 SHA-256 verified Release shards (7.29 GB compressed / 7.68 GB unpacked) on demand.
```

### Post 6 / 6 — Try It in 30 Seconds + Contributions Welcome
**Attach media**: None (or `ai_video_vault_launch_teaser_9x16_1080p.mp4` as a mobile-friendly closer if posting separately)

```text
6/ Try it locally in 30 seconds:

git clone https://github.com/sbraveyoung/ai-video-vault.git
cd ai-video-vault
python3 scripts/fetch_media_shards.py --preset starter --pull
python3 scripts/vault_doctor.py

MIT (code/shaders/workflows/studios) + CC0-1.0 (procedural media/LUTs/SFX/transitions/3D).

Repo: https://github.com/sbraveyoung/ai-video-vault
Live Browser AI Search: https://sbraveyoung.github.io/ai-video-vault/
```

---

## Optional Chinese Summary Post (Standalone X Post)

**Attach media**: `ai_video_vault_launch_teaser_16x9_1080p.mp4` (or `docs/assets/demo_preview.gif`)

```text
把一套 100% 本地优先的 AI 视频素材库 + 自动剪辑 MCP 引擎开源了（AI Video Vault v1.2.0）：

• 50 大类（01_-50_）、5,428 份资产 + 5,428 份 1:1 .meta.json 侧车（精确声明 24 种混合模式、亮度/色温、卡点峰值与许可协议）
• 零依赖纯 Python 标准库 MCP 服务（10 工具 + 3 资源 + 6 技能），直连 Claude Code / Cursor / Codex / Antigravity
• 三路本地语义检索：离线 SVD (<50ms) + 热守护 ChromaDB (<50ms) + 官网浏览器端本地 Transformers.js 语义搜索
• 轻量 Git 克隆仅 ~25 MB，30 秒拉取 --preset starter (~100-140 MB) 即可实跑；全量 40 个 SHA-256 分片 (7.29 GB) 按需拉取
• 广电级 BT.709 / -14 LUFS 成片 + 24 平台质检 + 无损导出剪映 / FCPXML 1.10 / OTIO

官网直接在线体验浏览器本地 AI 搜素材：
https://sbraveyoung.github.io/ai-video-vault/

GitHub：
https://github.com/sbraveyoung/ai-video-vault
```
