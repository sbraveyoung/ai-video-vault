---
name: period-historical-drama
description: Produce historical, Republican-era (民国), classical Eastern (古风/宫廷/禅意), and period anthology videos in 9:16 or 16:9 using MCP tools and categories 04_, 06_, 14_, 18_, 21_, 23_, 27_, 34_, 36_, 38_, 40_, 41_, 44_, 48_, 50_.
---

# Period & Historical Drama Production Skill / 民国年代剧与古风叙事剪辑流

## 1. Aesthetic & Continuity Rules / 年代感与古风视觉连续性原则

- **Coherent Lighting & Warmth**: Anchor shots in warm lantern/candlelight or cool misty-courtyard palettes. Use `search_assets` with `color_temp: "warm"` (or `"cool"` for rain/palace-winter scenes) and `luma_min`/`luma_max` to prevent jarring brightness jumps across cuts (`delta_luma <= 110`).
- **Matched Day-to-Night Time Passage (`18_`)**: Pair `18_` `matched_scene_pairs` using each sidecar's `paired_counterpart_path` and apply the **exact same `ken_burns` direction and `zoom_amount`** to both stills across a soft dissolve or `44_` palace-door wipe.
- **Tactile Period Details**: Combine `38_` architectural/street sets, `27_` antique props (wax-sealed envelope, pocket watch, bronze/jade artifacts), `04_` falling maple/petal alpha WebM, `23_` bamboo/window-lattice foreground bokeh, and `34_` subtle 35mm film grain/halation.
- **Guardrail (`video-character-guard`)**: Never generate ancient/Republican figures, robes, or faces using code drawing (PIL/SVG/Canvas/Three.js). Keep vault assets strictly for period environments, props, calligraphy/geometric frames, optical atmosphere, and acoustic foley.

---

## 2. Recommended Category Stack / 核心类目组合

| Role | Categories | Verified Examples & Compositing Notes |
| :--- | :--- | :--- |
| Period Sets & B-Roll | `38_`, `08_`, `18_` | `38_/era_01_1930s_shanghai_rainy_tram_street_9x16.png` · `18_/pair_01a_*` + `paired_counterpart_path` |
| Period Clue Inserts | `27_` | `27_/insert_01_antique_pocket_watch_velvet_9x16.png` · `27_/insert_02_crimson_wax_sealed_envelope_9x16.png` |
| True-Alpha Transitions | `44_`, `03_` | `44_/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm` (`alpha_over`, **`-c:v libvpx-vp9`**) |
| Atmospheric Depth | `04_`, `23_`, `34_` | `04_/alpha_26_飘落红枫叶透明层_FallingCrimsonMaple_9x16.webm` · `23_/fg_01_虚化竹叶四角前景遮挡_BokehBambooCorners_9x16.png` |
| Ornaments & Covers | `14_`, `21_` | `14_/svg_01_古风祥云鎏金角饰_CloudCornerGold.svg` · `21_/cover_01_古风鎏金印章竖版边框_AncientGoldSeal_9x16.png` |
| Color Grade & Subs | `06_`, `12_` | `06_/luts_电影感调色CUBE/lut_02_古风仙侠温润胶片_GuofengWarmJade.cube` (`0.65–0.80`) · Serif/Songti `.ass` preset |
| 4-Stem Score & Foley | `40_`, `41_`, `36_`, `48_` | `40_/bundle_02_historical_palace_drama.json` · `41_/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav` · `48_/vo_prosody_02_palace_intrigue_cold_9x16.json` |

---

## 3. Exact MCP Execution Workflow / 标准 MCP 调度步骤

### Step 1 — Search Period Sets, Matched Pairs & Period Props
```json
{"name": "search_assets", "arguments": {
  "category": "38,18", "aspect": "9:16", "query": "民国 古风 庭院 雨夜 茶馆",
  "color_temp": "warm", "no_people": true, "no_vocals": true,
  "top_k": 8, "with_meta": true
}}
```
Inspect any `18_` match with `get_asset_sidecar` to fetch its exact `paired_counterpart_path` so Shot A (day) and Shot B (night) align pixel-for-pixel.

### Step 2 — Retrieve Palace-Door Alpha Wipes, Maple Particles & Prop Foley
```json
{"name": "search_assets", "arguments": {
  "category": "44,04,23", "aspect": "9:16", "has_alpha": true,
  "query": "宫门 枫叶 竹叶 水墨", "top_k": 6, "with_meta": true
}}
```
```json
{"name": "search_assets", "arguments": {
  "category": "40,41,36", "query": "古风 宫廷 火漆 羊皮纸 庭院",
  "no_vocals": true, "top_k": 8, "with_meta": true
}}
```

### Step 3 — Build / Compile Timeline with Calm Period Pacing
- Keep shot durations slightly longer than modern thriller cuts (`3.5–6.0s`) with slow Ken Burns (`zoom_amount: 0.06–0.09`).
- Align `44_/alpha_trans_01_中式雕花宫门对开_*` using `visual_cut_peak_sec` so the hard cut happens at full door closure (`t_start = max(0, t_cut - visual_cut_peak_sec)`).
- Place `41_/foley_01_火漆封蜡脆裂开启` or `41_/foley_02_羊皮纸信件展开` with `"align_peak": true` right on clue reveal cuts, and lightly convolve VO/foley through a `36_` hall/courtyard IR (`afir=dry=10:wet=3`).
- Apply `06_` warm jade/film LUT in `pre_overlays` stage so `14_` gold borders, `21_` seals, and subtitles stay color-accurate.

### Step 4 — Validate, Render & Audit
```json
{"name": "validate_timeline", "arguments": {"timeline_path": "/tmp/period_ep01.edit.json"}}
```
```json
{"name": "render_timeline", "arguments": {
  "timeline_path": "/tmp/period_ep01.edit.json",
  "out_path": "/tmp/period_ep01_master.mp4",
  "emit_receipt": true,
  "inspect_frames": true
}}
```
```json
{"name": "run_prepublish_qc", "arguments": {
  "video_path": "/tmp/period_ep01_master.mp4",
  "profile_path": "pub_profile_03_wechat_channels_9x16.json",
  "deep": true,
  "visual_inspect": true
}}
```

---

## 4. Period Compositing Guardrails / 年代古风合成注意事项

- **True-Alpha VP9 Decoding**: Always pass `-c:v libvpx-vp9` before `-i` for `44_` palace-door/ink transitions and `04_` falling leaves/petals `.webm`; verify `yuva420p` alpha transparency instead of opaque black boxes.
- **Film Grain & Halation Restraint**: Composite `34_` grain (`overlay_blend`, opacity `0.20–0.28`) and halation (`screen_blend` in `format=gbrp`, opacity `0.25–0.40`) gently so lantern highlights never blow past the 18% highlight-clipping gate.
- **Foreground Safe Viewport**: Read `transparent_viewport_bbox` on `23_` bamboo/window-frame overlays and `21_` gold-seal frames so central props and calligraphic titles remain unobstructed.
