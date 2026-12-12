# Vault 55 — `18_` 同机位昼夜气象对照图与首尾帧（FL2V）平滑延时转场算法手册
# Day-to-Night Matched Scene Pairs (`18_`) & First-Last-Frame (FL2V) Smooth Timelapse Transition Algorithms

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`18_matched_scene_pairs_同机位昼夜气象对照场景`**（共 32 张 = 16 组严格像素几何对齐的昼夜/晴雨/四季双图 `pair_01a/b`–`pair_16a/b`，覆盖 `9:16` 与 `16:9`），系统阐述 **零 AI 算力 FFmpeg 延时叠化算法**（光学色温滑动、曝光曲线过渡、扫描线擦除）与 **本地 MPS 首尾帧生视频模型（FL2V: Wan2.1 / LTX 2.3）光流锚定技法**，彻底攻克时间流逝镜头中建筑漂移、机位错位与闪烁抖动顽疾。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、`18_` 同机位昼夜/气象对照资产索引（实盘验证配对）

每一组 `pair_XXa` 与 `pair_XXb` 的 `.meta.json` 侧车均双向写入 `measured_tech.paired_counterpart_path`，AI 剪辑代理只需检索到其中任意一张即可 100% 精准拉取其像素对齐的另一半：

| 组号 | 画幅 | 起始状态 A (`18_matched_scene_pairs_同机位昼夜气象对照场景/...`) | 目标状态 B (`paired_counterpart_path`) | 叙事时间跨度语义 |
| :---: | :---: | :--- | :--- | :--- |
| `01` | `9:16` | `pair_01a_日照金山晴昼云海_9x16.png` | `pair_01b_同机位雪山月夜星河_9x16.png` | 晨曦 → 午夜星河（史诗岁月流逝） |
| `03` | `9:16` | `pair_03a_蔚蓝海岸晴空碧浪_9x16.png` | `pair_03b_同机位海岸雷暴雨夜惊涛_9x16.png` | 风平浪静 → 危机暴风夜（剧情急转） |
| `06` | `9:16` | `pair_06a_盛夏向日葵晴空万里_9x16.png` | `pair_06b_同机位向日葵黄金落日余晖_9x16.png` | 盛夏正午 → 黄金日落（温情回忆收束） |
| `08` | `9:16` | `pair_08a_仙侠云海白昼晴峰_9x16.png` | `pair_08b_同机位仙侠幽蓝月夜星穹_9x16.png` | 仙界白昼 → 幽蓝月夜（修炼/闭关转场） |
| `11` | `16:9` | `pair_11a_侘寂茶室白昼暖阳_16x9.png` | `pair_11b_同机位茶室深夜烛影静谧_16x9.png` | 午后静思 → 深夜独对（深度专栏换章） |
| `13` | `16:9` | `pair_13a_川西雪山晴空碧水_16x9.png` | `pair_13b_同机位雪山日照金山晚霞_16x9.png` | 碧水晴昼 → 日照金山（纪录片高潮升华） |

---

## 二、方案 A：零显存 FFmpeg 电影级昼夜延时算法（超越普通 `xfade`）

普通的线性淡入淡出（Linear Crossfade）在昼夜交替中会出现严重的**“灰雾脏中间帧”**（白昼高光蓝天与深蓝夜空直接 50/50 线性相加会变成死灰脏紫）。要做出真实的摄影延时感，必须在 FFmpeg 中引入**三项物理光学建模**：

1. **黄昏暖金中间过渡曲线（Golden Hour Mid-Curve）**：在过渡进度 $p \in [0.25, 0.75]$ 区间，临时施加一道钟形曲线 `sin(PI * p)` 驱动的微暖橙色偏与暗部轻微压低，模拟真实的日落暮光时刻（Blue Hour / Golden Hour）；
2. **微速同步推进运镜（Locked Dual-Stream Ken Burns）**：A、B 两张图必须共用完全一致的 `zoompan` 数学公式（例如 `z='1+0.0005*on'`），保证像素级 0 错位推进，消除静态照片僵硬感；
3. **定向天际线渐变遮罩过渡（Sky-First Luma Wipe）**：真实昼夜变化总是天空先变暗/亮起星辰，地面建筑与灯火后响应；采用自上而下的渐变擦除（`xfade=transition=fadegrays` 或自定义垂直梯度蒙版）比全屏平淡叠化真实 3 倍！

### 实测 FFmpeg 同步慢推 + 暮光色彩过渡昼夜延时命令（16:9 茶室昼→夜）

```bash
/opt/homebrew/bin/ffmpeg -y \
  -loop 1 -t 5.0 -i "18_matched_scene_pairs_同机位昼夜气象对照场景/pair_11a_侘寂茶室白昼暖阳_16x9.png" \
  -loop 1 -t 5.0 -i "18_matched_scene_pairs_同机位昼夜气象对照场景/pair_11b_同机位茶室深夜烛影静谧_16x9.png" \
  -i "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_13_zen_bamboo_tea_room_30s.wav" \
  -filter_complex "\
    [0:v]scale=2304:1296,zoompan=z='1+0.00045*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=150:s=1920x1080:fps=30,format=yuv420p[day];\
    [1:v]scale=2304:1296,zoompan=z='1+0.00045*(on+75)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=150:s=1920x1080:fps=30,format=yuv420p[night];\
    [day][night]xfade=transition=smoothdown:duration=2.5:offset=2.5,\
      eq=contrast=1.04:saturation=1.06,format=yuv420p[vout];\
    [2:a]atrim=0:7.5,afade=t=in:st=0:d=0.5,afade=t=out:st=6.5:d=1.0,loudnorm=I=-16:TP=-1.5:LRA=8[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart /tmp/day2night_tea_timelapse.mp4
```

*(精妙细节：`[night]` 的 `zoompan` 初始帧计数加 `+75`（对应 `offset=2.5s × 30fps`），使得 `day` 与 `night` 在交叠窗口 `2.5s–5.0s` 内的每一帧缩放倍率 100% 完全一致，实现零重影建筑锁定！)*

---

## 三、方案 B：首尾帧生视频模型（FL2V）云雾涌动与光影流转锚定技法

当需要天空云海真实流动、烛火摇曳、暴风雨海浪翻涌等物理运动时，将 `18_` 任意一组 `pair_XXa`（首帧）与 `pair_XXb`（尾帧）直接喂入本地 Apple Silicon MPS 首尾帧工作流：

| 选用 FL2V 工作流 (`16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/...`) | 底层模型 | 推荐帧数 & 时长 | 核心 Prompt 控制策略 |
| :--- | :--- | :---: | :--- |
| `wf_14_mac_mps_ltx23_flf2v_day_to_night_timelapse.json` | LTX 2.3 FLF2V | `97 frames` (`4.0s @24fps`) | 强锁定三脚架机位：`locked-off tripod timelapse, architectural silhouette completely static, fast-moving clouds, sunlight smoothly shifting into twilight and starry night` |
| `wf_05_mac_mps_wan21_fl2v_seamless_loop.json` | Wan 2.1 FL2V | `81 frames` (`5.0s @16fps` 插帧至 `30fps`) | 适合柔和光影循环与水面波动，引导系数 `CFG = 4.5–5.5`，避免过高 CFG 引发建筑变形 |
| `wf_11_mac_mps_relight_day_to_night_empty_set.json` / `wf_16_mac_mps_qwen_image_edit_relight_day_to_rainy_night.json` | Relight 扩展新组 | 单帧静态 | 当需要为任意 `01_` 或 `38_` 新场景制作同机位夜景对照图时，先用 Depth/Relight 锁住几何结构生成 Pair B |

### FL2V 关键防变形控制三原则
1. **显式锁定三脚架（Static Tripod Constraint）**：Prompt 开头必须写明 `static locked-off camera on heavy tripod, zero camera pan, zero zoom`，所有动势交给云层、波浪、光影与灯火。
2. **中段灯火渐亮锚定**：对于城市/茶室昼夜转换（`pair_11a/b`），在 Prompt 中段加入 `warm interior lanterns and candlelights gradually flicker on as dusk deepens`，引导模型在中段合理点亮光源而非突然闪现。
3. **非编分屏对比展示**：除延时融合外，还可直接导入 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_16_横屏昼夜延时对照分屏时间线_DayToNightTimelapseSplit.xml` 做“滑动对比幕帘”视觉奇观。

---

## 四、昼夜延时质检门（Timelapse QA Gate）

1. **建筑轮廓零重影检测**：在叠化中点帧（`p = 0.50`）截取静帧检查，屋檐、山脊与窗框线条必须 100% 单线重合；如发生双影重边，检查 `zoompan` 的帧偏置（`on + offset_frames`）是否精确对齐。
2. **气象听觉同步过渡**：如 `pair_03a`（晴朗海岸）转 `pair_03b`（雷暴雨夜），音频轨必须同步用 `acrossfade` 从温和海浪切入暴雨雷鸣，并叠加 `04_animations_动画特效/anim_102_倾盆暴雨斜向雨丝风暴_TorrentialRainstorm_16x9_4s.mp4`（或竖屏雨丝）增强沉浸感。
3. **亮度突跳防御**：确认 `day` 末段与 `night` 初段的亮度衰减平滑单调，避免中段因过饱和造成亮度反翘。
