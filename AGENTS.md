# AGENTS.md — AI 视频素材库操作总手册

**简体中文** | [English](./docs/en/AGENTS.md) | [官方网站](https://sbraveyoung.github.io/ai-video-vault/)

> **Root**: `$AI_VIDEO_VAULT_ROOT`（默认当前仓库根）· **Scale**: **50 Categories** (`01_`–`50_`, 0 gaps) · **5,428 Assets** · **5,428 `.meta.json`** (1:1, 10,856 files, 7.68 GB)
> **Website**: https://sbraveyoung.github.io/ai-video-vault/ · **Repo**: https://github.com/sbraveyoung/ai-video-vault
> **For**: Antigravity · Claude Code · Codex · Cursor · Windsurf · OpenCode · Herdr · Cline · MCP 客户端 · Python 剪辑引擎

---

## 1. 30 秒接手 & 核心能力

**第一铁律**：**严禁 `glob` 扫盘；严禁 `read_file` 二进制媒体（`.png`/`.jpg`/`.mp4`/`.webm`/`.wav`/`.mp3`/`.glb`）。**

1. **MCP & 全局集成**：`mcp_server/ai_video_vault_mcp.py` 暴露 **10 Tools**（`vault_doctor`/`search_assets`/`vault_neural_search`/`get_asset_sidecar`/`validate_timeline`/`render_timeline`/`compile_voice_timeline`/`export_nle_project`/`run_prepublish_qc`/`run_director_autopilot`）与 **3 Resources**；可选 macOS 安装器 `scripts/install_global_integration.py` 支持部署 18 技能软链、4 MCP 配置与本地后台预览 `LaunchAgent`。
2. **双路检索**：`26_/ai_asset_retriever.py`（`<50ms`，238 词簇 + 128 维 SVD `ai_semantic_index.npz`，支持 `--room-pack`/`--aspect 3:4`/`--exclude-tag`/`--luma-*`/`--color-temp`）；`vault_neural_search` / `scripts/chroma_search.py`（`.chroma/` ChromaDB+MiniLM，默认走 `18920` `/api/neural_search` 热守护 `<100ms`，断线回退 `.venv`）；均默认无人物/无人声。
3. **导演与口播**：`26_/ai_director_autopilot.py` 为 `douyin_9x16`/`xiaohongshu_3x4`/`wechat_16x9`/`bilibili_16x9` 生成 5 产物套件；`26_/voice_to_timeline_compiler.py` 支持口播与 `36_` `afir` IR。
4. **质检与 MPS**：`26_/ai_timeline_renderer.py` 写 `.receipt.json`；`50_/ai_visual_frame_inspector.py` 联动 QC；`16_/tools/comfyui_mps_h3_acestep_vault_producer.py` 默认只读 `--dry-run --validate-against-8188`，执行需 `--execute-approved`。
5. **NLE / 演练 / 轻仓**：`26_/ai_nle_project_exporter.py` 导出剪映/FCPXML/`.otio`；完整离线演练范例见 `examples/showcase_rehearsal_v1/`；`scripts/vault_doctor.py` 自检、`scripts/fetch_media_shards.py --pull` 从 GitHub Releases `v1.1.0` 拉取 40 媒体分片。

---

## 2. 运行时环境与 FFmpeg 9.0.1

- **双 Venv 隔离** (建议 `-B`): 核心/MPS 使用主 Python 3.10+ 环境（`$PYTHON_BIN` 或含 PIL/NumPy/SciPy 的虚拟环境）；神经索引使用独立 `$ROOT/.venv/bin/python`（ChromaDB/MiniLM，与主环境隔离）。
- **工具链**: `ffmpeg` (**9.0.1**+) · `ffprobe` · `node`（自动探测 `PATH` 与 `/opt/homebrew/bin`）；无 `libass` 自动切 Pillow RGBA 字幕；R128 用 `16_/tools/auto_episode_loudness_master_r128.py`（`-14 LUFS`, `-c:v copy`）。
- **中文字体**: `STHeiti Medium.ttc` · `Hiragino Sans GB.ttc` · `Songti.ttc` (`/System/Library/Fonts/` 或系统 CJK 字体)
- **本地交互预览与热检索**：运行 `python3 preview_hub/server.py`（或通过可选 macOS `LaunchAgent` `scripts/install_global_integration.py` 启动）后，本机打开 `http://127.0.0.1:18920`（支持 Range 206 + 3D + 侧车 + `/api/search` + `/api/neural_search`）。

---

## 3. 全库 50 大类架构（`01_`–`50_` 零空缺）

> 每项数量与 `ai_tag_router.json["folder_counts"]` 严格 1:1 一致（总计 **5,428** 主资产 + **5,428** 精简侧车）。

| 目录 | 数 | 资产内容 | 主 `compositing.mode` |
| :--- | ---: | :--- | :--- |
| `01_images_图片素材` | 292 | 92 空镜 + 32 日常 + 32 四机位(8套) + 16 白昼 + 32 小红书3:4 + 80 UI + 8 V1 | `direct_track` / `alpha_over` |
| `02_audio_音频素材` | 760 | 80 长配乐 + 160 BGM + 36 ACE-Step 纯器乐 + 50 鼓 + 60 标识 + 70 底噪 + 300 SFX + 4 VO | `audio_bus` |
| `03_transitions_视频转场` | 140 | 80 滤色光效 + 60 LumaMatte 60fps MP4 | `screen_blend` / `luma_matte` |
| `04_animations_动画特效` | 170 | 130 粒子/光效 MP4 + 40 透明 WebM | `screen_blend` / `alpha_over` |
| `05_3d_models_3D模型` | 420 | 105 套 `.glb`/`.obj`/`.mtl` + 预览 PNG | `3d_scene_import` / `direct_track` |
| `06_luts_and_templates_调色预设与分镜脚本` | 140 | 130 `.cube` 3D LUT + 10 实战手册 | `lut3d_grade` / `reference_only` |
| `07_showcase_demo_成片样片` | 38 | 36 示范 + 2 旗舰演练成片 (`demo_37`/`38`) MP4 | `reference_or_tool` |
| `08_broll_videos_动态自然空镜视频` | 252 | 244 自然/都市/3:4 B-Roll + 8 MPS MiniMax H3 MP4 | `direct_track` |
| `09_motion_backgrounds_动态循环背景视频` | 64 | 6s 无缝循环抽象/赛博/水墨背景 MP4 | `direct_track` |
| `10_textures_and_mattes_质感底纹与遮罩` | 70 | 46 质感底纹 + 24 Luma 遮罩 PNG | `luma_matte` / `overlay_blend` |
| `11_motion_graphics_动态包装与片头组件` | 52 | 36 栏目包装 MP4 + 16 透明 WebM | `screen_blend` / `alpha_over` |
| `12_subtitle_styles_and_presets_字幕样式与剪辑预设` | 117 | 49 `.ass` + 17 `.srt` + 50 `.json`（含小红书 3:4）+ 1 MD | `subtitle_burn_in` / `subtitle_preset_spec` |
| `13_3d_turntables_3D模型动态旋转视频` | 64 | 48 支 360° 道具旋转 MP4 + 16 透明 WebM | `screen_blend` / `alpha_over` |
| `14_vector_svg_and_icons_矢量装饰与图标组件` | 301 | 300 无损矢量装饰/HUD/图表 SVG + 1 总览图 | `alpha_over` |
| `15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典` | 109 | 96 双语制作宝典 MD + 13 结构化 JSON 库 | `reference_only` / `manifest_recipe_json` |
| `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化` | 201 | 46 MPS JSON + 17 Py CLI + 54 Fusion + 46 XML + 36 JSX + 2 MD | `pipeline_tool` |
| `17_html5_webgl_motion_templates_交互式动态视觉模板` | 160 | 160 套零 CDN 离线 HTML5/WebGL 导出工作室 | `browser_render_export` |
| `18_matched_scene_pairs_同机位昼夜气象对照场景` | 32 | 16 组像素对齐昼夜/晴雨/四季对照 PNG | `direct_track` |
| `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面` | 52 | 36 俯拍台面/影棚 PNG + 16 循环演播厅 MP4 | `direct_track` |
| `20_color_charts_and_aspect_mattes_色彩基准卡与电影遮幅库` | 32 | 6 校准图 + 2 同步打板 MP4 + 24 RGBA 遮幅 | `alpha_over` / `direct_track` |
| `21_cover_and_thumbnail_templates_高点击率封面模板与安全区` | 86 | 平台 UI 避让安全区 + 高点击率封面 RGBA PNG（含 3:4） | `alpha_over` |
| `22_infographic_and_data_videos_数据图表与科普动效视频` | 84 | 56 科普/财经数据动效 MP4 + 28 透明 WebM | `screen_blend` / `alpha_over` |
| `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层` | 80 | 52 前景虚化 PNG + 12 MP4 + 16 透明 WebM | `alpha_over` / `screen_blend` |
| `24_callout_and_kinetic_cards_动态信息卡与标注贴片` | 40 | 28 含同步 SFX 弹窗贴片 MP4 + 12 透明 WebM | `screen_blend` / `alpha_over` |
| `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库` | 170 | 100 GLSL ES 3.00 + 68 FFmpeg SH + 2 索引 | `shader_post_fx` / `cli_filter_chain` |
| `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库` | 186 | 6 引擎 Py + 1 Schema + 1 词库 JSON + 124 配方 + 54 渲染样片 | `pipeline_tool` / `direct_track` |
| `27_story_clue_inserts_短剧关键线索道具特写` | 32 | 32 张短剧关键证物/特写插片 PNG（9:16 & 16:9） | `direct_track` |
| `28_genre_sound_kits_and_mixes_分题材成套配乐混音包` | 48 | 16 套 JSON 清单 + 32 条 `-20 LUFS` 人声槽混音 | `audio_bed_voice_pocket` / `manifest_recipe_json` |
| `29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板` | 36 | 24 多屏/PiP 边框 MP4 + 12 透明 WebM | `screen_blend` / `alpha_over` |
| `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡` | 32 | 19 章节过场卡 + 5 双窗片尾 + 8 透明 WebM | `direct_track` / `alpha_over` |
| `31_ai_beat_sync_and_pacing_kits_AI卡点节奏模板与转场音画套件` | 80 | 40 节拍网格 JSON + 40 音画一体卡点转场 MP4 | `screen_blend` / `beat_grid_recipe_json` / `beat_sync_grid_json` |
| `32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设` | 48 | 24 运镜/抖动曲线 JSON + 16 MP4 + 8 透明 WebM | `camera_curve_json` / `screen_blend` / `alpha_over` |
| `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件` | 60 | 25 紧张爬升 Riser + 35 打击乐分轨 WAV | `audio_bus` |
| `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库` | 44 | 20 胶片颗粒/光晕 MP4 + 16 片门 RGBA + 8 调色 SH | `alpha_over` / `overlay_blend` / `screen_blend` |
| `35_ai_hook_openers_and_countdown_packs_黄金三秒片头钩子与倒计时包` | 44 | 28 黄金三秒片头钩子 MP4 + 16 透明倒计时 WebM | `direct_track` / `alpha_over` |
| `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场` | 48 | 32 多维空间底噪 Roomtone + 16 卷积混响 IR WAV | `audio_bus` / `convolution_ir_wav` |
| `37_ai_hud_reticles_and_timeline_overlays_科技HUD瞄准镜与时间轴叠层` | 44 | 24 科幻/警侦 HUD MP4 + 20 透明 WebM | `screen_blend` / `alpha_over` |
| `38_era_period_drama_sets_年代剧与民国古风实景空镜` | 56 | 24 年代/古风实景 + 16 古风四机位(4套) PNG + 16 B-Roll MP4 | `direct_track` |
| `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库` | 48 | 32 动态几何划像遮罩 MP4 + 16 静态遮罩 PNG | `luma_matte` |
| `40_ai_multitrack_score_stems_全编制四轨分轨配乐库` | 60 | 12 套四轨分离配乐（48 WAV + 12 混音清单 JSON） | `audio_bus` / `manifest_recipe_json` |
| `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库` | 80 | 80 条短剧高频道具/门窗/器皿/动作拟音 WAV | `audio_bus` |
| `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库` | 44 | 24 透明字幕条 WebM + 20 滤色标题底板 MP4 | `alpha_over` / `screen_blend` |
| `43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库` | 140 | 112 标准分镜拍摄剧本 MD + 28 镜头 Cue JSON | `reference_only` / `manifest_recipe_json` |
| `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库` | 40 | 40 支原生 `yuva420p` 真透明光学/遮罩转场 WebM | `alpha_over` |
| `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库` | 50 | 50 条频道听觉锤/片尾声音标识 WAV | `audio_bus` |
| `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库` | 48 | 28 信息框 RGBA PNG + 20 动态展开 WebM | `alpha_over` |
| `47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件` | 9 | 1 端到端回归 CLI + 8 项 SLA/画质/音频基准 JSON | `manifest_recipe_json` / `pipeline_tool` |
| `48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库` | 72 | 48 口播气口蓝图 MD + 24 SSML 韵律 Cue JSON | `reference_only` / `manifest_recipe_json` |
| `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库` | 92 | 64 动态矢量图解 SVG + 28 Lottie 规范 JSON | `alpha_over` / `manifest_recipe_json` |
| `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库` | 61 | 32 发布 SOP MD + 24 平台规格 JSON + 5 QC/视觉巡检/转码 Py | `reference_only` / `manifest_recipe_json` / `pipeline_tool` |

---

## 4. 侧车契约与高频 CLI 工作流

- **5,428 份精简侧车**：消除重复 `path`/`semantic`，统一含 `license_tier`、`avoid_tags`、`mean_luma`、`color_temp`、`room_pack_id`/`camera_angle_role`/`sibling_angle_paths`（12 套 4 机位）、24 种 `compositing.mode`、`visual_cut_peak_sec`、`sync_peak_sec` 与安全区；`contains_people`(2)/`contains_vocals`(6) 默认全滤。

```bash
export ROOT="${AI_VIDEO_VAULT_ROOT:-$PWD}"
export PY="${PYTHON_BIN:-python3}"
export ENG="$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"
export C50="$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库"

# 1) 便携自检、全局集成核验 & 混合语义/多机位/3:4 检索
$PY -B "$ROOT/scripts/vault_doctor.py"
$PY -B "$ROOT/scripts/install_global_integration.py" --verify
$PY -B "$ENG/ai_asset_retriever.py" --room-pack room_01 --with-meta
$PY -B "$ENG/ai_asset_retriever.py" --aspect 3:4 --luma-min 150 --top-k 8

# 2) 一键导演 5 产物出片 / MPS 预审校验 / 口播编译与 NLE 导出
$PY -B "$ENG/ai_director_autopilot.py" --platform douyin_9x16 --room-pack room_01 --title "午夜密会" --out-dir /tmp/ap_out --dry-run
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/comfyui_mps_h3_acestep_vault_producer.py" --dry-run --validate-against-8188
$PY -B "$ENG/ai_timeline_renderer.py" "$ENG/recipes/recipe_01.edit.json" --out /tmp/ai_final.mp4 --inspect-frames
$PY -B "$ENG/ai_nle_project_exporter.py" "$ENG/recipes/recipe_01.edit.json" --format all --out-dir /tmp/nle_out

# 3) 14 项回归测试（含 ChromaDB 神经检索冒烟）+ 视觉防遮挡质检 + MCP 10 工具自测
$PY -B "$ROOT/47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py" --quick
$PY -B "$C50/ai_prepublish_qc_gate.py" /tmp/ai_final.mp4 --deep --visual-inspect --profile "$C50/pub_profile_01_douyin_9x16_1080p30.json"
$PY -B "$ROOT/mcp_server/test_mcp_stdio.py"
"$ROOT/.venv/bin/python" -B "$ROOT/scripts/chroma_search.py" "雨夜霓虹" --aspect 9:16 --top-k 5 --json
```

---

## 5. 硬性红线与入库维护

1. **零代码画人（`video-character-guard`）**：严禁用 PIL/SVG/Canvas/HTML/Three.js/Manim/Remotion 画真人、五官或卡通/动物角色。
2. **强制编码规范**：H.264 High `yuv420p` BT.709 TV `+faststart`（禁 `yuvj420p`）；VP9 透明 WebM 必在 `-i` 前加 `-c:v libvpx-vp9`；黑底滤色用 `format=gbrp` `screen`；音频 48 kHz Stereo `-14 LUFS` / `-1.5 dBTP`。
3. **只读保护**：普通剪辑勿改 `01_`–`50_` 既有资产，临时文件写 `/tmp/`。
4. **新增资产入库校验闭环（均须退出码 `0`）**：
```bash
$PY -B "$ROOT/scripts/slim_and_normalize_sidecars.py" --apply
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" --strict
$PY -B "$ROOT/scripts/build_ai_catalog_index.py"
$PY -B "$ROOT/scripts/build_semantic_search_index.py"
"$ROOT/.venv/bin/python" -B "$ROOT/scripts/build_chroma_index.py"   # 神经向量索引（可选，vault_neural_search 依赖）
$PY -B "$ROOT/scripts/export_opensource_release.py" --manifest-only
$PY -B "$ROOT/scripts/build_final_manifest_and_gallery.py"
$PY -B "$ROOT/scripts/verify_assets.py"
```
