---
name: multiplatform-qc-and-nle-handoff
description: Final broadcast mastering, 24-profile multi-platform QC gate (50_), provenance receipt auditing, visual contact-sheet anti-occlusion checks, regression testing (47_), and lossless Jianying/FCPXML/OTIO NLE handoff (26_, 16_) via MCP tools.
---

# Multi-Platform QC, Mastering & NLE Handoff Skill / 多平台质检母带与 NLE 工程交付流

## 1. End-to-End Release Pipeline / 发片前完整验收与交付闭环

Run this skill after assembling any `.edit.json` timeline or rendering a master MP4 before publishing or handing off to human editors in Jianying Pro / CapCut, Final Cut Pro, DaVinci Resolve, or Adobe Premiere Pro.

1. **Timeline Preflight (`validate_timeline`)**: Verify zero missing files, zero accidental `contains_people: true` / `contains_vocals: true` vault leaks, and valid FFmpeg filter graph (`dry_run=True`).
2. **Broadcast Master Render (`render_timeline`)**: Render BT.709 TV `yuv420p` H.264 High (`Level 4.1`) + 48 kHz Stereo AAC (`-14 LUFS`, `-1.5 dBTP`, `-movflags +faststart`) with `emit_receipt: true` (`<out>.receipt.json`) and `inspect_frames: true`.
3. **Strict Multi-Platform QC (`run_prepublish_qc`)**: Gate against target `50_/pub_profile_*.json` (`deep: true`, `visual_inspect: true`, optional `contact_sheet_out`).
4. **Multi-Platform Transcoding & Packaging (`50_`)**: Transcode derivatives from one clean master (`ai_multiplatform_transcoder.py`), generate platform chapter packs (`ai_chapter_metadata_packager.py`), and build A/B covers (`ai_cover_ab_pack_exporter.py`).
5. **Lossless NLE Project Export (`export_nle_project`)**: Export multi-track timelines (`fmt: "all"`) to **Jianying Pro / CapCut**, **FCPXML 1.10**, and **Pixar OpenTimelineIO (`.otio`)** with Ken Burns keyframes, blend modes, LUTs, subtitles, and ducked 4-bus audio preserved.

---

## 2. 24 Verified Delivery Profiles (`50_/pub_profile_*.json`) / 主流平台规格速查

| Platform & Target | Profile Filename (`50_/`) | Resolution / FPS / Audio |
| :--- | :--- | :--- |
| Douyin 9:16 Standard / High-Motion | `pub_profile_01_douyin_9x16_1080p30.json` · `02` · `19` | `1080x1920`, `30/60fps`, `-14 LUFS` |
| WeChat Channels 9:16 / 16:9 / 4K | `pub_profile_03_wechat_channels_9x16.json` · `04` · `18` | `1080x1920` / `1920x1080` / `4K30`, BT.709 TV |
| Xiaohongshu 3:4 / 9:16 | `pub_profile_05_xiaohongshu_3x4.json` · `06` · `17` | `1080x1440` (`3:4`) / `1080x1920` (`9:16`) |
| Bilibili 1080p60 / 4K60 / HEVC | `pub_profile_07_bilibili_16x9_1080p60.json` · `08` · `23` | `1920x1080@60` / `3840x2160@60` |
| YouTube Shorts / Longform | `pub_profile_09_youtube_shorts_9x16.json` · `10` | `1080x1920` / `1920x1080`, `-14 LUFS` |
| TikTok & Kuaishou 9:16 | `pub_profile_11_tiktok_9x16.json` · `12` | `1080x1920`, `30fps`, `-14 LUFS` |
| Cinema / Podcast / E-Com / ProRes | `pub_profile_13`..`16` · `20`..`22` · `24` | `2.39:1` / `16:9` / `1:1` / ProRes 422 HQ / OTT 4K24 |

---

## 3. Exact MCP Calls & CLI Mastery Commands / 精确调度与命令行

### Step 1 — Render With Provenance Receipt & Run Strict QC Gate
```json
{"name": "render_timeline", "arguments": {
  "timeline_path": "/tmp/master_cut.edit.json",
  "out_path": "/tmp/master_cut.mp4",
  "emit_receipt": true,
  "inspect_frames": true
}}
```
```json
{"name": "run_prepublish_qc", "arguments": {
  "video_path": "/tmp/master_cut.mp4",
  "profile_path": "pub_profile_01_douyin_9x16_1080p30.json",
  "deep": true,
  "visual_inspect": true,
  "timeline_path": "/tmp/master_cut.edit.json",
  "contact_sheet_out": "/tmp/master_cut_contact_sheet.png"
}}
```

### Step 2 — Export Multi-Track NLE Projects (Jianying + FCPXML 1.10 + OTIO)
```json
{"name": "export_nle_project", "arguments": {
  "timeline_path": "/tmp/master_cut.edit.json",
  "fmt": "all",
  "out_dir": "/tmp/master_cut_nle_handoff"
}}
```
Expected outputs inside `out_dir`:
- `jianying_<recipe_id>/draft_content.json` + `draft_meta_info.json` (microsecond timeline + Ken Burns keyframes + blend modes + LUTs + subtitles + ducked audio)
- `<recipe_id>.fcpxml` (FCPXML 1.10 importable into Final Cut Pro, DaVinci Resolve, and Premiere Pro)
- `<recipe_id>.otio` (Pixar OpenTimelineIO `Timeline.1` JSON preserving full `metadata.ai_video_vault`)

### Step 3 — Independent Dual-Pass Loudness, Transcode & Regression CLI
```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
# Dual-pass EBU R128 loudness master (-c:v copy, zero video re-encode)
$PY -B 16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_episode_loudness_master_r128.py \
  -i /tmp/master_cut.mp4 -o /tmp/master_r128.mp4 --preset douyin

# Multi-platform derivative transcode
$PY -B 50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_multiplatform_transcoder.py \
  /tmp/master_r128.mp4 --profile 50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_03_wechat_channels_9x16.json \
  --out /tmp/master_wechat.mp4

# Quick end-to-end vault regression check (47_)
$PY -B 47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py --quick
```

---

## 4. Failure Diagnosis & Instant Remediation Matrix / 常见质检失败速修表

| QC Check Failed | Root Cause | Immediate Fix |
| :--- | :--- | :--- |
| `faststart_moov_before_mdat` | `moov` atom at end of MP4 | Re-mux with `-c copy -movflags +faststart` |
| `no_full_range_yuvj` / `color_space` | Full-range `yuvj420p` or missing BT.709 tags | Re-encode with `-pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv` |
| `integrated_loudness` / `true_peak` | Audio outside `-14 ±1 LUFS` or `> -1.5 dBTP` | Run `16_/tools/auto_episode_loudness_master_r128.py` (dual-pass linear `loudnorm`, `-c:v copy`) |
| `head_not_black` / `head_not_silent` | >=0.5s black or >=1.0s silence in first 3s | Trim intro fade-in <= `0.35s` and add `35_` hook or `33_` riser at `t=0` |
| `highlight_clipping` (`Y > 250` > 18%) | Stacked `screen_blend` overlays too bright | Lower `screen_blend` opacity (`0.30–0.50`) and verify `format=gbrp` RGB blending |
| Opaque black box on `.webm` overlay | Decoded VP9 alpha without `libvpx-vp9` | Ensure `-c:v libvpx-vp9` precedes `-i` on every transparent `.webm` |
| `safe_zone_occlusion` | Subtitles/HUD inside bottom/right UI rail or `27_` clue center | Shift captions above bottom `14%` (9:16) / `10%` (16:9) and clear `[0.25..0.75, 0.30..0.70]` |
| `sidecar_zero_people` / `video-character-guard` | Non-compliant asset or code-drawn character | Replace via `search_assets(..., no_people=true, no_vocals=true)`; never draw characters in code |
