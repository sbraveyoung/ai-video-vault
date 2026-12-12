# Vault 37 — `32_` 运镜曲线 JSON、手持抖动数学模型与 FFmpeg `zoompan`/`rotate` 自动化手册
# Camera Motion Curves (`32_`), Handheld Physics & FFmpeg `zoompan`/`rotate` Automation Playbook

> **核心能力**：彻底告别死板的匀速推拉！本库 **`32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/`（48项）** 涵盖 **24 套 60fps 数学运镜与物理抖动 JSON（`camcurve_01..24`）**、**16 套黑底光学镜头特效 MP4（`camfx_01..16`）** 与 **8 套 VP9 透明取景器遮罩 WebM（`camfx_alpha_01..08`）**，可直接喂给 FFmpeg 滤镜链或 Python 批量渲染脚本。

---

## 一、手持微晃与物理冲击的数学动力学模型

每份 `camcurve_*.json` 均记录 `240 帧（4.0s @ 60fps）` 逐帧参数（`dx_norm`, `dy_norm`, `zoom`, `roll_deg`, `motion_blur_weight`）以及开箱即用的 `ffmpeg_ready_filter_chain`（16:9）与 `ffmpeg_ready_filter_chain_9x16`（9:16）：

1. **多谐波呼吸手持（Harmonic Breathe, `camcurve_01` / `19`）**：采用无理频率比正弦叠加 `0.014*sin(2*PI*t*0.50) + 0.006*sin(2*PI*t*1.25 + 1.1)` 与滚转 `0.65°*sin(2*PI*t*0.25)`，避免周期性机械重复感，赋予静帧与空镜纪录片真实呼吸感。
2. **指数衰减撞击瞬震（Damped Trauma Impulse, `camcurve_05` / `11`）**：在 `t = t_impact` 瞬间注入高频 `exp(-k*t)*sin(2*PI*f*t)` 衰减冲击波，精准锁死 `33_` 重低音撞击或 `31_` 转场爆点。
3. **滑动变焦透视压迫（Vertigo Push-Zoom, `camcurve_02` / `06` / `14`）**：利用非线性 S 型曲线（`smoothstep` 或双脉冲包络）驱动 `zoompan` 焦距跃迁，在悬疑对峙与反转前制造强烈心理压迫。
4. **防黑边过扫公式（Overscan Guardrail）**：当镜头产生最大旋转角 `θ_max` 与平移偏移 `δ_max` 时，必须先按 JSON 内预计算的 `overscan_factor`（通常 `1.06–1.18`）做 `scale=trunc(iw*overscan/2)*2:trunc(ih*overscan/2)*2`，旋转后再居中 `crop` 回 `1080p`，**100% 杜绝画面四角露出旋转黑三角形！**

---

## 二、`32_` 24 套数学运镜曲线分类速查表

| 运动家族 | JSON 资产文件 (`32_ai_camera_movement_and_shake_presets...`) | 运动特征与推荐应用场景 |
|---|---|---|
| **纪录呼吸与微距** | `camcurve_01_docu_handheld_breathe.json` · `camcurve_09_macro_focus_drift_float.json` · `camcurve_19_micro_breathing_interview_lock.json` | 静帧实景活化、`27_` 道具微距特写、口播机位轻微呼吸 |
| **电影推拉与升降** | `camcurve_07_cinematic_slow_push_in.json` · `camcurve_08_cinematic_slow_pull_out.json` · `camcurve_20_dramatic_reveal_tilt_up.json` · `camcurve_21_reveal_crane_descend.json` | 建筑定场、大法庭/宴会厅宏大揭幕、片尾缓退留白 |
| **悬疑压迫与心跳** | `camcurve_02_suspense_dolly_zoom_vertigo.json` · `camcurve_06_heartbeat_double_pulse_zoom.json` · `camcurve_13_dutch_angle_tension_tilt.json` · `camcurve_22_horror_twitch_glitch_jolt.json` | 深夜医院走廊、审讯室心理压迫、反派线索突然揭露 |
| **高速卡点与冲击** | `camcurve_03_whip_pan_right_snap.json` · `camcurve_04_whip_pan_left_snap.json` · `camcurve_05_seismic_impact_trauma_shake.json` · `camcurve_11_wuxia_sword_clash_shockwave.json` · `camcurve_14_crash_zoom_punch_in.json` · `camcurve_15_elastic_pop_bounce_in.json` | 抖音 128–145 BPM 强卡点、武侠/金库重击、电商价格弹性弹出 |
| **载具与航拍物理** | `camcurve_12_drone_orbital_glide.json` · `camcurve_16_vehicle_cabin_road_rumble.json` · `camcurve_17_ship_deck_ocean_sway.json` · `camcurve_18_train_rail_cadence_bob.json` | 高铁客舱（`set_09`）、私人飞机（`set_10`）、雪夜站台、峡湾航拍 |
| **监控与斜向平滑** | `camcurve_10_cctv_micro_jitter_lock.json` · `camcurve_23_smooth_kenburns_diag_tl_br.json` · `camcurve_24_smooth_kenburns_diag_br_tl.json` | 叠加 `camfx_alpha_02` 监控框模拟固定机位微震、图文科普慢摇 |

---

## 三、光学镜头特效（`camfx_01..16`）与透明取景器（`camfx_alpha_01..08`）联动

- **黑底光学叠层（`screen_blend` in `gbrp`）**：
  - 宽银幕变焦光斑：`camfx_01`（青蓝竖）/ `camfx_02`（琥珀横）
  - 快门漏光与闪光爆发：`camfx_03/04`（卷帘漏光）、`camfx_15/16`（闪光灯辉光）
  - 甩镜与径向速度线：`camfx_05/06`（径向隧道）、`camfx_11/12`（定向甩镜光流）——与 `camcurve_03/04` 甩镜曲线同步叠加效果翻倍！
  - 棱镜色散与浅景深散景：`camfx_07/08`、`camfx_09/10`、`camfx_13/14`
- **透明取景器遮罩（`-c:v libvpx-vp9` `alpha_over`）**：
  - `camfx_alpha_01`（16mm 电影十字准星 `16:9`）、`camfx_alpha_02`（CCTV 呼吸红点 `9:16`）、`camfx_alpha_03`（双筒望远镜 `16:9`）、`camfx_alpha_04`（实验室显微镜 `9:16`）、`camfx_alpha_05`（纪录片 REC 边框 `16:9`）、`camfx_alpha_06`（黄金比例构图网 `9:16`）、`camfx_alpha_07`（微距对焦峰值框 `9:16`）、`camfx_alpha_08`（复古 VHS 取景框 `16:9`）。

---

## 四、Python 自动化读取 `camcurve_*.json` 并驱动 FFmpeg 渲染

无需手工复制冗长数学表达式，直接用 12 行 Python 读取 JSON 并注入 FFmpeg 滤镜链（同步叠放透明取景器）：

```python
import json, subprocess
from pathlib import Path

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
curve = json.loads((
    ROOT / "32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设"
    / "camcurve_10_cctv_micro_jitter_lock.json"
).read_text(encoding="utf-8"))

chain = curve["ffmpeg_ready_filter_chain_9x16"].removesuffix(",format=yuv420p")
src = ROOT / "01_images_图片素材/everyday_drama_sets_日常短剧实景空镜/set_02_hospital_corridor_night_9x16.png"
vf = ROOT / "32_ai_camera_movement_and_shake_presets_运镜曲线与手持抖动预设/camfx_alpha_02_监控CCTV角标呼吸红点_SurveillanceCCTVFrame_9x16.webm"

subprocess.run([
    "/opt/homebrew/bin/ffmpeg", "-y",
    "-loop", "1", "-t", "4", "-i", str(src),
    "-c:v", "libvpx-vp9", "-i", str(vf),
    "-filter_complex", f"[0:v]{chain}[cam];[1:v]fps=60,scale=1080:1920[hud];[cam][hud]overlay=0:0:shortest=1,format=yuv420p[vout]",
    "-map", "[vout]", "-c:v", "libx264", "-profile:v", "high", "-crf", "17",
    "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
    "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart",
    "/tmp/camcurve_cctv_demo.mp4",
], check=True)
```

---

## 五、性能与画质工程提示

- **高倍裁切防锯齿**：给 `1080p` 静帧施加 `zoom > 1.15` 时，建议先预放大至 `1.2x` 或源图保持 `>= 1080p` 锐度，并将 `zoompan` 的 `d=1`（针对动态视频）与 `d=<总帧数>`（针对单帧图像输入）严格区分！
- **视频输入用 `d=1`**：对 `.mp4` 动态视频应用 `camcurve_*.json` 时，JSON 内的 `d=1` 逐帧采样天然兼容动态视频，避免重复静止帧卡顿。
