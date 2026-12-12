# Vault 74 — 自定义 GLSL ES 3.00 片元着色器与 FFmpeg 复杂滤镜图工程手册（`25_`）
# Custom GLSL ES 3.00 Fragment Shaders & FFmpeg Complex-Filter Engineering

> **适用域与合规红线 / Scope & Guardrails**：本手册深度剖析 `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库` 旗下的 **75 个纯光学/数学 GLSL ES 3.00 片元着色器（`shader_01..75.glsl`）** 与 **50 个生产级 FFmpeg 管线脚本（`ffmpeg_01..20.sh` + `ffpreset_21..50.sh`）** 及统一目录清册 `ffmpeg_recipes_catalog.json`。面向需要编写零依赖实时 GPU 后处理、高性能 CLI 视觉滤镜链以及构建自动化视频渲染引擎的工程师。

---

## 一、GLSL ES 3.00 统一接口契约与实时光学渲染体系

`25_` 中全部 75 份 `.glsl` 文件均遵循严格一致的 WebGL2 / GLSL ES 3.00（`#version 300 es`）接口规范（详见 `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/SHADER_USAGE_GUIDE.md`），可直接无缝挂载进 `17_` 任意离线 WebGL2 工作室、OBS ShaderFilter、TouchDesigner 或自定义 Python ModernGL 渲染器：

- **标准 Uniform 契约**：`uniform sampler2D u_tex;`（输入视频帧纹理）、`uniform vec2 u_resolution;`（画布像素宽高）、`uniform float u_time;`（秒级单调时钟）、`uniform float u_intensity;`（`0.0..1.0` 效果强度安全阀）。
- **核心防坑规范**：
  1. 采样 UV 边界严格使用 `clamp(uv, vec2(0.001), vec2(0.999))`，杜绝棱镜色散或鱼眼畸变在画面边缘拉出拖尾条纹；
  2. 亮部辉光（如 `shader_06_halation_film_bloom.glsl`、`shader_62_photochemical_film_halation_red_bloom.glsl`）必须在**近似线性空间（`pow(rgb, 2.2)`）**抽取阈值高亮再做高斯卷积，最后执行 Reinhard / ACES 色调映射回到 sRGB，绝不可在线性外直接加法截断发白；
  3. 禁止在片元循环中出现动态大步数未展开循环（控制卷积核采样点数 `<= 25` 或拆分为 H/V 两遍分离模糊），确保 Apple Silicon M 系列 GPU 在 `4K 60fps` 下稳定满帧。

---

## 二、五大类光学着色器与 FFmpeg 预设双引擎对照表（`25_`）

| 视觉工艺类别 | 代表 GLSL ES 3.00 着色器 (`25_`) | 等效或互补 FFmpeg Shell 管线 (`25_`) | 典型应用场景 |
| :--- | :--- | :--- | :--- |
| **电影光学红晕 / 胶片乳剂** | `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/shader_06_halation_film_bloom.glsl` · `shader_62_photochemical_film_halation_red_bloom.glsl` · `shader_60_film_gate_weave_exposure_flicker.glsl` | `25_.../ffmpeg_03_lut_grain_halation_chain.sh` · `ffpreset_21_cinema_bleach_bypass_contrast.sh` · `ffpreset_48_retro_16mm_24fps_pulldown_film_flicker.sh` | 年代剧、民国悬疑、胶片散文质感统一 |
| **镜头畸变 / 散景 / 分焦** | `25_.../shader_61_anamorphic_hexagonal_bokeh_depth_blur.glsl` · `shader_75_split_diopter_dual_plane_optical_focus.glsl` · `shader_64_dynamic_chromatic_prism_edge_dispersion.glsl` | `25_.../ffpreset_29_anamorphic_239_scope_crop_matte.sh` · `ffpreset_30_dreamy_pastel_promist_halo.sh` · `ffpreset_47_luxury_skincare_pearl_highlight_rolloff.sh` | 悬疑双焦点张力、高奢柔焦微光 |
| **玻璃折射 / 雨滴 / 焦散** | `25_.../shader_57_rain_on_glass_droplet_refraction.glsl` · `shader_68_underwater_volumetric_caustics_depth_fog.glsl` · `shader_71_glass_brick_architectural_refraction.glsl` | `25_.../ffpreset_45_noir_rainy_night_shadow_crush_specular.sh` · `ffmpeg_18_day_to_night_filter.sh` | 雨夜氛围升级、建筑光学过渡 |
| **赛博故障 / VHS / 蓝图** | `25_.../shader_08_glitch_vhs_tear.glsl` · `shader_73_analog_vhs_dropout_tracking_noise.glsl` · `shader_66_architectural_blueprint_cross_hatch_shading.glsl` | `25_.../ffpreset_23_cyber_rgb_channel_split_glitch.sh` · `ffpreset_31_hightech_thermal_pseudocolor.sh` | 科技拆解、监控回放、悬疑故障转折 |
| **专业监看 / 工程标准化** | `25_.../shader_74_precision_exposure_false_color_ire_monitor.glsl` · `shader_72_sumie_watercolor_edge_pigment_bleed.glsl` | `25_.../ffmpeg_01_ebu_r128_loudness_14lufs.sh` · `ffpreset_49_financial_news_crisp_sharpen_bottom_scrim.sh` · `ffpreset_50_broadcast_vertical_to_widescreen_ambient_blur.sh` | 曝光伪彩质检、水墨国风、多平台画幅转制 |

---

## 三、FFmpeg 复杂滤镜图（`filter_complex`）五大性能与色彩工程铁律

在生产环境编排超过 6 层的复杂滤镜图时，必须恪守以下底层规律（全部配方亦收录于 `vault_json_13_ffmpeg_compositing_cookbook_50.json`）：

1. **像素格式切换最小化**：每多一次无谓的 `yuv420p <-> gbrp <-> rgba` 转换就会损失精度并增加 CPU 负载。应将所有 `screen_blend` / `lut3d` / `geq` 操作合并在连续的 `gbrp` 段内，所有 `overlay` Alpha 叠加合并在连续的 `rgba` 段内，仅在图谱最末端执行一次 `format=yuv420p` 输出！
2. **`setpts=PTS-STARTPTS` 隔离时间基**：任何经过 `trim` 或 `-stream_loop` 的支路在接入 `blend`、`overlay` 或 `xfade` 前，必须强制重置时间戳，防止双输入帧率时间基不一致造成画面卡死或音画逐步漂移。
3. **分离色彩矩阵与范围标记**：涉及 `scale` 缩放时，建议声明 `scale=1080:1920:in_color_matrix=bt709:out_color_matrix=bt709:flags=lanczos` 并配合编码参数 `-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv`，确保 100% 色彩数学闭合。
4. **双分支 `split` 替代重复解码**：需要对同一视频源同时做原画保留 + 高斯发光（Bloom）或暗角压暗时，严禁用两个 `-i` 重复解码磁盘文件，始终用 `[0:v]split=2[orig][fx]` 零 I/O 分流。
5. **音频与视频同图同步修剪**：使用 `-shortest` 时若存在 `-stream_loop -1` 循环底图或循环声场，必须对循环支路先 `trim=0:T` 或显式指定输出 `-t T`，避免无限渲染挂死。

---

## 四、实测 CLI 示范：调用 `25_` 预设脚本 + 自定义双分支光学红晕合成图

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export FFMPEG=/opt/homebrew/bin/ffmpeg

# 1. 直接运行库内 25_ 预置脚本：暗夜高光压缩 + 宋代青瓷调色 / 金融锐化暗底
bash "$ROOT/25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/ffpreset_45_noir_rainy_night_shadow_crush_specular.sh" \
  "$ROOT/08_broll_videos_动态自然空镜视频/broll_01_日照金山云海流光空镜_9x16_6s.mp4" \
  /tmp/ff45_noir_test.mp4

# 2. 手写高阶单遍 FFmpeg 光学红晕（Halation）+ 1/4 黑柔焦（Pro-Mist）+ 微暗角复杂滤镜图
$FFMPEG -y \
  -i "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_04_1920s_gramophone_salon_9x16_6s.mp4" \
  -filter_complex "\
    [0:v]format=gbrp,split=3[base][hi][soft];\
    [hi]lutyuv=y='if(gt(val,205),val,0)':u=128:v=128,format=gbrp,\
      colorchannelmixer=rr=1.0:gg=0.22:bb=0.05,gblur=sigma=18[halation];\
    [soft]gblur=sigma=10[mist];\
    [base][halation]blend=all_mode=screen:all_opacity=0.38[b1];\
    [b1][mist]blend=all_mode=screen:all_opacity=0.14,\
      vignette=PI/5,format=yuv420p[vout]" \
  -map "[vout]" -t 6 -r 30 -c:v libx264 -profile:v high -crf 17 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/custom_optical_halation_bloom.mp4
```

---

## 五、查询与批量编排提示

若需由 AI Agent 动态挑选最优 FFmpeg 特效模板，优先读取 `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/ffmpeg_recipes_catalog.json` 与 `15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典/vault_json_13_ffmpeg_compositing_cookbook_50.json`，实现参数化自动拼装。
