# Vault 39 — `26_` AI 自动剪辑引擎 `.edit.json` 60 套配方扩展与批量出片工业化 SOP
# `26_` AI Auto-Edit Engine (`.edit.json` 60-Recipe Fleet) & Batch Production Industrial SOP

> **工程定位**：将全库 37 个类目（`01_`–`37_`）通过声明式时间线协议 **`26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/schemas/timeline_edit_schema.json`** 串联为全自动“检索 → 编排 → 预检 → 渲染 → 响度母带 → 质检”批量出片流水线。本手册同时对接 `26_/recipes/recipe_01..60.edit.json`（60 套现成配方）与 `15_/vault_json_06..07`（100 套分集蓝图）。

---

## 一、端到端工业化六步生产流水线（6-Stage Batch Pipeline）

```text
[1] 意图/分集检索              [2] 侧车水合 & 路径核验           [3] 声明式组装 (.edit.json)
ai_asset_retriever.py    --->  自动读取 <asset>.meta.json   --->  注入 shots / overlays / audio
(--no-people --no-vocals)      (mode / cut_peak / sync_peak)      匹配 timeline_edit_schema.json
                                                                           |
[6] 成品四查 & NLE 交付         [5] 正式渲染 & R128 母带            [4] 秒级 --dry-run 预检
ffprobe BT.709/LUFS      <---  ai_timeline_renderer.py      <---  ai_timeline_renderer.py --dry-run
+ 剪映/PR/DaVinci 导出          (H.264 High + -14 LUFS)            (校验路径/时长/滤镜图零报错)
```

---

## 二、`26_` 60 套官方配方（`recipe_01..60.edit.json`）架构分类

| 配方编号段 | 覆盖画幅与核心代际 | 典型接入类目与工业用途 |
|---|---|---|
| `recipe_01`–`recipe_10` | `9:16` 竖屏基础主力十强 | 涵盖悬疑/古风/赛博/电商/科普等经典竖屏模板（`01_`/`03_`/`06_`/`08_`/`12_`/`28_`） |
| `recipe_11`–`recipe_20` | `16:9` 横屏中视频十强 | 视频号/B站财经、科技、纪录片、双窗片尾模板（接入 `22_`/`29_`/`30_`） |
| `recipe_21`–`recipe_40` | `9:16` & `16:9` 进阶叙事扩展 | 融合 `18_` 昼夜对照转场、`19_` 虚拟影棚台面、`23_` 前景虚化、`24_` 动效贴片 |
| `recipe_41`–`recipe_60` | 全量联动旗舰配方（接入 `27_` & `31_`–`37_`） | 全面串联 `01_/set_*` 实景、`27_` 线索特写、`31_` 音画转场、`32_` 运镜与取景器、`33_` 爬升分轨、`34_` 胶片颗粒与片门、`35_` 黄金三秒钩子、`36_` 声场底噪与 `37_` HUD |

---

## 三、从 `vault_json_06` / `07` 蓝图一键编译为可执行 `.edit.json`

`15_/vault_json_06_douyin_9x16_edit_linked_episodes_50.json` 与 `vault_json_07_midvideo_16x9_edit_linked_episodes_50.json` 中的 100 集蓝图，每一镜均内嵌 `edit_json_shot` 片段，且全部顶层资产路径（`voice_pocket_mix_path`、`lut_path`、`hook_opener_path`、`film_grain_overlay_path`、`subtitle_ass_path`、`room_ir_path`）均实盘核验存在。编译脚本范例：

```python
import json
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
db = json.loads((
    ROOT / "15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典"
    / "vault_json_06_douyin_9x16_edit_linked_episodes_50.json"
).read_text(encoding="utf-8"))

ep = db["episodes"][0]  # 任选 EP_V2_9X16_001..050
edit_doc = {
    "schema_version": "1.0",
    "recipe_id": ep["episode_id"].lower(),
    "title_zh": ep["title_zh"],
    "title_en": ep["title_en"],
    "genre": ep["genre"],
    "canvas": ep["canvas"] | {"aspect_ratio": ep["aspect"]},
    "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.2, "fade_out": 0.4},
    "global_lut": {"path": ep["lut_path"], "intensity": 0.72},
    "shots": [s["edit_json_shot"] for s in ep["shots"]],
    "overlays": [
        {"path": ep["hook_alpha_path"], "mode": "alpha_over", "start": 0.0, "duration": 3.0, "opacity": 0.95},
        {"path": ep["film_grain_overlay_path"], "mode": "overlay_blend", "start": 0.0, "duration": ep["target_duration_sec"], "loop": True, "opacity": 0.28},
    ],
    "audio": {
        "bgm": {"path": ep["voice_pocket_mix_path"], "gain_db": 0.0, "loop": True},
        "ambience": {"path": ep["shots"][1]["soundscape_path"], "gain_db": -4.0, "loop": True},
        "master": {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 9.0},
    },
}
Path("/tmp/ep001_compiled.edit.json").write_text(json.dumps(edit_doc, ensure_ascii=False, indent=2))
```

---

## 四、批量 `--dry-run` 预检、渲染与并行吞吐规范

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
export REN="$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py"

# 1. 秒级干跑校验（必须先过 dry-run 再启动正式编码）
$PY -B "$REN" /tmp/ep001_compiled.edit.json --out /tmp/ep001_out.mp4 --dry-run

# 2. 正式渲染输出（BT.709 TV Range + EBU R128 -14 LUFS）
$PY -B "$REN" /tmp/ep001_compiled.edit.json --out /tmp/ep001_out.mp4

# 3. 批量巡检全库 60 套配方 dry-run（Apple Silicon 并发度建议 <= 4 防内存颠簸）
for f in "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes"/recipe_*.edit.json; do
  $PY -B "$REN" "$f" --out /tmp/dry_check.mp4 --dry-run >/dev/null && echo "OK $(basename "$f")"
done
```

---

## 五、交付前自动化四查门禁与 NLE 工程移交

每批成片在交付前必须过以下四道硬核门禁，不通过严禁上线：
1. **视频规格核查（`ffprobe`）**：`codec_name=h264`, `profile=High`, `pix_fmt=yuv420p`（严禁 `yuvj420p`）, `color_space=bt709`, `color_range=tv`, `moov` 前置 `+faststart`。
2. **音频响度核查**：双声道 `48000 Hz` Stereo，综合响度 `-14.0 ± 0.8 LUFS`，真峰值 `<= -1.5 dBTP`，零削波、零静默死轨。
3. **素材合规核查**：整条 `.edit.json` 引用资产 100% 满足 `contains_people: false` 与 `contains_vocals: false`（外部 A-Roll 真人镜头单独入轨叠加）。
4. **人类精修移交**：需要人工二次调字幕或配音时，用 `16_.../tools/auto_jianying_draft_builder.py` 导出剪映草稿，或结合 `16_.../nle_macros_and_scripts/` 下的 `nle_*.xml` / `fusion_*.setting` / `ae_*.jsx` 无缝进入 NLE 精修。
