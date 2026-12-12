# Vault 93 — `18_` 同机位昼夜四季对照图 FL2V / I2V 延时转场提示词工程手册
# Category 18 Matched Day-to-Night FL2V/I2V Timelapse Transition Prompting

> **适用域与合规红线 / Scope & Guardrails**：把白昼晴空无缝推演成暴雨惊雷、星河极光或赛博警戒红夜，是影视预告片、地理纪录片与情绪转折短剧最具“高级工业感”的视觉奇观。普通文生视频（T2V）很难守住建筑透视与山体轮廓不漂移，而本库 `18_matched_scene_pairs_同机位昼夜气象对照场景`（**16 组 32 张像素级同机位对齐 PNG：`pair_01a/b`–`pair_08a/b` 竖屏 9:16 + `pair_09a/b`–`pair_16a/b` 横屏 16:9**）将首帧（Start Frame）与尾帧（End Frame）的几何锚点锁死在像素级一致，可直接驱动 MiniMax H3 FL2VA、Wan 2.1 FL2V 或 LTX-Video 首尾帧条件模型实现零变形延时蜕变（严格零人物合规：`contains_people: false`、`contains_vocals: false`）。

---

## 一、`18_` 16 组像素级同机位对照锚点全表（含 `paired_counterpart_path`）

| 组号与画幅 | 首帧 Start Anchor (`a`) | 尾帧 End Anchor (`b`) | 最佳叙事转折语义与时间流逝速率 |
| :--- | :--- | :--- | :--- |
| **Pair 01 (`9:16`)** | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_01a_日照金山晴昼云海_9x16.png` | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_01b_同机位雪山月夜星河_9x16.png` | 日落星升 8 小时压缩至 `5.0 s`，史诗地理开篇 |
| **Pair 03 (`9:16`)** | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_03a_蔚蓝海岸晴空碧浪_9x16.png` | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_03b_同机位海岸雷暴雨夜惊涛_9x16.png` | 风平浪静骤变危机降临，配 `33_` 情绪爬升 |
| **Pair 05 (`9:16`)** | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_05a_盛夏翡翠竹海晴雾_9x16.png` | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_05b_同机位竹海凛冬覆雪寒岚_9x16.png` | 盛夏入冬四季流转，古风时光跨越蒙太奇 |
| **Pair 07 (`9:16`)** | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_07a_摩天楼幕墙黄昏实景_9x16.png` | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_07b_同机位赛博霓虹雨夜都会_9x16.png` | 写字楼黄昏入夜霓虹点亮，都市商战/悬疑转场 |
| **Pair 09 (`16:9`)** | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_09a_江南水巷白昼石桥_16x9.png` | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_09b_同机位江南夜雨暖灯倒影_16x9.png` | 江南水乡昼晴入夜雨、水面暖灯倒影渐亮 |
| **Pair 11 (`16:9`)** | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_11a_侘寂茶室白昼暖阳_16x9.png` | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_11b_同机位茶室深夜烛影静谧_16x9.png` | 侘寂室内日光移影至深夜独烛，治愈/哲思散文 |
| **Pair 14 (`16:9`)** | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_14a_纯白未来实验室白昼_16x9.png` | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_14b_同机位赛博警戒霓虹暗夜_16x9.png` | 洁净白室切红蓝赛博警戒，科技危机引爆点 |
| **Pair 15 (`16:9`)** | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_15a_挪威峡湾晴日倒影_16x9.png` | `18_matched_scene_pairs_同机位昼夜气象对照场景/pair_15b_同机位峡湾极光星空夜色_16x9.png` | 晴日倒影渐暗、碧绿极光自山脊垂落 |

> 注：本库 `08_` 已内置由 `Pair 14` 与 `Pair 15` 实测生成的现成动态延时样片：`08_broll_videos_动态自然空镜视频/broll_142_同机位延时纯白未来实验室转赛博警戒_16x9_6s.mp4` 与 `08_broll_videos_动态自然空镜视频/broll_143_同机位延时挪威峡湾晴日转极光星夜_16x9_6s.mp4`，可直接用作 FL2V 质量对标基准或直接进轨渲染。

---

## 二、FL2V 首尾帧延时提示词“四锁结构”规范

给 MiniMax H3 FL2VA、Wan 2.1 FL2V 或 LTX-Video 写首尾帧过渡提示词时，**最忌讳描写“镜头大范围摇移”**，因为机位一动就会破坏首尾帧像素锁定，引发严重果冻扭曲。必须使用以下四锁结构：

1. **锁死三脚架机位（Tripod Camera Lock）**：首句显式写明 `Locked-off static tripod camera, zero camera pan, zero dolly, architectural geometry and horizon line 100% stationary`。
2. **描述连续物理演变（Continuous Physical Interpolation）**：用现在时按时间推进描写“光源与介质的变化”，例如 `Smooth holy-grail timelapse transition: warm daylight fades across the stone arch, clouds accelerate overhead, rain begins rippling the canal surface as warm paper lanterns ignite one by one inside the windows`。
3. **强制帧数与画幅约束（H3 / MPS Alignment）**：Apple Silicon 本地跑 MiniMax H3 时，帧数严格落在 `17k + 5` 序列（如 `17×4+5 = 73` 帧、`17×5+5 = 90` 帧、`17×7+5 = 124` 帧，避免随意填 `100` 或 `120` 触发帧对齐报错），且宽高必为 `32` 的整数倍（如 `768×1344` / `1344×768`，导出后用 Lanczos 规范至 `1080×1920` / `1920×1080`）。
4. **负面提示词防幻觉**：强制附加 `no people, no silhouettes, no walking figures, no text, no watermark, no camera shake, no warping buildings, no flickering geometry`。

---

## 三、本机 Mac MPS ComfyUI 工作流与零算力 FFmpeg 延时替身

在没有开启 GPU 生视频时，也可用 FFmpeg 配合亮度/曲线渐变在 2 秒内产出极具质感的同机位叠化延时；需物理级云海流光演化时，则直接加载 `16_` 现成 Mac MPS 工作流 JSON：

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export FFMPEG=/opt/homebrew/bin/ffmpeg

# 1. 本地 Mac MPS ComfyUI 首尾帧工作流路径（直接导入 ComfyUI，零 CUDA 依赖）
#    - MiniMax H3 FL2VA 昼夜配对工作流:
#      16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_25_mac_mps_minimax_h3_fl2va_day_to_night_pair.json
#    - Wan 2.1 FL2V 首尾帧无缝循环工作流:
#      16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_05_mac_mps_wan21_fl2v_seamless_loop.json
#    - 多重 ControlNet 深度+边缘四季替换工作流:
#      16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_30_mac_mps_multicontrolnet_depth_canny_season_swap.json

# 2. 零 GPU 秒级同机位昼夜平滑溶叠 + 极缓推进（16:9 江南水巷白昼 -> 夜雨暖灯）
$FFMPEG -y \
  -loop 1 -t 4.0 -i "$ROOT/18_matched_scene_pairs_同机位昼夜气象对照场景/pair_09a_江南水巷白昼石桥_16x9.png" \
  -loop 1 -t 4.0 -i "$ROOT/18_matched_scene_pairs_同机位昼夜气象对照场景/pair_09b_同机位江南夜雨暖灯倒影_16x9.png" \
  -filter_complex "\
    [0:v]scale=1920:1080,fps=30,format=yuv420p[day];\
    [1:v]scale=1920:1080,fps=30,format=yuv420p[night];\
    [day][night]xfade=transition=dissolve:duration=2.4:offset=1.6,format=yuv420p[vout]" \
  -map "[vout]" -t 5.6 -c:v libx264 -profile:v high -crf 17 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/matched_pair09_day_to_night_16x9.mp4
```
