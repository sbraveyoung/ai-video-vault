# Vault 60 — `32_` 60fps 运镜曲线数学模型与手持呼吸/冲击抖动防眩晕参数标定
# 60fps Camera Curve Mathematics (`32_`): Handheld Breath, Trauma Impact Shake & Anti-Motion-Sickness Calibration

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设`**（全库 48 项资产：含 60fps 逐帧数学运镜轨迹 `camcurve_01..24*.json`、光学镜头炫光扫掠 `camfx_*.mp4` 与透明取景器框 `camfx_alpha_*.webm`）。深入解析 **多频 Perlin/正弦叠加手持呼吸模型、指数衰减冲击震荡模型、无黑边安全过扫描（Overscan）公式与防视觉眩晕红线**。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、`32_` 六大运镜数学原型与实盘标定参数表

每一份 `camcurve_*.json` 均预计算逐帧 `(dx_norm, dy_norm, zoom, roll_deg, motion_blur_weight)` 并在侧车中精确给出防止露黑边的最小过扫描倍率 `overscan_factor`：

| 运镜原型 | 实盘验证路径 (`32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/...`) | 强度等级 | `overscan_factor` | 缩放区间 `min..max_zoom` | 最大横滚 `max_roll_deg` | 最大位移 `(dx, dy)` | 峰值时刻 `peak_shake_sec` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **纪实手持微呼吸** (`loopable`) | `camcurve_01_docu_handheld_breathe.json` | `subtle` | `1.06` | `1.068–1.092` | `0.939°` | `(1.95%, 2.07%)` | `2.200s` |
| **震荡重击创伤抖动** (`one-shot`) | `camcurve_05_seismic_impact_trauma_shake.json` | `extreme` | `1.16` | `1.140–1.240` | `4.120°` | `(4.21%, 5.93%)` | `0.233s` |
| **微距对焦悬浮漂移** (`loopable`) | `camcurve_09_macro_focus_drift_float.json` | `subtle` | `1.06` | `1.050–1.090` | `0.992°` | `(2.51%, 1.92%)` | `2.833s` |
| **荷兰倾斜张力运镜** (`one-shot`) | `camcurve_13_dutch_angle_tension_tilt.json` | `high` | `1.28` | `1.060–1.180` | `8.500°` | `(1.40%, 0.80%)` | `1.983s` |
| **甲板波涛摇晃** (`loopable`) | `camcurve_17_ship_deck_ocean_sway.json` | `high` | `1.18` | `1.095–1.145` | `5.859°` | `(3.87%, 4.76%)` | `4.783s` |
| **摇臂下降揭幕** (`one-shot`) | `camcurve_21_reveal_crane_descend.json` | `moderate` | `1.06` | `1.180–1.250` | `0.900°` | `(2.50%, 8.00%)` | `1.983s` |

---

## 二、两大核心数学模型与防露黑边几何证明

### 2.1 手持呼吸多频叠加模型（Handheld Breath Model）
真实摄影师肩扛或手持稳定器的抖动绝不是白噪声（白噪声会让画面抽搐发晕），而是**生理呼吸低频（`0.22–0.35 Hz`）+ 肌群微颤中频（`1.1–2.4 Hz`）+ 步伐脉冲微扰**的无理数频率叠加：

$$\Delta x(t) = A_x \Big[ 0.65\sin(2\pi \cdot 0.28t + \phi_1) + 0.25\sin(2\pi \cdot 1.13t + \phi_2) + 0.10\sin(2\pi \cdot 2.71t + \phi_3) \Big]$$

因为各谐波频率互为无理/非整倍关系，在 `4–10s` 内不会出现僵硬的机械钟摆感。

### 2.2 阻尼冲击震荡模型（Damped Trauma Shake）
爆炸、摔门、反转惊雷瞬间的镜头抖动必须服从**欠阻尼弹簧震荡衰减方程**，在 `t = 0.05–0.25s` 达峰后于 `1.2–2.0s` 内衰减归零：

$$S(t) = A_0 \, e^{-\zeta \omega_n (t - t_0)} \cos\!\big(\omega_d (t - t_0)\big), \quad \zeta \in [0.18, 0.30], \; \omega_d \in [18, 28]\;\text{rad/s}$$

### 2.3 零黑边过扫描最小倍率公式（Anti-Black-Border Overscan Proof）
当对分辨率 $W \times H$ 的画面同时施加角度为 $\theta$（弧度）的旋转与归一化位移 $(|dx|, |dy|)$ 时，画幅四角不露黑边所需的最小前置缩放倍率 $Z_{\min}$ 严格为：

$$Z_{\min} = \max\!\left(\cos\theta + \frac{H}{W}\sin|\theta|,\;\; \cos\theta + \frac{W}{H}\sin|\theta|\right) + 2\max(|dx|, |dy|)$$

例如竖屏 `9:16`（$H/W = 1.778$）施加 `8.5°` 荷兰倾斜（`camcurve_13`）时，$\cos(8.5^\circ) + 1.778\sin(8.5^\circ) = 0.989 + 0.263 = 1.252$，加上位移安全余量正好对应侧车标定的 `overscan_factor = 1.28`！

---

## 三、防手机端视觉眩晕（Anti-Motion-Sickness）硬性标定阈值

在 `9:16` 竖屏手机近距观看场景下，横滚（Roll）与高幅低频晃动极易引发前庭视觉冲突（晕车感）。除极短 `<= 0.8s` 冲击转场外，正片镜头必须遵守以下防眩晕红线：

| 镜头功能 | `max_roll_deg` 红线 | `max_dx / dy` 红线 | 连续持续时长上限 | 配套光学动态模糊 (`motion_blur_weight`) |
| :--- | :---: | :---: | :---: | :--- |
| **口播 / 字幕阅读镜头** | `<= 0.8°` | `<= 1.5%` | 不限 | 禁用强模糊（保证字迹锐利） |
| **常态实景空镜呼吸感** | `<= 1.2°` | `<= 2.5%` | `<= 12s` | `<= 0.18`（轻柔顺滑） |
| **悬疑紧迫 / 荷兰倾斜** | `<= 8.5°`（单调缓倾，禁往复摇晃） | `<= 2.0%` | `<= 4.5s` | `0.06–0.20` |
| **重击卡点冲击 (`camcurve_05`)** | `<= 4.5°` | `<= 6.0%` | **`<= 0.9s` 峰值段** | `0.60–0.95`（强瞬态动感模糊掩蔽帧间跳跃） |

---

## 四、实测 Python/FFmpeg 运镜曲线驱动 + 光学炫光叠加管线

以下命令读取 `camcurve_01` 风格的手持呼吸与过扫描参数（`overscan = 1.08`），将其应用于 `38_` 静态空镜并叠加 `32_` 变形镜头青蓝炫光（`camfx_01`）与 16mm 取景器透明框（`camfx_alpha_01` 适配或竖屏直出）：

```bash
/opt/homebrew/bin/ffmpeg -y \
  -loop 1 -t 4.0 -i "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_01_1930s_shanghai_rainy_tram_street_9x16.png" \
  -i "32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_01_变形镜头青蓝光斑横扫_AnamorphicCyanStreak_9x16.mp4" \
  -filter_complex "\
    [0:v]fps=60,scale=1188:2112,\
      rotate='0.014*sin(2*PI*0.28*t)+0.005*sin(2*PI*1.13*t)':ow=1188:oh=2112:fillcolor=black,\
      crop=1080:1920:'54+18*sin(2*PI*0.26*t)+7*sin(2*PI*1.31*t)':'96+22*cos(2*PI*0.31*t)+8*sin(2*PI*1.07*t)',\
      tmix=frames=2:weights='0.75 0.25',format=gbrp[cam_move];\
    [1:v]fps=60,scale=1080:1920,trim=0:4.0,setpts=PTS-STARTPTS,format=gbrp[flare];\
    [cam_move][flare]blend=all_mode=screen:all_opacity=0.65:eof_action=pass,\
      fps=30,format=yuv420p[vout]" \
  -map "[vout]" -an -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/handheld_optics_demo.mp4
```

*(光学快门模拟技巧：在 `60fps` 内部高帧率空间做 `tmix=frames=2:weights='0.75 0.25'` 再降采样输出 `30fps`，可模拟真实电影摄影机 `180°` 快门角产生的自然运动模糊，彻底消除纯平移裁剪导致的阶梯锯齿感。)*

### 跨平台生态联动
- **After Effects 自动导入 `32_` 逐帧 JSON 曲线**：直接执行 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/ae_13_import_camcurve_keyframes_to_camera_null.jsx` 或 `ae_09_camera_shake_expression_presetter.jsx`。
- **横屏 16mm 取景器叠层**：使用 `-c:v libvpx-vp9 -i "32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_alpha_01_16mm电影取景器十字准星_Cinema16mmViewfinder_16x9.webm"`（实测安全视窗 `[124, 100, 1672, 884]`）。

---

## 五、运镜与防抖动 QA 检查门（Camera QA Gate）

1. **四角像素零黑边抽查**：取 `t = peak_shake_sec` 峰值帧，检测画幅四个顶角像素亮度，确保因 `overscan_factor` 充足而无旋转斜三角黑边。
2. **禁止在已大幅抖动的原始视频上二次叠加 `high/extreme` 抖动**：双重非同步震荡会彻底破坏观感；`camcurve_05`/`13`/`17` 主要服务于静态空镜、平稳三脚架视频或 3D 渲染镜头。
3. **重击冲击必配同步音画**：使用 `camcurve_05`（`peak_shake_sec = 0.233s`）时，必须对齐 `02_audio_音频素材/sfx_高频音效/sfx_01_重低音卡点冲击_CinematicBoom.wav`（`sync_peak_sec = 0.265s`），让视听冲击同时爆发。
