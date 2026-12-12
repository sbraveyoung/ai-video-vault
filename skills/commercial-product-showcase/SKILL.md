---
name: commercial-product-showcase
description: Produce high-CTR commercial product showcases, luxury brand TVCs, studio flat-lays, and 3D prop promos (9:16, 16:9, 3:4 Xiaohongshu, 1:1 E-Commerce) using MCP tools and categories 05_, 09_, 13_, 19_, 21_, 23_, 24_, 30_, 31_, 32_, 35_, 40_, 45_, 50_.
---

# Commercial & Product Showcase Production Skill / 商业高奢广告与产品展示剪辑流

## 1. Visual Craft & Pacing Principles / 商业质感与高转化节奏

- **Multi-Aspect Delivery Targets**:
  - Douyin / TikTok / WeChat Channels: `1080x1920` (`9:16`, 30/60fps)
  - Xiaohongshu Editorial Feed: `1080x1440` (`3:4`, `pub_profile_05` / `pub_profile_17`)
  - E-Commerce Detail Hero: `1080x1080` (`1:1`, `pub_profile_15`)
  - Brand Film / TVC: `1920x1080` (`16:9`, `pub_profile_13` 2.39:1 cinema matte or `pub_profile_10`)
- **Beat-Locked Energy (`31_` + `32_`)**: Drive product reveals using `31_` beat-sync JSON grids (`beats_sec`, `drop_sec`) and `32_` smooth camera/dolly curves (`camera_curve_json`) instead of static cuts.
- **Clean Studio & Optical Polish**: Pair `19_` overhead flat-lay plates (walnut, Carrara marble, studio sweep) with `13_` 360° transparent product/prop turntables (`_透明通道.webm`), `09_` liquid-gold/silk loops, subtle `23_` foreground bokeh, and `45_` brand sonic mnemonics.
- **Guardrail (`video-character-guard`)**: Never code-draw brand spokespeople, hands, models, or cartoon mascots. Keep vault assets strictly for studio backdrops, 3D props/turntables, callout badges, optical flares, and audio branding (composite model-generated talent clips separately if approved).

---

## 2. Recommended Category Stack / 核心类目组合

| Role | Categories | Verified Examples & Compositing Notes |
| :--- | :--- | :--- |
| Studio Plates & Loops | `19_`, `09_` | `19_/plate_01_暖胡桃木手作俯拍桌面_WalnutCraftDesk_16x9.png` · `19_/plate_02_卡拉拉白玉大理石美妆台面_CarraraMarbleCounter_16x9.png` · `09_/mbg_02_液态鎏金波浪循环背景_LiquidGoldWave_9x16_6s.mp4` |
| 3D Props & Turntables | `13_`, `05_` | `13_/turn_01_*_透明通道.webm` (`alpha_over`, **`-c:v libvpx-vp9`**) · `05_` `.glb`/`.obj`/`.mtl` for Blender/Three.js |
| Beat Cuts & Camera | `31_`, `32_`, `35_` | `31_` beat grids & AV transitions (`visual_cut_peak_sec` + `sync_peak_sec`) · `32_` dolly/whip curves · `35_` 3s hook openers |
| Callouts, Covers & CTA | `24_`, `21_`, `30_` | `24_/card_01_数字步骤徽章01弹窗_StepBadge01_9x16_3s.webm` · `21_` safe-zone covers · `30_` CTA endcards |
| Optical Polish & Grade | `23_`, `06_`, `34_` | `23_` anamorphic/bokeh layers · `06_` clean commercial LUT (`intensity: 0.55–0.70`) |
| Music & Sonic Branding | `40_`, `45_`, `02_` | `40_` 4-stem score (intro -> build -> drop) · `45_/mnemonic_01_晶透泛音微光和弦_GlassyHarmonicShimmerChord.wav` |
| Multi-Platform QC | `50_` | `pub_profile_05_xiaohongshu_3x4.json` · `pub_profile_15_ecommerce_product_square_1x1.json` · `ai_cover_ab_pack_exporter.py` |

---

## 3. Exact MCP Execution Workflow / 标准 MCP 调度步骤

### Step 1 — Retrieve Studio Plates, 3D Turntables & Beat-Sync Kits
```json
{"name": "search_assets", "arguments": {
  "category": "19,09", "query": "大理石 胡桃木 鎏金 展台 极简",
  "color_temp": "warm", "luma_min": 60, "luma_max": 190,
  "no_people": true, "no_vocals": true, "top_k": 8, "with_meta": true
}}
```
```json
{"name": "search_assets", "arguments": {
  "category": "13,24,31", "has_alpha": true, "bpm": 120,
  "query": "旋转 弹窗 卡点", "top_k": 8, "with_meta": true
}}
```
```json
{"name": "search_assets", "arguments": {
  "category": "45,40,35", "query": "晶透 品牌 片尾 倒计时 钩子",
  "no_vocals": true, "top_k": 6, "with_meta": true
}}
```

### Step 2 — Hydrate Sidecars & Lock Beat/Peak Timing
- Inspect `31_` beat-grid JSON sidecars and place every shot cut directly on `beats_sec` / `drop_sec`.
- Align `31_` / `03_` flash transitions using `t_start = max(0, t_cut - visual_cut_peak_sec)` and `"align_peak": true` on synced whooshes/risers (`sync_peak_sec`).
- Place `45_` brand sonic logo right on the final logo/endcard reveal (`30_`) with `align_peak: true`.

### Step 3 — Validate, Render With Visual Check & Run Commercial QC
```json
{"name": "validate_timeline", "arguments": {"timeline_path": "/tmp/product_tvc.edit.json"}}
```
```json
{"name": "render_timeline", "arguments": {
  "timeline_path": "/tmp/product_tvc.edit.json",
  "out_path": "/tmp/product_tvc_master.mp4",
  "emit_receipt": true,
  "inspect_frames": true
}}
```
```json
{"name": "run_prepublish_qc", "arguments": {
  "video_path": "/tmp/product_tvc_master.mp4",
  "profile_path": "pub_profile_15_ecommerce_product_square_1x1.json",
  "deep": true,
  "visual_inspect": true,
  "contact_sheet_out": "/tmp/product_tvc_sheet.png"
}}
```

---

## 4. Commercial Visual QA Guardrails / 商业成片防踩坑要点

- **Highlight Clipping Ceiling (`< 18%`)**: Avoid stacking multiple `screen_blend` flares (`03_`, `04_`, `23_`, `34_`) at full opacity over bright white marble (`19_`) or gold (`09_`) plates; keep `screen_blend` layers in **`format=gbrp`** at `0.30–0.50` opacity so `Y > 250` clipped pixels stay below `18%`.
- **Clean Product Alpha (`13_`, `24_`)**: Always decode `_透明通道.webm` turntables and `24_` transparent callout badges with **`-c:v libvpx-vp9` before `-i`**; use `scale_mode: "contain"` on non-fullscreen product turntables so 1:1 props never distort on 9:16 or 16:9 canvases.
- **Cover A/B Testing**: Check `21_` safe-zone PNG masks and export A/B cover frames via `50_/ai_cover_ab_pack_exporter.py` to keep titles clear of platform badges and feed crops.
