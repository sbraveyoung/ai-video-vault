# Vault 63 — `ai_catalog_index.jsonl` + `.meta.json` 毫秒级语义检索与 AI 自动剪辑 Agent 接入最佳实践
# Sub-50ms Semantic Retrieval (`ai_catalog_index.jsonl` + `.meta.json`) & AI Auto-Edit Agent Integration Best Practices

> **定位与合规声明 / Scope & Compliance**：本手册为多智能体与自研 Python AI 剪辑引擎（Antigravity / Claude Code / Codex / Cursor / Windsurf / Cline / 自研编排器）提供接入本素材库（46 个编号类目、数千项 1:1 侧车资产）的权威架构指南，核心围绕 **`ai_catalog_index.jsonl`**、**`ai_tag_router.json`**、**`26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_asset_retriever.py`** 及 **`ai_timeline_renderer.py`** 构建 `< 50ms` 零上下文爆炸的检索-水合-渲染闭环。零人物/零人声默认过滤合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、三层零上下文爆炸接入架构（Zero-Bloat Agent Architecture）

AI Agent 接入大型媒体资产库时，最致命的错误是调用 `glob`/`find` 把几千条文件名灌入上下文，或直接 `read_file` 二进制音视频导致 Token 崩溃与工具异常。全库强制遵循**三步漏斗闭环**：

1. **Layer 1：倒排标签路由 + 流式索引检索（`< 50ms`）**
   - 先通过 `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_asset_retriever.py` 查询 `ai_catalog_index.jsonl` 与 `ai_tag_router.json`；
   - 默认强制开启 `--no-people` 与 `--no-vocals`，每次仅取 `--top-k 3..5` 候选条目进入 LLM 上下文（每次调用消耗 `< 600 tokens`）。
2. **Layer 2：精准按需水合 `<filename>.meta.json` 侧车**
   - 严禁根据中文文件名主观猜测分辨率、合成模式或峰值秒数！只读取命中资产的同名 `.meta.json`（或在检索命令直接附加 `--with-meta`）；
   - 从侧车提取确定性机器字段：`compositing.mode`、`measured_tech.visual_cut_peak_sec`、`sync_peak_sec`、`slot_bboxes_px`、`primary_text_bbox_px`、`transparent_viewport_bbox`、`recommended_gain_db` 与 `compositing.ffmpeg_snippet`。
3. **Layer 3：声明式 `.edit.json` 预检 (`--dry-run`) 与确定性渲染**
   - 按 `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/schemas/timeline_edit_schema.json` 组装时间线 JSON；
   - 必须先执行 `--dry-run`（秒级校验所有路径、侧车参数与 FFmpeg 滤镜图拓扑），通过后再执行正式视频渲染或导出 NLE 工程。

---

## 二、`.meta.json` 侧车核心机器字段契约速查表

每一份侧车均严格通过 `ai_meta_validator.py --strict` 校验，AI Agent 编写滤镜与时间轴时必须消费以下字段而非硬编码猜测：

| 侧车字段路径 | 覆盖类目 | 机器消费规则（Agent Mandatory Consumption） |
| :--- | :--- | :--- |
| `compositing.mode` | 全库 `01_`–`46_` | 唯一路由键：`screen_blend` → `format=gbrp` RGB 滤色；`alpha_over` + `.webm` → 输入前必加 `-c:v libvpx-vp9`；`luma_matte` → `alphamerge`/`maskedmerge`；`lut3d_grade` → `lut3d` `0.55–0.75` 混合 |
| `measured_tech.visual_cut_peak_sec` | `03_`、`31_`、`44_` | 切点 $t_{\text{cut}}$ 对应的转场起播时刻：`max(0, t_cut - visual_cut_peak_sec)` |
| `measured_tech.sync_peak_sec` | `02_`、`24_`、`28_`、`30_`、`31_`、`33_`、`41_`、`45_` | 音频瞬态峰值秒数；对齐目标命中时刻 $t_{\text{hit}}$ 时设置 `adelay = max(0, round((t_hit - sync_peak_sec)*1000))` |
| `measured_tech.primary_text_bbox_px` & `text_hold_window_sec` | `42_` | 字幕条/标题底板文字安全框 `[x, y, w, h]` 与停留时间窗 `[t_in, t_out]`，直接驱动 `drawtext` 坐标与淡入淡出 |
| `measured_tech.slot_bboxes_px` / `endcard_slot_bboxes_px` | `29_`、`30_` | 多屏画中画与片尾推荐窗精确像素槽位，统一执行 `scale=w:h:force_original_aspect_ratio=increase,crop=w:h` |
| `measured_tech.transparent_viewport_bbox` | `01_`、`20_`、`21_`、`23_`、`32_`、`34_` | 透明可视安全区，核心主体与文字严禁越界 |
| `measured_tech.paired_counterpart_path` / `recommended_ir_path` | `18_`、`36_`、`40_` | 图-图昼夜配对、场景-IR 混响配对、分轨-配方配对的图谱边指针，支持 1 跳自动拉齐配套资产 |
| `contains_people` & `contains_vocals` | 全库 `01_`–`46_` | 合规守门布尔值，通用无人物项目强制过滤 `false` |

---

## 三、实测 `< 50ms` 多维检索引擎 CLI 与 Python API 接入示例

### 3.1 常用精准组合检索命令（毫秒级响应）

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
export RET="$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_asset_retriever.py"

# 1. 检索 9:16 竖屏悬疑空镜视频并直接返回水合后的侧车字段
$PY -B "$RET" --category 08 --aspect 9:16 --query "雨夜 悬疑" --top-k 4 --with-meta

# 2. 检索真透明 VP9 转场或栏目字幕条（按 has-alpha 过滤）
$PY -B "$RET" --category 44 --aspect 16:9 --has-alpha true --top-k 5 --with-meta
$PY -B "$RET" --category 42 --aspect 9:16 --has-alpha true --query "财经 磨砂" --top-k 3 --with-meta

# 3. 检索四轨配乐配方包与对应空间的卷积混响 IR
$PY -B "$RET" --category 40 --compositing-mode manifest_recipe_json --query "悬疑" --top-k 3 --with-meta
$PY -B "$RET" --category 36 --compositing-mode convolution_ir_wav --query "法庭 大理石" --top-k 3 --with-meta
```

### 3.2 Python Agent 内联高速读取 `ai_catalog_index.jsonl` 与图谱一跳水合

```python
import json
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")

def query_catalog(category_prefix: str, mode: str | None = None, limit: int = 5) -> list[dict]:
    hits = []
    with (ROOT / "ai_catalog_index.jsonl").open("r", encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            if row.get("contains_people") or row.get("contains_vocals"):
                continue
            if not str(row.get("category", "")).startswith(category_prefix + "_"):
                continue
            if mode and row.get("compositing_mode") != mode:
                continue
            hits.append(row)
            if len(hits) >= limit:
                break
    return hits

for item in query_catalog("44", mode="alpha_over", limit=3):
    meta = json.loads((ROOT / f"{item['relative_path']}.meta.json").read_text(encoding="utf-8"))
    print(item["relative_path"], "peak=", meta["measured_tech"].get("visual_cut_peak_sec"))
```

---

## 四、AI 自动剪辑引擎集成规范与调试入口

- **完整引擎接入协议**：深入字段定义、滤镜图构建与音轨混流规范，详参根目录 `AI_EDITOR_INTEGRATION_SPEC.md` 及渲染核心源码 `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py` 与 `ai_renderer_audio_subs.py`。
- **60+ 套实盘 `.edit.json` 配方参考**：直接查阅 `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes/recipe_15.edit.json`（16:9 横屏示范）、`recipe_49.edit.json`（9:16 竖屏示范）与 `recipe_66.edit.json`（长节奏多镜示范）。
- **可视化元数据与分镜板调试器**：浏览器打开 `17_html5_webgl_motion_templates_交互式动态视觉模板/studio_88_ai_asset_meta_json_inspector.html` 与 `studio_95_edit_json_storyboard_card_board.html` 进行人机协同检视。

---

## 五、Agent 接入避坑 QA 门（Integration QA Gate）

1. **禁止跳过 `--dry-run` 直接渲染 60s 成片**：复杂多轨滤镜链必须先 `--dry-run` 验证路径与侧车完整性，避免跑完 30 秒才因单个拼写错误失败。
2. **禁止跨轮缓存过期索引**：每当有新素材入库后，必须先运行 `scripts/build_ai_catalog_index.py` 重建 `ai_catalog_index.jsonl` 与 `ai_tag_router.json`，确保检索与磁盘 100% 同步。
3. **只读保护铁律**：AI 剪辑输出成片、临时中间帧与草稿一律写入 `/tmp/` 或用户指定的交付目录，严禁污染 `01_`–`46_` 原始素材目录。
