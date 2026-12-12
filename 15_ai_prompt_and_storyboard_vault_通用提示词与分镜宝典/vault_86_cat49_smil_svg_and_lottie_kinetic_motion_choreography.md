# Vault 86 — `49_` SMIL 动态矢量图解与 Lottie 关键帧编舞工程指南
# Category 49 SMIL Animated SVG Diagrams & Lottie Kinetic Motion Choreography

> **适用域与合规红线 / Scope & Guardrails**：科普中视频、宏观财经拆解、科技发布会与精密机械展示最需要“无限清晰、零像素锯齿、可数学改参”的动态矢量图解。本库 `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库` 现已完备 **68 项零人物矢量动效资产**（49 份自包含 SMIL `<animate>` / `<animateTransform>` 离线 `.svg` 图解 + 19 份 Lottie v5.9+ 兼容 `vec_motion_*.json` 关键帧规范）。所有图形仅表达几何机理、数据流与光学路径，严禁绘制任何人物或卡通角色（`contains_people: false`、`contains_vocals: false`）。

---

## 一、SMIL SVG 与 Lottie JSON 双轨选型架构

| 工程维度 | SMIL 动画 SVG (`anim_svg_01..49_*.svg`) | Lottie 关键帧 JSON (`vec_motion_01..16_*.json`) |
| :--- | :--- | :--- |
| **核心技术栈** | 纯 XML 矢量路径 + 原生 `<animate>` / `<animateTransform>` / `<animateMotion>` | Bodymovin v5.9 JSON 场景树（贝塞尔缓动 `i`/`o` 句柄、Trim Paths、色板图层） |
| **最佳应用场景** | 复杂物理原理图（电路数据包、机械擒纵齿轮、斗拱力学、三棱镜色散、深海声呐） | 高频 UI 徽章与微交互包装（圆形进度环、倒计时爆点、字幕条揭示、雷达信标、光圈快门） |
| **渲染导出路径** | 浏览器 / 无头 Chromium / `rsvg-convert` 逐帧采样为透明 PNG 序列 → VP9 `yuva420p` | After Effects Bodymovin / Web Canvas / Remotion / Lottie-player 直读渲染 |
| **色彩与线宽改参** | 直接替换 SVG `<defs>` 线性渐变与 `stroke` 十六进制色值，零重绘成本 | 遍历 `layers[*].shapes[*].c.k` RGBA 浮点数组（`0.0–1.0`）批量换肤 |

---

## 二、`49_` 工业级精选矢量图解与 Lottie 编舞对照库

| 叙事主题 | `49_` SMIL 矢量图解（竖/横成对） | 配套 `49_` Lottie 微动效 JSON | 叠层建议与目标不透明度 |
| :--- | :--- | :--- | :--- |
| **芯片与数据通路科普** | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_02_电路板数据包流_CircuitDataPacketFlow_16x9.svg` | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_07_轨道加载环_LoadingOrbitalRing.json` | 暗底蓝青画布右上角 `alpha_over` `0.88`，同步 `41_` 遥测蜂鸣 |
| **精密制表与齿轮力学** | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_05_机械擒纵齿轮组_ClockworkEscapementGears_9x16.svg` | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_01_圆形进度环_CircularProgressRing.json` | 微距静帧旁侧叠层 `0.82`，对齐 60/120 BPM 滴答节拍 |
| **全球航运与海底光缆** | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_36_全球海运咽喉航道物流脉动_MaritimeChokepointFlow_16x9.svg` · `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_49_深海测深声呐等深线扫描图_DeepOceanSonarBathymetry_9x16.svg` | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_08_脉冲雷达信标_PulsingRadarBeacon.json` | 搭配 `22_` 数据图表与 `37_` 坐标网格，构建双层信息纵深 |
| **古建榫卯与园林几何** | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_20_中式斗拱石拱桥构造_TimberStoneArchAssembly_16x9.svg` · `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_46_苏州园林月洞门与木格花窗开合_SuzhouMoonGateLattice_16x9.svg` | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_06_章节分割擦除_ChapterDividerWipe.json` | 暖象牙金线 `#E6C98F` 贴合木构空镜，低频呼吸 `0.85` |
| **光学色散与镜头光圈** | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_24_三棱镜彩虹光线色散_PrismRainbowDispersion_16x9.svg` · `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_48_光学镜头八叶光圈呼吸聚焦环_OpticalApertureIris8Blade_16x9.svg` | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_16_电影光圈快门_CinemaApertureShutter.json` | 物理原理转场中段叠合，高光峰值对齐 `03_` 光晕 |
| **四轨混音与历史时间轴** | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_42_四轨音频总线与侧链闪避电平图_FourBusSidechainAudio_16x9.svg` · `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/anim_svg_28_历史时间轴里程碑脉冲_TimelineMilestonePulse_16x9.svg` | `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_10_均衡器脉冲柱_EqualizerPulseBars.json` · `49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_15_时间轴节点链_TimelineNodeChain.json` | 音频母带讲解 / 纪录片编年史章节主视觉核心叠层 |

---

## 三、三阶动力学编舞法则（3-Phase Kinetic Choreography）

要让静态图形产生“苹果发布会 / 纪录片频道”质感，所有 `49_` 矢量动效必须遵循 **入场加速 — 呼吸驻留 — 利落收束** 三拍律：

1. **入场错峰（Stagger `60–110 ms`）**：严禁所有线条同时弹出；先出主骨架（`0.00 s`），再出流动节点（`+0.09 s`），最后亮出标签徽章（`+0.18 s`），使用非对称三次贝塞尔曲线 `cubic-bezier(0.22, 1.0, 0.36, 1.0)`（快速切入 + 丝滑制动）。
2. **安全区锚定与底衬对比度**：叠放于高反差实景空镜之上时，优先在图解下层垫一层 `0.28–0.42` 半透暗灰磨砂框（`46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库` 或 `vec_motion_13_毛玻璃卡片滑入_GlassCardSlideIn.json`），确保细线条 `>= 2 px`（1080p）且对比度 `>= 4.5:1`，避免被平台二次压码糊成噪点。
3. **周期整除帧率**：所有循环 SMIL `dur` 必须能被时间线节奏整除（如 `2.0s` / `3.0s` / `4.0s` @ `30fps` = `60` / `90` / `120` 帧），保证循环首尾零跳帧。

---

## 四、实测 CLI：检查 Lottie 关键帧并合成为 VP9 透明叠层

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
export FFMPEG=/opt/homebrew/bin/ffmpeg

# 1. 检查 49_ Lottie JSON 帧率、总帧数、图层树与画幅规格
$PY -B -c "
import json
d = json.load(open('$ROOT/49_ai_svg_animated_diagrams_and_lottie_specs_动态矢量图解与Lottie关键帧规范库/vec_motion_15_时间轴节点链_TimelineNodeChain.json'))
print('v:', d.get('v'), 'fps:', d.get('fr'), 'frames:', d.get('ip'), '->', d.get('op'), 'size:', d.get('w'), 'x', d.get('h'), 'layers:', len(d.get('layers', [])))
"

# 2. 将无头浏览器导出的透明 PNG 帧序列封装为库标准 VP9 yuva420p 透明叠加素材
$FFMPEG -y -framerate 30 -i /tmp/smil_frames_%04d.png \
  -c:v libvpx-vp9 -pix_fmt yuva420p -auto-alt-ref 0 -crf 18 -b:v 0 \
  /tmp/diagram_alpha_overlay_16x9.webm

# 3. 合成至 16:9 实景底画（务必在输入前加 -c:v libvpx-vp9 保留 Alpha）
$FFMPEG -y \
  -i "$ROOT/08_broll_videos_动态自然空镜视频/broll_24_云端群山日出流金光束_16x9_6s.mp4" \
  -c:v libvpx-vp9 -i /tmp/diagram_alpha_overlay_16x9.webm \
  -filter_complex "[0:v]scale=1920:1080[bg];[1:v]scale=1920:1080[ov];[bg][ov]overlay=0:0:shortest=1,format=yuv420p[v]" \
  -map "[v]" -c:v libx264 -profile:v high -crf 18 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/diagram_composited_16x9.mp4
```
