---
name: short-drama-9x16-suspense
description: Produce 9:16 vertical short-drama, urban noir, detective, and high-retention suspense edits (Douyin, WeChat Channels, Kuaishou, TikTok) using MCP tools and categories 03_, 06_, 08_, 12_, 23_, 27_, 28_, 33_, 34_, 35_, 36_, 37_, 40_, 41_, 43_, 44_, 48_, 50_.
---

# 9:16 Short-Drama & Suspense Production Skill / 竖屏悬疑短剧高能剪辑流

## 1. Visual & Narrative Architecture / 竖屏悬疑短剧黄金结构

- **Canvas**: `1080x1920` (`9:16`), `30 fps` (or `60 fps` for high-motion FX), BT.709 TV `yuv420p`, `-14.0 LUFS` / `-1.5 dBTP`.
- **Golden 3-Second Hook (0–3s)**: Start immediately with motion, visual pressure, or a macro clue (`35_` hook opener + `08_` dark rain/neon establishing B-Roll + `33_` riser). Never allow >=0.5s black frames or >=1.0s silence in the first 3 seconds.
- **Clue & Reversal Beats (3–45s)**: Alternate `08_` atmosphere shots (`2.5–4.5s`) with `27_` `story_clue_inserts` macro evidence shots (Ken Burns `zoom_in`, `zoom_amount: 0.10–0.14`) and `37_` detective HUD overlays.
- **Cliffhanger Button (Final 3–4s)**: Cut cleanly on a `02_`/`33_` sub-boom or `41_` door/lock foley transient aligned via `sync_peak_sec`.
- **Guardrail (`video-character-guard`)**: Never code-draw suspects, silhouettes, or animated characters. Keep this pipeline strictly for non-human clues, environments, optical VFX, HUDs, captions, and sound design (or composite external model-generated character clips on the main track).

---

## 2. Recommended Category Stack / 核心类目组合

| Layer | Categories | Verified Examples & Notes |
| :--- | :--- | :--- |
| Script & Pacing | `43_`, `48_` | `43_/script_01_urban_suspense_unopened_hospital_locker.md` · `48_/vo_prosody_01_urban_suspense_twist_9x16.json` |
| Hook & Main Shots | `35_`, `08_`, `27_` | `08_/broll_158_*_9x16_6s.mp4` · `27_/insert_01_antique_pocket_watch_velvet_9x16.png` |
| Transitions | `03_`, `31_`, `44_` | `03_/trans_01_胶片漏光烧灼闪白_LightLeakBurn_1080p60.mp4` (`screen_blend`) · `44_` true-alpha WebM |
| Depth, HUD & Film | `23_`, `34_`, `37_` | `23_/fg_09_雨滴窗台玻璃边缘前景_RainyWindowSill_9x16.png` · `37_/hud_01_刑侦红线线索节点网_DetectiveRedThreadWeb_9x16_4s.mp4` |
| Color & Captions | `06_`, `12_`, `46_` | `06_/luts_电影感调色CUBE/lut_01_都市短剧青橙电影感_TealAndOrange.cube` (`0.72`) · `12_/preset_01_抖音高能爆款黄白粗体描边_9x16.ass` |
| 4-Bus Audio | `28_`, `40_`, `33_`, `36_`, `41_` | `28_/kit_01_*` (`-20 LUFS` voice pocket) · `40_/bundle_01_urban_suspense_noir.json` · `41_/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav` |
| Delivery QC | `50_` | `50_/pub_profile_01_douyin_9x16_1080p30.json` · `50_/pub_profile_03_wechat_channels_9x16.json` |

---

## 3. Exact MCP Execution Workflow / 标准 MCP 调度步骤

### Step 1 — Retrieve Aspect-Matched Non-Human Visuals & Clue Props
```json
{"name": "search_assets", "arguments": {
  "category": "08", "aspect": "9:16", "mood": ["悬疑", "暗黑"],
  "query": "雨夜 霓虹 走廊", "color_temp": "cool", "luma_max": 130,
  "no_people": true, "no_vocals": true, "top_k": 6, "with_meta": true
}}
```
```json
{"name": "search_assets", "arguments": {
  "category": "27,37", "aspect": "9:16", "query": "线索 证物 怀表 刑侦",
  "no_people": true, "no_vocals": true, "top_k": 6, "with_meta": true
}}
```

### Step 2 — Retrieve Peak-Aligned Transitions & 4-Bus Suspense Audio
```json
{"name": "search_assets", "arguments": {
  "category": "03,44", "query": "闪白 故障 擦除", "top_k": 5, "with_meta": true
}}
```
```json
{"name": "search_assets", "arguments": {
  "category": "28,33,40,41,36", "query": "悬疑 紧张 重低音 火漆 门锁",
  "no_vocals": true, "top_k": 8, "with_meta": true
}}
```

### Step 3 — Voiceover-First Compilation (Optional) or Recipe Adaptation
When external voiceover audio exists, compile directly on breath-pause valleys:
```json
{"name": "compile_voice_timeline", "arguments": {
  "voice_path": "/tmp/ep01_vo.wav",
  "script_text": "凌晨三点，那只停摆的怀表突然响了。\n信封上的火漆，被人动过手脚。",
  "aspect": "9:16",
  "genre": "suspense",
  "prosody_profile": "48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_01_urban_suspense_twist_9x16.json",
  "out_edit_json": "/tmp/ep01.edit.json",
  "out_ass": "/tmp/ep01.ass"
}}
```
Alternatively, clone and adapt `26_/recipes/recipe_01.edit.json`.

### Step 4 — Validate, Render & Gate Against Douyin / WeChat Profile
```json
{"name": "validate_timeline", "arguments": {"timeline_path": "/tmp/ep01.edit.json"}}
```
```json
{"name": "render_timeline", "arguments": {
  "timeline_path": "/tmp/ep01.edit.json",
  "out_path": "/tmp/ep01_final.mp4",
  "emit_receipt": true,
  "inspect_frames": true
}}
```
```json
{"name": "run_prepublish_qc", "arguments": {
  "video_path": "/tmp/ep01_final.mp4",
  "profile_path": "pub_profile_01_douyin_9x16_1080p30.json",
  "deep": true,
  "visual_inspect": true,
  "timeline_path": "/tmp/ep01.edit.json",
  "contact_sheet_out": "/tmp/ep01_sheet.png"
}}
```

---

## 4. Compositing & Safe-Zone Checklist / 防踩坑检查清单

- **Peak-Locked Cuts**: Hydrate `visual_cut_peak_sec` from `03_`/`44_` sidecars (`t_start = max(0, t_cut - visual_cut_peak_sec)`); set `"align_peak": true` on `41_`/`33_`/`02_` SFX so `sync_peak_sec` snaps to the exact cut frame.
- **No Gray Blacks or Lost Alpha**: Render `03_`/`37_`/`34_` `screen_blend` overlays strictly in `format=gbrp` RGB (opacity `0.35–0.55` to prevent highlight clipping >18%); decode `44_`/`04_`/`42_` `.webm` with `-c:v libvpx-vp9` before `-i`.
- **Voice Clarity**: Use `28_` `audio_bed_voice_pocket` (`-20 LUFS`) at `0.0 dB` OR duck `40_`/`02_` BGM by `-5.5` to `-9.5 dB` via `duck_windows` during every speech line; apply `36_` room IR (`afir=dry=10:wet=3`) if VO sounds overly dry.
- **9:16 Platform UI Safe Margins**: Keep subtitles and `46_` caption boxes above the bottom `14%` (`y <= 1650 px`) and away from the right `14%` interaction rail (`x <= 928 px`). Never place text or HUD banners across the central macro-prop focus box `[0.25..0.75, 0.30..0.70]` during `27_` clue inserts.
