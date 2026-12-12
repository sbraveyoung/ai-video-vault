# Vault 35 — 四轨响度母带与 `36_` `afir` 空间卷积混响人声拟真贴合工艺手册
# 4-Bus Loudness Mastering & `36_` `afir` True-Stereo Spatial Convolution Playbook

> **核心痛点解决**：AI TTS 配音与棚录干声直接叠在影视画面上，常出现“声音浮在玻璃外、像贴在耳膜上、与画面建筑空间彻底割裂”的廉价感。本手册系统规范 **`28_` 人声槽混音（-20 LUFS）**、**`36_` 32 套 30s 无缝环境底噪（`scape_01..32`）**、**`36_` 16 套真立体声脉冲响应（`ir_01..16`）** 与 **EBU R128 双遍母带（-14 LUFS / -1.5 dBTP）** 的广播级贴合工艺。

---

## 一、四轨母带总线标准架构（4-Bus Broadcast Architecture）

| 总线 | 轨道职能 | 推荐本库资产源 | 混音目标电平 | 频谱管理与避让策略 |
|---|---|---|---|---|
| **A1 Voice** | 外部口播 / 旁白 / AI 配音干声 | 外部录入 + `36_/ir_01..16` 卷积 | `-6..-3 dB`（峰值 `-2 dBTP`） | `80 Hz` 高通去喷麦；经 `afir` 赋予真实建筑早期反射与尾音 |
| **A2 Score** | 人声槽专属情绪配乐铺底 | `28_/mix_01..16_*VoiceBed_60s.wav` | `0.0 dB`（自带 `-20 LUFS`） | 已在 `1000–3500 Hz` 预挖 `-3.4 dB` 人声槽，零打架直铺 |
| **A3 Space** | 场景物理空气感与环境底噪 | `36_/scape_01..32_*_30s.wav` | `-4..0 dB`（原片 `-28.5..-22.2 dBFS`） | 全循环无缝衔接（`loop_seam_delta <= 0.04`），与 `01_/set_01..32` 1:1 绑定 |
| **A4 FX/Perc** | 爬升、冲击、鼓组、拟音 | `33_/riser_01..30` + `stem_01..30` + `02_` | `-12..-8 dB` | 按 `sync_peak_sec` 帧锁对齐切点；在主轨挂软限幅防过载 |

---

## 二、`36_` 全量 16 套真立体声脉冲响应（IR）实测声学参数表

每套 IR 均基于镜像声源早期反射（Early Reflections）与四频段频率相关扩散尾音合成，实测 ISO 3382 Schroeder `RT60` 覆盖 `0.278s` 至 `4.227s`：

| IR 资产文件 (`36_ai_layered_soundscapes_and_roomtones...`) | 实测 `RT60` | 推荐干/湿比 (`Dry/Wet`) | 对应建筑声学场景与绑定实景 (`01_/set_*`) |
|---|---|---|---|
| `ir_01_tight_closet_0.35s.wav` | `0.278s` | `84% / 16%` | 织物强吸音密闭空间（`set_17` 衣帽间、贴耳内心独白） |
| `ir_02_car_interior_0.40s.wav` | `0.333s` | `82% / 18%` | 紧凑座舱短反射（`set_09` 高铁客舱、`set_10` 私人飞机、车内戏） |
| `ir_03_podcast_wood_booth_0.50s.wav` | `0.407s` | `82% / 18%` | 暖木声学播客室（`19_/plate_30` 播客棚、科技财经知识口播） |
| `ir_04_modern_apartment_0.65s.wav` | `0.549s` | `78% / 22%` | 现代居家/办公厅室（`set_01/05/06/07/08/22` 公寓/会议室/病房） |
| `ir_05_concrete_interrogation_0.85s.wav` | `0.748s` | `74% / 26%` | 裸露混凝土硬反射（`set_04` 暗黑审讯室、冷峻金属桌面） |
| `ir_06_wooden_study_0.95s.wav` | `0.898s` | `76% / 24%` | 温润木构书房厅堂（`set_11/14/24/27` 教室/书房/旧书店/咖啡馆） |
| `ir_07_bamboo_tea_pavilion_1.10s.wav` | `0.902s` | `75% / 25%` | 半开放木竹茶亭与古风厅（`set_13` 茶室、`set_30` 本草药房） |
| `ir_08_hospital_corridor_1.45s.wav` | `1.247s` | `72% / 28%` | 瓷砖/玻璃硬质长廊（`set_02` 医院夜廊、`set_12` 实验室、`set_29` 电梯厅） |
| `ir_09_courthouse_hall_1.80s.wav` | `1.694s` | `70% / 30%` | 挑高红木庄严大厅（`set_03` 大法庭、`set_31` 艺术阁楼） |
| `ir_10_steel_bank_vault_2.10s.wav` | `2.021s` | `68% / 32%` | 厚重钢壁金属长尾反射（`set_18` 银行金库、地下密室） |
| `ir_11_subway_tunnel_2.40s.wav` | `2.339s` | `66% / 34%` | 地下隧道瓷砖混响（`set_26` 午夜地铁站台、隧道追逐） |
| `ir_12_crystal_banquet_ballroom_2.70s.wav` | `2.417s` | `66% / 34%` | 巨型大理石水晶大厅（`set_15` 宴会厅、`set_23` 温室、`set_25` 五星大堂） |
| `ir_13_museum_marble_rotunda_3.10s.wav` | `2.832s` | `64% / 36%` | 石砌高穹顶展厅（`set_21` 博物馆穹顶、`set_28` 法院大理石廊） |
| `ir_14_stone_spa_cavern_3.40s.wav` | `3.305s` | `62% / 38%` | 湿润岩洞水面强漫反射（`set_32` 玄武岩私汤温泉、溶洞秘境） |
| `ir_15_ancient_palace_courtyard_2.90s.wav` | `2.538s` | `65% / 35%` | 露天高墙回声庭院（`set_16` 红绸宫廷院、`set_19` 雪夜老站台） |
| `ir_16_grand_cathedral_canyon_4.20s.wav` | `4.227s` | `58% / 42%` | 宏大史诗峡谷/云海天台（`set_20` 停机坪、仙侠云境、预告片独白） |

---

## 三、FFmpeg `afir` 真立体声卷积核心算法与防爆音规范

使用 FFmpeg `afir` 滤镜时，**必须开启 `gtype=none:irnorm=2:irfmt=input`（L2 能量归一化 + 保留真实双声道立体声映射）**，并使用 `asplit=2` 将干声与湿声精确并联控制干湿比，切勿直接在 `afir` 内拉高 `wet` 导致电平飙升削波。

### 工艺命令 1：单轨干声空间卷积贴合（以 `set_03` 大法庭为例）
```bash
/opt/homebrew/bin/ffmpeg -y \
  -i dry_narration.wav \
  -i "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_09_courthouse_hall_1.80s.wav" \
  -filter_complex "\
    [0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=85,asplit=2[dry][to_rev];\
    [to_rev][1:a]afir=dry=1:wet=1:gtype=none:irnorm=2:irfmt=input[wet];\
    [dry]volume=0.70[d];\
    [wet]highpass=f=180,lowpass=f=7500,volume=0.30[w];\
    [d][w]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[aout]" \
  -map "[aout]" -ar 48000 -ac 2 -c:a pcm_s16le /tmp/voice_in_courtroom.wav
```
> **关键技巧**：给湿声支路 `[wet]` 额外串接 `highpass=f=180,lowpass=f=7500`（经典影院级混响带通滤波），可彻底清除低频轰鸣与齿音刺耳感，确保长混响下对白字字清晰。

### 工艺命令 2：四轨完整混音 + EBU R128 响度母带（`-14 LUFS / -1.5 dBTP`）
```bash
/opt/homebrew/bin/ffmpeg -y \
  -i /tmp/voice_in_courtroom.wav \
  -i "28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_02_法庭庭审悬疑人声槽混音_CourtroomTensionVoiceBed_60s.wav" \
  -stream_loop -1 -i "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_03_grand_courtroom_30s.wav" \
  -i "33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav" \
  -filter_complex "\
    [0:a]volume=0dB[a1];\
    [1:a]atrim=0:30,volume=-1dB[a2];\
    [2:a]atrim=0:30,volume=-3dB[a3];\
    [3:a]adelay=12000|12000,volume=-9dB[a4];\
    [a1][a2][a3][a4]amix=inputs=4:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[aout]" \
  -map "[aout]" -ar 48000 -ac 2 -c:a aac -b:a 192k /tmp/master_4bus_courtroom.m4a
```
> 生产级双遍精确母带请直接调用 `16_.../tools/auto_episode_loudness_master_r128.py -i raw.mp4 -o master.mp4 --preset douyin`（抖音 `-14 LUFS`）或 `--preset wechat`（视频号/B站 `-14 LUFS`, `LRA 9`）。

---

## 四、空间声学质检红线（Acoustic QC）

1. **严禁对已带重度混响的音频二次卷积**：仅对干声配音、干声拟音（脚步/关门/器物）使用 `ir_01..16`。
2. **无缝循环长度控制**：`scape_01..32` 均为 `30.0s` 精确无缝循环，超 30s 视频使用 `-stream_loop -1` 加 `atrim`，切勿做粗糙淡入淡出导致呼吸断层。
3. **转场无缝声学过渡**：从密闭室内（如 `ir_01` 衣帽间）切至宽广厅堂（`ir_12` 宴会厅）时，用 `0.3s` 交叉淡化切换 `scape` 底噪，确保空间感自然呼吸。
