# Vault 51 — `25_` 60 套 GLSL ES 3.00 后处理着色器（Kuwahara/Bloom/GodRays/CRT）接入指南
# GLSL ES 3.00 Post-FX Shader Engineering Guide (`25_`): Kuwahara, Dual-Kawase Bloom, God Rays & CRT Integration

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库`**（全库 102 项资产：含 60 套标准 GLSL ES 3.00 片段着色器 `shader_*.glsl`、40+ 套生产级 FFmpeg 滤镜链脚本 `ffmpeg_*.sh` / `ffpreset_*.sh` 及总说明 `SHADER_USAGE_GUIDE.md`）。完整阐述如何将 `.glsl` 片段着色器接入 **WebGL2 离线工作室 (`17_`)、Python `moderngl` 离屏批渲染管线、mpv/libplacebo 及 FFmpeg 等效滤镜链路**。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、`25_` 核心 GLSL ES 3.00 着色器家族与数学架构表（实盘校验）

库内所有 `shader_*.glsl` 遵循统一标准 Uniform 接口契约（`#version 300 es`, `precision highp float;`），便于任意 WebGL2 / OpenGL 引擎零修改热插拔：
- `uniform sampler2D uTexture;`（输入视频帧或静帧纹理，线性或 sRGB 采样）
- `uniform vec2 uResolution;`（帧画幅分辨率，如 `vec2(1920.0, 1080.0)`）
- `uniform float uTime;`（精确时间戳秒数 `frame_idx / fps`）
- `uniform float uIntensity;`（标准化强度参数 `0.0–1.0`，建议生产安全区 `0.25–0.75`）

| 着色器家族 | 实盘验证路径 (`25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/...`) | 核心 GPU 数学算法 | 单帧开销 (`1080p` Apple Silicon) | 典型视觉语境 |
| :--- | :--- | :--- | :---: | :--- |
| **油画笔触风格化** | `shader_31_kuwahara_oil_paint_brush.glsl` | 四象限方差最小化各向异性 Kuwahara 滤波 | `~1.8ms` | 艺术转场、历史画卷、概念定格 |
| **电影级双通道辉光** | `shader_34_dual_kawase_cinematic_bloom.glsl` | 阈值提取 + Dual-Kawase 降/升采样金字塔辉光 | `~0.9ms` | 霓虹雨夜、奢华珠宝、烛光高光溢出 |
| **胶片红光晕溢色** | `shader_06_halation_film_bloom.glsl` | R 通道高光宽核高斯散射 + 软叠回源画 | `~0.8ms` | 35mm 电影胶片感、年代剧强逆光 |
| **丁达尔体积光束** | `shader_45_volumetric_crepuscular_god_rays.glsl` | 屏幕空间径向射线步进（Radial Ray-Marching Decay） | `~1.4ms` | 森林晨雾、古殿窗棂光束、神圣开场 |
| **体积雾层散射** | `shader_27_volumetric_fog.glsl` | 3D fBm 柏林噪声层叠 + 深度指数衰减 | `~1.1ms` | 悬疑迷雾、仙侠云海、暗黑地下室 |
| **复古显像管光栅** | `shader_36_crt_aperture_grille_phosphor.glsl` & `shader_03_crt_scanlines.glsl` | 三色荧光槽子像素掩膜 + 桶形畸变 + 扫描线 | `~0.6ms` | 90 年代回忆、监控回放、赛博终端 |
| **色散脉冲与故障** | `shader_44_radial_zoom_chromatic_pulse.glsl` & `shader_02_chromatic_aberration.glsl` & `shader_08_glitch_vhs_tear.glsl` | 径向 RGB 通道分离位移 + 水平撕裂偏移 | `~0.7ms` | 节拍重击卡点、悬疑惊悚瞬闪 |
| **热浪折射与红外伪彩** | `shader_10_heat_haze_shimmer.glsl` & `shader_48_infrared_aerochrome_foliage_shift.glsl` | 正弦相位 UV 扰动 / 红外红绿通道矩阵映射 | `~0.6ms` | 丝路荒漠热浪、超现实梦境视效 |

---

## 二、三种工业级接入路径（WebGL2 / Python GPU 离屏 / FFmpeg CLI）

### 2.1 路径 A：零配置 WebGL2 浏览器交互调试与录制（推荐快速验证）
无需编译环境，直接打开库内配套离线 WebGL2 工作室实时拖参数并导出高码率 WebM：
- Kuwahara 油画/半调实验室：`17_html5_webgl_motion_templates_交互式动态视觉模板/studio_94_kuwahara_halftone_stylizer_webgl2.html`
- 丁达尔体积光束实验室：`17_html5_webgl_motion_templates_交互式动态视觉模板/studio_97_volumetric_godrays_tyndall_webgl2.html`

### 2.2 路径 B：WebGL2 最小化加载器（全屏三角形 Zero-Quad 架构）
渲染后处理全屏特效时，使用**单个覆盖屏幕的巨型三角形**（3 顶点，无需 Vertex Buffer 或 Index Buffer）可避免两三角形对角线接缝上的 GPU 2x2 像素块过度着色（Quad Overdraw）：

```glsl
#version 300 es
out vec2 vUv;
void main() {
    vec2 pos[3] = vec2[](vec2(-1.0, -1.0), vec2(3.0, -1.0), vec2(-1.0, 3.0));
    gl_Position = vec4(pos[gl_VertexID], 0.0, 1.0);
    vUv = pos[gl_VertexID] * 0.5 + 0.5;
}
```

### 2.3 路径 C：FFmpeg 零 GPU 依赖命令行等价滤镜链（开箱即跑）
在批处理服务器或纯 CPU/FFmpeg 自动化管线中，可直接调用 `25_` 内置的 `.sh` 滤镜脚本实现同款电影后处理：
- 胶片 LUT + 颗粒 + 红光晕三联链：`25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/ffmpeg_03_lut_grain_halation_chain.sh`
- 复古 VHS 跟踪色度滞后：`25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/ffpreset_34_retro_vhs_tracking_chroma_lag.sh`
- 商业广告高锐微反差质感：`25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/ffpreset_33_commercial_crisp_micro_contrast.sh`
- ASS 字幕与滤镜一体烧录：`25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/ffmpeg_17_ass_subtitle_burn_in.sh`

---

## 三、多着色器串联（Ping-Pong FBO）渲染顺序黄金法则

当同时串联 3 个以上着色器（例如：*Kuwahara 风格化 + Dual-Kawase Bloom + Halation + CRT 扫描线*）时，**渲染先后顺序直接决定画质成败**：

1. **第 1 级（空间几何与笔触滤波）**：先执行 `shader_31_kuwahara_oil_paint_brush.glsl` 或 `shader_10_heat_haze_shimmer.glsl`（依赖邻域像素结构，必须在加噪点前运行）；
2. **第 2 级（线性光能光学层）**：再执行 `shader_34_dual_kawase_cinematic_bloom.glsl`、`shader_45_volumetric_crepuscular_god_rays.glsl` 与 `shader_06_halation_film_bloom.glsl`（在 `RGBA16F` 半浮点 FBO 中计算高光溢出，严禁 8-bit 提前截断）；
3. **第 3 级（镜头像差与显像管终端层）**：接着执行 `shader_02_chromatic_aberration.glsl` 或 `shader_36_crt_aperture_grille_phosphor.glsl`；
4. **第 4 级（终态暗角与胶片颗粒）**：最后一步施加 `shader_15_vignette_grain.glsl`，避免颗粒被前序 Bloom 或模糊滤镜糊成脏斑！

### 实测 FFmpeg 电影红光晕 + 轻微色散 + 颗粒等效离线批渲染命令

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "08_broll_videos_动态自然空镜视频/broll_127_深海水下通透上升气泡奇观_16x9_6s.mp4" \
  -filter_complex "\
    [0:v]fps=30,scale=1920:1080,format=gbrp,split=2[base][hl];\
    [hl]lutyuv=y='if(gt(val,185),val,0)':u=128:v=128,format=gbrp,\
      colorchannelmixer=rr=1.0:gg=0.22:bb=0.06,gblur=sigma=18[halation];\
    [base][halation]blend=all_mode=screen:all_opacity=0.42,\
      rgbashift=rh=-2:bh=2,noise=alls=5:allf=t+u,format=yuv420p[vout]" \
  -map "[vout]" -an -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/shader_halation_equiv_demo.mp4
```

---

## 四、着色器工程 QA 审核红线（Shader QA Gate）

1. **禁止 `uIntensity = 1.0` 全开出片**：CRT 扫描线与色散超过 `0.45` 会严重降低手机小屏字幕可读性；建议先阅读 `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/SHADER_USAGE_GUIDE.md` 核对各着色器安全区间。
2. **禁止在低精度 `mediump` 下计算 `uTime` 哈希噪声**：WebGL2 移动端或部分驱动下 `mediump float` 超过 `1024s` 出现周期块状伪影，全库强制 `precision highp float;`。
3. **纹理边界防拉伸伪影**：所有热浪位移与径向缩放着色器必须将 `TEXTURE_WRAP_S/T` 设为 `CLAMP_TO_EDGE`，防止画幅边缘漏出对侧撕裂像素。
