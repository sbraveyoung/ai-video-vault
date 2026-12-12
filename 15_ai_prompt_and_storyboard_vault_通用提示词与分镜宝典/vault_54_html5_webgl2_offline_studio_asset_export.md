# Vault 54 — `17_` 100+ 零外链 HTML5/WebGL2 浏览器交互工作室调参录屏与素材自产指南
# Offline HTML5 / WebGL2 Interactive Studio Playbook (`17_`): Zero-CDN Tuning, Recording & Self-Serve Asset Export

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`17_html5_webgl_motion_templates_交互式动态视觉模板`**（全库 104 套单文件自包含、**100% 零外部 CDN/零联网依赖** 的 HTML5 Canvas 2D / WebGL2 / WebAudio 交互工作室）。当现有预渲染素材配色、文案、数据或节奏需要即时定制时，无需安装 AE/C4D，直接在浏览器调节参数即可实时导出 **透明通道 WebM、无损 PNG、48kHz WAV 音频、SRT 字幕与 JSON 配置**。零人物/零卡通角色合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、`17_` 离线交互工作室六大功能集群与实盘路径索引

所有工作室均通过 `preview_hub/server.py`（`http://127.0.0.1:18920/`）或直接用 Chrome/Safari/Edge 打开本地 `file://` 即可 60fps 流畅运行：

| 工作室功能集群 | 实盘验证路径 (`17_html5_webgl_motion_templates_交互式动态视觉模板/...`) | 渲染引擎 | 原生导出产物 | 核心自产用途 |
| :--- | :--- | :---: | :---: | :--- |
| **字幕条 / 封面 / 安全区设计** | `canvas_13_毛玻璃动态字幕条生成器_GlassLowerThirdStudio.html`、`studio_37_高点击率封面排版与平台安全区导出器_CoverSafeZoneStudio.html`、`studio_86_douyin_wechat_cover_safezone_tester.html`、`studio_92_broadcast_lower_third_alpha_designer.html` | Canvas 2D | 透明 PNG / VP9 WebM | 定制专属频道配色字幕条、快速审计抖音/视频号封面遮挡 |
| **GLSL 着色器与光学视效** | `webgl_01_极光流光幕布生成器_AuroraCurtainStudio.html`、`webgl_06_深海焦散水波光网_UnderwaterCausticsStudio.html`、`studio_84_anamorphic_flare_optics_lab.html`、`studio_94_kuwahara_halftone_stylizer_webgl2.html`、`studio_97_volumetric_godrays_tyndall_webgl2.html` | WebGL2 | 高帧率 WebM / PNG | 实时生成循环背景、变形镜头炫光、油画/丁达尔定制贴层 |
| **音频混音 / 混响 / 拟音 / 响度** | `studio_54_环形音频频谱光环生成器_CircularAudioSpectrumRing.html`、`studio_83_audio_spectrum_circular_visualizer.html`、`studio_87_room_reverb_ir_visualizer.html`、`studio_89_four_stem_score_arranger_wav.html`、`studio_93_foley_impact_layer_synthesizer.html`、`studio_96_ebu_r128_loudness_spectrum_meter.html` | WebAudio + Canvas | 48kHz WAV / WebM | 交互编排四轨配乐、合成多层拟音、实时测 EBU R128 响度 |
| **3D 道具布光与蒙版编排** | `studio_90_3d_prop_turntable_lighting_webm.html`、`studio_91_luma_matte_wipe_choreographer.html`、`studio_98_ink_bleed_fluid_reveal_canvas.html` | WebGL2 / Canvas | 透明 WebM / 灰度 MP4 | 给 `05_` 3D 道具重新打光旋转导出、定制专属水墨/几何擦除蒙版 |
| **运镜 / 时间码 / 海报动效** | `studio_71_包豪斯几何海报动态工作室_BauhausPosterMotionStudio.html`、`studio_85_parallax_kenburns_framing_previewer.html`、`studio_99_chronometer_timecode_burnin_lab.html` | Canvas 2D | WebM / JSON | 预览 Ken Burns 视差构图、生成高精度时间码/计时器叠层 |
| **AI 资产元数据与分镜板审查** | `studio_88_ai_asset_meta_json_inspector.html`、`studio_95_edit_json_storyboard_card_board.html` | DOM + Canvas | 审计报告 / JSON | 可视化检视 `.meta.json` 侧车安全窗与 `.edit.json` 分镜卡片 |

---

## 二、浏览器原生 `MediaRecorder` 无损透明导出与色彩防偏规范

浏览器内置的 `canvas.captureStream(30)` + `MediaRecorder` 是自产视频素材的最快引擎，但默认配置存在**帧率抖动（VFR 可变帧率）与码率偏低发糊**两大工程隐患。调参导出后务必遵守以下两段标准工序：

### 2.1 浏览器端推荐录屏编码参数
- 优先使用 **Chromium / Chrome / Edge**（对 `video/webm;codecs=vp9` 的透明 `Alpha` 通道支持最完善；Safari 部分版本默认导出不带透明通道的 MP4）；
- 在工作室导出栏勾选 **Transparent Background（透明背景）**、分辨率锁定 **`1080x1920`** 或 **`1920x1080`**、帧率 **`30fps`**、码率 **`>= 12 Mbps`**；
- 录屏期间保持标签页处于**前台可见状态**（浏览器后台标签页会将 `requestAnimationFrame` 强行降频至 `1fps`，造成严重掉帧！）。

### 2.2 导出 WebM 后的标准化清洗管线（VFR → CFR + BT.709 规范）

浏览器录制的 `.webm` 往往带有可变帧率（VFR）且缺少明确时长头（Duration `N/A`）。在送入 FFmpeg 主剪辑工程或入库前，必须运行以下标准清洗命令：

```bash
# 情况 A：保留真透明通道（用于透明字幕条/频谱/3D旋转等，输出标准 CFR 30fps VP9 yuva420p）
/opt/homebrew/bin/ffmpeg -y \
  -c:v libvpx-vp9 -i /tmp/studio_raw_export.webm \
  -vf "fps=30,format=yuva420p" \
  -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 20 -auto-alt-ref 0 -row-mt 1 \
  /tmp/studio_clean_alpha_cfr30.webm

# 情况 B：不透明背景/滤色层（用于极光/光斑/水墨遮罩，输出标准 H.264 High BT.709 TV）
/opt/homebrew/bin/ffmpeg -y \
  -i /tmp/studio_raw_bg.webm \
  -vf "fps=60,scale=1920:1080,format=yuv420p" \
  -c:v libx264 -profile:v high -crf 16 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/studio_clean_bg_60fps.mp4
```

---

## 三、自动化无头录制与零 CDN 合规审计

若需要批量按 CSV/JSON 参数驱动 `17_` 工作室自动生成 50 张不同标题封面或数据卡片，可结合本地静态预览服与 Playwright 无头脚本，并随时使用库内严格审计工具验证所有 HTML 零外链红线：

```bash
# 校验 17_ 全库 104 套工作室零外部 CDN/字体外链及 1:1 侧车合规
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B \
  "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" \
  --category 17 --strict
```

### 自产新素材快速水合侧车入库流程
凡是从 `17_` 工作室导出并沉淀复用的新 `.webm`/`.mp4`/`.png`/`.wav` 素材：
1. 按规范命名放入对应类目目录（例如自制字幕条放 `42_`、自制循环背景放 `09_`）；
2. 补齐同名 `<filename>.meta.json`（完整填写 `measured_tech` 与 `compositing.mode`）；
3. 运行全库索引刷新与验证四连（详见 Vault 64），即可立即被 `ai_asset_retriever.py` 毫秒检索调用。

---

## 四、浏览器自产素材 QA 检查门（Studio Export QA）

1. **零外链死守**：自定义改造任何 `17_` HTML 工作室时，严禁引入外部 CDN 脚本或网络字体链接（`ai_meta_validator.py --strict` 会直接拦截报错），全部采用系统本地字体栈与纯原生 JS/GLSL。
2. **首尾无缝帧检查**：导出循环背景（如 `webgl_01`、`webgl_06`）时，用周期整数倍时长录制（如 `T = 6.000s`），检查第 `0` 帧与末帧亮度均值差 `<= 2.0`，确保循环衔接零跳变。
3. **Alpha 通道存活复检**：透明导出清洗完毕后，必跑 `ffprobe -c:v libvpx-vp9 -show_entries stream=pix_fmt,r_frame_rate` 确认输出为 `yuva420p` 与恒定 `30/1`。
