# GLSL ES 3.00 Fragment Shaders & FFmpeg Filter Recipes — Usage Guide

本目录 (`25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/`) 收录 **30 枚标准 GLSL ES 3.00 片段着色器**（`shader_01`..`shader_30.glsl`）与 **20 套 macOS Apple Silicon 开箱即用 FFmpeg 滤镜脚本**（`ffmpeg_01`..`ffmpeg_20.sh`），全部遵循统一接口、零外部依赖、无人物/卡通元素规范，可直接接入 WebGL2 网页、Shadertoy、OBS Shaderfilter、TouchDesigner、Hydra 或本地剪辑流水线。

---

## 1. 统一 Uniform 接口规范（GLSL ES 3.00）

所有 30 个 `.glsl` 文件统一使用以下标准声明：

```glsl
#version 300 es
precision highp float;

uniform float u_time;        // 播放时间（秒）
uniform vec2  u_resolution;  // 画布分辨率（像素 width, height）
uniform sampler2D u_tex0;    // 输入图像 / 视频帧纹理
uniform float u_intensity;   // 效果强度（推荐 0.0 ~ 1.0，部分支持至 2.0）

out vec4 fragColor;
```

### 1.1 WebGL2 最小全屏顶点着色器（配合任意 `shader_XX.glsl`）

```glsl
#version 300 es
precision highp float;
const vec2 POS[3] = vec2[3](
    vec2(-1.0, -1.0),
    vec2( 3.0, -1.0),
    vec2(-1.0,  3.0)
);
void main() {
    gl_Position = vec4(POS[gl_VertexID], 0.0, 1.0);
}
```

### 1.2 Shadertoy 一键兼容映射

在 Shadertoy 中使用时，移除首行 `#version 300 es` 与 `uniform` 声明，在顶部添加：

```glsl
#define u_time iTime
#define u_resolution iResolution.xy
#define u_tex0 iChannel0
#define u_intensity 0.75
// 将 void main() 改为 void mainImage(out vec4 fragColor, in vec2 fragCoord)
// 并将 gl_FragCoord.xy 替换为 fragCoord
```

### 1.3 OBS Studio / TouchDesigner / FFmpeg 接入提示

- **OBS (`obs-shaderfilter`)**：将 `u_time` 映射到 `elapsed_time`，`u_resolution` 映射到 `uv_size`，`u_tex0` 映射到 `image`，并把 `u_intensity` 暴露为滑块属性。
- **TouchDesigner (`GLSL TOP`)**：在 `Vectors` 页添加 `u_time` (`absTime.seconds`)、`u_resolution` (`me.width, me.height`)、`u_intensity`，采样输入改为 `sTD2DInputs[0]`。
- **macOS 本地批处理**：结合本目录 `ffmpeg_01`..`ffmpeg_20.sh`（默认绑定 `/opt/homebrew/bin/ffmpeg`），可与 `17_html5_webgl_motion_templates_交互式动态视觉模板/` 导出的透明 WebM / PNG 资产无缝串联。

---

## 2. 30 枚着色器完整清单

| 编号 | 文件名 | 中文效果名 | 典型强度 `u_intensity` | 推荐应用场景 |
|---|---|---|---|---|
| 01 | `shader_01_anamorphic_flare.glsl` | 电影变形宽银幕蓝金水平拉丝眩光 | `0.6 - 1.2` | 夜景车灯、高光片头、科幻镜头 |
| 02 | `shader_02_chromatic_aberration.glsl` | 镜头径向RGB色散色差 | `0.4 - 1.0` | 冲击转场、复古广角镜头 |
| 03 | `shader_03_crt_scanlines.glsl` | 复古CRT显像管曲率扫描线 | `0.6 - 1.0` | 复古监视器、怀旧游戏包装 |
| 04 | `shader_04_watercolor_bleed.glsl` | 水彩纸纹颜料晕染滤镜 | `0.5 - 1.0` | 文艺风景转绘、插画片头 |
| 05 | `shader_05_ink_wash_edge.glsl` | 水墨丹青勾边宣纸晕染 | `0.7 - 1.0` | 国风空镜、古建筑水墨化 |
| 06 | `shader_06_halation_film_bloom.glsl` | 35mm胶片红橙高光光晕扩散 | `0.5 - 1.2` | 柯达胶片模拟、霓虹夜景 |
| 07 | `shader_07_radial_speed_blur.glsl` | 径向高速动感放射模糊 | `0.5 - 1.5` | 节奏卡点、高速推进转场 |
| 08 | `shader_08_glitch_vhs_tear.glsl` | 故障VHS磁带水平撕裂与色偏 | `0.4 - 1.2` | 赛博朋克故障、悬疑信号中断 |
| 09 | `shader_09_liquid_glass_distortion.glsl` | 液态水波玻璃折射畸变 | `0.5 - 1.2` | 梦境过渡、时尚玻璃质感 |
| 10 | `shader_10_heat_haze_shimmer.glsl` | 热浪空气折射上升波动 | `0.5 - 1.0` | 沙漠公路、夏日柏油路空气扭曲 |
| 11 | `shader_11_starry_bokeh.glsl` | 星芒光斑散景虚化叠加 | `0.5 - 1.2` | 节日氛围、梦幻夜景前景 |
| 12 | `shader_12_aurora_curtain.glsl` | 极光流体光幕滤镜 | `0.5 - 1.0` | 星空空镜、科技发布会背景 |
| 13 | `shader_13_underwater_caustics.glsl` | 深海焦散水波光网折射 | `0.6 - 1.2` | 水下空镜、泳池折射光影 |
| 14 | `shader_14_rain_droplets_lens.glsl` | 镜头雨滴滑落折射滤镜 | `0.6 - 1.2` | 雨夜情绪、车窗主观视角 |
| 15 | `shader_15_vignette_grain.glsl` | 电影光学暗角与35mm胶片颗粒 | `0.4 - 1.0` | 通用电影质感收尾叠加 |
| 16 | `shader_16_prism_split.glsl` | 水晶三棱镜光谱分色折射 | `0.4 - 1.0` | 创意MV、奢华产品展示 |
| 17 | `shader_17_hex_pixelate.glsl` | 六边形蜂窝几何像素化 | `0.3 - 1.0` | 科技感马赛克、全息解码 |
| 18 | `shader_18_spiral_vortex.glsl` | 螺旋旋涡时空扭曲滤镜 | `0.4 - 1.2` | 时空穿越转场、抽象动效 |
| 19 | `shader_19_fire_burn_dissolve.glsl` | 烈焰燃烧余烬溶解遮罩 | `0.0 -> 1.0` | 胶片烧灼转场、卡片燃尽 |
| 20 | `shader_20_frost_freeze_matte.glsl` | 冰晶寒霜边缘冻结遮罩 | `0.4 - 1.2` | 冬季转场、寒潮降温氛围 |
| 21 | `shader_21_cinematic_duotone.glsl` | 电影级青金双色调色映射 | `0.5 - 1.0` | 封面统一色调、纪录片风格化 |
| 22 | `shader_22_neon_edge_glow.glsl` | 赛博霓虹轮廓高光描边 | `0.6 - 1.4` | 建筑线框高亮、科技短片 |
| 23 | `shader_23_cinema_letterbox.glsl` | 电影宽银幕2.39比1上下黑边遮幅 | `0.8 - 1.0` | 电影感宽幅遮幅动画 |
| 24 | `shader_24_kaleidoscope.glsl` | 万花筒几何镜像对称折射 | `0.5 - 1.0` | 抽象音乐视觉、对称万花筒 |
| 25 | `shader_25_plasma_energy.glsl` | 谐波等离子能量波流场 | `0.4 - 1.0` | 电子音乐背景、能量过场 |
| 26 | `shader_26_light_leak_sweep.glsl` | 胶片暖金洋红漏光扫屏 | `0.6 - 1.2` | 柔和情感转场、回忆片段 |
| 27 | `shader_27_volumetric_fog.glsl` | 体积晨雾丁达尔光柱叠层 | `0.5 - 1.0` | 森林晨雾、建筑体积光增强 |
| 28 | `shader_28_golden_dust.glsl` | 鎏金微尘粒子飘浮叠层 | `0.6 - 1.2` | 黑金高端展台、阳光浮尘 |
| 29 | `shader_29_comic_halftone.glsl` | 漫画网点印刷半调滤镜 | `0.6 - 1.0` | 复古波普印刷、视觉科普 |
| 30 | `shader_30_motion_echo_trails.glsl` | 动态多重残影拖尾光效 | `0.5 - 1.2` | 动感节奏、荧光残影转场 |

---

## 3. FFmpeg 滤镜脚本快速用法

所有 `ffmpeg_01`..`ffmpeg_20.sh` 均已设置 `chmod +x` 并固定调用 `/opt/homebrew/bin/ffmpeg`（同时支持 `FFMPEG_BIN` 环境变量覆盖）。无参数执行任意脚本即可打印中文/英文参数说明：

```bash
./ffmpeg_01_ebu_r128_loudness_14lufs.sh input.mp4 output_14lufs.mp4
```

完整 20 条脚本清单与参数结构见同目录 `ffmpeg_recipes_catalog.json`。
