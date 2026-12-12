# Vault 50 — `05_` glTF 2.0 3D 道具与 `13_` 旋转素材在 Blender/Three.js/FFmpeg 中的合成流程
# 3D Prop (`05_` glTF 2.0) to Turntable (`13_`) Compositing Pipeline Across Blender, Three.js & FFmpeg

> **定位与合规声明 / Scope & Compliance**：本手册打通 **`05_3d_models_3D模型`**（420 项文件 = 多套含 `.glb`/`.obj`/`.mtl` 及预览图的三维道具资产）与 **`13_3d_turntables_3D模型动态旋转视频`**（64 项 360° 无缝旋转预渲染素材，含 `1080x1080` 方幅、`9:16` 竖屏 60fps 与真透明 VP9 WebM），建立从 **静态 3D 模型布光渲染 → 预渲染旋转叠层快速合成 → 阴影与光照方向统一** 的完整工业管线。零人物/零卡通角色合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、`05_` 源模型 vs `13_` 预渲染旋转视频选型决策矩阵

AI 视频剪辑存在“快交付（无需开 Blender）”和“定制机位/反射贴图（需实时 3D 管线）”两种模式，应按以下矩阵精准选型：

| 生产模式 | 选用类目与实盘路径 | 核心优势 | 合成方式 (`compositing.mode`) | 典型耗时 |
| :--- | :--- | :--- | :--- | :---: |
| **极速免三维叠层（透明通道优先）** | `13_3d_turntables_3D模型动态旋转视频/turn_15_玉石莲花底座360旋转_1080x1080_透明通道.webm` | 原生 `yuva420p` 真透明，白底/浅色实景均能干净叠加且无黑底发灰 | `-c:v libvpx-vp9` + `alpha_over` | `< 3s` |
| **暗底高光道具叠加** | `13_3d_turntables_3D模型动态旋转视频/turn_01_仙侠悬浮青霜剑360旋转_1080x1080.mp4`、`turn_23_赛博全息能量核心360旋转_1080x1080.mp4`、`turn_39_青铜水晶沙漏360旋转_9x16_1080x1920.mp4` | 60fps/30fps 自带霓虹/金属高光溢色，叠在暗调 B-Roll 上自带辉光氛围 | `format=gbrp` + `screen_blend` | `< 3s` |
| **浏览器零依赖实时布光导出 WebM** | `05_3d_models_3D模型/model_01_短视频黄金播放奖牌盾_PlayButtonTrophy.glb` + `17_html5_webgl_motion_templates_交互式动态视觉模板/studio_90_3d_prop_turntable_lighting_webm.html` | 无需装 Blender，在浏览器调三点布光/金属度/转速并导出透明 WebM | `browser_render_export` → `alpha_over` | `15–30s` |
| **Blender 无头精渲（写实投影与物理焦散）** | `05_3d_models_3D模型/model_30_多面体发光水晶簇_CrystalCluster.glb`、`model_65_水晶王座荣耀基座_CrystalThronePedestal.glb` + `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/blender_procedural_stage_generator.py` | 支持 Cycles/EEVEE 透明阴影捕获层（Shadow Catcher）与自定义摄像机轨迹 | `3d_scene_import` → RGBA 序列 / ProRes 4444 / VP9 | `1–4 min` |

---

## 二、Blender 无头命令行批渲染 `.glb` 转透明旋转序列标准规范

在 Apple Silicon Mac 上，使用 Blender CLI 结合 Metal 后端可将 `05_` 中任意 `.glb` 渲染为带真实透明背景（Film Transparent）的 PNG 序列，再由 FFmpeg 封装为符合全库契约的 VP9 `yuva420p` 透明 WebM：

### 2.1 三点布光与摄像机标定黄金参数
- **镜头焦段**：采用 `85mm` 中长焦（消除广角边缘透视畸变，使道具在叠加到 `19_` 展台或 `08_` 空镜时比例自然）；
- **主光 / 辅光 / 轮廓光比**：Key Light `45°` 侧前 `5600K`（强度 `1.0`）、Fill Light `-50°` 柔光（强度 `0.35`）、Rim Light 正后上方 `150°`（强度 `0.75`）专门勾勒透明边缘高光，避免道具“融进背景”；
- **360° 完美无缝循环角速度**：设帧率 `30fps`、总时长 `4.0s`（`120 frames`），第 `0` 帧旋转角 `0°`，第 `120` 帧设为 `360°`（线性插值 `LINEAR`），但**仅渲染第 `0` 至 `119` 帧**！切忌把 `0°` 与 `360°` 两帧同时渲染进去，否则循环接缝处会出现 1 帧停顿抖动。

### 2.2 Blender 渲染后转真透明 VP9 WebM 标准封装命令

```bash
/opt/homebrew/bin/ffmpeg -y -framerate 30 -i /tmp/prop_frames/frame_%04d.png \
  -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 22 -auto-alt-ref 0 \
  -row-mt 1 -deadline good /tmp/prop_turntable_alpha.webm
```

*(关键参数提醒：编码透明 VP9 时务必加 `-auto-alt-ref 0`，防止 VP9 替代参考帧在部分解码器下引发 Alpha 通道闪烁。)*

---

## 三、FFmpeg 将 `13_` 3D 旋转道具无违和合成进 `08_`/`19_` 实景空镜

直接把 `13_` 旋转道具贴在空镜中心会显得“像贴纸飘在空中”。高阶工业合成必须补足三件事：**① 缩放位置对齐构图黄金点；② 在道具底部生成同步呼吸缩放的柔和接触投影（Fake Ground Contact Shadow）；③ 匹配主画面的色调与胶片颗粒**。

### 实测命令：透明玉石莲花 (`turn_15`) 叠加 `19_` 展台 + 悬浮正弦微浮动 + 接触投影

```bash
/opt/homebrew/bin/ffmpeg -y \
  -loop 1 -t 4.0 -i "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/pro_podium_02_volcanic_basalt_ember_9x16.png" \
  -c:v libvpx-vp9 -i "13_3d_turntables_3D模型动态旋转视频/turn_15_玉石莲花底座360旋转_1080x1080_透明通道.webm" \
  -i "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_25_冰块落入水晶杯_IceCubesDropCrystalTumbler.wav" \
  -filter_complex "\
    [0:v]fps=30,scale=1080:1920,format=rgba[stage];\
    [1:v]fps=30,scale=680:680:flags=bilinear,format=rgba,split=2[prop][prop_sh];\
    [prop_sh]colorchannelmixer=rr=0:gg=0:bb=0:aa=0.45,scale=680:120,gblur=sigma=18[shadow];\
    [stage][shadow]overlay=x=200:y=1150:shortest=1[stage_sh];\
    [stage_sh][prop]overlay=x=200:y='560+14*sin(2*PI*t/4.0)':shortest=1,format=yuv420p[vout];\
    [2:a]adelay=500|500,apad=whole_dur=4.0,volume=-10dB,loudnorm=I=-14:TP=-1.5:LRA=8[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart /tmp/prop_podium_composite_demo.mp4
```

### 暗底旋转道具（`screen_blend`）快速合成模板（以 `turn_39` 竖屏沙漏为例）

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "08_broll_videos_动态自然空镜视频/broll_161_冷峻刑侦临床暗黑悬疑地下车库_9x16_6s.mp4" \
  -i "13_3d_turntables_3D模型动态旋转视频/turn_39_青铜水晶沙漏360旋转_9x16_1080x1920.mp4" \
  -filter_complex "\
    [0:v]fps=30,scale=1080:1920,trim=0:4.0,setpts=PTS-STARTPTS,format=gbrp[bg];\
    [1:v]fps=30,scale=1080:1920,trim=0:4.0,setpts=PTS-STARTPTS,format=gbrp[prop];\
    [bg][prop]blend=all_mode=screen:all_opacity=0.88,format=yuv420p[vout]" \
  -map "[vout]" -an -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/hourglass_screen_demo.mp4
```

---

## 四、3D 道具合成避坑与 QA 核查门（3D Compositing QA）

1. **禁止 `.obj` 脱离 `.mtl` 单独拷贝**：引用 `05_` 中的 `.obj`（如 `model_12_航海鎏金罗盘道具_GoldenCompass.obj`、`model_47_中式琉璃宝塔微缩_GlazedPagoda.obj`、`model_82_黄铜放大镜_BrassMagnifyingGlass.obj`）导入 Blender/Three.js 时，务必保持同名 `.mtl` 同目录，优先选用单文件自包含材质的 `.glb` 格式。
2. **禁止在亮白天空白底上使用 `screen_blend` 道具**：白底叠加 `screen` 会使道具半透明消失；亮场景必须切换为 `turn_15_*_透明通道.webm` 或通过 `studio_90` 导出透明 WebM。
3. **色温一致性校对**：将暖金色 3D 道具叠入冷青色暗夜场景时，先对道具支路加 `colorbalance=bs=0.06:bm=0.04` 微偏冷，避免“强行抠图感”。
