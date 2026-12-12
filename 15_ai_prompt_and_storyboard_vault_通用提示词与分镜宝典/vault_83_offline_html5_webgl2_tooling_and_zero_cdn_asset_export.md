# Vault 83 — 零 CDN 离线 HTML5 / WebGL2 创意工作室与浏览器素材直出指南（`17_`）
# Offline HTML5/WebGL2 Creative Tooling & Zero-CDN Browser Asset Export

> **适用域与合规红线 / Scope & Guardrails**：当固定视频素材无法满足定制标题、实时数据数值、品牌色号、自定义声波或定制听觉和弦时，传统流程需要打开重型 After Effects / Cinema 4D 渲染数十分钟。本库 `17_html5_webgl_motion_templates_交互式动态视觉模板/` 内置 **128 套 100% 单文件零 CDN 离线运行的 HTML5 Canvas / WebGL2 / Web Audio 交互式创意工作室（`canvas_13..24`、`webgl_01..36`、`studio_*`）**，打开浏览器即刻调参，一键导出 **透明 WebM、高分辨率 PNG、48kHz WAV 音频、SRT 字幕与 FCPXML 时间线**。全目录通过 `ai_meta_validator.py --strict` 零外链审计！

---

## 一、零 CDN 单文件离线架构与五大浏览器原生导出协议

`17_` 全部 128 个 `.html` 文件严格遵循三项工程规范：
1. **断网 100% 可用（Zero-CDN Mandate）**：绝无任何 `unpkg.com`、`jsdelivr.net`、`cdnjs` 或 `fonts.googleapis.com` 外链脚本，所有 WebGL2 GLSL 着色器、Canvas 2D 排版引擎、Web Audio DSP 合成器与 WAV/WebM 封装器全部内联在单 HTML 内，支持直接双击本地文件或通过 `preview_hub/server.py`（`http://127.0.0.1:18920/`）访问。
2. **原生 `MediaRecorder` VP9 透明视频直出**：支持 `canvas.captureStream(60)` 以 `video/webm;codecs=vp9` 导出高码率 `8–16 Mbps` 动画素材；需直出真透明 Alpha 通道时，确保 WebGL2 上下文初始化 `{ alpha: true, premultipliedAlpha: false }` 并在每帧执行 `gl.clearColor(0, 0, 0, 0)`。
3. **无损离线渲染导出 48kHz PCM WAV**：所有声音合成类工作室（如 `studio_105`、`studio_115`）均采用 Web Audio `OfflineAudioContext(2, 48000 * dur, 48000)` 离线超实时计算并封装 RIFF `pcm_s16le` `.wav`，音质与专业 DAW 数学等价。

---

## 二、`17_` 六大核心生产力工作室集群速查表

| 工作室类别 | 代表实盘离线 HTML 文件 (`17_`) | 支持导出格式 | 解决的刚需痛点 |
| :--- | :--- | :--- | :--- |
| **WebGL2 流体背景 & 光学转场机** | `17_html5_webgl_motion_templates_交互式动态视觉模板/webgl_01_极光流光幕布生成器_AuroraCurtainStudio.html` · `webgl_02_水墨丹青流体扩散_InkWashFluidStudio.html` · `webgl_25_水墨笔触溶解转场机_InkDissolveTransitionStudio.html` · `webgl_36_黑金菱形奢华揭幕转场机_LuxuryDiamondTransitionStudio.html` | `WebM (60fps)` / `PNG` | 任意品牌色极光、水墨晕染、棱镜缩放、黑金转场秒级定制 |
| **数据可视化 & 新闻卡片构建器** | `17_.../studio_101_sankey_waterfall_chart_animator.html` · `studio_102_glassmorphism_quote_card_builder.html` · `studio_107_unbranded_chat_bubble_animator.html` · `studio_112_newspaper_dossier_highlight_animator.html` | `WebM` / `PNG` | 填入真实财报数字、自定义剪报荧光笔高亮与零品牌对话气泡 |
| **光学调色、分焦与 2.5D 景深实验室** | `17_.../studio_103_split_diopter_tiltshift_depth_lab.html` · `studio_108_quad_lut_color_comparator_webgl2.html` · `studio_111_parallax_25d_depth_camera_webgl2.html` · `studio_117_voronoi_glass_shatter_vfx_webgl2.html` | `WebM` / `PNG` | 四分屏实时比对 `.cube` LUT、自定义 2.5D 深度视差推轨、玻璃碎裂特效 |
| **Web Audio 听觉锤 & 声场混音台** | `17_.../studio_105_sonic_logo_mnemonic_synth_wav.html` · `studio_115_audio_foley_roomtone_mixer_wav.html` | **`48kHz Stereo WAV`** | 浏览器内零安装合成定制频道片尾听觉锤与拟音底噪混合轨 |
| **字幕条、章节卡、片尾与 HUD 包装** | `17_.../canvas_13_毛玻璃动态字幕条生成器_GlassLowerThirdStudio.html` · `studio_100_neon_cyber_radar_reticle_hud.html` · `studio_104_dual_window_endcard_choreographer.html` · `studio_114_kinetic_chapter_bumper_studio.html` | `WebM` / `PNG` | 一键填中文标题出栏目包装、双推荐窗片尾与时间码烧录器（`studio_99`） |
| **工程结构化生成器（FCPXML & ComfyUI）** | `17_.../studio_109_fcpxml_beat_timeline_generator.html` · `studio_110_comfyui_mps_prompt_graph_builder.html` · `studio_106_alpha_opaque_wipe_transition_lab.html` | `.fcpxml` / `.json` / `WebM` | 可视化拖拽节拍导出 FCPXML 1.10 或编排 Mac MPS ComfyUI 节点图 |

---

## 三、从浏览器导出的 WebM 标准化为 `01_`–`50_` 广播合规母带

浏览器 `MediaRecorder` 导出的 `.webm` 文件通常存在两项通病：**① 缺少精准总时长元数据（`Duration: N/A`）与 VFR 轻微帧率波动；② 色彩未显式写入 BT.709 TV Range**。导入剪辑引擎前，务必用以下单步规范化命令洗净：

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export FFMPEG=/opt/homebrew/bin/ffmpeg
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python

# 1. 启动本地媒体预览与工作室交互中心（后台常驻 127.0.0.1:18920）
# 访问 http://127.0.0.1:18920/ 即可零配置体验全部 128 套 17_ 离线工作室
# $PY -B "$ROOT/preview_hub/server.py"

# 2. 将浏览器导出的不透明动态背景 WebM 标准化为 CFR 60fps H.264 BT.709 TV +faststart MP4
$FFMPEG -y -i /tmp/studio_export_raw.webm \
  -vf "fps=60,scale=1920:1080:flags=lanczos,format=yuv420p" \
  -c:v libx264 -profile:v high -crf 17 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/studio_export_bt709_cfr60.mp4

# 3. 将浏览器导出的透明层 WebM 重封装为严格 CFR 30fps VP9 yuva420p（带 -auto-alt-ref 0）
$FFMPEG -y -c:v libvpx-vp9 -i /tmp/studio_alpha_raw.webm \
  -vf "fps=30,format=yuva420p" \
  -c:v libvpx-vp9 -pix_fmt yuva420p -auto-alt-ref 0 -crf 18 -b:v 0 \
  /tmp/studio_alpha_clean_cfr30.webm

# 4. 审计 17_ 全部 128 套工作室零外链 CDN 合规与 1:1 侧车完整度
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" \
  --category 17 --strict
```

---

## 四、无头自动化录制（Playwright Headless Batch Export）思路

当需要将 `studio_101`（桑基/瀑布图）或 `studio_102`（毛玻璃金句卡）批量生成 50 张不同文案的数据卡片时，可通过本地 Playwright 无头 Chromium 打开本地 `file://` URL，用 `page.evaluate(...)` 注入 JSON 数据集并触发 `canvas.toDataURL('image/png')` 直接落盘，免去手工点按界面，每秒可批产 8–12 张高质感无损 PNG 信息卡片。
