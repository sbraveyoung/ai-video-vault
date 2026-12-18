# AI 视频自动剪辑智能体接入与调度技术规范（50 大类 · 6 大架构升级版）

**简体中文** | [English](./docs/en/AI_EDITOR_INTEGRATION_SPEC.md) | [官方网站](https://sbraveyoung.github.io/ai-video-vault/)

> **Repository Root**: `$AI_VIDEO_VAULT_ROOT`（默认按脚本位置自动定位仓库根 `/path/to/ai-video-vault`）
> **Official Website**: https://sbraveyoung.github.io/ai-video-vault/ · **GitHub Repo**: https://github.com/sbraveyoung/ai-video-vault
> **Library Scale**: **50 Contiguous Categories** (`01_`–`50_`, 0 gaps) · **5,428 Primary Assets** (`01_`=292, `02_`=760, `07_`=38, `08_`=252, `12_`=117, `16_`=201, `21_`=86, `26_`=186, `38_`=56, `50_`=61) · **5,428 slimmed `.meta.json` Sidecars** (100% 1:1 parity, 10,856 files, 7.68 GB, 0 duplicate `asset_id`)
> **Flagship Rehearsal**: [`examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md`](./examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md) (`douyin_9x16` + `wechat_16x9` full 5-artifact bundles + `07_/demo_37` & `demo_38`)
> **Engine, Protocol & QA**: `mcp_server/` (**10 Tools** incl. `vault_neural_search` & `run_director_autopilot` + 3 Resources) · `skills/` (6 Modular Style Skills, 18 Global Symlinks) · `scripts/install_global_integration.py` (4 MCP Configs + Optional macOS `LaunchAgent` for local `preview_hub/server.py` `/api/search` & warm `/api/neural_search`) · `26_` (Hybrid Retriever + Voice Compiler + Renderer + Multi-NLE Exporter + `ai_director_autopilot.py` + 124 Recipes + 54 Proofs) · `.venv` + `.chroma/` (ChromaDB + Multilingual MiniLM isolated from core `.venv`) · `16_` (`comfyui_mps_h3_acestep_vault_producer.py`) · `47_` (**14-Check** Regression Suite) · `50_` (Visual Frame Inspector + Multi-Platform QC Gate)

---

## 1. Six-Layer Production Architecture / 六层闭环架构

1. **Slimmed Sidecar & Provenance Layer (`<filename>.meta.json` + `LICENSE`)**：全库 `01_`–`50_` 共 **5,428** 项主资产 100% 配齐精简同目录侧车（由 `scripts/slim_and_normalize_sidecars.py` 去重归一化），统一附 `license_tier`（`CC0-1.0-Procedural` 3,836 / `MIT-Code-And-Docs` 1,309 / `AI-Generated-NanoBanana3` 276 / `Legacy-V1-Sample` 7）与结构化 `avoid_tags`；12 套同场景四机位套图（`room_01..08` + `eraroom_01..04`，共 48 张）顶层附 `room_pack_id`、`camera_angle_role`（`a1_wide_establishing` / `a2_ots_focus` / `a3_reverse_doorway` / `a4_detail_corner`）与 `sibling_angle_paths`，由 `16_.../tools/ai_meta_validator.py --strict` 零警告把关。
2. **Hybrid Semantic, Neural Vector, Multi-Angle & Optical Retrieval Layer**：`scripts/build_ai_catalog_index.py` 生成 5,428 行 `ai_catalog_index.jsonl` 与 `ai_tag_router.json`；`scripts/build_semantic_search_index.py` 生成 128 维 `float16` Truncated-SVD 离线矩阵 `ai_semantic_index.npz`（3.45 MB）；`26_.../ai_asset_retriever.py` 融合精确词项 + 238 组双语概念簇 + SVD（`<50ms`），支持 `--room-pack`、`--aspect 3:4`、`--exclude-tag`、`--luma-*`、`--color-temp`。另由本仓独立 `.venv`（与 ComfyUI `.venv` 隔离）维护 `.chroma/` ChromaDB + 多语言 MiniLM 跨语言神经向量索引（`scripts/build_chroma_index.py` / `scripts/chroma_search.py`，支持 `--top-k`、`--category`、`--aspect`、`--asset-type`、默认 `--no-people`/`--no-vocals`）；`preview_hub/server.py`（`127.0.0.1:18920`）暴露 `/api/search` 与懒加载持久化 `.venv` `--stdio-worker` 的 `/api/neural_search` 热守护（热查询 `<100ms`，CLI/MCP 自动命中并在不可达时回退本地 `.venv`）。
3. **MCP Protocol, Global Integration & Modular Style Skills Layer**：零第三方依赖的 JSON-RPC 2.0 stdio 服务 `mcp_server/ai_video_vault_mcp.py` 暴露 **10 Tools**（`vault_doctor`、`search_assets`、`vault_neural_search`、`get_asset_sidecar`、`validate_timeline`、`render_timeline`、`compile_voice_timeline`、`export_nle_project`、`run_prepublish_qc`、`run_director_autopilot`）与 **3 Resources**（`vault://manual/agents`、`vault://manual/spec`、`vault://index/router`）；可选 macOS 安装器 `scripts/install_global_integration.py`（`--apply` / `--verify` / `--json`）支持幂等部署 18 条全局技能软链（6 套 `skills/*/SKILL.md` → `~/.agents/skills`、`~/.gemini/skills`、`~/.claude/skills`）、4 份全局 MCP 客户端配置与可选本地预览后台 `LaunchAgent`（`127.0.0.1:18920`）。
4. **Turnkey Director Autopilot, Voice Compiler & Declarative Renderer**：`26_.../ai_director_autopilot.py`（及 MCP 工具 `run_director_autopilot`）面向 `douyin_9x16`、`xiaohongshu_3x4`、`wechat_16x9`、`bilibili_16x9` 全本地编排并输出 5 产物交付套件（`timeline.edit.json` + `subtitles.ass`、R128 母带 `final_master.mp4` + `.receipt.json`、`qc_report.json` + `visual_contact_sheet.png`、`nle_handoff/` 剪映/FCPXML/OTIO、`platform_cover.png` 与 `bundle_manifest.json`），严格零外部生图/生视频 API 调用；`26_.../voice_to_timeline_compiler.py` 支持 Tier A/B/C 口播编译与 `36_` `afir` 卷积混响 IR；`26_.../ai_timeline_renderer.py` 自动写 `<out>.receipt.json`。
5. **Lossless Multi-NLE Exporter & Apple Silicon MPS Producer**：`26_.../ai_nle_project_exporter.py`（及 `16_.../tools/auto_jianying_draft_builder.py --from-edit-json`）零 `ffprobe` 开销水合侧车，无损导出 **剪映 Pro/CapCut 草稿**、**FCPXML 1.10** 与 **OpenTimelineIO `.otio`**；`16_.../tools/comfyui_mps_h3_acestep_vault_producer.py` 针对 Apple Silicon MPS 本机 ComfyUI 编排 8 镜 MiniMax H3（`snap17` 17k+5 / 32 倍数画幅 / 相对开销 < 3.0x）+ 12 首 ACE-Step v1 3.5B 纯器乐无 vocals 音轨，严格默认只读 `--dry-run --validate-against-8188`（校验节点、模型与统一内存预算），实际提交 `/prompt` 仅在显式授权 `--execute-approved` 时放行且强制 `concurrency=1`。
6. **Visual Anti-Occlusion QC, Preflight & Open-Source Shards**：`50_.../ai_visual_frame_inspector.py`（已集成至 `ai_prepublish_qc_gate.py --visual-inspect`）抽帧生成 3×3 联系表检测过曝（`Y > 250`）、黑帧、平台 UI 危险区/道具中心遮挡与切镜亮度跳变；`scripts/vault_doctor.py` 负责跨平台自检；`scripts/export_opensource_release.py` + `media_shards_manifest.json` + `scripts/fetch_media_shards.py` + `.gitignore`/`.gitattributes` 实现轻仓代码与 40 个 GitHub Releases `v1.1.0` 二进制媒体分片解耦（`python3 scripts/fetch_media_shards.py --category 27 --pull` 即可按 SHA-256 拉取）。

---

## 2. Hybrid Retrieval, Voice Compiler & Multi-NLE CLI

```bash
export ROOT="${AI_VIDEO_VAULT_ROOT:-$PWD}"
export PY="${PYTHON_BIN:-python3}"
export ENG="$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"

# 混合语义检索 + 同场景四机位套图 + 原生 3:4 + 亮度/色温过滤（默认严格过滤人物与人声）
$PY -B "$ENG/ai_asset_retriever.py" --room-pack room_01 --with-meta
$PY -B "$ENG/ai_asset_retriever.py" --aspect 3:4 --luma-min 150 --top-k 8
$PY -B "$ENG/ai_asset_retriever.py" --category 38 --query "古风酒楼" \
  --color-temp warm --luma-min 40 --luma-max 160 --top-k 5 --with-meta
$PY -B "$ENG/ai_asset_retriever.py" --category 02,41 --query "打雷" \
  --exclude-tag "循环铺底" --top-k 5

# 音频优先口播编译器（支持 --voice + --script / --whisper-json / --prosody-profile）
$PY -B "$ENG/voice_to_timeline_compiler.py" \
  --prosody-profile 48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_01_urban_suspense_twist_9x16.json \
  --room-ir 36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_04_modern_apartment_0.65s.wav \
  --out /tmp/vo_compiled.edit.json --out-ass /tmp/vo_compiled.ass

# 一键导演 5 产物套件（douyin_9x16 / xiaohongshu_3x4 / wechat_16x9 / bilibili_16x9）
$PY -B "$ENG/ai_director_autopilot.py" --platform douyin_9x16 --room-pack room_01 \
  --title "午夜董事局密会" --out-dir /tmp/autopilot_bundle --dry-run

# Apple Silicon MPS MiniMax H3 + ACE-Step 20 项只读预审校验（实际生成需 --execute-approved）
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/comfyui_mps_h3_acestep_vault_producer.py" \
  --dry-run --validate-against-8188 --json

# 无损导出剪映草稿 / FCPXML 1.10 / OTIO
$PY -B "$ENG/ai_nle_project_exporter.py" "$ENG/recipes/recipe_01.edit.json" \
  --format all --out-dir /tmp/nle_export
```

---

## 3. Complete `compositing.mode` Dispatch Table / 全量 24 种合成模式（5,428 项）

| `compositing.mode` | Count | Typical Categories | FFmpeg / Engine Dispatch Rule |
| :--- | ---: | :--- | :--- |
| `direct_track` | 918 | `01_`, `05_`预览, `08_`, `09_`, `18_`, `19_`, `20_`, `26_`, `27_`, `30_`, `35_`, `38_` | 主轨直放；静帧自动 Ken Burns；`scale=increase+crop` 禁拉伸 |
| `screen_blend` | 535 | `03_`, `04_`, `11_`, `13_`, `22_`, `23_`, `24_`, `29_`, `31_`, `32_`, `34_`, `37_`, `42_` | 黑底光效/HUD/光晕/转场；`format=gbrp` RGB 下 `screen`，禁 YUV 抬黑 |
| `alpha_over` | 926 | `01_`UI, `04_`/`11_`/`13_`/`22_`/`23_`/`24_`/`29_`/`30_`/`32_`/`35_`/`37_`/`42_`/`44_`/`46_` WebM, `14_`/`49_` SVG, `20_`/`21_`/`34_` PNG | 原生 Alpha 叠加；**解码 VP9 `.webm` 必在 `-i` 前加 `-c:v libvpx-vp9`** |
| `luma_matte` | 133 | `03_`, `10_`, `39_` | 黑白遮罩；`alphamerge` 赋给 Shot B 后与 Shot A `overlay` |
| `lut3d_grade` | 130 | `06_` `.cube` | `lut3d=file=...` 按 `recommended_intensity`（默认 `0.55–0.85`）混合 |
| `overlay_blend` / `multiply_blend` | 41 | `10_`, `34_` | 胶片颗粒与底纹；`gbrp` 下 `0.2–0.35` 低不透明度叠加 |
| `chroma_key` | 2 | `04_` 绿幕 | `colorkey` / `chromakey` 去绿底后合成 |
| `audio_bus` | 1030 | `02_`, `33_`, `36_`, `40_`, `41_`, `45_` | 按 `recommended_gain_db` 分配四轨电平（BGM `-20` / 环境 `-26` / 鼓 `-14` / 音效 `-10` dB） |
| `audio_bed_voice_pocket` | 32 | `28_` 人声槽混音 | 预挖 `1000–3500 Hz -3.4 dB` 并母带至 `-20 LUFS`，`0.0 dB` 垫口播 |
| `convolution_ir_wav` | 16 | `36_` 空间脉冲响应 IR | FFmpeg `afir=dry=10:wet=6` 对 `audio.voiceover` / 拟音施加真实空间混响 |
| `beat_sync_grid_json` / `beat_grid_recipe_json` | 40 | `31_` 节拍网格 | 解析 `beats_sec` / `cut_points_sec` / `drop_sec` 驱动卡点切镜 |
| `camera_curve_json` | 24 | `32_` 运镜曲线 | 映射逐帧 `dx`/`dy`/`zoom`/`roll` 至 `crop`/`zoompan`/`rotate` |
| `subtitle_burn_in` / `subtitle_preset_spec` | 116 | `12_` `.ass`/`.srt`/`.json` | 自动检测 `libass`，缺失时无感切换 Pillow 抗锯齿 RGBA 叠加 |
| `manifest_recipe_json` | 149 | `15_`, `26_`词库, `28_`, `40_`, `43_`, `47_`, `48_`, `49_`, `50_` | 同义词库/分轨/剧本 Cue/SSML 气口/Lottie/发布规格/回归清单 |
| `pipeline_tool` | 335 | `16_`, `26_`, `47_`, `50_` | ComfyUI MPS JSON、Python CLI（含一键导演与 MPS 预审）、NLE 导出与宏、`.edit.json` 配方 |
| `3d_scene_import` | 315 | `05_` `.glb`/`.obj`/`.mtl` | 导入 Blender / Three.js / C4D / AE |
| `browser_render_export` | 160 | `17_` 零 CDN HTML5 工作室 | 浏览器离线调参导出 WebM / PNG / WAV / SRT |
| `shader_post_fx` / `cli_filter_chain` | 176 | `25_`, `34_` `.glsl`/`.sh` | GLSL ES 3.00 着色器 / macOS FFmpeg 滤镜脚本 |
| `reference_or_tool` / `reference_only` | 350 | `01_`, `06_`, `07_`, `12_`, `14_`, `15_`, `16_`, `25_`, `26_`, `43_`, `48_`, `50_` | 样片对标、剧本/口播蓝图、发布 SOP 与文档 |

---

## 4. Provenance Receipts, Visual QC & Broadcast Standards

1. **Frame-Accurate Sync & Safe Viewports**：转场按 `visual_cut_peak_sec` 对齐（$t_{\text{start}}=\max(0, t_{\text{cut}}-\text{peak})$）；音频瞬态按 `sync_peak_sec` 对齐；主体与字幕严格落入 `transparent_viewport_bbox`、`slot_bboxes_px`、`text_safe_bbox_px` 与 `endcard_slot_bboxes_px`。
2. **Render Provenance Receipt (`<out>.receipt.json`)**：每次非 `dry_run` 渲染（输出在 `01_`–`50_` 外时默认开启，可用 `--receipt-out` 或 `--no-receipt` 控制）自动记录 `timeline_sha256`、`output_sha256`、`cut_points_sec`、`ffmpeg_cmd` 及所有使用素材的 `asset_id`、`sha256_head64k`、`license_tier`、`timeline_window_sec`。
3. **Visual Frame Inspector (`50_/ai_visual_frame_inspector.py`)**：抽取最多 9 帧代表画面检测高光过曝（BT.709 `Y > 250`）、内段死黑帧（`mean_luma < 3.5`）、平台 UI 危险区与 `27_` 线索道具中心遮挡、相邻切镜亮度跳变，并可输出 3×3 标注联系表 PNG；通过 `ai_prepublish_qc_gate.py --visual-inspect` 或 `ai_timeline_renderer.py --inspect-frames` 一键联动。
4. **Broadcast Output Specs**：`libx264` High (`Level 4.1`), `yuv420p`, `BT.709` TV, CFR, `-movflags +faststart`; 48kHz Stereo AAC 192k (`loudnorm -14 LUFS`, `-1.5 dBTP` + `alimiter`); 无 `libass` 时自动启用 Pillow RGBA 字幕叠加。

---

## 5. End-to-End Verification & Rebuild Pipeline

```bash
export ROOT="${AI_VIDEO_VAULT_ROOT:-$PWD}"
export PY="${PYTHON_BIN:-python3}"

# 便携自检（含 chroma_neural_index）+ 全局集成验证 + 侧车严格校验 + 全量资产验收 + 14 项回归套件 + MCP 10 工具验证
$PY -B "$ROOT/scripts/vault_doctor.py"
$PY -B "$ROOT/scripts/install_global_integration.py" --verify --json
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" --strict
$PY -B "$ROOT/scripts/verify_assets.py"
$PY -B "$ROOT/47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py" --quick
$PY -B "$ROOT/mcp_server/test_mcp_stdio.py"
"$ROOT/.venv/bin/python" -B "$ROOT/scripts/chroma_search.py" "雨夜霓虹" --aspect 9:16 --top-k 5 --json
```

本地交互媒体与侧车浏览器：运行 `python3 preview_hub/server.py`（或通过可选 macOS `LaunchAgent` `scripts/install_global_integration.py` 启动）后，在本机浏览器打开 `http://127.0.0.1:18920`（仅限本机启动服务后访问）。
