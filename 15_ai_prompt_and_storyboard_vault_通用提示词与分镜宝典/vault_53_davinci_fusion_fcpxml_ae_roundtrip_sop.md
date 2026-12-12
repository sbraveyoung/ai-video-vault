# Vault 53 — `16_` AI 粗剪导出剪映/Premiere/FCPX/DaVinci/AE 人工精修双向往返 SOP
# AI Rough-Cut to NLE Finishing Roundtrip SOP (`16_`): CapCut/Jianying, Premiere, FCPX, DaVinci Fusion & After Effects

> **定位与合规声明 / Scope & Compliance**：本手册系统规范 **AI 自动粗剪（`26_` `.edit.json`）→ 商业非编工程导出（剪映草稿 / FCPXML / Premiere XML / DaVinci Fusion Macro / After Effects JSX）→ 人工精修调色混音 → 回流母带质检** 的全链路双向往返标准操作程序（SOP）。核心工具均驻留于 **`16_comfyui_and_automation_workflows_本地工作流与剪辑自动化`**（含 `tools/` 与 `nle_macros_and_scripts/` 全部已核验文件）。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、五大非编平台往返接口与实盘资产总控表

不同团队成员偏好的精修工具截然不同，AI 引擎不应把成片焊死在单一 MP4 里，而应输出**无损分层、保留时间码与标记点（Markers）的可编辑工程**：

| 目标非编平台 | 交付工程格式 | 库内实盘构建工具 / 模板 (`16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/...`) | 保留的核心轨道信息 | 往返注意红线 |
| :--- | :--- | :--- | :--- | :--- |
| **剪映专业版 (CapCut)** | `draft_content.json` 草稿目录 | `tools/auto_jianying_draft_builder.py` | V1 空镜/A-Roll、V2 包装叠层、A1 BGM、A2 音效与微秒级时间轴 | 时间单位为 **微秒 (`1s = 1,000,000 us`)**；生成后勿改素材原绝对路径 |
| **Premiere Pro / FCPX** | FCP7 XML / FCPXML | `nle_macros_and_scripts/nle_01_竖屏9x16快节奏五镜短剧模板_FastCut5Shot.xml`、`nle_07_三幕式60秒竖屏短剧完整骨架_3Act60sEpisodeSkeleton.xml`、`nle_10_四轨母带总线混音模板_MultiTrack4BusAudio.xml`、`nle_14_竖屏60秒三幕悬疑短剧四轨骨架_ShortDrama60s3Act4Bus.xml` | 完整四轨音频总线（Voice/BGM/Amb/SFX）、多画幅序列设置、切点标记 | 严格统一时基 `timebase=30`（或 `60`）与 `ntsc=FALSE` 整数帧率，避开 `29.97` 丢帧漂移 |
| **DaVinci Resolve / Fusion** | `.setting` 节点宏 + XML | `nle_macros_and_scripts/fusion_02_青橙好莱坞胶片调色节点_TealOrangeFilmGrade.setting`、`fusion_05_35mm胶片颗粒暗角质感_FilmGrainVignette.setting`、`fusion_06_极简毛玻璃双栏分屏_GlassSplitScreen.setting`、`fusion_12_径向极速推拉动感模糊_RadialSpeedZoomBlur.setting`、`fusion_31_古卷水墨晕染揭幕转场_InkBleedAncientScrollReveal.setting` | 非破坏性节点树、关键帧曲线、色彩空间管理（RCM） | 导入 `44_`/`42_` VP9 WebM 时，Resolve 免费版若不支持 Alpha WebM，需先转 ProRes 4444 (`yuva444p10le`) 桥接 |
| **After Effects (AE)** | ExtendScript `.jsx` | `nle_macros_and_scripts/ae_13_import_camcurve_keyframes_to_camera_null.jsx`、`ae_14_auto_markers_and_cut_layers_from_beatgrid.jsx`、`ae_15_batch_apply_34_film_grain_red_halation_stack.jsx`、`ae_16_auto_build_multiscreen_comp_from_slot_bboxes.jsx`、`ae_18_auto_align_transitions_by_meta_visual_cut_peak.jsx` | 自动读取 `31_` 节拍网格、`32_` 运镜 JSON、`29_` 分屏坐标与 `.meta.json` 峰值 | AE 面板需开启 `Allow Scripts to Write Files and Access Network`，工程统一 `30fps / 16bpc` |

---

## 二、标准六步双向往返 SOP（AI Rough-Cut ↔ Human Finishing）

### Step 1：AI 粗剪预审与 `--dry-run` 校验
先用 `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py` 验证所有素材路径、侧车水合及转场对齐，确保时间轴结构零错误：
```bash
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B \
  "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py" \
  "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes/recipe_15.edit.json" \
  --out /tmp/ai_rough_dry.mp4 --dry-run
```

### Step 2：一键导出剪映草稿（面向短视频快速人工微调）
```bash
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B \
  "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_jianying_draft_builder.py" \
  --name "EP01_Roundtrip_9x16" --out-dir /tmp/jy_roundtrip --aspect 9:16 \
  --broll "08_broll_videos_动态自然空镜视频/broll_01_日照金山云海流光空镜_9x16_6s.mp4" \
  --bgm "28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_01_都市悬疑人声槽混音_UrbanSuspenseVoiceBed_60s.mp3"
```

### Step 3：VP9 透明素材向 DaVinci / Premiere / AE 无损桥接转码（ProRes 4444）
商业非编软件（如旧版 Premiere/Resolve/AE）原生对 VP9 `yuva420p` WebM 兼容不一。执行往返导出前，将本集用到的 `42_`、`44_`、`13_` 透明 `.webm` 批量转为 **Apple ProRes 4444 (12-bit Straight Alpha)** 桥接文件，100% 保留透明边缘零损失：
```bash
/opt/homebrew/bin/ffmpeg -y \
  -c:v libvpx-vp9 \
  -i "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_04_拉丝钢金库机械快门_BrushedSteelVaultShutter_16x9.webm" \
  -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -alpha_bits 16 \
  -vendor apl0 /tmp/bridge_alpha_trans_04.mov
```

### Step 4：After Effects 自动化装配（读取库内 JSON 元数据）
打开 AE 后按顺序运行 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/` 下的脚本（详参同目录 `NLE_AUTOMATION_GUIDE.md`）：
1. `ae_14_auto_markers_and_cut_layers_from_beatgrid.jsx`：读入 `31_/beatgrid_*.json`，在时间轴打满精准节拍 Marker 并切割镜头层；
2. `ae_13_import_camcurve_keyframes_to_camera_null.jsx`：读入 `32_/camcurve_*.json`，绑定至 2D/3D Camera Null 空对象；
3. `ae_18_auto_align_transitions_by_meta_visual_cut_peak.jsx`：自动解析 `.meta.json` 的 `visual_cut_peak_sec`，将所有转场层峰值精准锁在切点上；
4. `ae_19_batch_export_render_queue_h264_prores_safezone.jsx`：带平台安全区自检批量入队导出。

### Step 5：人工精修回流与双遍 EBU R128 响度母带
人工精修导出高码率母带（ProRes 422 HQ 或 CRF 14 MP4）后，严禁直接发布，必须回流调用库内母带脚本完成全平台响度合规校准与动效字幕升级：
```bash
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B \
  "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_episode_loudness_master_r128.py" \
  -i /tmp/nle_human_master.mp4 -o /tmp/final_release_master.mp4 --preset douyin
```

### Step 6：多平台画幅二次衍射（9:16 ↔ 16:9）
使用 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/batch_aspect_converter_9x16_16x9.py` 或 `ae_10_batch_social_aspect_comp_duplicator.jsx` 派生跨平台分发版本。

---

## 三、往返工程常见故障排查清单（Roundtrip QA Gate）

1. **XML 导进 Resolve/Premiere 后素材离线（Media Offline）**：所有 `nle_*.xml` 均使用标准路径占位，导入时在 NLE 勾选 `Automatically relink from root folder` 指向 `/Users/sbraveyoung/Downloads/AI/video` 即可秒级重连。
2. **颜色发灰/伽马漂移（Mac QuickTime Gamma 1.96 vs 2.4 Bug）**：在 DaVinci Resolve 导出面板明确设定 `Color Space Tag = Rec.709` 与 `Gamma Tag = Rec.709 (Scene)`（对应 NCLC `1-1-1`），与全库 `bt709 / tv` 完全对齐。
3. **音频采样率不匹配导致爆音**：NLE 序列音频采样率务必锁定 `48,000 Hz`（严禁 `44,100 Hz`），与全库 `02_`/`28_`/`36_`/`40_`/`41_`/`45_` WAV 资产 1:1 匹配。
