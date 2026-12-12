# Vault 95 — `16_` 跨 NLE（FCPXML / DaVinci Fusion / AE / 剪映）与 ComfyUI MPS 混合工作流手册
# Category 16 Cross-NLE (FCPXML/Fusion/AE/CapCut) & ComfyUI MPS Hybrid Workflow

> **适用域与合规红线 / Scope & Guardrails**：全自动 AI 渲染（`26_` 引擎）适合 80% 批量出片，但在商业广告精修、院线级调色或导演手工微调节奏时，团队需要把 AI 粗剪无损移交给人类剪辑师的 **Premiere Pro / Final Cut Pro / DaVinci Resolve / After Effects / 剪映**，并在发现缺镜时随时调用本机 **Apple Silicon Mac MPS ComfyUI** 补齐零人物定制空镜。本手册系统串联 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化`（**200 项实盘资产**：36 套零 CUDA ComfyUI Mac MPS 工作流 + 16 个自动化 Python 工具 + 148 套 NLE XML / Fusion `.setting` / AE `.jsx` 宏与脚本），打通 AI 与人类后期团队的双向无损往返（Roundtrip）。

---

## 一、`16_` 五大混合生产子系统架构图谱

| 子系统模块 | 文件范围 (`16_`) | 典型实盘资产路径 | 核心解决的跨软件痛点 |
| :--- | :--- | :--- | :--- |
| **Apple Silicon MPS ComfyUI 补镜工作流** | `wf_01..36_*.json`（100% 剔除 SageAttention / CUDA 专有节点） | `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_01_mac_mps_flux_empty_scenery_9x16.json` · `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_15_mac_mps_minimax_h3_t2va_architectural_establishing.json` · `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_28_mac_mps_qwen_image21_period_courtyard_gen.json` · `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_36_mac_mps_batch_keyframe_4state_lighting_grid.json` | 统一内存安全线内本机 0 Credits 补齐无人物空镜、四季对照图与 4K 去噪放大 |
| **剪映（CapCut）草稿直出引擎** | `tools/auto_jianying_draft_builder.py` | `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_jianying_draft_builder.py` | AI 选好 `08_` 空镜 + `28_` 混音后，直接生成剪映可双击打开的 `draft_content.json` |
| **Premiere / FCPX 通用时间线骨架** | `nle_macros_and_scripts/nle_*.xml` | `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_01_竖屏9x16快节奏五镜短剧模板_FastCut5Shot.xml` · `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_08_16x9横屏信息图数据科普骨架_16x9InfographicExplainer.xml` · `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_10_四轨母带总线混音模板_MultiTrack4BusAudio.xml` · `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_12_双语宽银幕纪录片时间线模板_DualLangCinemaDoc.xml` | 预建 4 轨音频总线、双语字幕轨与 2.39 遮幅轨，导入即换素材 |
| **DaVinci Resolve Fusion 节点宏** | `nle_macros_and_scripts/fusion_*.setting` | `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/fusion_01_电影宽银幕235遮幅_CinemaLetterbox.setting` · `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/fusion_08_高光炫光水平拉丝_AnamorphicStreakFlare.setting` · `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/fusion_15_电流边缘故障闪动_ElectricGlitchEdge.setting` | 直接拖入 DaVinci Fusion 节点面板，免装付费插件即享变形宽银幕拉丝眩光与故障边 |
| **After Effects ExtendScript 批处理** | `nle_macros_and_scripts/ae_*.jsx` | `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/ae_01_batch_import_organize_folders.jsx` · `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/ae_04_beat_marker_flash_cuts.jsx` · `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/ae_08_batch_lut_adjustment_applier.jsx` · `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/ae_10_batch_social_aspect_comp_duplicator.jsx` | 自动建仓分类、按音乐节拍打标记闪切、批量套 `.cube` 调节层与 9:16/16:9 双画幅派生 |

---

## 二、AI 与人类后期团队双向无损交接四步 SOP

1. **Step 1 · 本机 MPS 补镜入临时仓**：遇到库内尚缺的特定场景时，加载 `16_/wf_01..36`（如 `wf_22_mac_mps_outpaint_9x16_to_16x9_widescreen_extension.json` 竖转横扩图），输出遵循无人物红线并用 `wf_06_mac_mps_batch_4k_upscale_denoise.json` 做纹理一致性处理。
2. **Step 2 · 批处理前置预备（Python 工具链）**：用 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/srt_to_ass_kinetic_upgrader.py` 升级动态花字，用 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_lut_contact_previewer.py` 生成 9 宫格 LUT 样张交给导演定调。
3. **Step 3 · 一键导出可编辑工程**：移动端快剪团队走 `auto_jianying_draft_builder.py`；桌面精修团队导入 `nle_01..12*.xml` + `fusion_*.setting` 或在 AE 执行 `ae_01` → `ae_08` → `ae_12_unused_footage_cleaner_collector.jsx` 打包工程。
4. **Step 4 · 回到统一母带与质检闸门**：人类剪辑师导出的粗母带重新交回 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_episode_loudness_master_r128.py` 做双遍 EBU R128 响度定标，再过 `50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库/ai_prepublish_qc_gate.py`。

---

## 三、实测 CLI：剪映草稿生成、LUT 批量抽检与严格侧车校验

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
export TOOLS="$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools"

# 1. 一键生成剪映 9:16 可编辑草稿（直接注入实盘 08_ 空镜 + 28_ 混音）
$PY -B "$TOOLS/auto_jianying_draft_builder.py" \
  --name "EP101_Hybrid_Draft" --out-dir /tmp/jy_hybrid_test --aspect 9:16 \
  --broll "$ROOT/08_broll_videos_动态自然空镜视频/broll_55_古风藏书阁烛光老胶片_9x16_6s.mp4" \
  --bgm "$ROOT/28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_01_都市悬疑人声槽混音_UrbanSuspenseVoiceBed_60s.wav"

# 2. 查看 12_ 动态字幕升级器支持的全部预设
$PY -B "$TOOLS/srt_to_ass_kinetic_upgrader.py" --list-presets

# 3. 对 16_ 全部 200 项工具、工作流与 NLE 宏执行严格 1:1 侧车健康审计
$PY -B "$TOOLS/ai_meta_validator.py" --category 16 --strict
```
