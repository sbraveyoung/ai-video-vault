# Vault 84 — 50 类目全栈 AI 视频 Agent 编排架构与工业生产总蓝图（`01_`–`50_`）
# Complete 50-Category AI Video Agent Orchestration & Production Blueprint

> **适用域与合规红线 / Scope & Guardrails**：本手册是整座 **50 类目（`01_`–`50_`）、逾 4,800 项跨模态资产、100% 1:1 `.meta.json` 侧车覆盖** 超大规模 AI 视频素材库的**顶层 Agent 编排总纲**。无论你是自主多模态剪辑 Agent、Python 流水线架构师还是短剧/中视频工业化团队，均可按本蓝图的 **六阶段状态机（Plan → Retrieve → Synthesize → Render → Publish → QA）** 在 3 分钟内自动产出从剧本、画面、四轨母带、动效字幕到全平台合规成片与 A/B 封面的完整交付包。全库严格恪守 **`video-character-guard`、`contains_people: false`、`contains_vocals: false`**。

---

## 一、50 类目六大功能域全景地形图（50-Category Architectural Map）

| 功能域 (Layer) | 覆盖类目编号 | 核心生产职责 | 关键机器入口 / 数据库 |
| :--- | :--- | :--- | :--- |
| **域 1 · 剧本、节奏与知识大脑** | `15_` · `31_` · `43_` · `48_` | 大师手册（`vault_01..84`）、结构化路由库（`vault_json_01..13`）、75 份标准分镜剧本（`43_`）、40 套多拍号节拍网格（`31_`）、48 份口播韵律模板（`48_`） | `15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典/vault_json_12_genre_to_50cat_routing_rules.json` · `vault_json_10_period_era_24set_continuity_matrix.json` |
| **域 2 · 实景底画与无人物视觉资产** | `01_` · `05_` · `08_` · `09_` · `13_` · `18_` · `19_` · `27_` · `38_` | 现代 32 景（`01_/set_*`）、年代 24 景+16 动态（`38_`）、232 自然空镜（`08_`）、64 循环背景（`09_`）、16 昼夜对照（`18_`）、52 演播厅/展台（`19_`）、32 微距线索（`27_`）、3D 模型与旋转（`05_`/`13_`） | `15_.../vault_json_08_32set_audiovisual_continuity_matrix.json` · `26_.../ai_asset_retriever.py` |
| **域 3 · 光学转场、遮罩、调色与运镜** | `03_` · `04_` · `06_` · `10_` · `20_` · `23_` · `25_` · `32_` · `34_` · `39_` · `44_` | 130 电影 LUT（`06_`）、44 胶片颗粒红晕片门（`34_`）、40 VP9 真透明物理转场（`44_`）、48 动态分屏/深度遮罩（`39_`）、48 运镜曲线与取景器（`32_`）、75 GLSL+50 FFmpeg 滤镜（`25_`）、前景/粒子/肌理（`23_`/`04_`/`10_`） | `15_.../vault_json_13_ffmpeg_compositing_cookbook_50.json` · `25_.../ffmpeg_recipes_catalog.json` |
| **域 4 · 信息图表、包装与排版系统** | `11_` · `12_` · `14_` · `21_` · `22_` · `24_` · `29_` · `30_` · `35_` · `37_` · `42_` · `46_` · `49_` | 黄金 3 秒钩子（`35_`）、84 动态数据图表（`22_`）、44 科技 HUD（`37_`）、44 栏目字幕条（`42_`）、48 非人物信息框（`46_`）、48 动态矢量/Lottie（`49_`）、81 字幕预设（`12_`）、36 多屏/PiP（`29_`）、32 章节片尾（`30_`）、70 封面安全区（`21_`） | `12_.../preset_08_通用FFmpeg一键烧录ASS_LUT_音频混流配方.json` |
| **域 5 · 工业级四轨声音宇宙** | `02_` · `28_` · `33_` · `36_` · `40_` · `41_` · `45_` | 724 音频基础库（`02_`）、16 套预挖人声槽配乐（`28_`）、60 情绪爬升与三分轨打击乐（`33_`）、32 空间底噪+16 真立体声 IR（`36_`）、12 套全编制四轨配乐（`40_`）、80 道具拟音（`41_`）、50 频道听觉锤（`45_`） | `16_.../tools/ai_room_ir_convolver.py` · `smart_bgm_sfx_autoducker.py` |
| **域 6 · 生成、渲染、回归与全网发布** | `07_` · `16_` · `17_` · `26_` · `47_` · `50_` | 36 Mac MPS ComfyUI 工作流 + 108 NLE 宏/XML/AE + 16 工具（`16_`）、128 离线工作室（`17_`）、自动剪辑引擎与 100 配方（`26_`）、8 维回归 SLA 套件（`47_`）、16 平台发布规范与 4 工具（`50_`）、样片标杆（`07_`） | `26_.../ai_timeline_renderer.py` · `47_.../run_ai_editor_regression.py` · `50_.../ai_prepublish_qc_gate.py` |

---

## 二、自主 AI 视频 Agent 六阶段确定性状态机（Deterministic 6-Stage FSM）

禁止 Agent 凭记忆胡猜路径或一次性将几千文件塞入上下文！必须严格沿以下六步执行：

1. **Stage 1 · 题材路由与分镜规划（Route & Script）**：根据用户需求（题材、画幅、时长、目标平台），读取 `15_/vault_json_12_genre_to_50cat_routing_rules.json` 锁定推荐类目组合、BPM、LUT、声场、字幕预设与 `50_` 交付配置；参考 `43_` 剧本与 `48_` 气口规范生成结构化镜头表。
2. **Stage 2 · 毫秒级检索与侧车水合（Retrieve & Hydrate `< 50ms`）**：调用 `26_/ai_asset_retriever.py --with-meta`（默认开启 `--no-people`、`--no-vocals`）精准召回素材并解析 `compositing.mode`、`visual_cut_peak_sec`、`sync_peak_sec`、`text_safe_bbox_px`、`slot_bboxes_px`。
3. **Stage 3 · 按需本地补齐生成（Local Synthesis Fallback）**：若库内无完全匹配的定制空镜或自定义图表，优先调用 `17_` 离线工作室直出卡片/转场，或调用 `16_/wf_01..36` 本地 Mac MPS ComfyUI 补齐无人物空镜（严禁代码手绘人物/卡通）。
4. **Stage 4 · 声明式时间线组装与 `--dry-run` 预检（Assemble & Dry-Run）**：依据 `26_/schemas/timeline_edit_schema.json` 生成 `.edit.json`，强制先跑 `ai_timeline_renderer.py --dry-run` 零耗时验通全部路径与滤镜图，通过后再正式单遍渲染主母版（H.264 High `yuv420p` BT.709 TV `+faststart` + `48 kHz Stereo` `-14/-16 LUFS`）。
5. **Stage 5 · 全网转码、封面 A/B 与章节打包（Multi-Platform Pack）**：调用 `50_/ai_multiplatform_transcoder.py` 派生多平台文件，调用 `50_/ai_cover_ab_pack_exporter.py` 产出 4 套安全区验证封面，调用 `50_/ai_chapter_metadata_packager.py` 生成发布文案与章节时间戳；若需人工精修，同步经 `16_` 导出剪映草稿 / FCPXML。
6. **Stage 6 · 发布前物理 QC 与全库零回归审计（Strict QC Gate）**：运行 `50_/ai_prepublish_qc_gate.py --deep` 确认成片 `PASS`；若是向库内新增永久资产，必须跑完四步入库总检（`ai_meta_validator.py --strict` → `build_ai_catalog_index.py` → `build_final_manifest_and_gallery.py` → `verify_assets.py`）与 `47_/run_ai_editor_regression.py`。

---

## 三、端到端主控编排命令速查（Master Agent Runbook）

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python

# 1. 毫秒检索 + 水合侧车
$PY -B "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_asset_retriever.py" \
  --category 38 --aspect 9:16 --query "上海 雨夜" --top-k 3 --with-meta

# 2. 声明式时间线预检与渲染
$PY -B "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py" \
  "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes/recipe_01.edit.json" \
  --out /tmp/master_ep01.mp4 --dry-run

# 3. 50_ 多平台转码 + 深度物理 QC + 4 变体 A/B 封面预演
$PY -B "$ROOT/50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_multiplatform_transcoder.py" \
  "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/renders/ai_cut_17.mp4" \
  --profile 01,03,05 --qc --out-dir /tmp/deliverables --dry-run

# 4. 47_ 自动化回归门禁 + 16_ 严格元数据审计
$PY -B "$ROOT/47_ai_end_to_end_pipeline_benchmarks_AI全自动剪辑基准测试与回归套件/run_ai_editor_regression.py" --quick
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" --category 15 --strict
```

---

## 四、50 类目终极铁律汇总（Non-Negotiable System Invariants）

1. **零死链（0 Broken Refs）**：任何时间线、手册或 JSON 数据库中出现的跨类目相对路径必须 100% 磁盘实存。
2. **零人物零人声通用合规**：默认检索强制过滤，严禁代码绘制任何人物/五官/卡通生物。
3. **三项编码死线**：MP4 必须 `yuv420p + bt709 + tv + faststart`；VP9 透明 WebM 解码必前置 `-c:v libvpx-vp9`；黑底滤色必在 `format=gbrp` 下执行。
4. **1:1 侧车永不脱节**：每增加 1 份资产必配齐精确字节数的 `.meta.json`，确保全库 `errors=0, warnings=0`。
