# Vault 79 — DaVinci Resolve Fusion、FCPXML 1.10 与 After Effects AI 工程无损交接指南（`16_`）
# DaVinci Resolve Fusion, FCPXML 1.10 & After Effects ExtendScript AI Handoff

> **适用域与合规红线 / Scope & Guardrails**：AI 自动剪辑引擎（`26_`）完成 85% 的粗剪、卡点、调色与包装后，最后 15% 的精修审片常需无缝移交人类剪辑师、调色师或包装师在 **剪映（CapCut）、Final Cut Pro、Premiere Pro、DaVinci Resolve 与 After Effects** 中微调。本手册统筹 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/` 中的 **44 个 DaVinci Fusion 节点宏（`fusion_01..44.setting`）**、**28 个 AE ExtendScript 自动化脚本（`ae_01..28.jsx`）** 与 **36 个多轨 XML 时间线骨架（`nle_01..36.xml`）**，构建双向可逆的“AI ⇄ NLE”工业交接桥梁。

---

## 一、四大主流非编软件（NLE）交接接口与文件格式选型表

| 目标后期软件 | 交接资产格式 | 本库 `16_` 实盘路径示例 | 优势与核心注意事项 |
| :--- | :--- | :--- | :--- |
| **剪映专业版 (CapCut)** | `draft_content.json` + `draft_meta_info.json` | `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_jianying_draft_builder.py` | 一键生成完整音视频轨道草稿目录；素材使用绝对路径，拷贝至剪映 `Movies/JianyingPro/User Data/Projects/com.lveditor.draft/` 即开即剪 |
| **Final Cut Pro / Premiere / Resolve 时间线** | **FCPXML 1.10 / XMEML** (`nle_01..36.xml`) | `16_.../nle_macros_and_scripts/nle_30_横屏四轨分轨配乐与41道具拟音对点时间线_FourStemScoreAndFoleySpotting.xml` · `nle_31_竖屏VP9真透明全遮挡快剪蒙太奇骨架_AlphaOpaqueWipeRapidMontage.xml` · `nle_33_竖屏民国年代剧60秒胶片红晕时间线_RepublicPeriodDramaHalation60s.xml` | 保留完整多轨结构、标记点（Markers）、转场占位与时间码（Rational Fraction `1001/30000s` 或 `1/30s`） |
| **DaVinci Resolve Fusion 合成与调色** | **Lua 宏节点树 (`.setting`)** (`fusion_01..44`) | `16_.../nle_macros_and_scripts/fusion_02_青橙好莱坞胶片调色节点_TealOrangeFilmGrade.setting` · `fusion_41_同机位昼夜无缝曝光演变曲线_DayToNightCrossMorphExposureCurve.setting` · `fusion_44_奢华香槟金高光扫掠边框_LuxuryChampagneGoldSpecularBorder.setting` | 零第三方插件！纯原生 Fusion 节点，直接拖入节点图并连上 `MediaIn1 -> Macro -> MediaOut1` 即可实时调参 |
| **Adobe After Effects 动效精修与反导** | **ExtendScript (`.jsx`)** (`ae_01..28`) | `16_.../nle_macros_and_scripts/ae_25_export_active_comp_cutlist_to_26_edit_json.jsx` · `ae_26_auto_apply_39_animated_luma_split_mattes.jsx` · `ae_27_batch_audition_swap_06_cube_luts_lumetri.jsx` · `ae_28_auto_create_45_sonic_logo_30_endcard_outro.jsx` | 支持一键导库分箱、批量应用 `39_` 动态遮罩、Lumetri 快速切换 `06_` LUT，且可用 `ae_25` 反向导出 `26_` `.edit.json`！ |

---

## 二、FCPXML 1.10 与 XMEML 跨软件导入三大零丢帧护栏

在把 AI 生成的 XML 时间线导入 Final Cut Pro、Premiere Pro 或 DaVinci Resolve 时，95% 的“导入报错/黑屏离线”源于以下三点，本库 `nle_01..36.xml` 已系统规避：

1. **有理数时间基（Rational Frame Duration）严密对齐**：FCPXML 1.10 要求 `duration` 与 `offset` 必须为帧周期 `frameDuration`（如 `1/30s` 或 `1/60s`）的精确整数倍（例如 `90/30s`、`120/60s`），严禁写入无法整除的十进制小数秒如 `3.333333s`！
2. **VP9 Alpha WebM 的 NLE 代理桥接**：Premiere Pro 与 Final Cut Pro 对 `.webm (VP9 yuva420p)` 的原生导入支持有限；在将含 `44_` / `46_` / `42_` 透明层的项目交给苹果 FCPX 或 Premiere 精修前，务必用本库脚本 `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/ffmpeg_13_alpha_webm_to_prores4444.sh` 批量无损转封为 **Apple ProRes 4444 (`.mov`, `yuva444p10le`)**，零损保留 10-bit Alpha 通道且实现 M 芯片硬件实时满帧回放！
3. **字体与中文路径编码规范**：XML 文件头统一 UTF-8 无 BOM；所有本地媒体 `src="file://..."` 中的中文目录名须经 RFC 3986 URL 百分号编码，确保 macOS 与跨平台 NLE 零“Media Offline”红屏。

---

## 三、After Effects ⇄ `26_` AI 自动剪辑引擎双向闭环（Round-Trip）

借助 `ae_25..28.jsx`，团队可以建立极具威力的**“人类创意定调 → AI 批产 100 集”**闭环：
1. 设计师在 After Effects 中跑 `ae_01_batch_import_organize_folders.jsx` 自动建好素材分箱，使用 `ae_26` 套用 `39_` 动态分屏遮罩、用 `ae_27` 试看比对 `06_` `.cube` LUT、用 `ae_28` 挂载 `45_` 听觉锤与 `30_` 片尾双推荐窗；
2. 定版示范集后，执行 `File -> Scripts -> Run Script File... -> ae_25_export_active_comp_cutlist_to_26_edit_json.jsx`，把合成中的图层起止点、切镜节奏、转场偏移量自动序列化为符合 `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/schemas/timeline_edit_schema.json` 的标准模板；
3. 后续 99 集直接由 Python 替换素材路径、喂给 `26_/ai_timeline_renderer.py` 无头批产！

---

## 四、实测 CLI 示范：一键生成剪映草稿 + ProRes 4444 透明代理转封 + Fusion/XML 盘点

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python

# 1. 一键生成可直接导入剪映专业版的 9:16 短剧工程草稿
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_jianying_draft_builder.py" \
  --name "PeriodDrama_EP01_Draft" \
  --out-dir /tmp/jy_handoff_drafts \
  --aspect 9:16 \
  --broll "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4" \
  --bgm "$ROOT/28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_14_复古港风霓虹人声槽混音_RetroHongKongVoiceBed_60s.wav"

# 2. 将 44_ VP9 真透明转场无损转封为 FCPX / Premiere / DaVinci 原生满帧 ProRes 4444 MOV 代理
bash "$ROOT/25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/ffmpeg_13_alpha_webm_to_prores4444.sh" \
  "$ROOT/44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm" \
  /tmp/alpha_trans_01_prores4444.mov

# 3. 批量校验 16_/nle_macros_and_scripts 全部 36 份 XML 时间线语法完整性
$PY -B -c "
import glob, xml.etree.ElementTree as ET
xmls = sorted(glob.glob('$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_*.xml'))
for x in xmls: ET.parse(x)
print(f'XML integrity OK: {len(xmls)}/36 timelines parsed cleanly.')
"
```

---

## 五、交接打包规范（Delivery Handoff Checklist）

向外包或内部精修团队交付 NLE 工程包时，必须同步交付：① 目标 `.xml` / 剪映草稿文件夹；② 对应 `06_` `.cube` LUT 副本；③ ProRes 4444 透明层代理；④ `15_` 对应分镜文档与 `50_/pub_profile_*.json` 终版出口编码参数表，确保成片回交一次过检。
