# Vault 59 — 四轨母带 `-14 LUFS` 响度规范与 `36_` 16 种空间卷积混响 (`afir`) 空间融合手册
# Four-Bus `-14 LUFS` EBU R128 Mastering & 16-Room Convolution IR (`36_` `afir`) Spatial Mixing Playbook

> **定位与合规声明 / Scope & Compliance**：本手册系统定义全库 **四轨独立音频总线架构（Voice / BGM / Ambience / SFX）**、双遍 EBU R128 响度母带标准（`-14.0 LUFS` / `-1.5 dBTP`）以及 **`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场`**（16 组真实标定 `rt60_sec` 的立体声脉冲响应 `ir_01..16` + 32 组 30 秒无缝循环空间环境底噪 `scape_01..`）的 FFmpeg `afir` 卷积融景工程工艺。零人声/零人物素材合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、四轨母带总线增益阶梯与频率避让架构（4-Bus Gain Staging）

成片听起来“吵、糊、忽大忽小”的根因在于将不同功能的音轨随意叠加后单靠最后一层限幅器硬压。广播与流媒体工业标准采用**四条独立母线分层增益 + 频谱让位**：

| 总线编号 | 总线职能 | 推荐总线响度 / 增益基准 | 高通 / 频段塑形 (EQ) | 推荐库内资产来源 |
| :---: | :--- | :---: | :--- | :--- |
| **Bus 1** | **外部口播 / 对白 (Voice)** | `-15.5` 至 `-14.5 LUFS`（标称 `-6..-3 dB`） | `HPF 85 Hz`；`2.8–4.0 kHz +1.5 dB` 清晰度 | 外部录制干声（接入 `36_` `ir_*` 轻混响贴地） |
| **Bus 2** | **配乐 / 分轨 (Music / BGM)** | 口播时 `-22..-20 LUFS`（`-20 dB`）；空镜高潮 `-15 LUFS` | `HPF 35 Hz`；口播段 `1.8 kHz -3.5 dB` 挖槽 | `28_` 人声槽混音（已预挖至 `-20 LUFS`，直接 `0.0 dB`）；`40_` 四轨分轨 |
| **Bus 3** | **空间底噪 / 环境声 (Ambience)** | `-30..-26 LUFS`（`-26 dB` 基底） | `HPF 60 Hz`, `LPF 12 kHz` 退居声场后景 | `36_` `scape_01..`（标定 `-25 dB` 左右，附 `paired_scene_path`）；`02_/amb_*` |
| **Bus 4** | **拟音 / 冲击 / 听觉锤 (SFX)** | 峰值比配乐高 `4–6 dB`（推荐 `-10..-8 dB`） | 按材质切频，高能低音炮留足 `40–80 Hz` | `41_` 道具拟音、`33_` Riser、`45_` 听觉锤、`02_/sfx_*` |

---

## 二、`36_` 16 种全空间卷积混响 IR 声学参数全表（实盘校验）

库内 16 条 `48kHz/16-bit Stereo` 脉冲响应（Impulse Response）严格覆盖 `0.28s`（极密闭衣柜）到 `4.23s`（宏大石窟圣殿）完整混响阶梯，每一条均实测 `rt60_sec`、`early_reflection_ms` 与 `predelay_ms`：

| 空间档位 | 实盘 IR 路径 (`36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/...`) | 实测 `rt60_sec` | 干声口播建议湿比 | 道具拟音 (`41_`) 建议湿比 | 对应空间底噪 (`36_`) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **极小密闭** | `ir_01_tight_closet_0.35s.wav` | `0.278s` | `10%–14%` | `12%–18%` | `scape_17_luxury_walkin_closet_30s.wav` |
| **座舱车厢** | `ir_02_car_interior_0.40s.wav` | `0.333s` | `10%–15%` | `14%–20%` | `scape_09_highspeed_train_cabin_30s.wav` |
| **播客木棚** | `ir_03_podcast_wood_booth_0.50s.wav` | `0.407s` | `8%–12%` | `10%–15%` | 演播室/桌面访谈底噪 |
| **现代公寓/病房** | `ir_04_modern_apartment_0.65s.wav` | `0.549s` | `12%–16%` | `16%–22%` | `scape_01_vip_hospital_room_30s.wav` / `scape_05_executive_boardroom_30s.wav` |
| **混凝土审讯室** | `ir_05_concrete_interrogation_0.85s.wav` | `0.748s` | `14%–18%` | `20%–30%` | `scape_04_noir_interrogation_room_30s.wav` |
| **木质书房** | `ir_06_wooden_study_0.95s.wav` | `0.898s` | `12%–16%` | `18%–26%` | 古宅/复古书房场景 |
| **竹林茶亭** | `ir_07_bamboo_tea_pavilion_1.10s.wav` | `0.902s` | `12%–16%` | `18%–28%` | `scape_13_zen_bamboo_tea_room_30s.wav` |
| **医院长廊** | `ir_08_hospital_corridor_1.45s.wav` | `1.247s` | `16%–22%` | `25%–36%` | `scape_02_night_hospital_corridor_30s.wav` |
| **庄严法庭大厅** | `ir_09_courthouse_hall_1.80s.wav` | `1.694s` | `18%–24%` | `28%–40%` | `scape_03_grand_courtroom_30s.wav` |
| **钢铁银行金库** | `ir_10_steel_bank_vault_2.10s.wav` | `2.021s` | `18%–25%` | `30%–42%` | 金库密室/冷冽金属空间 |
| **地铁隧道** | `ir_11_subway_tunnel_2.40s.wav` | `2.339s` | `20%–26%` | `32%–45%` | 地下追逐/铁轨回响 |
| **水晶宴会厅** | `ir_12_crystal_banquet_ballroom_2.70s.wav` | `2.417s` | `18%–24%` | `28%–38%` | 豪门晚宴/大型会堂 |
| **大理石博物馆** | `ir_13_museum_marble_rotunda_3.10s.wav` | `2.832s` | `20%–26%` | `32%–45%` | `scape_21_museum_marble_rotunda_30s.wav` |
| **石窟温泉洞穴** | `ir_14_stone_spa_cavern_3.40s.wav` | `3.305s` | `22%–28%` | `35%–50%` | 地下溶洞/水滴回响 |
| **古宫廷殿院** | `ir_15_ancient_palace_courtyard_2.90s.wav` | `2.538s` | `18%–24%` | `30%–42%` | 唐宋大殿/宫门开合 |
| **大教堂/峡谷** | `ir_16_grand_cathedral_canyon_4.20s.wav` | `4.227s` | `22%–30%` | `38%–55%` | 史诗独白/神圣空间 |

---

## 三、双遍线性 EBU R128 响度母带（True Two-Pass `loudnorm`）工程规范

单遍 `loudnorm`（Dynamic Mode）会在静音段落后过度拉升底噪形成“呼吸泵效应”（Pumping）。成片交付必须走 **双遍线性母带（Linear Two-Pass）**——库内已封装全自动脚本：

```bash
# 1. 使用库内一键双遍 EBU R128 母带脚本（支持 douyin / wechat / bilibili / cinema 预设）
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B \
  "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_episode_loudness_master_r128.py" \
  -i /tmp/raw_episode.mp4 -o /tmp/master_r128.mp4 --preset douyin

# 2. 使用库内专用卷积混响工具将任意干声/拟音自动融景至 36_ IR
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B \
  "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_room_ir_convolver.py" --help
```

### 实测四轨空间卷积 + 双遍第一步响度扫描 FFmpeg 命令

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_49_大理石地面清脆五步_FootstepsPolishedMarble5.wav" \
  -i "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav" \
  -i "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_21_museum_marble_rotunda_30s.wav" \
  -i "28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_01_都市悬疑人声槽混音_UrbanSuspenseVoiceBed_60s.mp3" \
  -filter_complex "\
    [0:a]adelay=1200|1200,volume=-6dB,asplit=2[f_dry][f_wet_in];\
    [f_wet_in][1:a]afir=dry=0:wet=10,highpass=f=160,lowpass=f=7500,volume=0.34[f_wet];\
    [f_dry][f_wet]amix=inputs=2:duration=longest:normalize=0[bus_sfx];\
    [2:a]atrim=0:10.0,volume=-2dB[bus_amb];\
    [3:a]atrim=0:10.0,afade=t=in:st=0:d=0.5,afade=t=out:st=8.8:d=1.2,volume=0dB[bus_bgm];\
    [bus_bgm][bus_amb][bus_sfx]amix=inputs=3:duration=first:normalize=0,\
      loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json[aout]" \
  -map "[aout]" -c:a pcm_s16le -ar 48000 /tmp/four_bus_ir_master.wav
```

> **浏览器声学可视化**：打开 `17_html5_webgl_motion_templates_交互式动态视觉模板/studio_87_room_reverb_ir_visualizer.html` 检视 IR 衰变曲线，用 `studio_96_ebu_r128_loudness_spectrum_meter.html` 实时观察集成/短期响度与真峰值。

---

## 四、母带质检硬指标（Audio Mastering QA Gate）

| 指标 | 抖音 / 短剧标准 | 视频号 / B站中视频 | 影院级预告样片 |
| :--- | :---: | :---: | :---: |
| **Integrated Loudness (LUFS)** | `-14.0 ± 0.5 LUFS` | `-14.0 ± 0.5 LUFS` | `-16.0 ± 0.5 LUFS` |
| **True Peak Ceiling (dBTP)** | `<= -1.5 dBTP` | `<= -1.5 dBTP` | `<= -1.0 dBTP` |
| **Loudness Range (LRA)** | `6.0–9.0 LU` | `8.0–12.0 LU` | `10.0–15.0 LU` |
| **采样率 / 通道 / 直流偏移** | `48 kHz / Stereo / DC < 1e-4` | `48 kHz / Stereo / DC < 1e-4` | `48 kHz / Stereo / DC < 1e-4` |
