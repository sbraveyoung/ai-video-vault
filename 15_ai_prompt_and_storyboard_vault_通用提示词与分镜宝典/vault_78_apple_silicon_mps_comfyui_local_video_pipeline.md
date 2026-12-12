# Vault 78 — Apple Silicon (MPS) 本地 ComfyUI 视频与空镜生成流水线指南（`16_`）
# Apple Silicon MPS Local ComfyUI Video Pipeline (MiniMax H3, Wan2.1, LTX-2.3, Flux & Qwen-Image)

> **适用域与合规红线 / Scope & Guardrails**：本手册专为 **macOS Apple Silicon（M1/M2/M3/M4/M5 统一内存 + PyTorch MPS 后端）** 定制，全面统筹 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化` 中的 **36 套零 CUDA 独占依赖工作流 JSON（`wf_01..36`）** 与 `COMFYUI_MAC_USAGE.md`。覆盖统一内存安全预算、MiniMax H3 / Wan2.1 GGUF / LTX-2.3 / Flux / Qwen-Image 2.1 的参数硬约束、并发安全 API 批量驱动及出片四查验收。严格零代码绘制人物、零云端额度浪费。

---

## 一、Apple Silicon 统一内存（Unified Memory）与零 CUDA 铁律

与传统 NVIDIA 独显不同，Apple Silicon 上 CPU 与 GPU 共享统一物理内存，因此把 Windows/Linux CUDA 工作流直接导入 Mac 会瞬间报错或 OOM 崩溃：
1. **绝对禁用 CUDA 独占节点**：严禁在 `wf_*.json` 中混入 `SageAttention`、`FlashAttention2`、`bitsandbytes`、`xformers`、`Nunchaku` 或 `torch.compile(backend="inductor")`；本库 `16_/wf_01..36` 全部已清理为原生 MPS PyTorch SDP 注意力算子。
2. **统一内存安全水位线（Memory Budget）**：
   - `24–32 GB` 机型：优先 GGUF `Q4_K_M / Q5_K_M` 量化权重 + 分块 VAE 解码（`VAE Decode (Tiled)` `tile_size=512`），生视频单段分辨率控在 `768x448` 或 `448x768` 后接 `wf_19` / `wf_35` 两遍无损放大至 1080p/4K；
   - `48–64 GB` 机型：可直接跑 `Wan2.1 14B Q6_K/Q8_0`、`MiniMax H3` 标准 720p 单镜与 `Flux Dev FP16` 原生 1080p；
   - `96–128 GB+` 机型：支持 `MiniMax H3 FL2VA` 满帧率高分辨率 + 批量队列长跑，无需频繁卸载显存。
3. **环境变量必设**：启动本地 ComfyUI 服务时务必开启 `PYTORCH_ENABLE_MPS_FALLBACK=1` 与 `--force-fp16`（对部分不支持 bf16 算子的节点做安全回落），服务端口常规侦听 `127.0.0.1:8188` 或 `8189`。

---

## 二、五大生成通道 × `16_` 36 套 Mac MPS 工作流精准路由表

| 生成任务与模型引擎 | 硬性几何/帧数物理约束 | 本库 `16_` 实盘工作流 JSON | 典型生产用途 |
| :--- | :--- | :--- | :--- |
| **Flux 空镜 / 展台 / 材质** | 宽高为 `16` 或 `32` 倍数；CFG `1.0` + FluxGuidance `3.5` | `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_01_mac_mps_flux_empty_scenery_9x16.json` · `wf_18_mac_mps_flux_canny_luxury_product_podium_swap.json` · `wf_29_mac_mps_flux_luxury_podium_lighting_variants.json` · `wf_31_mac_mps_flux_seamless_pbr_material_pack.json` | 9:16 竖屏空镜、高奢展台换景、无缝 PBR 纹理 |
| **Qwen-Image 2.1 国风与改光** | 中文提示词理解力最强；适合建筑院落与日转雨夜重打光 | `16_.../wf_02_mac_mps_qwen_image_poster_backdrop_16x9.json` · `wf_16_mac_mps_qwen_image_edit_relight_day_to_rainy_night.json` · `wf_28_mac_mps_qwen_image21_period_courtyard_gen.json` | 民国/古风院落建置、同机位晴昼改暴雨夜景 |
| **MiniMax H3 声画一体视频 (T2VA / FL2VA)** | **帧数严格落在 `17k + 5`（如 `73, 90, 107, 124` 帧）**；**宽高严格为 `32` 倍数** | `16_.../wf_15_mac_mps_minimax_h3_t2va_architectural_establishing.json` · `wf_25_mac_mps_minimax_h3_fl2va_day_to_night_pair.json` | 建筑大远景建置、`18_` 昼夜对照首尾帧延时 |
| **Wan2.1 GGUF 图生视频与无缝循环** | 帧数符合 `4k + 1`（如 `81` 帧 ≈ 5s @ 16fps）；适合平稳推轨 | `16_.../wf_05_mac_mps_wan21_fl2v_seamless_loop.json` · `wf_13_mac_mps_wan21_14b_gguf_i2v_empty_scene_motion.json` · `wf_26_mac_mps_wan21_gguf_arch_camera_push_i2v.json` | 空镜平滑前推、6s 无缝循环动态背景 |
| **LTX-Video / LTX-2.3 极速试片与微距绕拍** | 帧数符合 `8k + 1`（如 `97` 帧）；MPS 推理极快，适合批量分镜草稿与微距绕拍 | `16_.../wf_03_mac_mps_ltxv_t2v_nature_broll.json` · `wf_14_mac_mps_ltx23_flf2v_day_to_night_timelapse.json` · `wf_27_mac_mps_ltx23_macro_prop_clue_slow_orbit_i2v.json` | 自然空镜批量出片、`27_` 线索道具微距绕拍 |
| **空间一致性、扩展、深度与 4K 精修** | Depth/Canny 双 ControlNet 锁定建筑透视；Tiled VAE 防 OOM | `16_.../wf_17_mac_mps_flux_depth_controlnet_period_drama_restyle.json` · `wf_22_mac_mps_outpaint_9x16_to_16x9_widescreen_extension.json` · `wf_24_mac_mps_matte_alpha_depth_extraction_ffmpeg_maskedblur.json` · `wf_35_mac_mps_4k_arch_upscale_micro_detail_tiled_vae.json` | 竖转横无损扩图、年代转绘、深度图提取、4K 放大 |

---

## 三、MiniMax H3 帧数/画幅数学对齐器与 ComfyUI API 安全检测脚本

批量提交前务必使用纯标准库脚本检查本机 ComfyUI 健康状态与 H3 `17k+5` / `32px` 参数合法性，零外部依赖：

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python

# 1. 验证本机 16_ 全部 36 套 Mac MPS 工作流 JSON 合法性且 0 CUDA 禁用节点
$PY -B -c "
import json, glob
banned = ('SageAttention', 'Nunchaku', 'FlashAttention', 'bitsandbytes', 'xformers')
wfs = sorted(glob.glob('$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_*.json'))
bad = []
for p in wfs:
    txt = open(p, encoding='utf-8').read()
    json.loads(txt)
    for b in banned:
        if b.lower() in txt.lower(): bad.append((p, b))
print(f'Verified {len(wfs)} MPS workflows, CUDA violations={len(bad)}')
"

# 2. MiniMax H3 帧数 snap17 (17k+5) 与画幅 32px 对齐自算器
$PY -B -c "
def snap17(n): return max(22, round((n - 5) / 17) * 17 + 5)
def snap32(x): return max(256, round(x / 32) * 32)
for sec in (3, 4, 5, 6):
    f = snap17(sec * 24)
    print(f'{sec}s @ 24fps -> H3 valid frames={f} ({f/24:.2f}s)')
print('9:16 720p aligned:', snap32(576), 'x', snap32(1024))
print('16:9 720p aligned:', snap32(1024), 'x', snap32(576))
"

# 3. 查阅本库 Mac ComfyUI 环境部署与排查手册
head -n 40 "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/COMFYUI_MAC_USAGE.md"
```

---

## 四、本地生成素材进入 `01_`–`50_` 剪辑管线前的四查验收标准

任何从 ComfyUI 产出的视频或静帧，在喂入 `26_` 自动剪辑引擎前必须过四关：
1. **颜色标准化**：ComfyUI 默认导出的 MP4 常无色域标签或错标 `yuvj420p`；经 FFmpeg 无损重整为 `yuv420p + bt709 + color_range=tv + faststart` 后再入时间线。
2. **首尾帧闪烁检查**：抽检第 1 帧、中点帧、末帧，拦截前 2 帧解码绿屏或末帧曝光突变。
3. **纯净合规检查**：开启全局强负面词（参考 `15_/vault_json_09_160_multimodal_shot_and_negative_prompts.json` 与 `vault_json_11_120_camera_and_lighting_prompts.json`），核实画面零误生人物剪影、零畸形乱码英文字符、零商标。
4. **帧率统一**：Wan2.1（16fps）与 MiniMax H3（24fps）素材与主剪辑轨（30/60fps）混剪前，通过 `25_/ffmpeg_02_60fps_smooth_interpolation.sh` 或 `minterpolate` 统一帧率，杜绝画面抽帧卡顿。
