# Vault 89 — `41_` 道具拟音打点表与帧精确瞬态撞击同步手册
# Category 41 Prop Foley Spotting & Frame-Accurate Impact Synchronization

> **适用域与合规红线 / Scope & Guardrails**：无人物空镜短剧如何让观众产生“伸手可触”的银幕临场感？答案不是更吵的配乐，而是**帧精确（±1 帧 / 33 ms 以内）的物理道具拟音（Foley）**。本库 `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库` 收录 **80 支 48 kHz Stereo 无损道具与动作拟音（`foley_01..80_*.wav`）**，每支均在侧车 `.meta.json` 实测标注了精确到毫秒的 `measured_tech.sync_peak_sec` 峰值坐标，可直接由 `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py` 的 `"align_peak": true` 机制自动提前垫入起音（Pre-Transient），实现帧级命中。

---

## 一、拟音前置起音（Pre-Transient）与 `sync_peak_sec` 数学对齐公式

真实物理发声都有起音包络：例如拉抽屉、举锤落锤、火漆崩裂前的纸面应力声。若直接把音频第 `0.000 s` 放在画面切点 `t_hit` 上，真正的撞击能量高峰往往晚了 `4–12 帧`，观众会立刻感到“音画发飘”。

**强制峰值提前对齐公式**：
- 设目标画面切点或动作撞击点为 `t_hit`（单位：秒）；
- 从拟音侧车 `<foley>.wav.meta.json` 读取实测瞬态峰值时刻 `t_peak = measured_tech.sync_peak_sec`；
- 实际音频注入起点 `t_insert = max(0.0, t_hit - t_peak)`，在 FFmpeg 中换算为毫秒级延迟 `adelay = round(t_insert * 1000)`；
- **心理声学偏置（Psychoacoustic Advance）**：对于硬冲击（落锤、摔门、碎玻璃），提前 **1 帧（`33 ms` @ `30fps`）** 落地比滞后 1 帧更显利落有力；严禁滞后超过 `+2 帧（66 ms）`。

---

## 二、`41_` 六大高频叙事场景道具拟音打点矩阵（Spotting Matrix）

| 叙事场景簇 | 典型 `41_` 实盘拟音资产 | 推荐电平 (`dB`) | 视觉动作锚点 & 声像宽度 |
| :--- | :--- | :---: | :--- |
| **案卷密信与书房证物** | `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_04_精装硬壳书猛合_HardcoverSlamShut.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_19_瓷印章重按落印_PorcelainSealStampPress.wav` | `-12..-10 dB` | `27_` 火漆信 / 账册特写切入后 `+0.6s`，置中偏干（IR `<= 6%`） |
| **精密机械与金库锁具** | `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_10_金库钢轮旋钮卡扣_VaultSteelWheelSpinLatch.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_15_机械腕表上链咔哒_MechanicalWristwatchWindTick.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_79_银行金库液压锁解锁_BankVaultHydraulicDisengage.wav` | `-12..-9 dB` | 机械游丝/锁舌微距推进，高频 `4–8 kHz` 清晰穿透配乐 |
| **茶室药房与玻璃材质** | `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_21_热茶注入青瓷杯_HotTeaPourCeladonCup.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_23_水晶红酒杯戏剧碎裂_CrystalWineglassShatter.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_39_玻璃烧瓶轻碰脆响_GlassLabFlaskClink.wav` | `-13..-10 dB` | 玻璃脆响前给配乐挖 `150 ms` 微缺口，突出晶莹瞬态 |
| **宫门古建与气象门窗** | `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_44_沉重宫殿木门吱呀开_HeavyTimberPalaceDoorCreak.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_46_铁质牢门金库闸咣当_IronPrisonVaultGateClang.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_58_古寺铜钟深沉悠鸣_TempleBronzeBellToll.wav` | `-11..-8 dB` | 绑定 `44_` 实体门扇转场，低频 `80–200 Hz` 叠加 `36_` 大厅 IR |
| **都市电梯与通信器材** | `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_67_电梯抵达清脆提示与开门_ElevatorChimeAndDoorSlide.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_64_老式拨盘电话回转咔哒_AntiqueRotaryPhoneDialSpin.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_61_单反相机快门清脆单拍_DSLRCameraShutterSnap.wav` | `-12..-10 dB` | 密室停电、悬疑定格切镜瞬态打点，切忌连续堆叠超过 2 层 |
| **科技遥测与声呐数据** | `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_71_全息界面玻璃开机铃音_HolographicUIGlassPowerUp.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_72_雷达声呐单次脉冲滴声_RadarSonarSinglePing.wav` · `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_73_数字遥测数据流蜂鸣簇_DigitalTelemetryBeepCluster.wav` | `-14..-11 dB` | 同步 `37_` 雷达 HUD 与 `49_` 矢量曲线入场首帧 |

---

## 三、避免“廉价音效拼贴感”的四条声音设计铁律

1. **宁缺毋滥（1 镜 <= 1.5 枚拟音）**：5 秒镜头内同时塞 4 个不同拟音会让听觉焦点碎裂；每个镜头只挑选 **1 个最具叙事指向性的物理主动作** 打点。
2. **干湿空间一致**：室内木桌上的落印或翻书声（近景特写），卷积混响湿声比例不超过 `8%`；远景古寺铜钟或水泥长廊脚步（`41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_53_水泥长廊空旷回响步_FootstepsConcreteCorridorEcho.wav`）湿声可拉至 `18–25%`，由 `36_` 同空间 IR 统一粘合。
3. **避让口播重音字**：拟音瞬态绝不可正好压在 `[VO_SLOT]` 关键数字或转折词上；必须放在句首 `0.3 s` 前、逗号气口里或句尾留白处。
4. **高低频互补分层**：当画面出现重型视觉撞击（如大木门关闭），将 `41_` 真实材质瞬态与 `33_ai_tension_risers_and_percussion_stems_情绪爬升与分轨打击乐套件/riser_27_院线铜管震撼重锤_CinematicBraaamImpact_4s.wav`（压低 `-11 dB`）上下错频叠加，既保材质真实又具银幕下潜感。

---

## 四、实测 CLI：自动读取 `sync_peak_sec` 并执行帧精确拟音合轨

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
export FFMPEG=/opt/homebrew/bin/ffmpeg

# 1. 自动读取 3 枚拟音侧车实测峰值并计算各自 adelay（毫秒）
$PY -B -c "
import json, pathlib
root = pathlib.Path('$ROOT')
cues = [
  ('41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_67_电梯抵达清脆提示与开门_ElevatorChimeAndDoorSlide.wav', 1.2),
  ('41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_01_火漆封蜡脆裂开启_WaxSealCrackOpen.wav', 6.5),
  ('41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_46_铁质牢门金库闸咣当_IronPrisonVaultGateClang.wav', 12.0),
]
for rel, hit in cues:
    meta = json.loads((root / (rel + '.meta.json')).read_text())
    peak = float(meta['measured_tech'].get('sync_peak_sec', 0.0))
    delay_ms = max(0, round((hit - peak) * 1000))
    print(f'hit={hit:.2f}s peak={peak:.3f}s -> adelay={delay_ms}ms | {rel.split(\"/\")[-1]}')
"

# 2. 结合 26_ 声明式 JSON 的 align_peak:true 自动完成全部拟音峰值对齐
$PY -B "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_timeline_renderer.py" \
  "$ROOT/26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes/recipe_01.edit.json" \
  --out /tmp/foley_sync_dry.mp4 --dry-run
```
