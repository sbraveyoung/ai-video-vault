# Vault 52 — `16_` Apple Silicon (M3/M4/M5) 统一内存 MPS 下 Wan2.1/LTX/H3/Flux 显存调度与防 OOM 手册
# Apple Silicon Unified Memory (MPS) ComfyUI Video Optimization Playbook (`16_`): Wan2.1, LTX, MiniMax H3 & Flux Anti-OOM Guide

> **定位与合规声明 / Scope & Compliance**：本手册基于 **`16_comfyui_and_automation_workflows_本地工作流与剪辑自动化`**（24 套零 CUDA 依赖的原生 Apple Silicon MPS ComfyUI 工作流 `wf_01..24*.json` + `COMFYUI_MAC_USAGE.md`），系统解决 macOS Apple Silicon (M3/M4/M5) 在统一内存（Unified Memory）架构下运行 **Flux / Qwen-Image / Wan2.1 / LTX-Video / MiniMax H3** 时常见的 `MPS backend out of memory`、VAE 解码峰值爆内存、帧数/尺寸报错与长队列内存泄漏问题。零人物生成指令合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、Apple Silicon 统一内存安全预算与档位映射表

与独立显卡（独立 VRAM）不同，Apple Silicon 的 CPU 与 GPU 共享同一块物理统一内存，macOS 内核默认将约 `66%–75%` 划为 Metal 推荐最大工作集（`recommendedMaxWorkingSetSize`）。超出该红线虽不会立刻崩溃，但会触发高频磁盘交换（Swap Thrashing），推理速度暴跌 `5×–15×`。

| 物理统一内存 | Metal 安全预算上限 | 推荐 ComfyUI 启动参数 | 适配生图通道 (`wf_01/02/16/17`) | 适配生视频通道 (`wf_03/04/05/13/14/15`) | 单镜分辨率 × 帧数安全天花板 |
| :---: | :---: | :--- | :--- | :--- | :---: |
| **16–24 GB** | `11–16 GB` | `--lowvram --force-fp16` | Flux GGUF Q4 / Qwen-Image GGUF | LTX-Video FP8/GGUF、Wan2.1 1.3B | `768x448` × `49–65 frames` |
| **32–48 GB** | `22–34 GB` | `--normalvram --force-fp16` | Flux GGUF Q8 / FP8、Qwen-Image-Edit | Wan2.1 14B GGUF Q4 (`wf_13`)、LTX 2.3 (`wf_14`) | `960x544` × `73–89 frames` |
| **64–96 GB** | `46–68 GB` | `--highvram --force-fp16` | Flux FP16 + ControlNet Depth/Canny | Wan2.1 14B Q8、LTX 2.3 1080p、MiniMax H3 (`wf_15`) | `1280x704` × `89–121 frames` |
| **128 GB+** | `92 GB+` | `--highvram --force-bf16` | 全精度多 ControlNet 并发队列 | Wan2.1 14B FP16 / H3 长镜 + 双遍 4K 放大 (`wf_19`) | `1280x720` × `121+ frames` |

---

## 二、四大视频/生图模型的硬性数学尺寸与帧数约束（防报错红线）

视频潜空间扩散模型对空间步长（Spatial Stride）与时间压缩比（Temporal VAE Compression）有严格数学要求，输错 1 像素或 1 帧即可触发张量拼接崩溃：

| 模型家族 | 实盘 Mac MPS 工作流 (`16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/...`) | 画幅宽高步长 | 合法帧数公式 | 关键 MPS 避坑参数 |
| :--- | :--- | :---: | :---: | :--- |
| **Flux.1 / Depth / Canny** | `wf_01_mac_mps_flux_empty_scenery_9x16.json`、`wf_17_mac_mps_flux_depth_controlnet_period_drama_restyle.json`、`wf_18_mac_mps_flux_canny_luxury_product_podium_swap.json` | `16` 的倍数 | 单帧静图 (`1`) | 禁用 `torch.compile` 与 `SageAttention`；开启 `VAE Decode (Tiled)` 切片 `512` |
| **Qwen-Image / Edit** | `wf_02_mac_mps_qwen_image_poster_backdrop_16x9.json`、`wf_16_mac_mps_qwen_image_edit_relight_day_to_rainy_night.json` | `16` 的倍数 | 单帧静图 (`1`) | 绝不使用 Nunchaku CUDA 变体；采用 GGUF/FP16 原生 MPS 节点 |
| **LTX-Video / LTX 2.3** | `wf_03_mac_mps_ltxv_t2v_nature_broll.json`、`wf_04_mac_mps_ltxv_i2v_scenery_animate.json`、`wf_14_mac_mps_ltx23_flf2v_day_to_night_timelapse.json` | **`32` 的倍数** | **`8k + 1`** (`49, 65, 81, 97, 121`) | 强制 `fp16/bf16`，关闭 `fp8_fast` CUDA 内核 |
| **Wan 2.1 (1.3B / 14B GGUF)** | `wf_05_mac_mps_wan21_fl2v_seamless_loop.json`、`wf_13_mac_mps_wan21_14b_gguf_i2v_empty_scene_motion.json` | **`16` 的倍数** | **`4k + 1`** (`49, 65, 81`) | 14B 必须用 GGUF + `Tiled VAE Decode`（时间切片 `temporal_size=32`） |
| **MiniMax H3 (T2VA/I2VA)** | `wf_15_mac_mps_minimax_h3_t2va_architectural_establishing.json` | **`32` 的倍数** | **`17k + 5`** (`56, 73, 90, 107, 124`) | 严禁超额设帧导致音频-视频潜空间错位；大画幅务必开启分块解码 |

---

## 三、MPS 防 OOM 五项核心环境与调度工程规范

1. **正确配置 PyTorch MPS 水位线（绝不无脑设为 `0.0`）**：
   - 将 `PYTORCH_MPS_HIGH_WATERMARK_RATIO` 设为 `0.0` 会彻底关闭缓存上限，极易把整机 macOS 拖进系统级冻结。安全做法是保持默认或设为 `0.78`（低水位 `0.55`），并开启 CPU 回退算子 `PYTORCH_ENABLE_MPS_FALLBACK=1` 以兼容极少数缺失 Metal 实现的算子。
2. **先“中小分辨率出动态”，再“双遍分块超分至 1080p/4K”**：
   - 不要在 MPS 上直接扩散 `1920x1080 × 121` 帧视频（注意力矩阵显存呈 $O((H \cdot W \cdot T)^2)$ 平方爆炸）。工业标准是先用 `wf_03` / `wf_13` 在 `832x480` 或 `960x544` 生成流畅运动，再经 `wf_06_mac_mps_batch_4k_upscale_denoise.json` 或 `wf_19_mac_mps_dual_pass_tile_upscaler_1080p_to_4k.json` 做空间分块超分 + `wf_12_mac_mps_batch_sharpen_film_grain_finishing.json` 锐化润色。
3. **批处理队列间强制主动清仓（Empty Cache Barrier）**：
   - 使用 `wf_21_mac_mps_batch_folder_empty_set_keyframe_queue.json` 连续跑 20+ 镜头时，每 3–5 镜调用一次 ComfyUI `/free` API（`{"unload_models": false, "free_memory": true}`）回收碎片化 Metal 缓冲区。

### 实测 Apple Silicon ComfyUI 守护启动与硬件自检命令

```bash
# 1. 一键读取本机芯片、统一内存与 MPS 可用性
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B -c "
import torch, subprocess
mem_gb = int(subprocess.check_output(['sysctl','-n','hw.memsize']).decode()) / (1024**3)
print(f'Unified RAM: {mem_gb:.0f} GB | PyTorch: {torch.__version__} | MPS: {torch.backends.mps.is_available()}')
"

# 2. MPS 生产级推荐启动环境变量（监听本机 127.0.0.1:8188）
PYTORCH_ENABLE_MPS_FALLBACK=1 \
PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.78 \
PYTORCH_MPS_LOW_WATERMARK_RATIO=0.55 \
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B \
  /Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/main.py \
  --listen 127.0.0.1 --port 8188 --force-fp16 --preview-method auto
```

### 自动化内存清理与批量 API 队列回收片段（Python）

```python
import json, urllib.request

def free_comfy_mps_cache(host: str = "http://127.0.0.1:8188", unload: bool = False) -> None:
    payload = json.dumps({"unload_models": unload, "free_memory": True}).encode("utf-8")
    req = urllib.request.Request(f"{host}/free", data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        print("ComfyUI /free status:", resp.status)
```

---

## 四、MPS 产物后处理与入库 QA 门（ComfyUI Output QA）

1. **禁止直接把 ComfyUI 原始导出当作最终成片交付**：ComfyUI 默认 `VHS_VideoCombine` 易输出 `yuvj420p` 或缺失 `bt709` 色彩标签。出片后必须走 FFmpeg 二次标准化至 `H.264 High / yuv420p / bt709 / tv / +faststart`。
2. **禁止在 MPS 工作流中保留 `xFormers` / `SageAttention` / `FlashAttention2`**：凡移植社区 JSON，先参照 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/COMFYUI_MAC_USAGE.md` 摘除所有 CUDA 独占加速节点，改用 PyTorch 原生 SDPA（Metal 加速）。
3. **无人物安全复核**：所有通过 `wf_01..24` 生成的通用库空镜/道具/纹理必须经过人工或视觉模型二次确认零畸形人体/文字水印后方可入库。
