# AI Video Vault — Cold-Start Launch Playbook (Day 0 to Day 14)

This playbook is the operational runbook for launching **AI Video Vault** (`v1.2.0` starter-pack release) across developer, AI-agent, ComfyUI, and video-editing communities. Every number, command, and claim matches the repository's verified build artifacts.

- Official Website (with browser-local `Transformers.js` semantic search):
  https://sbraveyoung.github.io/ai-video-vault/
- GitHub Repository:
  https://github.com/sbraveyoung/ai-video-vault
- Releases (40 SHA-256 shards + `--preset starter` pack):
  https://github.com/sbraveyoung/ai-video-vault/releases

---

## 1. Core Verified Facts Sheet (Use Consistently Everywhere)

Never invent metrics or exaggerate numbers. Cite only these verified repository figures:

- **Scale**: `50` contiguous categories (`01_`–`50_`, 0 gaps) · `5,428` primary assets + `5,428` 1:1 `.meta.json` sidecars (`10,856` files total).
- **Storage Architecture**: `~25 MB` lightweight Git clone (engines, MCP server, indexes, 5,428 sidecars, shaders, LUTs, HTML5 studios, docs) + `~100–140 MB` `--preset starter` 30-second onboarding pack (`v1.2.0`) + `7.29 GB` across 40 SHA-256 verified compressed Release shards (`7.68 GB` unpacked).
- **AI Agent Surface**: Zero-dependency pure-Python stdlib MCP server exposing `10` tools and `3` resources, paired with `6` modular production skills (`ai-video-vault-core`, `short-drama-9x16-suspense`, `explainer-infographic-16x9`, `period-historical-drama`, `commercial-product-showcase`, `multiplatform-qc-and-nle-handoff`).
- **Triple Search Surface**:
  1. Offline hybrid SVD retrieval (`26_/ai_asset_retriever.py`, 238 bilingual clusters + 128-d `ai_semantic_index.npz`, `<50ms`).
  2. Warm local neural vector search (`vault_neural_search` / ChromaDB + multilingual MiniLM via `127.0.0.1:18920/api/neural_search`, `<50ms` warm).
  3. Zero-install browser-local AI semantic search (`Transformers.js`) directly on GitHub Pages.
- **Safety & Determinism**: Default `contains_people: false` / `contains_vocals: false` filter gate, zero code-drawn characters (`video-character-guard`), H.264 High `yuv420p` BT.709 TV / VP9 `yuva420p` / 48 kHz `-14 LUFS` EBU R128 mastering, 24 platform QC profiles, `.receipt.json` provenance receipts, and lossless export to Jianying/CapCut, FCPXML 1.10, and OpenTimelineIO (`.otio`).
- **Licensing**: MIT (`MIT-Code-And-Docs`) + CC0 1.0 Universal (`CC0-1.0-Procedural`) + explicit `AI-Generated-NanoBanana3` tier (every file declares `license_tier` in its sidecar).

---

## 2. Positioning Matrix vs. Single-Purpose Video / MCP Tools

| Dimension | Single-Purpose FFmpeg MCP Wrappers | Cloud Stock / Gen-Video APIs | AI Video Vault |
| :--- | :--- | :--- | :--- |
| Asset Library Included | None (bring your own files) | Paid API / subscription credits | 5,428 local assets across 50 categories + 1:1 `.meta.json` sidecars |
| Compositing Metadata | Agent guesses blend modes & safe zones | Basic keyword tags only | 24 deterministic `compositing.mode` specs, `mean_luma`, `visual_cut_peak_sec`, `slot_bboxes_px` |
| Search Architecture | None or `ls`/`glob` | Remote cloud API | Offline SVD (`<50ms`) + warm ChromaDB (`<50ms`) + browser-local `Transformers.js` |
| Execution & Privacy | Local FFmpeg wrapper | Uploads prompts/media to cloud | 100% local-first, zero telemetry, path-confined stdlib MCP server |
| NLE Handoff | Raw MP4 only | Raw MP4 only | Lossless Jianying/CapCut + FCPXML 1.10 + OpenTimelineIO (`.otio`) |
| Pre-Publish QC | None | None | 24 platform profiles, EBU R128 loudness check, visual anti-occlusion inspector |
| Onboarding Cost | Low (no media) | API key + billing | `~25 MB` Git clone + `~100–140 MB` `--preset starter` (30 seconds) |

---

## 3. Pre-Launch Media & Technical Asset Checklist (T-24h Gate)

Confirm every item below is live and verified before posting on Day 0:

### Visual & Video Launch Assets
- [ ] `docs/assets/demo_preview.gif` — Looping terminal + visual retrieval/render demo GIF embedded in README & Show HN/X/V2EX posts (check size `< 10 MB` for crisp GitHub/X playback).
- [ ] `ai_video_vault_launch_teaser_16x9_1080p.mp4` — 16:9 widescreen launch teaser (`1080p`, H.264 `yuv420p` BT.709, `-14 LUFS`, ready for X, Bilibili, YouTube, Reddit).
- [ ] `ai_video_vault_launch_teaser_9x16_1080p.mp4` — 9:16 vertical launch teaser (`1080x1920`, H.264 `yuv420p` BT.709, `-14 LUFS`, ready for Xiaohongshu, Douyin, WeChat Channels, X mobile).
- [ ] `preview_hub/overview.png` — 50-category visual panorama contact sheet.
- [ ] Browser-local AI search screenshot — 16:9 high-DPI capture of `https://sbraveyoung.github.io/ai-video-vault/` executing a live Chinese/English semantic query in-browser with `Transformers.js`.
- [ ] Optional NLE/QC screenshot — Side-by-side of `50_/ai_prepublish_qc_gate.py` 26/26 PASS output + exported FCPXML/Jianying timeline.

### Repository & Release Sanity Gate
- [ ] `git clone` fresh test in `/tmp/` confirms clone size `~25 MB` and `python3 scripts/fetch_media_shards.py --preset starter --pull` completes cleanly (`~100–140 MB`).
- [ ] `python3 scripts/vault_doctor.py` and `python3 mcp_server/test_mcp_stdio.py` exit `0`.
- [ ] GitHub Pages site loads cleanly on desktop and mobile; browser-local `Transformers.js` search returns results with zero console errors.
- [ ] GitHub Releases `v1.2.0` shows starter pack + 40 shards with SHA-256 verification instructions.
- [ ] `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, Issue Templates, and PR Template are merged on `main`.
- [ ] Repo topics configured on GitHub: `mcp`, `mcp-server`, `video-editing`, `ffmpeg`, `ai-agents`, `claude-code`, `comfyui`, `local-first`, `open-source-assets`, `fcpxml`, `opentimelineio`.

---

## 4. Day 0 to Day 14 Rollout Calendar

| Day | Window (UTC) | Primary Channels | Action Items & Owner Focus |
| :--- | :--- | :--- | :--- |
| Day 0 | 12:00–14:00 | GitHub Release + MCP Directories | Publish `v1.2.0`, verify Pages & starter pack; submit PRs/forms to `modelcontextprotocol/servers`, `punkpeye/awesome-mcp-servers`, `mcp.so`, `smithery.ai`, `glama.ai`, `Cursor Directory`. |
| Day 1 | 13:30–16:00 | Hacker News (`Show HN`) + X/Twitter | Post Show HN (see `SHOW_HN_AND_REDDIT.md`); stay online 4 hours to answer every technical comment with real benchmarks and code links. Publish 6-post English X thread with `docs/assets/demo_preview.gif` and `ai_video_vault_launch_teaser_16x9_1080p.mp4`. |
| Day 2 | 14:00–17:00 | Reddit (`r/ClaudeAI`, `r/LocalLLaMA`) | Post tailored MCP integration write-up to `r/ClaudeAI` and local-first architecture post to `r/LocalLLaMA`. Never cross-post verbatim. |
| Day 3 | 02:00–06:00 | V2EX 创造者 + 即刻 | Publish Chinese engineering deep-dive on V2EX `/go/create` and concise builder card on 即刻 with browser AI search demo link. |
| Day 4 | 14:00–17:00 | Reddit (`r/comfyui`) | Share the 46 Mac MPS workflows, 16 matched same-camera scene pairs (`18_`), and 130 verified `.cube` LUTs with `r/comfyui`. |
| Day 5 | 02:00–06:00 | 掘金 (Juejin) | Publish full architecture teardown ("Why AI video agents fail without sidecars: 50 categories, dual offline search, and deterministic FFmpeg QC"). |
| Day 6 | 11:00–14:00 | B站 (Bilibili) | Upload 60-second real-run demo video (using `ai_video_vault_launch_teaser_16x9_1080p.mp4` + voiceover script from `ZH_COMMUNITY_POSTS.md`); pin GitHub & Pages links in comment. |
| Day 7 | 04:00–08:00 | 小红书 (Xiaohongshu) | Publish 3:4 visual carousel + 9:16 short video (`ai_video_vault_launch_teaser_9x16_1080p.mp4`) targeting AI creators & indie editors. |
| Day 8 | 14:00–17:00 | Reddit (`r/videoediting`) | Share the editor-focused free CC0/MIT pack (130 LUTs, 40 true-alpha WebM transitions, FCPXML/OTIO/CapCut handoff, R128 mastering) — zero AI buzzwords. |
| Day 9 | All day | Issue Triage & Patch Release | Close early Windows/Linux/FFmpeg edge-case bugs reported in Week 1; tag `v1.2.1` if needed. |
| Day 10 | 14:00–16:00 | MCP Directory Follow-ups | Respond to reviewer feedback on `modelcontextprotocol/servers` and `awesome-mcp-servers` PRs; verify live cards on `mcp.so`, `smithery.ai`, `glama.ai`, `Cursor Directory`. |
| Day 11 | 13:00–16:00 | X/Twitter + Chinese Follow-up | Post a Week-1 changelog / real user demo thread showcasing one community-rendered timeline or top requested feature shipped. |
| Day 12 | All day | Good First Issues Sprint | Label 5–8 approachable `good first issue` tickets (new `.cube` LUTs, new GLSL shaders, Windows path tests, new platform QC profile). |
| Day 13 | All day | Community Showcase Outreach | Share concise demos in relevant Discord/Slack communities (ComfyUI, OpenTimelineIO, MCP Developers, Claude Code builders) only in dedicated `#showcase` channels. |
| Day 14 | All day | Retro & KPI Review | Audit metrics against Day-14 targets, summarize top friction points from `vault_doctor.py` reports, and publish Roadmap v1.3 issue. |

---

## 5. Launch KPIs & Measurement Plan

Track these concrete, falsifiable metrics via GitHub Traffic, GitHub Releases download counts, and directory status:

| Metric | Day 1 Target | Day 7 Target | Day 14 Target | Data Source |
| :--- | ---: | ---: | ---: | :--- |
| GitHub Stars | 150+ | 600+ | 1,200+ | GitHub Repo Insights |
| Unique Repo Cloners | 100+ | 500+ | 1,000+ | GitHub Traffic (`Clones`) |
| `--preset starter` / Release Shard Downloads | 50+ | 300+ | 750+ | GitHub Releases API (`download_count`) |
| MCP Directories Listed (out of 6 targets) | 2 submitted | 4 live | 6 live | Directory PRs & live cards |
| External Issues / Feature Discussions | 5+ | 25+ | 50+ | GitHub Issues |
| Community PRs Merged (code, docs, or assets) | 0 | 3+ | 10+ | GitHub Pull Requests |

---

## 6. Engagement & Anti-Spam Guardrails

1. **Lead with engineering constraints, not adjectives**: Explain *why* 1:1 `.meta.json` sidecars, `yuv420p` BT.709 enforcement, and zero-code-drawn characters exist. Engineers respect concrete failure modes solved.
2. **Never dump links and disappear**: Block 3–4 uninterrupted hours after every Show HN, Reddit, and V2EX post to answer follow-up questions with direct file paths and reproducible commands.
3. **Never cross-post identical text**: Each community has distinct norms (see `SHOW_HN_AND_REDDIT.md` and `ZH_COMMUNITY_POSTS.md`).
4. **Be transparent about licensing & AI provenance**: Proactively explain the MIT + CC0-1.0 + `AI-Generated-NanoBanana3` split and the default `contains_people: false` / `contains_vocals: false` filter whenever asked.
