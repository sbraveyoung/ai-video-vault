# AI Video Vault 贡献指南

[English](../../CONTRIBUTING.md) | **简体中文**

感谢你为 **AI Video Vault** 做出贡献！本项目是一套涵盖 50 大类（`01_`–`50_`）、5,428 份核心资产的 AI 原生视频生产素材库、离线 FFmpeg 自动剪辑引擎与零依赖 MCP 服务。

本文档明确所有代码、文档与素材贡献的技术契约、许可协议、强制校验闭环与 Pull Request 流程。

- 官方网站（内置浏览器端本地 AI 语义检索）：
  https://sbraveyoung.github.io/ai-video-vault/
- GitHub 仓库：
  https://github.com/sbraveyoung/ai-video-vault
- 媒体分片发布页（GitHub Releases）：
  https://github.com/sbraveyoung/ai-video-vault/releases

---

## 1. 仓库架构与存储边界

AI Video Vault 采用「轻量 Git 核心仓 + SHA-256 校验 Release 媒体分片」分层架构：

- **直接提交至 Git（轻量克隆约 `25 MB`）**：
  - Python 剪辑引擎（`26_/`）、发布质检与转码工具（`50_/`）、MCP 服务（`mcp_server/`）、本地预览中心（`preview_hub/`）、维护脚本（`scripts/`）与 6 套模块化技能（`skills/`）。
  - 全部 `5,428` 份 1:1 `*.meta.json` 侧车文件及根目录检索/路由索引（`ai_catalog_index.jsonl`、`ai_tag_router.json`、`ai_semantic_index.npz`、`manifest.json`、`media_shards_manifest.json`）。
  - 轻量文本/代码类资产：`.cube` 3D LUT、`.glsl` 着色器、`.sh` FFmpeg 滤镜脚本、`.svg` 矢量图解、`.ass`/`.srt`/`.json` 字幕样式与镜头配方、`.html` 零 CDN 离线动态工作室、ComfyUI 工作流 JSON、`.md` 制作手册及轻量 NLE 工程导出文件。
- **通过 GitHub Releases 分发（40 个压缩分片，压缩后 `7.29 GB` / 解压后 `7.68 GB`）**：
  - 重型二进制媒体：`.mp4`、`.webm`、`.wav`、`.mp3`、`.png`、`.jpg`、`.glb`、`.obj`/`.mtl`。
  - **严禁直接向 Git 提交重型二进制媒体文件。** 如需贡献二进制媒体（如转场视频、音效、3D 模型等），请使用 **Asset Contribution** Issue 模板提交审核与分片打包；文本/代码类资产可直接通过 PR 提交。

---

## 2. 不可妥协的五条硬性红线

所有贡献必须同时满足以下五项仓库不变量：

1. **零代码画人（`video-character-guard`）**：
   - 严禁提交任何使用 Pillow、SVG、Canvas、HTML/CSS、Three.js、Manim 或 Remotion 绘制人物主体、五官或卡通/动物角色的代码或模板。
2. **默认无人物 / 无人声安全闸门**：
   - 所有新增素材与模板必须保持无人物、无人声（`"contains_people": false`、`"contains_vocals": false`），确保 AI 自动剪辑流水线默认安全可用。
3. **严格的广电级编码与技术契约**（适用于媒体贡献）：
   - **MP4 视频**：H.264 High Profile、`yuv420p`（严禁 `yuvj420p`）、BT.709 TV 色域（`tv`）、`+faststart`。
   - **透明 WebM 视频**：原生 VP9 `yuva420p` 真透明通道（解码须在 `-i` 前指定 `-c:v libvpx-vp9`）。
   - **滤色叠层（Screen Blend）**：纯黑底 `#000000`，适配 `format=gbrp` `screen` 混合模式。
   - **音频**：48 kHz 立体声 WAV/MP3；成片响度遵循 `-14 LUFS` / `-1.5 dBTP`（人声槽背景乐为 `-20 LUFS`）。
   - **3D LUT**：标准 `33x33x33` `.cube` 格式，且必须通过 `ffmpeg -vf lut3d` 校验。
4. **零个人路径与密钥泄漏**：
   - 严禁提交包含本机绝对路径（如 `/Users/<用户名>`、`C:\Users\<用户名>`）、私有内网地址、API Token 或 `.env` 的内容。所有路径必须基于 `AI_VIDEO_VAULT_ROOT` 或 `Path(__file__).resolve()` 动态解析。
5. **1:1 `.meta.json` 侧车一致与清晰许可**：
   - `01_`–`50_` 下每个主资产都必须配有同名侧车 `<文件名>.meta.json`，显式声明 `license_tier`、`avoid_tags`、`compositing.mode` 以及 `contains_people` / `contains_vocals` 布尔字段。

---

## 3. 贡献内容许可协议要求

提交 PR 或素材 Issue 即代表你确认拥有对应内容的合法授权，并同意按 [`LICENSE`](../../LICENSE) 中的分层协议发布：

| 贡献类型 | 必填 `license_tier` | 适用协议 |
| :--- | :--- | :--- |
| 代码、MCP 工具、脚本、着色器、ComfyUI JSON、HTML5 工作室、文档、侧车 | `MIT-Code-And-Docs` | MIT License |
| 程序化合成媒体、LUT、SVG、音效、转场、3D 道具 | `CC0-1.0-Procedural` | CC0 1.0 Universal（公有领域） |
| AI 生成静态空镜/道具图（须注明生成模型来源） | 显式模型层级（如 `AI-Generated-*`） | 须声明 `source_model` 并符合上游模型服务条款 |

**严禁**提交第三方商业图库/素材库搬运内容、有版权音乐/音效、爬虫抓取内容或带水印媒体。

---

## 4. 本地开发环境准备

```bash
# 1) Fork 并克隆轻量核心仓库（约 25 MB）
git clone https://github.com/<your-username>/ai-video-vault.git
cd ai-video-vault

# 2) 可选：30 秒拉取新手体验包（约 100-140 MB，v1.2.0）用于本地渲染验证
python3 scripts/fetch_media_shards.py --preset starter --pull

# 3) 运行环境自检（Python 3.10+、FFmpeg/ffprobe、滤镜与索引完整性）
python3 scripts/vault_doctor.py
```

若改动涉及跨语种神经向量检索（`vault_neural_search` / `scripts/chroma_search.py`），请保持 ChromaDB 与 Sentence-Transformers 依赖隔离在仓库独立的 `.venv` 中，勿污染主 Python 运行环境。

---

## 5. 提交 PR 前的强制校验闭环

在仓库根目录依次执行以下校验命令，确保全部命令返回退出码 `0`：

```bash
export PY="${PYTHON_BIN:-python3}"

# 1) 规范化并严格校验全部 5,428+ 份侧车文件
$PY -B scripts/slim_and_normalize_sidecars.py --apply
$PY -B 16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py --strict

# 2) 重建资产目录、SVD 语义索引、分片清单与画廊元数据（当资产或侧车变更时）
$PY -B scripts/build_ai_catalog_index.py
$PY -B scripts/build_semantic_search_index.py
$PY -B scripts/export_opensource_release.py --manifest-only
$PY -B scripts/build_final_manifest_and_gallery.py

# 3) 全库资产与完整性核验
$PY -B scripts/verify_assets.py

# 4) 14 项端到端回归测试 + MCP 10 工具 stdio 自测
$PY -B 47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py --quick
$PY -B mcp_server/test_mcp_stdio.py
```

若本次 PR 仅涉及文档、治理配置或 MCP 服务逻辑，未修改 `01_`–`50_` 资产与侧车，至少须执行：

```bash
python3 scripts/vault_doctor.py
python3 mcp_server/test_mcp_stdio.py
```

---

## 6. 提交流程与规范

1. 从 `main` 拉出语义清晰的功能分支（例如 `feat/glsl-film-halation`、`fix/mcp-sidecar-path`、`docs/zh-contributing`）。
2. 每个 PR 聚焦单一主题，避免夹带无关格式化改动。
3. 提交信息遵循 Conventional Commits（`feat:`、`fix:`、`docs:`、`refactor:`、`test:`、`chore:`）。
4. 完整勾选 `.github/PULL_REQUEST_TEMPLATE.md` 中的检查项，并在 PR 描述中附上本地校验输出。
5. 修改面向用户的核心根目录文档时，请同步维护中英双语一致（如 `README.md` 与 `README.zh-CN.md`、`CONTRIBUTING.md` 与 `docs/zh-CN/CONTRIBUTING.md`）。

---

## 7. 社区准则与安全通报

所有贡献者与维护者均须遵守 [`CODE_OF_CONDUCT.md`](../../CODE_OF_CONDUCT.md)。如发现安全漏洞，请**勿**在公开 Issue 中披露，请严格按照 [`SECURITY.md`](../../SECURITY.md) 的私密通道上报。
