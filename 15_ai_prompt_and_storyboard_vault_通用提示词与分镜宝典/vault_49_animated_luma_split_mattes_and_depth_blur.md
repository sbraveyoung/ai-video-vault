# Vault 49 — `39_` 动态分屏遮罩 (`alphamerge`) 与 `maskedmerge` 移轴景深虚化进阶指南
# Advanced Animated Luma Split Mattes (`alphamerge`) & Tilt-Shift Depth Blur (`maskedmerge`) Using `39_`

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库`**（全库 48 项零色偏纯灰度 `max_rgb_channel_diff = 0` 蒙版，含 60fps 动态几何分屏遮罩 `matte_01..` 与 256 级抗色带抖动静帧深度蒙版 `depthmatte_01..`）。深入解析 **`alphamerge` 双镜头动态分屏** 与 **`maskedmerge` 电影移轴虚化/暗角压暗** 两大高阶 FFmpeg 合成技法。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、`39_` 双子库几何参数与白占比索引（实盘测量数据）

`39_` 中所有灰度蒙版均遵循标准亮度语义：**纯白 (`255`) = 100% 透出上层前景 / 保持清晰；纯黑 (`0`) = 100% 透出底层背景 / 完全虚化**，且 `depthmatte_*` 全部启用 8-bit 误差扩散抖动（`dithered_anti_band: true`, `unique_luma_levels: 256`），彻底消除 8-bit 编码渐变色带断层。

| 子库与资产相对路径 (`39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/...`) | 类型 / 帧率 | `active_matte_bbox_px` | 实测 `white_ratio_mid` | 核心应用场景 |
| :--- | :---: | :---: | :---: | :--- |
| `matte_01_对角利刃分屏滑入_DiagonalRazorSplitSlide_9x16_4s.mp4` | 60fps MP4 | `[0, 0, 1080, 1236]` | `51.88%` | 双时空对峙、动作斜切双屏 |
| `matte_05_三栏竖条手风琴级联遮罩_ThreeStripVerticalAccordion_9x16_4s.mp4` | 60fps MP4 | `[59, 115, 962, 1690]` | `74.78%` | 三景联展、商品多视角逐条展开 |
| `matte_09_圆角画中画居中扩移角窗遮罩_ExpandingRoundedPiPMorph_9x16_4s.mp4` | 60fps MP4 | `[567, 182, 454, 576]` | `12.57%` | 细节放大镜、居中弹入角窗 PiP |
| `matte_13_六边形蜂巢晶格渐现遮罩_HexagonalHoneycombGrid_9x16_4s.mp4` | 60fps MP4 | `[77, 76, 926, 1768]` | `58.01%` | 科技蜂巢解锁、空间矩阵转场 |
| `matte_17_旋转菱形光圈展开遮罩_RotatingDiamondAperture_9x16_4s.mp4` | 60fps MP4 | `[25, 445, 1030, 1030]` | `27.74%` | 珠宝/道具特写聚焦揭幕 |
| `matte_21_正弦液态波浪分屏遮罩_SinusoidalLiquidDivider_9x16_4s.mp4` | 60fps MP4 | `[0, 0, 1080, 1101]` | `52.77%` | 治愈风光、前后对比液态波浪滑屏 |
| `depthmatte_01_水平微缩移轴焦点带遮罩_HorizontalTiltShiftFocusBand_9x16.png` | 8-bit Gray PNG | `[0, 479, 1080, 962]` | `50.00%` | 城市/自然微缩移轴景深（Tilt-Shift） |
| `depthmatte_05_电影级椭圆柔光暗角遮罩_EllipticalSpotlightVignette_9x16.png` | 8-bit Gray PNG | `[180, 320, 720, 1280]` | `34.79%` | 中心聚光高亮 + 四周暗角虚化 |
| `depthmatte_09_下三分之一字幕压暗渐变遮罩_BottomThirdSubtitleScrim_9x16.png` | 8-bit Gray PNG | `[0, 1381, 1080, 539]` | `28.00%` | 底部字幕防反光渐变压暗条（Scrim） |
| `depthmatte_13_径向变焦中心清晰度遮罩_RadialZoomCenterClarity_9x16.png` | 8-bit Gray PNG | `[182, 602, 716, 715]` | `19.31%` | 中心清晰 + 边缘强冲击模糊 |

---

## 二、技法一：`alphamerge` 动态分屏与无锯齿灰度蒙版合成

当使用 `matte_*.mp4` 将两段全画幅视频（Clip A 底轨、Clip B 顶轨）合并为动感分屏时，**严禁将有限范围（TV Range `16–235`）的灰度遮罩直接喂给 `alphamerge`**——否则黑色像素 `16` 会变成 `6%` 半透明鬼影，白色像素 `235` 会变成 `92%` 透底！

### 关键防透底公式（Full-Range Matte Stretch）
在送入 `alphamerge` 之前，必须对灰度蒙版显式做全范围拉伸：`format=gray,lut=y='clip((val-16)*255/219,0,255)'`（若源文件已为 `0..255` PNG 则直接 `format=gray`）。

### 实测 `alphamerge` 对角利刃分屏 FFmpeg 管线

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4" \
  -i "08_broll_videos_动态自然空镜视频/broll_161_冷峻刑侦临床暗黑悬疑地下车库_9x16_6s.mp4" \
  -i "39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/matte_01_对角利刃分屏滑入_DiagonalRazorSplitSlide_9x16_4s.mp4" \
  -filter_complex "\
    [0:v]fps=30,scale=1080:1920,trim=0:4.0,setpts=PTS-STARTPTS,format=rgba[clipA];\
    [1:v]fps=30,scale=1080:1920,trim=0:4.0,setpts=PTS-STARTPTS,format=rgba[clipB];\
    [2:v]fps=30,scale=1080:1920,trim=0:4.0,setpts=PTS-STARTPTS,\
      format=gray,lut=y='clip((val-16)*255/219,0,255)'[mask];\
    [clipB][mask]alphamerge[clipB_masked];\
    [clipA][clipB_masked]overlay=0:0:shortest=1,format=yuv420p[vout]" \
  -map "[vout]" -an -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/luma_split_demo.mp4
```

---

## 三、技法二：`maskedmerge` 电影移轴景深虚化与智能字幕压暗底幕

FFmpeg 的 `maskedmerge` 滤镜接受三路同分辨率、同色彩格式输入：`[base][overlay][mask]`，逐像素执行线性插值：

$$O(x,y) = B(x,y)\cdot\big(1 - \tfrac{M(x,y)}{255}\big) + F(x,y)\cdot\tfrac{M(x,y)}{255}$$

这让我们无需三维渲染即可在纯 FFmpeg 中实时合成两类电影级效果：

1. **光学移轴虚化（Tilt-Shift Depth Blur）**：
   - 将原视频一分为二：`[sharp]`（清晰原画）与 `[blurred]`（经 `gblur=sigma=14` 或 `boxblur=16:2` 虚化）；
   - 将 `depthmatte_01_水平微缩移轴焦点带遮罩_HorizontalTiltShiftFocusBand_9x16.png` 作为 `[mask]`，调用 `[blurred][sharp][mask]maskedmerge`：白色焦点带（`y ∈ [479, 1441]`）保持 100% 锐利，上下黑色边缘平滑过渡至奶油散景。
2. **下三分之一字幕自动压暗底幕（Smart Subtitle Scrim）**：
   - 将原视频复制一份做压暗去饱和：`eq=brightness=-0.22:contrast=0.92`；
   - 以 `depthmatte_09_下三分之一字幕压暗渐变遮罩_BottomThirdSubtitleScrim_9x16.png` 驱动 `maskedmerge`，仅在底部 `y ∈ [1381, 1920]` 生成丝滑半透暗底，保证白字字幕在雪景/晴空空镜上依然清晰锐利。

### 实测 `maskedmerge` 移轴景深 + 底部字幕压暗组合命令

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "08_broll_videos_动态自然空镜视频/broll_58_清晨粉色朝霞云海微风_9x16_6s.mp4" \
  -loop 1 -t 6.0 -i "39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/depthmatte_01_水平微缩移轴焦点带遮罩_HorizontalTiltShiftFocusBand_9x16.png" \
  -loop 1 -t 6.0 -i "39_ai_animated_split_mattes_and_wipe_masks_动态分屏遮罩与几何蒙版库/depthmatte_09_下三分之一字幕压暗渐变遮罩_BottomThirdSubtitleScrim_9x16.png" \
  -filter_complex "\
    [0:v]fps=30,scale=1080:1920,format=yuv420p,split=2[sharp][to_blur];\
    [to_blur]gblur=sigma=14:steps=2[blurred];\
    [1:v]fps=30,scale=1080:1920,format=yuv420p[dmask];\
    [blurred][sharp][dmask]maskedmerge,split=2[dof_orig][to_dark];\
    [to_dark]eq=brightness=-0.20:saturation=0.88[dark];\
    [2:v]fps=30,scale=1080:1920,format=yuv420p[smask];\
    [dof_orig][dark][smask]maskedmerge[vout]" \
  -map "[vout]" -an -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/tiltshift_scrim_demo.mp4
```

> **联动工作流**：若需从任意实景空镜自动提取深度图驱动 `maskedmerge`，可使用 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_24_mac_mps_matte_alpha_depth_extraction_ffmpeg_maskedblur.json`；浏览器交互编排遮罩运动节奏可使用 `17_html5_webgl_motion_templates_交互式动态视觉模板/studio_91_luma_matte_wipe_choreographer.html`。

---

## 四、蒙版合成 QA 检查清单（Matte QA Gate）

1. **三路输入格式强一致**：`maskedmerge` 要求三路输入尺寸、帧率与 `pix_fmt` 完全一致（建议全线统一 `yuv420p` 或全线 `gbrp`），否则 FFmpeg 会静默转换色域或报格式不匹配。
2. **反转蒙版技巧**：若想反转 `depthmatte_05` 让中心模糊、四周清晰，仅需在蒙版流后追加 `negate` 滤镜即可，无需生成新文件。
3. **禁止用低码率转压蒙版 MP4**：二次有损压缩会在 `0` 与 `255` 边界引入蚊式噪点，破坏锐利分屏边缘；始终直接引用 `39_` 原盘资产。
