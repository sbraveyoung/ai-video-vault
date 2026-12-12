# Vault 45 — `41_` 80 项短剧道具拟音 `sync_peak_sec` 逐帧动效点位表（Spotting Sheet）实战
# Drama Prop Foley Spotting Sheet Methodology (`41_`): Frame-Accurate `sync_peak_sec` Alignment & Spatial Layering

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库`**（共 80 项 48kHz/16-bit Stereo PCM 无损拟音 WAV，横跨纸张卷宗锁具、器皿冰水火焰、建筑门扉武侠脚步、复古机械科技遥测四大族群）。所有音频均已标定峰值 `-1.4 dBTP`、零直流偏移（`dc_offset = 0.0`）及实测 **`sync_peak_sec` 瞬态峰值时刻**，严守零人声/零人物规范（`contains_people: false`, `contains_vocals: false`）。

---

## 一、拟音点位表（Foley Spotting Sheet）四大族群与实盘校验索引

AI 生成的空镜与微距道具画面（如 `27_` 线索特写、`38_` 年代场景、`08_` 自然空镜）默认缺少物理交互声响，观感易显“塑料漂浮”。引入拟音点位表的核心法则为：**先对准物理撞击/断裂/落锁的瞬态帧（Action Frame $t_{\text{hit}}$），再用侧车 `sync_peak_sec` 反推起播延迟（Pre-Roll Offset）**。

| 拟音族群 (`foley_group`) | 实盘验证路径 (`41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/...`) | 物理材质 | 时长 | 实测 `sync_peak_sec` | 建议混音电平 | 典型配套视觉 (`27_` / `38_` / `08_`) |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **纸张卷宗与锁具** (`paper_legal_lock_vault`) | `foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav` | `wax_parchment` | `1.05s` | `0.214s` | `-10.0 dB` | 信封拆封、遗产遗嘱、`27_/insert_16` 钥匙特写 |
| **纸张卷宗与锁具** | `foley_09_铸铁锁链撞击哗啦_CastIronChainClank.wav` | `cast_iron_chain` | `1.90s` | `0.565s` | `-10.0 dB` | 地牢铁门、悬疑证据链切换 |
| **纸张卷宗与锁具** | `foley_17_古董木箱吱呀开启_AntiqueChestCreakOpen.wav` | `aged_oak_hinge` | `2.40s` | `0.989s` | `-10.0 dB` | `44_/alpha_trans_01` 宫门开合、古宅藏宝箱 |
| **器皿玻璃与液体** (`tableware_glass_fire_liquid`) | `foley_25_冰块落入水晶杯_IceCubesDropCrystalTumbler.wav` | `ice_crystal` | `1.60s` | `0.970s` | `-10.0 dB` | 豪门会客厅、晚宴微距、情绪冷静停顿 |
| **器皿玻璃与液体** | `foley_33_水滴回响坠入石潭_WaterDropletsEchoStonePool.wav` | `water_stone` | `2.60s` | `0.246s` | `-10.0 dB` | 山林溶洞、雨夜石板、时间静默悬念 |
| **门扉武侠与脚步** (`architecture_doors_wuxia_footsteps`) | `foley_41_青铜古剑出鞘清鸣_BronzeSwordUnsheatheRing.wav` | `bronze_blade` | `1.70s` | `0.397s` | `-10.0 dB` | `13_/turn_01` 青霜剑旋转、武侠对峙开场 |
| **门扉武侠与脚步** | `foley_49_大理石地面清脆五步_FootstepsPolishedMarble5.wav` | `polished_marble` | `2.80s` | `1.775s` | `-10.0 dB` | 走廊推进、`38_/era_05` 大殿空镜 |
| **门扉武侠与脚步** | `foley_57_雷鸣大木鼓单声重击_ThunderousWoodenDrumStrike.wav` | `war_drum_wood` | `2.50s` | `0.195s` | `-10.0 dB` | 反转硬切、章回定版卡落点 |
| **复古机械与科技** (`tech_transport_retro_mechanicals`) | `foley_65_复古双铃金属电话铃声_RetroTwinBellTelephoneRing.wav` | `brass_bell_phone` | `2.40s` | `1.737s` | `-10.0 dB` | `27_story_clue_inserts_短剧关键线索道具特写/insert_06_brass_rotary_phone_noir_16x9.png` |
| **复古机械与科技** | `foley_73_数字遥测数据流蜂鸣簇_DigitalTelemetryBeepCluster.wav` | `digital_fsk` | `1.70s` | `0.494s` | `-10.0 dB` | `22_` 数据图表弹出、赛博终端 HUD |

---

## 二、Spotting Sheet（逐帧点位表）工程数据结构与对齐数学

专业影视后期使用标准 **Spotting Sheet JSON** 驱动拟音总线渲染。核心对齐公式如下：

$$t_{\text{delay\_ms}} = \max\!\Big(0,\; \text{round}\big((t_{\text{hit\_sec}} - t_{\text{sync\_peak\_sec}}) \times 1000\big)\Big)$$

其中**心理声学提前补偿（Psychoacoustic Pre-Sync Lead）**：
- 对金属碰撞、火漆脆裂、剑鸣等高频硬瞬态（Rise Time `< 15ms`），**声音比视觉画面提前 `0` 至 `1 帧`（`-16ms` 至 `0ms`）** 听感最“脆”最“实”；
- 对沉重木鼓、石潭水滴、大型机械门闭合，保持 `0ms` 精确对齐，并将声像（Stereo Pan）微调至道具所在画幅水平坐标 $p = \text{clamp}(\frac{2x}{W} - 1,\; -0.65,\; +0.65)$。

### 标准 Spotting Sheet JSON 样例

```json
{
  "episode_id": "ep01_noir_locker",
  "fps": 30,
  "room_ir": "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav",
  "spots": [
    {
      "cue_id": "F01",
      "action_desc": "黄铜转盘电话特写切入响铃",
      "target_hit_sec": 3.500,
      "foley_path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_65_复古双铃金属电话铃声_RetroTwinBellTelephoneRing.wav",
      "gain_db": -9.0,
      "ir_wet_ratio": 0.22
    },
    {
      "cue_id": "F02",
      "action_desc": "火漆密封卷宗脆裂打开",
      "target_hit_sec": 6.800,
      "foley_path": "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav",
      "gain_db": -8.5,
      "ir_wet_ratio": 0.16
    }
  ]
}
```

---

## 三、贴地空间化：干声拟音 + `36_` 卷积混响 (`afir`) 干湿比标定

直接将近场干声拟音（Dry Foley）叠在空镜上会显得“贴在耳膜上”而非处于镜头空间内。正确做法是**先按场景空间材质分配干湿比（Wet/Dry Ratio）并通过 `36_` 的 `ir_01..16` 卷积融景**：

| 场景镜头空间 | 对应 `36_` 脉冲响应 IR 路径 | `rt60_sec` | 近景特写湿声占比 | 中远景湿声占比 | 声学处理要点 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **密闭审讯室 / 地下车库** | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav` | `0.748s` | `15%–20%` | `30%–38%` | 高通 `120 Hz` 清除低频浑浊，强化 `2.5kHz` 硬反射 |
| **木质书房 / 民国诊所** | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_06_wooden_study_0.95s.wav` | `0.898s` | `12%–18%` | `25%–32%` | 低通 `8.5 kHz` 模拟木壁高频吸收 |
| **竹林茶室 / 庭院回廊** | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_07_bamboo_tea_pavilion_1.10s.wav` | `0.902s` | `10%–16%` | `24%–30%` | 与 `scape_13_zen_bamboo_tea_room_30s.wav` 底噪叠合 |
| **宫廷大殿 / 大理石展厅** | `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_13_museum_marble_rotunda_3.10s.wav` | `2.832s` | `22%–28%` | `40%–50%` | 脚步声 `foley_49` 务必加此混响，否则丧失宏大空间尺度 |

---

## 四、实测自动点位对齐 + 卷积空间化 FFmpeg 合成命令

以下命令将 `foley_01`（`sync_peak_sec=0.214s` 对齐至 `t=2.000s` → 延迟 `1786ms`）与 `foley_49`（`sync_peak_sec=1.775s` 对齐至 `t=4.500s` → 延迟 `2725ms`）混合并通过 `ir_05` 进行 `20%` 湿声空间卷积，再与 `scape_04` 审讯室底噪融合：

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav" \
  -i "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_49_大理石地面清脆五步_FootstepsPolishedMarble5.wav" \
  -i "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_05_concrete_interrogation_0.85s.wav" \
  -i "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/scape_04_noir_interrogation_room_30s.wav" \
  -filter_complex "\
    [0:a]adelay=1786|1786,volume=-8.5dB[f1];\
    [1:a]adelay=2725|2725,volume=-9.5dB[f2];\
    [f1][f2]amix=inputs=2:duration=longest:normalize=0,asplit=2[dry][wet_in];\
    [wet_in][2:a]afir=dry=0:wet=10,highpass=f=140,lowpass=f=8000,volume=0.22[wet];\
    [dry][wet]amix=inputs=2:duration=longest:normalize=0[foley_bus];\
    [3:a]atrim=0:8.0,volume=-4dB[room];\
    [room][foley_bus]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=9[aout]" \
  -map "[aout]" -c:a pcm_s16le -ar 48000 /tmp/foley_spotted_bus.wav
```

> **交互式分层拟音合成参考**：若需自定义多材质撞击尾音与瞬态包络，可直接启动离线浏览器工具 `17_html5_webgl_motion_templates_交互式动态视觉模板/studio_93_foley_impact_layer_synthesizer.html`。

---

## 五、拟音混音 QA 检查门（Spotting QA Gate）

1. **禁止未读侧车直接设 `adelay=t_hit`**：部分拟音前导起振长达 `1.7s`（如 `foley_49`、`foley_65`），直接按 `t_hit` 起播会导致严重拖拍；必须读取 `.meta.json` 的 `sync_peak_sec`。
2. **禁止拟音掩蔽台词清晰度**：当拟音与旁白同时发生时，对拟音总线加 `-3 dB` 瞬态避让或 `equalizer=f=2400:t=q:w=1.5:g=-3.0`。
3. **声场一致性校验**：同场戏所有拟音必须经过同一个 `ir_*.wav` 发送总线，严禁镜头 A 干声、镜头 B 大堂混响的跳戏听感。
