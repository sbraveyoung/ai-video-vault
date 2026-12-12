# macOS Apple Silicon（MPS）ComfyUI 本地工作流与自动化剪辑工具使用指南

本目录包含 **6 套专为 Apple Silicon（M1/M2/M3/M4/M5 · MPS 统一内存）适配的 ComfyUI `.json` 工作流**，以及 **6 个开箱即用的 Python + FFmpeg / Blender 自动化剪辑 CLI 工具**。所有模板均**严格剔除 CUDA 专属陷阱**，聚焦**无人物、无人声、高复用通用空镜与后期合成**。

---

## 一、Apple Silicon（MPS）核心避坑原则

1. **零 CUDA 独占节点**：所有 `.json` 均已摘除 `SageAttention`、`torch.compile`、`Nunchaku`（INT4 CUDA 内核）与高风险 CUDA-only 远程代码节点（如 LTXV 的 Florence-2 `LTXVPromptEnhancerLoader`）。
2. **避免 `fp8_e4m3fn` 默认加载**：MPS 缺乏原生 FP8 算子，易报错或静默反量化占满统一内存。本库工作流统一优先使用 **`default`（bf16/fp16）** 或 **GGUF Q8_0（`ComfyUI-GGUF`）**，文本编码器默认选用 `t5xxl_fp16.safetensors` / `umt5_xxl_fp16.safetensors`。
3. **POSIX 正斜杠路径**：全部子目录模型路径均采用 `/`（如 `Qwen/Qwen_Image-Q8_0.gguf`、`LTXV/ltx-video-2b-v0.9.5.safetensors`），兼容 macOS 与 Linux。
4. **统一内存安全线**：Apple Silicon 无独立显存，建议按统一内存规划并发：
   - **16GB–24GB**：推荐 `wf_01`（Flux GGUF/dev 单图）、`wf_03`/`wf_04`（LTXV 2B 0.9.5）、`wf_06`（4K 超分）。
   - **36GB–64GB+**：全套 6 个工作流均可流畅运行（`wf_05` Wan2.1 14B bf16 建议独占内存，不要并行多任务）。

---

## 二、6 套 ComfyUI 工作流一览

| 文件名 | 适用场景 | 推荐模型（置于 `~/ComfyUI-Shared/models/`） | 输出规格 |
|---|---|---|---|
| `wf_01_mac_mps_flux_empty_scenery_9x16.json` | 9:16 竖屏高清自然风光/建筑无人空镜文生图 | `unet/flux1-dev.safetensors` + `clip/t5xxl_fp16.safetensors` + `clip/clip_l.safetensors` + `vae/ae.safetensors` | 精确 `1080×1920` PNG |
| `wf_02_mac_mps_qwen_image_poster_backdrop_16x9.json` | 16:9 横屏高级展台/商业海报通用背景（GGUF 路线） | `diffusion_models/Qwen/Qwen_Image-Q8_0.gguf` + `text_encoders/Qwen/qwen_2.5_vl_7b_fp16.safetensors` + `vae/Qwen/qwen_image_vae.safetensors` | 精确 `1920×1080` PNG |
| `wf_03_mac_mps_ltxv_t2v_nature_broll.json` | LTX-Video 0.9.5 文生自然动态空镜视频 | `checkpoints/LTXV/ltx-video-2b-v0.9.5.safetensors` + `clip/t5xxl_fp16.safetensors` | `768×512` 24fps 97帧 MP4 (`yuv420p`) |
| `wf_04_mac_mps_ltxv_i2v_scenery_animate.json` | 将本库 `01_images/nature_scenery/nat_01..92.png` 静态底图一键活化为动态空镜 | 同 `wf_03` + 将目标 `nat_XX.png` 放入 `~/ComfyUI-Shared/input/` | 竖屏 `512×896` / 横屏 `896×512` 24fps MP4 |
| `wf_05_mac_mps_wan21_fl2v_seamless_loop.json` | Wan2.1 首尾帧无缝循环动态空镜（首尾接同一张图即 100% 无缝循环） | `diffusion_models/Wan2.1/wan2.1_flf2v_720p_14B_bf16.safetensors` + `text_encoders/umt5_xxl_fp16.safetensors` + `clip_vision/open_clip_xlm_roberta_large_vit_huge_14.pth` + `vae/wan2.1_vae.safetensors` | `832×480` 16fps 81帧无缝循环 MP4 |
| `wf_06_mac_mps_batch_4k_upscale_denoise.json` | 1080p 静态图 / 视频帧无损超分至 4K 并微锐化 | `upscale_models/4x-UltraSharp.pth`（100% ComfyUI 内置节点） | `3840×2160`（16:9）或 `2160×3840`（9:16） |

### 本地服务检查与启动（macOS）

```bash
# 1. 检查 ComfyUI Desktop 或本地 API 是否在线
curl -s http://127.0.0.1:8188/system_stats | python3 -m json.tool

# 2. 若需命令行后台启动
cd /Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI
nohup .venv/bin/python main.py --listen 127.0.0.1 --port 8188 \
  > /tmp/comfyui.log 2>&1 &
```

---

## 三、6 个本地自动化剪辑 CLI 工具（`tools/`）

均基于本机 Python 3 + `/opt/homebrew/bin/ffmpeg`（及 Blender `bpy`），支持 `--help` 查看全部参数：

1. **`tools/auto_jianying_draft_builder.py`**：输入任意组 B-Roll、转场、BGM 与 SFX 路径，一键生成符合剪映 / CapCut 规范的草稿目录（`draft_content.json` + `draft_meta_info.json`），拖入剪映草稿箱即可二次精剪。
2. **`tools/batch_lut_preview_and_grade.py`**：对任意单图或视频批量套用本库 60 款 `.cube` 3D LUT，支持生成「多款 LUT 对比网格图（Contact Sheet）」或单条视频高质量调色导出（严格 `yuv420p`）。
3. **`tools/auto_broll_kenburns_composer.py`**：将任意用户静态图转化为 30/60fps `1080×1920` 或 `1920×1080` 动态空镜 MP4（含 9 种电影运镜、可选 `.cube` LUT、可选纯黑滤色 VFX 特效叠加、可选 48kHz 立体声环境音）。
4. **`tools/smart_bgm_sfx_autoducker.py`**：智能音频混音工具——底层铺设 BGM，在指定时间点自动压低 BGM 闪避（Ducking / Sidechain）并精准叠入卡点 SFX，经 `alimiter` 防削波输出 48kHz 立体声 WAV/MP3/AAC。
5. **`tools/batch_aspect_converter_9x16_16x9.py`**：16:9 ↔ 9:16 一键无损画幅转换器，支持「毛玻璃高斯模糊动态背景填充 + 居中主体微投影」或「智能居中裁切」，并支持叠加透明 PNG 安全区参考框。
6. **`tools/blender_procedural_stage_generator.py`**：Blender `bpy` 程序化 3D 展台脚本——一键生成可定制的圆柱/阶梯/棱镜产品展台、专业三点布光与 360° 环绕摄像机轨道，支持命令行无头渲染输出 `.blend` / `.glb` / 旋转样片。
