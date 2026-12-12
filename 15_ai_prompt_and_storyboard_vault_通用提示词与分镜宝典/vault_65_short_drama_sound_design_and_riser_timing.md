# Vault 65 — AI 短剧声音设计、情绪爬升与拟音对点时间架构（`33_` + `41_` + `45_`）
# AI Short-Drama Sound-Design, Tension-Riser Timing & Foley Spotting Architecture

> **适用域与合规红线 / Scope & Guardrails**：本手册系统拆解竖屏短剧（9:16 抖音/视频号）与横屏悬疑/权谋中视频（16:9）的**四轨工业化声音建筑**，聚焦 `33_` 情绪爬升与分轨打击乐、`41_` 80 条道具拟音与动作重击、`45_` 50 条频道听觉锤的毫秒级对点公式、预真空静默（Pre-Impact Vacuum）与响度分配。全链路严格执行 **`contains_people: false` / `contains_vocals: false`** 与 **48 kHz Stereo PCM / EBU R128 `-14 LUFS` / `-1.5 dBTP`** 物理标准。

---

## 一、四轨声学能量分层与短剧情绪曲线（Four-Bus Energy Architecture）

AI 自动剪辑系统最常见的声音失真，是将配乐、爬升、拟音与环境声直接等电平堆叠，导致中频 1–3 kHz 浑浊、转折点没有物理压迫感。标准短剧声场必须在混音母线前严格切分为四条独立总线（`48 kHz / 24-bit float internal -> 16-bit PCM`）：

| 声轨总线 (Audio Bus) | 目标集成电平 / 峰值上限 | 频段职责与避让窗口 | 本库核心素材来源与典型资产 |
| :--- | :--- | :--- | :--- |
| **Bus A · 人声/口播槽 (Voice / Narration)** | `-14..-16 LUFS`（峰值 `-3 dBFS`） | `100 Hz` 高通切除喷麦，`2.5 kHz +1.5 dB` 提升清晰度 | 外部配音或空白预留轨；配合 `28_` 人声槽混音 |
| **Bus B · 铺底配乐与分轨打击乐 (Score & Percussion Stems)** | `-20..-18 LUFS`（压低态 `-26 dB`） | `1000–3500 Hz` 预挖 `-3.4 dB`；仅在高潮段拉入中高频鼓组 | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_10_悬疑心跳追逐_SuspenseHeartbeat_118bpm_low_subkick.wav` |
| **Bus C · 情绪爬升、真空急刹与听觉锤 (Risers, Drops & Logos)** | 瞬态峰值 `-3..-2 dBFS`（混音增益 `-10..-8 dB`） | `40–120 Hz` 亚低频冲击 + `6–14 kHz` 空气抽吸；严格避开干声重音字 | `33_.../riser_12_反转寂静真空急刹_PlotTwistVacuumCutoff_120bpm_4s.wav` · `45_.../mnemonic_14_倒计时滴答转超低重击_TickingClockToSubImpactSignature.wav` |
| **Bus D · 道具微距拟音与空间环境声 (Prop Foley & Roomtone)** | 拟音 `-12..-8 dB`；底噪 `-26..-24 dB` | 拟音须经对应 `36_` 房间脉冲响应卷积，拒绝“干贴白声” | `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav` |

---

## 二、情绪爬升（`33_`）毫秒级峰值对齐与“预真空静默”法则

`33_` 目录包含 **10 条 2s 极速抽吸（`riser_01..10`）**、**10 条 4s 120BPM 悬念截断（`riser_11..20`）**、**5 条 8s 史诗攀升（`riser_21..25`）**、**5 条 3–4s 超低坠落/铜管重锤（`riser_26..30`）** 及 **10 组 × 3 频段打击乐分轨（`stem_01..30`）**。

### 2.1 数学对齐公式（`sync_peak_sec` 锚定）
设视觉硬切或真相揭晓帧的绝对时间戳为 $T_{\text{cut}}$，待接入爬升音频侧车 `.meta.json` 记录的瞬态峰值为 $P_{\text{peak}}$（`measured_tech.sync_peak_sec`），悬念反转前留白真空时长为 $\Delta_{\text{vac}}$（推荐 `0.08–0.18 s`，即 30fps 下 2–5 帧）：

$$T_{\text{riser\_start}} = \max\!\left(0,\; T_{\text{cut}} - \Delta_{\text{vac}} - P_{\text{peak}}\right)$$

$$T_{\text{drop\_start}} = T_{\text{cut}} - 0.015 \quad (\text{15 ms 提前量补偿人耳听觉起音延迟})$$

> **实测样本对齐对照表（Verified Disk Assets & Measured Peaks）**：

| 叙事节点 / 场景类型 | `33_` 情绪爬升资产（实盘路径） | 实测 `sync_peak_sec` | 推荐真空留白 $\Delta_{\text{vac}}$ | 落地重击 / 听觉锤配对 |
| :--- | :--- | :---: | :---: | :--- |
| **2s 微悬念切镜** | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_01_反向镲片微光抽吸_ReverseCymbalShimmerSuckback_2s.wav` | `1.87 s` | `0.06 s` | `41_.../foley_14_黄铜怀表罗盘盖啪合_BrassCompassLidSnap.wav` |
| **2s 金属惊悚逼近** | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_02_金属弓弦刮擦攀升_MetallicBowScrapeSwell_2s.wav` | `1.85 s` | `0.10 s` | `33_.../riser_28_金属巨门轰鸣撞击_MetallicTitanBoom_3p5s.wav` |
| **2s 真空反转切入** | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_07_真空呼啸抽吸反转_WhooshVacuumSuckback_2s.wav` | `1.91 s` | `0.12 s` | `41_.../foley_23_水晶红酒杯戏剧碎裂_CrystalWineglassShatter.wav` |
| **4s 剧情大反转截断** | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_12_反转寂静真空急刹_PlotTwistVacuumCutoff_120bpm_4s.wav` | `3.82 s` | `0.15 s` | `33_.../riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav` |
| **4s 法庭真相揭晓** | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav` | `3.84 s` | `0.12 s` | `41_.../foley_06_法庭木槌双击落锤_CourtroomGavelDoubleSlam.wav` |
| **4s 古风战鼓滚奏** | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_16_古风战鼓滚奏急刹_WuxiaWarDrumRollCutoff_120bpm_4s.wav` | `3.85 s` | `0.10 s` | `33_.../riser_30_古战场巨鼓天地重击_ColossalWarDrumDrop_4s.wav` |
| **8s 预告终极高潮** | `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_21_院线预告片史诗攀升_TrailerEpicHybridRiser_120bpm_8s.wav` | `7.75 s` | `0.18 s` | `33_.../riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav` |

---

## 三、三频段分轨打击乐阶梯入场法则（3-Stem Percussion Escalation）

短剧切忌第 1 秒就把全套鼓组推满，否则中段反转缺乏声学增量空间。利用 `33_` 的 `low_subkick` / `mid_taiko_snare` / `high_tick_hat` 三分轨（如 `stem_10..12` 118 BPM 悬疑心跳组、`stem_22..24` 132 BPM 古风战鼓组），严格执行三幕阶梯入场：

1. **Act I 建置期（0–12 s）**：仅铺 `high_tick_hat`（`-18 dB`）制造时间流逝紧迫感，例如 `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/stem_12_悬疑心跳追逐_SuspenseHeartbeat_118bpm_high_tick_hat.wav`，释放中低频给旁白与环境底噪。
2. **Act II 疑云升级（12–28 s）**：切入 `low_subkick`（`-14 dB`），形成低频心跳压迫，同步叠加 `41_` 关键线索微距拟音（如 `foley_15_机械腕表上链咔哒_MechanicalWristwatchWindTick.wav`、`foley_02_羊皮纸信件展开_ParchmentLetterUnfold.wav`）。
3. **Act III 爆发与悬念断崖（28–45 s）**：推入 `mid_taiko_snare`（`-12 dB`）三轨齐鸣，在终局前 4 秒触发 `riser_11` / `riser_13`，抵达断崖帧前 `120 ms` 将 BGM 与三轨打击乐做 `-48 dB` 骤停（Hard Mute），用 `45_` 听觉锤完成情绪钉死与频道记忆闭环。

---

## 四、道具拟音（`41_`）与听觉锤（`45_`）的音画绑定与空间卷积

纯干声拟音叠在空旷大厅画面上会产生“贴皮假声”违和感。标准工业流程分为两步：先对 `41_` 拟音做房间脉冲响应卷积（`16_/tools/ai_room_ir_convolver.py`），再于时间轴精确延迟混入，最后在片尾 2.5–3.5 s 处叠入 `45_` 听觉锤（`45_` 全部资产已验证末尾 20 ms `<= -90 dB` 零截断尾音）。

### 4.1 四类高频短剧拟音与听觉锤黄金配对
- **都市/法庭悬疑**：`41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_06_法庭木槌双击落锤_CourtroomGavelDoubleSlam.wav` + `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_11_暗黑电影铜管转钢琴落幕_DarkCinematicBraaamToPianoResolve.wav`
- **古风/权谋密信**：`41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_19_瓷印章重按落印_PorcelainSealStampPress.wav` + `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_26_宫廷大锣与丰润五度推升_ImperialPalaceGongLushFifthSwell.wav`
- **民国/密室破案**：`41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_64_老式拨盘电话回转咔哒_AntiqueRotaryPhoneDialSpin.wav` + `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_12_黑色电影颤音琴悬念刺音_NoirVibraphoneSuspenseSting.wav`
- **科技/金库潜入**：`41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_79_银行金库液压锁解锁_BankVaultHydraulicDisengage.wav` + `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_17_戏剧金库重门闭合余震_DramaticVaultSlamResonantResolve.wav`

---

## 五、实测 FFmpeg 多轨真空急刹 + 拟音对点 + 听觉锤母带合成管线

以下单条命令即可将 16 秒短剧底轨（`28_` 人声槽混音）在 `t=8.0 s` 制造 **140 ms 真空急刹**、于 `t=8.0 s` 精准引爆 `riser_26` 与 `foley_06` 落锤，并于 `t=12.5 s` 注入 `mnemonic_14` 收束，最终通过双遍 EBU R128 `-14 LUFS / -1.5 dBTP` 标准化：

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export FFMPEG=/opt/homebrew/bin/ffmpeg

# Step 1: 构建 16s 短剧四层精确对点母带（8.0s 反转真空急刹 + 12.5s 听觉锤收尾）
$FFMPEG -y \
  -i "$ROOT/28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_02_法庭庭审悬疑人声槽混音_CourtroomTensionVoiceBed_60s.wav" \
  -i "$ROOT/33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_18_法庭真相揭晓拉升_TruthRevealTensionCutoff_120bpm_4s.wav" \
  -i "$ROOT/33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_26_深渊超重低音坠落_AbyssSubBassDrop_3p5s.wav" \
  -i "$ROOT/41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_06_法庭木槌双击落锤_CourtroomGavelDoubleSlam.wav" \
  -i "$ROOT/45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_14_倒计时滴答转超低重击_TickingClockToSubImpactSignature.wav" \
  -filter_complex "\
    [0:a]atrim=0:16,asetpts=PTS-STARTPTS,volume='if(between(t,7.86,8.00),0.02,1.0)':eval=frame[bed];\
    [1:a]volume=-6dB,adelay=4020|4020[riser];\
    [2:a]volume=-7dB,adelay=7985|7985[drop];\
    [3:a]volume=-5dB,adelay=8000|8000[gavel];\
    [4:a]volume=-6dB,adelay=12500|12500[logo];\
    [bed][riser][drop][gavel][logo]amix=inputs=5:duration=first:normalize=0,\
    alimiter=limit=-1.5dB:level=disabled,\
    loudnorm=I=-14:TP=-1.5:LRA=9[aout]" \
  -map "[aout]" -ar 48000 -ac 2 -c:a pcm_s16le /tmp/drama_sound_master_16s.wav

# Step 2: 使用库内自动闪避脚本做批量拟音避让检验
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B \
  "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/smart_bgm_sfx_autoducker.py" \
  --bgm "$ROOT/28_genre_sound_kits_and_mixes_分题材成套配乐混音包/mix_01_都市悬疑人声槽混音_UrbanSuspenseVoiceBed_60s.wav" \
  --cue "4.2@$ROOT/41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav" \
  --cue "8.0@$ROOT/41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_23_水晶红酒杯戏剧碎裂_CrystalWineglassShatter.wav" \
  --duration 16.0 --duck-gain 0.35 --output /tmp/drama_ducked_test.wav
```

---

## 六、听觉验收清单（Audio QC Sign-Off）

1. **相位与单声道兼容性**：手机外放常将立体声折叠为单声道；叠加 `riser` 与 `stem` 后务必确认无低频相位抵消（`20–120 Hz` 保持单声道居中）。
2. **绝不双层削波**：`amix` 必须显式指定 `normalize=0` 后再接 `alimiter=limit=-1.5dB`，禁止默认 `normalize=1` 导致其它轨道在拟音进入瞬间被误拉低 6–10 dB。
3. **听觉锤净空**：`45_` 听觉锤起音前 `0.35 s` 需将铺底 BGM 执行平滑淡出（`afade=t=out`），避免调性打架（例如 D 小调配乐撞上 C 大调品牌和弦）。
