# CLAUDE.md — AI 视频素材库极速桥接

**简体中文** | [English](./docs/en/CLAUDE.md) | [官方网站](https://sbraveyoung.github.io/ai-video-vault/)

> **FIRST**: 进入本仓立即阅读根手册 [`AGENTS.md`](./AGENTS.md)（英文版 [`docs/en/AGENTS.md`](./docs/en/AGENTS.md)；引擎底层与 6 大架构细则见 [`AI_EDITOR_INTEGRATION_SPEC.md`](./AI_EDITOR_INTEGRATION_SPEC.md)）。
> **Scale**: **50 个连续类目**（`01_`–`50_`，零空缺）· **5,428** 项主资产（`01_`=292，`02_`=760，`07_`=38，`08_`=252，`12_`=117，`16_`=201，`21_`=86，`26_`=186，`38_`=56，`50_`=61）· **5,428** 份精简 `.meta.json` 侧车（总计 **10,856** 文件，**7.68 GB**，含 12 套同场景四机位套图 + 72 项原生 `3:4` 资产）。
> **Website**: https://sbraveyoung.github.io/ai-video-vault/ · **GitHub**: https://github.com/sbraveyoung/ai-video-vault · **Flagship Rehearsal**: [`examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md`](./examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md)

## 1. 优先通过 MCP 与模块化 Skills 接入

- **本地零依赖 MCP Server**（`mcp_server/ai_video_vault_mcp.py`，配置参考 `mcp_server/mcp_config_example.json`）：
  - **10 Tools**: `vault_doctor`、`search_assets`、`vault_neural_search`（ChromaDB + 多语言 MiniLM 跨语言神经检索，默认过滤人物/人声，优先复用 `18920` `/api/neural_search` 热守护 `<100ms` 并自动回退 `.venv`）、`get_asset_sidecar`、`validate_timeline`、`render_timeline`、`compile_voice_timeline`、`export_nle_project`、`run_prepublish_qc`、`run_director_autopilot`
  - **3 Resources**: `vault://manual/agents`、`vault://manual/spec`、`vault://index/router`
- **可选全局集成与本地后台服务**（`scripts/install_global_integration.py` 支持 `--apply` / `--verify` / `--json`）：
  - **18 条全局技能软链**：将 `skills/*/SKILL.md` 6 套技能统一软链至 `~/.agents/skills`、`~/.gemini/skills`、`~/.claude/skills`。
  - **4 份全局 MCP 客户端配置**：幂等注册 `ai-video-vault` 至 `~/.gemini/config/mcp_config.json`、`~/.gemini/settings.json`、`~/.claude.json`、`~/.codex/config.toml`。
  - **可选 macOS `LaunchAgent`**：守护本地 `preview_hub/server.py` 绑定 `127.0.0.1:18920`（也可直接前台运行 `python3 preview_hub/server.py`）。
- **一键导演成片与 Apple Silicon MPS 预审生产器**：
  - `26_/ai_director_autopilot.py`（及 MCP `run_director_autopilot`）面向 `douyin_9x16` / `xiaohongshu_3x4` / `wechat_16x9` / `bilibili_16x9` 全本地生成 5 产物套件（`timeline.edit.json`+`subtitles.ass`、R128 `final_master.mp4`+凭证、`qc_report.json`+联系表、`nle_handoff/` 剪映/FCPXML/OTIO、`platform_cover.png` 与 `bundle_manifest.json`）。
  - `16_/tools/comfyui_mps_h3_acestep_vault_producer.py` 面向 Apple Silicon MPS MiniMax H3 + ACE-Step v1 3.5B，默认只读 `--dry-run --validate-against-8188` 校验 20 项工作流与统一内存预算，实际提交 `/prompt` 严格锁定在 `--execute-approved` 门禁后。
- **跨机便携路径与开源媒体分片**：所有核心工具自动识别 `$AI_VIDEO_VAULT_ROOT` 与 `PATH`/`/opt/homebrew/bin` 下的 `ffmpeg`/`ffprobe`/`node`；新机先运行 `scripts/vault_doctor.py`，轻仓克隆后执行 `python3 scripts/fetch_media_shards.py --category all --pull`（或 `--category 01,08,27 --pull`）从 GitHub Releases `v1.1.0` 按 SHA-256 校验拉取 40 个二进制媒体分片。
- **离线全链路成片演练**：[`examples/showcase_rehearsal_v1/`](./examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md) 收录 `douyin_9x16` + `wechat_16x9` 双平台 Autopilot 完整时间轴、字幕、QC 报告、溯源凭证与剪映/FCPXML/OTIO 工程，对应成片 `07_/demo_37` 与 `demo_38`。

## 2. 推荐运行时环境

- **双 Python Venv 隔离边界**：
  - **核心 / MPS Venv** (PIL/NumPy/SciPy/可选 PyTorch): `$PYTHON_BIN`（如 `/path/to/python3`，Python 3.10+）
  - **神经检索 Venv** (ChromaDB + sentence-transformers MiniLM): `$ROOT/.venv/bin/python`（供 `scripts/build_chroma_index.py`、`scripts/chroma_search.py` 与 `preview_hub` 热子进程使用，与主 Python 环境隔离）
- **FFmpeg / FFprobe / Node.js**: 自动探测 `PATH` 与 `/opt/homebrew/bin`（推荐 FFmpeg 8+/9+ 与 Node.js 18+）
  - 若宿主 FFmpeg 无 `libass`，`26_.../ai_renderer_audio_subs.py` 自动回退至 Pillow 抗锯齿 RGBA PNG 字幕叠加。
  - 双遍响度母带优先调用 `16_.../tools/auto_episode_loudness_master_r128.py`（`-14 LUFS`，视频 `-c:v copy`）。
- **中文字体**: macOS 默认 `/System/Library/Fonts/STHeiti Medium.ttc` · `Hiragino Sans GB.ttc` · `Supplemental/Songti.ttc`（Linux/Windows 自动回退系统 CJK 字体）
- **本地交互预览与热神经检索服务**：本地运行 `python3 preview_hub/server.py`（或通过可选 macOS `LaunchAgent` `scripts/install_global_integration.py` 启动）后，在浏览器打开 `http://127.0.0.1:18920`（支持 HTTP 206 Range + 3D `.glb` + `.meta.json` 弹窗 + `/api/search` + `/api/neural_search` 持久化 `.venv` 热子进程）。

## 3. 高频 CLI 命令速查

```bash
export ROOT="${AI_VIDEO_VAULT_ROOT:-$PWD}"
export PY="${PYTHON_BIN:-python3}"
export ENG="$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"

# 1) 环境自检、全局集成验证 & 混合语义/多机位/3:4/光学检索（ai_semantic_index.npz + 238 词簇）
$PY -B "$ROOT/scripts/vault_doctor.py"
$PY -B "$ROOT/scripts/install_global_integration.py" --verify --json
$PY -B "$ENG/ai_asset_retriever.py" --room-pack room_01 --with-meta
$PY -B "$ENG/ai_asset_retriever.py" --aspect 3:4 --luma-min 150 --top-k 8
$PY -B "$ENG/ai_asset_retriever.py" --category 38 --query "古风酒楼" \
  --color-temp warm --luma-min 40 --luma-max 160 --top-k 5 --with-meta
$PY -B "$ENG/ai_asset_retriever.py" --category 02,41 --query "打雷" \
  --exclude-tag "循环铺底" --top-k 5

# 2) 一键导演 5 产物套件 / Apple Silicon MPS 预审生产器 / 口播编译
$PY -B "$ENG/ai_director_autopilot.py" --platform douyin_9x16 --room-pack room_01 \
  --title "午夜董事局密会" --out-dir /tmp/autopilot_bundle --dry-run
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/comfyui_mps_h3_acestep_vault_producer.py" \
  --dry-run --validate-against-8188 --json
$PY -B "$ENG/voice_to_timeline_compiler.py" \
  --prosody-profile 48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/vo_prosody_01_urban_suspense_twist_9x16.json \
  --out /tmp/vo_compile.edit.json --out-ass /tmp/vo_compile.ass

# 3) 声明式渲染（自动落盘 <out>.receipt.json 溯源凭证）& 无损多 NLE 导出（剪映/FCPXML/OTIO）
$PY -B "$ENG/ai_timeline_renderer.py" "$ENG/recipes/recipe_01.edit.json" \
  --out /tmp/ai_preview.mp4 --dry-run
$PY -B "$ENG/ai_nle_project_exporter.py" "$ENG/recipes/recipe_01.edit.json" \
  --format all --out-dir /tmp/nle_export
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_jianying_draft_builder.py" \
  --from-edit-json "$ENG/recipes/recipe_01.edit.json" --out-dir /tmp/jy_draft

# 4) 14 项回归套件（含 ChromaDB 神经检索冒烟）+ 视觉防遮挡巡检 + 发片前质检 + MCP 10 工具自测
$PY -B "$ROOT/47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py" --quick
"$ROOT/.venv/bin/python" -B "$ROOT/scripts/chroma_search.py" "雨夜霓虹" --aspect 9:16 --top-k 5 --json
$PY -B "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_visual_frame_inspector.py" \
  "$ENG/renders/ai_cut_01.mp4" --contact-sheet-out /tmp/qc_sheet.png
$PY -B "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_prepublish_qc_gate.py" \
  /tmp/ai_preview.mp4 --deep --visual-inspect \
  --profile "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/pub_profile_01_douyin_9x16_1080p30.json"
$PY -B "$ROOT/mcp_server/test_mcp_stdio.py"
```

## 4. 硬性红线（零例外）

1. **禁止 Glob/读取原始二进制媒体**：优先用 MCP `search_assets`/`get_asset_sidecar` 或 `ai_asset_retriever.py`，仅读命中素材的 `<filename>.meta.json`。
2. **禁止代码绘制人物与卡通角色（`video-character-guard`）**：严禁用 PIL/SVG/Canvas/HTML/Three.js/Manim/Remotion 画人或角色。
3. **严格遵守 `.meta.json`**：尊重 `compositing.mode`、`avoid_tags`、`license_tier`、`visual_cut_peak_sec`、`sync_peak_sec`、`transparent_viewport_bbox`、`slot_bboxes_px`、`text_safe_bbox_px`、`recommended_gain_db`。
4. **编码规范**：H.264 High `yuv420p` BT.709 TV `+faststart`（禁 `yuvj420p`）；透明 VP9 WebM 解码必在 `-i` 前加 `-c:v libvpx-vp9`；黑底滤色用 RGB `format=gbrp` `screen`；音频 48 kHz `-14 LUFS`。
5. **只读保护**：勿修改 `01_`–`50_` 既有素材，临时文件落 `/tmp/`。
