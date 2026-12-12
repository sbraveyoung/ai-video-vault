---
name: explainer-infographic-16x9
description: Produce 16:9 widescreen knowledge explainers, finance/tech breakdowns, and data-driven documentaries (Bilibili, YouTube, WeChat Channels 16:9) using MCP tools and categories 09_, 14_, 17_, 22_, 24_, 28_, 29_, 30_, 31_, 39_, 42_, 43_, 45_, 46_, 48_, 49_, 50_.
---

# 16:9 Explainer & Infographic Production Skill / 横屏深度科普与数据可视化剪辑流

## 1. Editorial Structure & Visual Hierarchy / 横屏中视频信息架构

- **Canvas**: `1920x1080` (`16:9`), `30 fps` or `60 fps` (preferred for smooth data motion on Bilibili/YouTube), BT.709 TV `yuv420p`, `-14.0 LUFS` / `-1.5 dBTP`.
- **Chapterized Rhythm**: Open with a clear thesis card (`35_` / `30_` chapter bumper), divide arguments into 3–5 clean visual chapters (`30_` bumpers + `50_/ai_chapter_metadata_packager.py` chapter timestamps), and close with a `30_` dual-window endcard + `45_` channel sonic mnemonic.
- **Voiceover-First Legibility**: Pair `28_` `audio_bed_voice_pocket` (`-20 LUFS`, `1000–3500 Hz` pre-carved) with `48_` explainer prosody curves so technical narration stays crystal clear without fighting mid-range synth leads.
- **Guardrail (`video-character-guard`)**: Never code-draw cartoon presenters, stick-figure lecturers, or mascots in SVG/HTML/Canvas/PIL. Use pure-geometric diagrams (`14_`, `22_`, `49_`), offline HTML5/WebGL charts (`17_`), non-human quote/data cards (`46_`), and real B-Roll (`08_`, `09_`).

---

## 2. Recommended Category Stack / 核心类目组合

| Role | Categories | Verified Examples & Compositing Notes |
| :--- | :--- | :--- |
| Backgrounds & B-Roll | `09_`, `08_` | `09_/mbg_01_极光流光丝绸渐变循环_AuroraSilk_9x16_6s.mp4` (search `16:9` variants) · 6s seamless loops |
| Data Charts & Diagrams | `22_`, `49_`, `14_`, `17_` | `22_/info_01_霓虹青蓝递增柱状图_RisingBarChart_16x9_5s.webm` (`alpha_over`) · `49_/anim_svg_02_*_16x9.svg` |
| Lower Thirds & Callouts | `42_`, `46_`, `24_` | `42_/l3rd_alpha_02_极简白金双栏字幕条_EditorialWhiteGold_16x9.webm` · `46_/box_02_暗夜磨砂玻璃金句卡片_FrostedDarkGlassQuote_16x9.png` |
| Split Screens & Chapters | `29_`, `39_`, `30_` | `29_` PiP rigs (`slot_bboxes_px`) · `39_` wipe masks (`luma_matte`) · `30_` chapter bumpers & dual-window endcards |
| Scripts, Audio & Branding | `43_`, `48_`, `28_`, `45_` | `28_` `-20 LUFS` voice-pocket beds (`0.0 dB`) · `45_/mnemonic_02_量子晶体三音清鸣_QuantumCrystallineTriNotePing.wav` |
| Delivery Profiles | `50_` | `50_/pub_profile_07_bilibili_16x9_1080p60.json` · `50_/pub_profile_10_youtube_longform_16x9.json` |

---

## 3. Exact MCP Execution Workflow / 标准 MCP 调度步骤

### Step 1 — Search 16:9 Data Charts, Animated Diagrams & Lower Thirds
```json
{"name": "search_assets", "arguments": {
  "category": "22,49,42,46", "aspect": "16:9", "has_alpha": true,
  "query": "数据 图表 曲线 字幕条 金句", "no_people": true, "no_vocals": true,
  "top_k": 10, "with_meta": true
}}
```
```json
{"name": "search_assets", "arguments": {
  "category": "09,28,30,45", "query": "科技 财经 极简 频道 标识",
  "no_vocals": true, "top_k": 8, "with_meta": true
}}
```

### Step 2 — Compile Voiceover + Explainer Script Into 16:9 Timeline
```json
{"name": "compile_voice_timeline", "arguments": {
  "voice_path": "/tmp/explainer_vo.wav",
  "script_path": "/tmp/explainer_script.md",
  "aspect": "16:9",
  "genre": "explainer",
  "out_edit_json": "/tmp/explainer_16x9.edit.json",
  "out_ass": "/tmp/explainer_16x9.ass"
}}
```

### Step 3 — Hydrate Safe Boxes Before Placing Text, Charts & PiP
Call `get_asset_sidecar` on every `42_` lower third, `46_` caption box, `29_`/`39_` split rig, and `30_` endcard:
- Place lower-third titles strictly inside `text_safe_bbox_px`.
- Place comparison footage inside `slot_bboxes_px` (`29_`/`39_`).
- Place related-video thumbnails inside `endcard_slot_bboxes_px` (`30_`).
- Place `45_` channel sonic mnemonic at the endcard entry with `"align_peak": true` (`sync_peak_sec`).

### Step 4 — Validate, Render & Run 16:9 Broadcast QC
```json
{"name": "validate_timeline", "arguments": {"timeline_path": "/tmp/explainer_16x9.edit.json"}}
```
```json
{"name": "render_timeline", "arguments": {
  "timeline_path": "/tmp/explainer_16x9.edit.json",
  "out_path": "/tmp/explainer_16x9_master.mp4",
  "emit_receipt": true,
  "inspect_frames": true
}}
```
```json
{"name": "run_prepublish_qc", "arguments": {
  "video_path": "/tmp/explainer_16x9_master.mp4",
  "profile_path": "pub_profile_10_youtube_longform_16x9.json",
  "deep": true,
  "visual_inspect": true,
  "timeline_path": "/tmp/explainer_16x9.edit.json"
}}
```

---

## 4. Compositing & Readability Checklist / 科普可视化防踩坑清单

- **Dual-Variant Chart Choice (`22_`)**: Prefer `.webm` (`alpha_over`) over `.mp4` (`screen_blend`) whenever compositing charts over light or mid-tone backgrounds. Always place **`-c:v libvpx-vp9` before `-i`** for every `.webm` asset (`22_`, `24_`, `42_`, `44_`, `46_`).
- **Dark-BG Chart Blending**: When using `.mp4` `screen_blend` charts over `09_` dark motion loops, blend strictly in **`format=gbrp`** RGB to prevent dark-box haloing.
- **Luma Separation**: Search `09_` backgrounds with `luma_max: 75` so bright `22_`/`49_` cyan/gold charts and `12_` white subtitles maintain crisp visual contrast without clipping.
- **Bottom 10% Subtitle Safe Zone**: On `16:9` players (Bilibili/YouTube), keep bottom captions clear of player scrub bars (`y <= 972 px`) and never stack `42_` lower thirds directly on top of active subtitles.
