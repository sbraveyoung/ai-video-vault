# Vault 82 — 动态亮度分屏遮罩、移轴景深图与光学局部虚化工艺（`39_`）
# Animated Luma Split-Mattes, Tilt-Shift Depth Maps & Masked-Blur Optical Craft

> **适用域与合规红线 / Scope & Guardrails**：静态生硬的 50/50 直线分屏早已令观众审美疲劳。本手册深入解析 `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库` 的全部 **48 项高精密度黑白灰阶蒙版资产**：**32 条 4 秒动态几何/分屏亮度遮罩视频（`matte_01..32.mp4`）** 与 **16 张 256 级无色带光学深度/压暗蒙版 PNG（`depthmatte_01..16.png`）**。涵盖 `alphamerge` 双流无缝蒙版揭示、`maskedmerge` 真实光学移轴景深（Tilt-Shift）与对角分焦（Split-Diopter）模拟、以及字幕区隐形渐变暗角保护。

---

## 一、亮度遮罩（Luma Matte）与深度图（Depth Matte）的物理原理区分

`39_` 下的两类黑白灰资产在 FFmpeg 中对应截然不同的数学算子，严禁混用：

| 资产子类 (`39_`) | 灰阶语义定义 (`0..255`) | 核心 FFmpeg 算子 | 典型视觉效果 |
| :--- | :--- | :--- | :--- |
| **`matte_01..32_*.mp4`**（动态分屏/擦除遮罩） | `255`（纯白）= 露出前景层 B，`0`（纯黑）= 露出底层 A，`1..254` = 平滑抗锯齿羽化边 | **`[B][matte]alphamerge[B_alpha]; [A][B_alpha]overlay`** | 对角利刃分屏、三格斜切漫画、液态波浪、圆角画中画扩移、复古拱门虹膜揭幕 |
| **`depthmatte_01..16_*.png`**（静态 256 级光学深度/渐变图） | `255`（纯白）= 采样流 2（焦外模糊/暗化层），`0`（纯黑）= 采样流 1（实焦清晰层），256 级平滑过渡防色带 | **`[sharp][blurred][depth]maskedmerge`** | 微缩景观移轴焦点带、走廊纵深虚化、电影双焦点分焦（Split-Diopter）、下三分之一隐形字幕压暗（Scrim） |

> **关键坑位预警**：`alphamerge` 要求主视频流为 `rgba` 或 `yuva420p` 且遮罩流为灰度平面（`format=gray`）；若直接传入 `yuv420p` 的彩色 MP4，务必先对遮罩支路显式执行 **`format=gray`** 并确保宽高与主视频逐像素一致（`scale=W:H`），否则会产生边缘绿边或报错崩溃。

---

## 二、`39_` 六大高频叙事场景蒙版速查矩阵

| 创意剪辑需求 | `39_` 实盘资产路径（9:16 & 16:9 成对） | 适用题材与导演语法 |
| :--- | :--- | :--- |
| **双时空 / 前后对照动感分屏** | `39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_01_对角利刃分屏滑入_DiagonalRazorSplitSlide_9x16_4s.mp4` · `matte_21_正弦液态波浪分屏遮罩_SinusoidalLiquidDivider_9x16_4s.mp4` | 同机位昼夜对比（配合 `18_`）、商战双线并行、好物前后评测 |
| **多线索 / 四象限监控同步推进** | `39_.../matte_07_三格斜切漫画分镜遮罩_SlantedMangaThreePanel_9x16_4s.mp4` · `matte_24_四象限错落入场分屏遮罩_FourQuadrantStaggeredReveal_16x9_4s.mp4` | 悬疑案发多点复盘、多地供应链并列、快剪高燃卡点 |
| **解说画面自然让出图表侧栏** | `39_.../matte_32_解说图表L型侧栏滑入遮罩_LShapedExplainerSidePanel_16x9_4s.mp4` · `matte_10_圆角画中画居中扩移角窗遮罩_ExpandingRoundedPiPMorph_16x9_4s.mp4` | 视频号/B 站财经科技科普：空镜平滑退缩为角窗，L 型主区揭示 `22_` 桑基图/瀑布图 |
| **历史窥视 / 宽银幕开合仪式** | `39_.../matte_15_复古拱门钥匙孔虹膜揭幕遮罩_AntiqueKeyholeArchIris_9x16_4s.mp4` · `matte_20_上下弹性电影宽银幕开合遮罩_ElasticCinemaBandOpen_16x9_4s.mp4` | 民国密室揭秘、古风正片开场、院线感预告片 |
| **光学微缩移轴 / 双焦平面分焦** | `39_.../depthmatte_02_水平微缩移轴焦点带遮罩_HorizontalTiltShiftFocusBand_16x9.png` · `depthmatte_08_对角分焦双焦点平面遮罩_DiagonalSplitDiopterPlane_16x9.png` | 城市延时微缩化、高悬疑前景道具与远景建筑同清晰 |
| **无痕迹字幕/标题可读性暗渐变** | `39_.../depthmatte_09_下三分之一字幕压暗渐变遮罩_BottomThirdSubtitleScrim_9x16.png` · `depthmatte_12_上三分之一标题压暗渐变遮罩_TopThirdHeaderScrim_16x9.png` | 解决浅色雪景/白墙画面上白色字幕看不清的顽疾，零生硬黑框感 |

---

## 三、实测 FFmpeg 双管线：动态亮度分屏（`alphamerge`）与真实光学移轴虚化（`maskedmerge`）

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export FFMPEG=/opt/homebrew/bin/ffmpeg

# 管线 A：用 matte_01 对角利刃动态遮罩，将两段 9:16 昼夜/双城空镜无缝动态分屏拼接
$FFMPEG -y \
  -i "$ROOT/08_broll_videos_动态自然空镜视频/broll_01_日照金山云海流光空镜_9x16_6s.mp4" \
  -i "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4" \
  -i "$ROOT/39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_01_对角利刃分屏滑入_DiagonalRazorSplitSlide_9x16_4s.mp4" \
  -filter_complex "\
    [0:v]trim=0:4,setpts=PTS-STARTPTS,scale=1080:1920,fps=30,format=rgba[a];\
    [1:v]trim=0:4,setpts=PTS-STARTPTS,scale=1080:1920,fps=30,format=rgba[b];\
    [2:v]trim=0:4,setpts=PTS-STARTPTS,scale=1080:1920,fps=30,format=gray[m];\
    [b][m]alphamerge[b_masked];\
    [a][b_masked]overlay=0:0,format=yuv420p[vout]" \
  -map "[vout]" -t 4 -r 30 -c:v libx264 -profile:v high -crf 17 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/matte01_diagonal_split_4s.mp4

# 管线 B：用 depthmatte_02 256级灰阶深度图 + maskedmerge 打造电影级水平移轴浅景深（零色带）
$FFMPEG -y \
  -i "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_11_tang_vermilion_throne_hall_16x9_6s.mp4" \
  -loop 1 -t 6 -i "$ROOT/39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/depthmatte_02_水平微缩移轴焦点带遮罩_HorizontalTiltShiftFocusBand_16x9.png" \
  -filter_complex "\
    [0:v]trim=0:6,setpts=PTS-STARTPTS,scale=1920:1080,format=gbrp,split=2[sharp][toblur];\
    [toblur]gblur=sigma=14,eq=saturation=1.08[blurred];\
    [1:v]scale=1920:1080,format=gbrp[depth];\
    [sharp][blurred][depth]maskedmerge,format=yuv420p[vout]" \
  -map "[vout]" -t 6 -r 30 -c:v libx264 -profile:v high -crf 17 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/depthmatte02_tiltshift_6s.mp4
```

---

## 四、光学景深与分屏高级调优技巧

1. **反相遮罩一键翻面**：想把 `depthmatte_02` 改为“中间虚化、上下清晰”或反转 `matte_01` 露出方向，只需在遮罩支路加上 `negate` 滤镜即可零成本翻转。
2. **自定义深度图生成**：对任意复杂建筑空镜，可调用 `16_/wf_24_mac_mps_matte_alpha_depth_extraction_ffmpeg_maskedblur.json` 在本地 Apple Silicon ComfyUI 提取真实场景 Depth Map，再送入本手册管线 B 实现真三维纵深拉焦！
3. **配合 `17_` 交互微调**：需要动态调节分焦倾角与虚化光圈半径时，打开离线浏览器工具 `17_html5_webgl_motion_templates_交互式动态视觉模板/studio_103_split_diopter_tiltshift_depth_lab.html` 实时拖杆预览并直接导出遮罩视频。
