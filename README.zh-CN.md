# AI Video Vault — 50 大类全品类 AI 原生视频创作资产库

[English](./README.md) | **简体中文** | [官方网站与在线 AI 检索](https://sbraveyoung.github.io/ai-video-vault/)

> 严格零代码画人、默认无人物/无人声安全门禁、100% 确定性校验通过：**50 个连续类目（`01_`–`50_` 零空缺）· 5,428 项主资产 + 5,428 份 1:1 `.meta.json` 侧车（总计 10,856 文件 · 7.68 GB）**。
> 全面适配 **AI 自动剪辑 Agent（Antigravity / Claude Code / Codex / Cursor）/ 剪映（CapCut）/ Premiere Pro / Final Cut Pro / DaVinci Resolve / After Effects / Blender / ComfyUI (Apple Silicon MPS) / OBS / Seedance / Veo / MiniMax H3 / LTX-2.5**。

- 官方网站与浏览器本地 5,428 资产 AI 语义检索（GitHub Pages）：
  https://sbraveyoung.github.io/ai-video-vault/
- GitHub 开源仓库：
  https://github.com/sbraveyoung/ai-video-vault
- GitHub Releases `v1.2.0`（`85.8 MiB` 轻量入门包与 1080p 宣传片）：
  https://github.com/sbraveyoung/ai-video-vault/releases/tag/v1.2.0
- GitHub Releases `v1.1.0`（40 个 SHA-256 校验全量二进制媒体分片）：
  https://github.com/sbraveyoung/ai-video-vault/releases/tag/v1.1.0

![AI Video Vault 15s Workflow Demo](./docs/assets/demo_preview.gif)

![50 大类资产总览](./preview_hub/overview.png)

## 零部署体验浏览器本地 AI 语义检索

无需克隆仓库、无需后端与 API Key，打开官网即可在浏览器本地毫秒级检索全部 **5,428 项资产**：

- 在线交互资产浏览器与 AI 语义搜索：
  https://sbraveyoung.github.io/ai-video-vault/

内置**瞬时混合检索（Instant Hybrid）**（中英双语词元 + 238 概念词簇 + 画幅/分类/合成模式筛选）与**浏览器本地神经向量检索**（Transformers.js 多语言 MiniLM + 2.0 MB int8 量化矩阵 `neural_embeddings_q8.bin`，纯前端离线推理）。

## 30 秒极速上手（首选 85.8 MiB Starter Pack 入门包）

本 Git 仓库采用**轻量化代码 + 侧车 + 语义索引架构**（`< 45 MB` 即可克隆全部代码、引擎、配方、文档与 `5,428` 份 `.meta.json` 语义侧车）。首选 **`85.8 MiB` Starter Pack 入门包（52 项精选高频资产、覆盖 13 大类、30 秒跑通全流程，`v1.2.0`）**，也可按场景预设或按类目按需拉取 GitHub Releases `v1.1.0` 上的 **40 个确定性 SHA-256 校验全量分片**：

```bash
# 1) 克隆轻量主仓（约 40 MB，含全部 5,428 份 .meta.json、索引、MCP Server 与剪辑引擎）
git clone https://github.com/sbraveyoung/ai-video-vault.git
cd ai-video-vault

# 2) 首选：30 秒拉取 85.8 MiB 入门包（52 项精选资产，开箱直跑 Autopilot 演练，v1.2.0）
python3 scripts/fetch_media_shards.py --preset starter --pull

# 或按场景预设 / 全量 40 分片（~7.7 GB，v1.1.0）按需拉取并 SHA-256 校验：
python3 scripts/fetch_media_shards.py --list
python3 scripts/fetch_media_shards.py --preset drama9x16 --pull      # 9:16 竖屏短剧与悬疑制作包
python3 scripts/fetch_media_shards.py --preset xhs34 --pull          # 3:4 小红书生活方式与商业展示包
python3 scripts/fetch_media_shards.py --preset explainer16x9 --pull  # 16:9 知识科普与数据图表包
python3 scripts/fetch_media_shards.py --category all --pull          # 全量 40 分片（~7.7 GB）

# 3) 环境自检与语义检索
python3 scripts/vault_doctor.py
python3 26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_asset_retriever.py --query "雨夜霓虹" --aspect 9:16 --top-k 5
```

## 三大接入路径

1. **MCP Protocol 与模块化 Skills（AI Agent 首选）**：
   - 零第三方依赖 JSON-RPC 2.0 stdio 服务：`mcp_server/ai_video_vault_mcp.py`（详见 [`mcp_server/README.zh-CN.md`](./mcp_server/README.zh-CN.md) 与 `mcp_server/mcp_config_example.json`），暴露 **10 Tools**（`vault_doctor`、`search_assets`、`vault_neural_search`、`get_asset_sidecar`、`validate_timeline`、`render_timeline`、`compile_voice_timeline`、`export_nle_project`、`run_prepublish_qc`、`run_director_autopilot`）与 **3 Resources**（`vault://manual/agents`、`vault://manual/spec`、`vault://index/router`）。
   - 6 套模块化风格技能包（`skills/*/SKILL.md`）与可选 macOS 全局安装脚本（`scripts/install_global_integration.py`，可一键部署技能软链、MCP 客户端配置及可选后台预览 `LaunchAgent`）。
2. **CLI 引擎、双路语义检索与一键导演 Autopilot（Python 流水线）**：
   - **双路语义检索**：`26_/ai_asset_retriever.py`（精确词项 + 238 词簇 + 128 维 SVD `ai_semantic_index.npz`，`<50ms`）与本仓独立 `.venv` 维护的 `.chroma/` ChromaDB + 多语言 MiniLM 跨语言神经索引（`scripts/chroma_search.py` 经本地热守护 `/api/neural_search` `<100ms` 响应，不可达时自动回退 `.venv`）。
   - **一键导演成片**：`26_/ai_director_autopilot.py` 面向 `douyin_9x16` / `xiaohongshu_3x4` / `wechat_16x9` / `bilibili_16x9` 全本地生成 5 产物套件（时间轴与字幕、R128 成片与 `.receipt.json` 溯源凭证、50_ 深度视觉防遮挡 QC 报告、多 NLE 工程、平台封面与清单）。
3. **多 NLE 无损工程移交（专业剪辑师与团队）**：
   - `26_/ai_nle_project_exporter.py` 与 `16_/tools/auto_jianying_draft_builder.py --from-edit-json` 直接从 `.meta.json` 侧车水合元数据，无损导出 **剪映草稿（`draft_content.json`）**、**FCPXML 1.10** 与 **OpenTimelineIO `.otio`** 工程。

## 本地交互预览中心（Local Preview Hub）

在本地启动零第三方依赖的交互式媒体预览、3D `.glb` 旋转查看、`.meta.json` 侧车透视与双路检索服务：

```bash
python3 preview_hub/server.py
```

本地服务启动后，在浏览器打开 `http://127.0.0.1:18920`（仅限启动本机服务后本地访问；支持 HTTP 206 Range 音视频拖拽播放、3D 交互预览、`/api/search` 混合检索与 `/api/neural_search` ChromaDB 热守护）。

## 旗舰全自动离线出片演练

- 完整演练报告与一键复现命令：[`examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md`](./examples/showcase_rehearsal_v1/REHEARSAL_REPORT.md)
- 四幕分镜脚本：[`examples/showcase_rehearsal_v1/script_brief.md`](./examples/showcase_rehearsal_v1/script_brief.md)
- 演练双平台成片样片（`07_showcase_demo_成片样片/`）：`demo_37_autopilot_rehearsal_9x16_midnight_neon.mp4`（抖音 9:16，`-14.0 LUFS`，26 PASS / 0 FAIL）与 `demo_38_autopilot_rehearsal_16x9_midnight_neon.mp4`（微信视频号/B站 16:9，`-16.3 LUFS`，26 PASS / 0 FAIL），对应轻量时间轴、字幕、QC 报告、溯源凭证（`.receipt.json`）及剪映/FCPXML/OTIO 工程全部随 Git 仓直接检出。

## 中英双语文档、社区贡献与发布工具箱

- **项目总览 README**：简体中文（[`README.zh-CN.md`](./README.zh-CN.md)）· English（[`README.md`](./README.md)）
- **AI Agent 总控手册**：简体中文（[`AGENTS.md`](./AGENTS.md) / [`docs/zh-CN/AGENTS.md`](./docs/zh-CN/AGENTS.md)）· English（[`docs/en/AGENTS.md`](./docs/en/AGENTS.md)）
- **Claude Code 极速桥接**：简体中文（[`CLAUDE.md`](./CLAUDE.md)）· English（[`docs/en/CLAUDE.md`](./docs/en/CLAUDE.md)）
- **引擎接入与合成技术规范**：简体中文（[`AI_EDITOR_INTEGRATION_SPEC.md`](./AI_EDITOR_INTEGRATION_SPEC.md)）· English（[`docs/en/AI_EDITOR_INTEGRATION_SPEC.md`](./docs/en/AI_EDITOR_INTEGRATION_SPEC.md)）
- **MCP Server 配置指南**：简体中文（[`mcp_server/README.zh-CN.md`](./mcp_server/README.zh-CN.md)）· English（[`mcp_server/README.md`](./mcp_server/README.md)）
- **贡献指南与安全策略**：中文贡献指南（[`docs/zh-CN/CONTRIBUTING.md`](./docs/zh-CN/CONTRIBUTING.md)）· English（[`CONTRIBUTING.md`](./CONTRIBUTING.md)）· [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md) · [`SECURITY.md`](./SECURITY.md)
- **开源冷启动发布手册**：[`docs/launch/LAUNCH_PLAYBOOK.md`](./docs/launch/LAUNCH_PLAYBOOK.md)
- **协议与核心索引**：[`LICENSE`](./LICENSE) · `starter_pack_manifest.json` · `media_shards_manifest.json` · `ai_catalog_index.jsonl`（5,428 行）· `ai_tag_router.json` · 128 维离线 SVD 矩阵 `ai_semantic_index.npz` · `.chroma/` 神经向量索引

## 50 大分类资产全景总表（`01_`–`50_`）

| 分类目录 | 主资产数 | 核心内容与亮点 |
| :--- | ---: | :--- |
| `01_images_图片素材/` | **292** | 92 无人物自然空镜 + 32 日常实景 + 32 现代四机位套图(8套) + 16 高明度白昼实景 + 32 小红书原生3:4实景 + 80 RGBA 透明UI + 8 V1 |
| `02_audio_音频素材/` | **760** | 80 60s 长配乐(WAV+MP3) + 160 循环 BGM(WAV+MP3) + 36 ACE-Step v1 3.5B 纯器乐(18曲 WAV+MP3) + 50 卡点鼓组 + 60 片头尾标识 + 70 环境底噪 + 300 音效 SFX + 4 VO |
| `03_transitions_视频转场/` | **140** | 80 滤色光效 + 60 LumaMatte 亮度遮罩 60fps H.264 转场（含实测 `visual_cut_peak_sec`） |
| `04_animations_动画特效/` | **170** | 130 支 60fps 雪/雨/樱花/光束/粒子/火焰特效 MP4 + 40 支免抠 `yuva420p` 透明 WebM |
| `05_3d_models_3D模型/` | **420** | 105 套完整 glTF 2.0 `.glb` + `.obj`/`.mtl` + 高清 `_preview.png`（内置 360° 交互预览） |
| `06_luts_and_templates_调色预设与分镜脚本/` | **140** | 130 款 `33×33×33` `.cube` 电影感与 LOG 还原 3D LUT（全量通过 `ffmpeg lut3d`）+ 10 份实战手册 |
| `07_showcase_demo_成片样片/` | **38** | 36 支 9:16 & 16:9 组装示范样片 + 2 支 Autopilot 旗舰实拍演练母带（`demo_37`/`demo_38`，含 48kHz R128 混音） |
| `08_broll_videos_动态自然空镜视频/` | **252** | 244 支自然/延时/都市/实景/原生 3:4 立体声 B-Roll + 8 支 Apple Silicon MPS MiniMax H3 实产 B-Roll（零人物零人声） |
| `09_motion_backgrounds_动态循环背景视频/` | **64** | 64 支 6s 无缝周期循环抽象/水墨/赛博/星云动态背景视频 |
| `10_textures_and_mattes_质感底纹与遮罩/` | **70** | 46 张胶片颗粒/纸纹/金属质感底纹 + 24 张分屏/水墨揭幕亮度遮罩 PNG |
| `11_motion_graphics_动态包装与片头组件/` | **52** | 36 支倒计时/字幕条/频谱/HUD 栏目包装 MP4 + 16 支原生透明 WebM |
| `12_subtitle_styles_and_presets_字幕样式与剪辑预设/` | **117** | 49 `.ass` + 17 `.srt` + 50 `.json` 抖音/古风/赛博/财经/纪录片与小红书原生 3:4 字幕样式及烧录预设 |
| `13_3d_turntables_3D模型动态旋转视频/` | **64** | 48 支 1080×1080 360° 悬浮道具无缝旋转 MP4 + 16 支透明 WebM |
| `14_vector_svg_and_icons_矢量装饰与图标组件/` | **301** | 300 枚国风/HUD/图表/地图/徽章无损矢量 SVG + 1 张缩略图总览 |
| `15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典/` | **109** | 96 份双语提示词与分镜制作宝典 MD + 13 大结构化 JSON 资产库（含 100 集蓝图） |
| `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/` | **201** | 46 Mac MPS ComfyUI JSON + 17 Python CLI（含 MPS H3/ACE-Step 预审脚本）+ 54 Fusion 宏 + 46 XML + 36 AE JSX + 2 指南 |
| `17_html5_webgl_motion_templates_交互式动态视觉模板/` | **160** | 160 套零外部 CDN 离线 HTML5/WebGL/Canvas 动态工作室（实时调参导出 WebM/PNG/WAV/SRT） |
| `18_matched_scene_pairs_同机位昼夜气象对照场景/` | **32** | 16 组（32 张）像素级对齐同机位昼夜/晴雨/四季光学对照场景 PNG（I2V/FL2V 专用） |
| `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/` | **52** | 36 张 PBR 俯拍台面/虚拟影棚底板 PNG + 16 支 6s 循环动态演播厅 MP4 |
| `20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库/` | **32** | 6 色彩/锐度校准卡 + 2 支 1kHz 同步打板片头 MP4 + 24 张电影画幅透明遮幅 RGBA PNG |
| `21_cover_and_thumbnail_templates_高点击率封面模板与安全区/` | **86** | 86 张抖音/视频号/小红书(含原生 3:4)/B站 UI 避让安全区蒙版与高点击率空白封面套版 RGBA PNG |
| `22_infographic_and_data_videos_数据图表与科普动效视频/` | **84** | 56 支柱状/折线/环形/路线/倒计时数据动效 MP4 + 28 支免抠透明 WebM |
| `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/` | **80** | 52 张前景虚化竹叶/樱花/散景 RGBA PNG + 12 MP4 + 16 透明 WebM 动态镜头层 |
| `24_callout_and_kinetic_cards_动态信息卡与标注贴片/` | **40** | 28 支含同步 UI 音效的步骤/评分/三连标注贴片 MP4 + 12 支透明 WebM |
| `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/` | **170** | 100 支 GLSL ES 3.00 片段着色器 + 68 个 macOS 可执行 FFmpeg 滤镜脚本 + 2 份索引 |
| `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/` | **186** | 6 引擎 Py（含一键导演 `ai_director_autopilot`/检索/渲染/配音编译/多NLE导出）+ 1 Schema + 1 词库 + 124 配方 + 54 渲染样片 |
| `27_story_clue_inserts_短剧关键线索道具特写/` | **32** | 32 张短剧关键证物/信物/细节特写插片 PNG（9:16 & 16:9，零人物） |
| `28_genre_sound_kits_and_mixes_分题材成套配乐混音包/` | **48** | 16 套分题材成套配乐 JSON 清单 + 32 条 `-20 LUFS` 预挖人声槽混音（WAV+MP3） |
| `29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板/` | **36** | 24 支双拼/三栏/四宫格多屏与 PiP 边框 MP4 + 12 支透明 WebM（含精确 `slot_bboxes_px`） |
| `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/` | **32** | 19 支章节过场卡 + 5 支双窗片尾 MP4 + 8 支透明 WebM（含 `text_safe_bbox_px`） |
| `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件/` | **80** | 40 份 BPM 节拍网格切点表 JSON + 40 支音画一体卡点转场套件 MP4 |
| `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/` | **48** | 24 份运镜与手持抖动曲线 JSON + 16 支动态参考 MP4 + 8 支透明 WebM |
| `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/` | **60** | 25 条情绪爬升 Riser + 35 条分轨打击乐循环 WAV（48kHz 立体声） |
| `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/` | **44** | 20 支 65mm/35mm/16mm 胶片颗粒与光晕 MP4 + 16 张片门画框 RGBA PNG + 8 调色 SH |
| `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包/` | **44** | 28 支黄金三秒片头钩子 MP4 + 16 支原生透明倒计时 WebM |
| `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/` | **48** | 32 条多维室内外空间底噪 Roomtone + 16 条卷积混响脉冲响应 IR WAV（支持 `afir`） |
| `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层/` | **44** | 24 支科幻/侦测 HUD 瞄准镜与时间轴 MP4 + 20 支透明 WebM |
| `38_era_period_drama_sets_年代剧与民国古风实景空镜/` | **56** | 24 张民国/年代/古风实景 + 16 张年代古风四机位套图(4套) PNG + 16 支动态年代剧 B-Roll MP4 |
| `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/` | **48** | 32 支动态几何分屏与划像遮罩 MP4 + 16 张静态 Luma 遮罩 PNG |
| `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/` | **60** | 12 套全编制四轨分离配乐（48 条分轨 WAV + 12 份混音清单 JSON） |
| `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/` | **80** | 80 条短剧高频道具/门窗/茶具/脚步/动作拟音 WAV（含 `sync_peak_sec`） |
| `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/` | **44** | 24 支原生透明栏目字幕条 WebM + 20 支滤色标题底板 MP4 |
| `43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/` | **140** | 112 份短剧与中视频标准分镜拍摄剧本 MD + 28 份结构化镜头 Cue JSON |
| `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/` | **40** | 40 支原生 `yuva420p` 真透明光学与遮罩转场 WebM（免抠直叠） |
| `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/` | **50** | 50 条片尾声音标识与频道听觉锤 WAV（48kHz 立体声） |
| `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/` | **48** | 28 张非人物信息气泡/金句图文框 RGBA PNG + 20 支动态展开透明 WebM |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/` | **9** | 1 个端到端 AI 剪辑回归套件 CLI + 8 项检索 SLA/画质/音频/连续性基准 JSON |
| `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库/` | **72** | 48 份口播气口与停顿蓝图 MD + 24 份 SSML 韵律节奏 Cue JSON |
| `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/` | **92** | 64 枚动态矢量图解 SVG + 28 份 Lottie 关键帧规范 JSON |
| `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/` | **61** | 32 份主流平台发布 SOP MD + 24 套 `pub_profile_*.json` 交付规格 + 5 个 QC/视觉巡检/转码/封面 CLI |

## 离线工作室、着色器与全链路回归

- **离线工作室与着色器**：`17_` 160 套零 CDN 离线 HTML5/WebGL 工作室在浏览器实时调参导出 WebM/PNG/WAV/SRT；`25_` 100 个 GLSL ES 3.00 着色器与 68 个 macOS FFmpeg 脚本开箱即跑；全库 `.meta.json` 侧车已精简归一并标注 `license_tier` 与 `avoid_tags`。
- **14 项确定性回归与质检**：运行 `47_/run_ai_editor_regression.py --quick`、`50_/ai_prepublish_qc_gate.py --deep --visual-inspect`、`scripts/verify_assets.py` 与 `mcp_server/test_mcp_stdio.py` 验证全链路端到端健康度。
