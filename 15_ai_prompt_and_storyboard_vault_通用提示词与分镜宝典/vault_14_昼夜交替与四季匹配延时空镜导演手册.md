# Vault 14 — 昼夜交替与四季匹配延时空镜导演手册
# Matched Day-to-Night & Seasonal Time-Lapse Empty-Shot Directing Playbook

> **定位 / Scope**：时间流逝（从破晓到深夜、从初春到深冬）是无人物空镜短剧与纪录片中最高效的叙事引擎。若前后镜头机位偏移、焦段突变或色温断层，观众会立刻出戏。本手册确立 **“锁定三脚架锚点法则（Locked Tripod Anchor Rules）”**、曝光斜坡控制、开尔文色温演变表、**FL2V / I2V 跨时态桥接提示词配方**与 FFmpeg 无缝时间折叠母带命令。

---

## 一、锁定三脚架锚点铁律（Locked Tripod Anchor Rules）

要让同一建筑、街区、窗景或自然地标在 **“昼→夜”** 或 **“春→夏→秋→冬”** 之间实现零跳变物理匹配，必须严格锁死以下 5 项几何不变量：

1. **地平线与水平轴锁定（Horizon & Pitch Lock）**：将视平线固定在画面垂直高度的 `33.3%`（仰拍天空云层变化）或 `50.0%`（城市建筑对称倒影），跨时段生图时在 Prompt 开头写入完全一致的焦段与视角短语（如 `locked static tripod 24mm rectilinear architectural lens, exact eye-level 50% horizon`）。
2. **刚性建筑锚点（Rigid Architectural Anchors）**：画面左右两侧边缘至少保留 **2 个不可变形刚性几何结构**（如落地窗铝框、古亭立柱、石桥拱券、摩天楼屋脊），作为前后帧对齐的视觉锚栓，杜绝飘忽不定的植被充当唯一参照。
3. **I2V / Edit 锚定工作流（Anchor-First Pipeline）**：切忌对昼景与夜景分别随机抽卡文生图！正确工业流程为：
   - **Step 1**：先用 Nano Banana Pro / Flux 生成一张高清晰度基准日景图（`Anchor_Day_A.png`），锁定全部建筑线与透视；
   - **Step 2**：将 `Anchor_Day_A.png` 作为参考底图输入图生图编辑模型（Nano Banana Pro `--input-image` 或 Qwen-Image-Edit），**仅改写光源方向、天空状态、季节地表覆盖与窗内灯光**，严格保留原构图透视，产出 `Anchor_Night_B.png` 或 `Anchor_Winter_D.png`；
   - **Step 3**：将 A 图设为首帧、B 图设为尾帧，送入 **MiniMax H3（FL2VA）**、**Seedance 2.0** 或 **LTX-Video 2.5** 执行物理级连续时间推移。
4. **镜头运动解耦策略**：纯延时首选 **绝对静止机位（Static Locked-Off）**，把动态视觉动能交给云层奔涌、影子旋转与灯光渐亮；若需增强电影感，仅在后期 4K→1080p 裁剪空间内叠加极慢恒速推镜（`100% → 108%` 线性缩放），严禁生视频阶段出现晃动与呼吸效应。

---

## 二、昼夜交替开尔文色温与曝光斜坡参考表（Kelvin & Exposure Ramping Table）

自然光在 24 小时内的色温（Kelvin）、阴影长度与室内外光比遵循严格的物理曲线；AI 生图与调色必须贴合下表数据才能杜绝“假夜景（Day-for-Night）”：

| 时段阶段 / Time Phase | 太阳仰角 | 天空环境色温 | 室内人工补光 | 曝光目标 (Exposure Offset) | 阴影特征 | 本库精准 LUT 匹配 |
|---|---|---|---|---|---|---|
| **01. 天文拂晓 (Pre-Dawn)** | `-6° ~ 0°` | `8500K–10000K` 深靛青 | `2700K` 残存孤灯 | `-1.8 EV` | 无明确硬影，漫反射青灰 | `lut_18` / `lut_56` |
| **02. 黄金破晓 (Golden Sunrise)** | `0° ~ 12°` | `2800K–3500K` 琥珀金 | 室内熄灯/极弱 | `-0.3 EV` | 极长拉丝硬影（影长 > 物高 3x） | `lut_05` / `lut_55` |
| **03. 正午通透 (Midday Sun)** | `45° ~ 75°` | `5500K–5800K` 中性日光 | 关闭 | `0.0 EV`（基准） | 短促锐利高反差阴影 | `lut_08` / `lut_22` |
| **04. 黄金暮色 (Golden Sunset)** | `10° ~ 2°` | `3000K–3800K` 熔金暖橙 | 建筑窗格初亮 `3200K` | `-0.5 EV` | 斜长暖金光切片横扫墙面 | `lut_46` / `lut_05` |
| **05. 蓝调时刻 (Blue Hour)** | `-2° ~ -6°` | `7500K–9500K` 宝石钴蓝 | `2900K–3200K` 全亮 | `-1.2 EV`（最出片） | 建筑轮廓融入天际，窗光成主角 | `lut_01` / `lut_07` |
| **06. 深夜寂静 (Deep Night)** | `< -12°` | `4200K` 城市光污染暗空 | `2700K` 暖灯 + `6000K` 霓虹 | `-2.2 EV` | 极高反差局部池光 + 湿路倒影 | `lut_47` / `lut_25` |

### 曝光斜坡防闪烁铁律（Anti-Flicker Exposure Ramping）
- 昼转夜过程绝非均匀线性变暗，而是**“自然天光指数衰减 + 室内/街灯离散阶跃点亮”**的叠加过程。
- 在 FL2V 提示词中必须写明“路灯与建筑窗格在蓝调时刻逐一亮起（`warm tungsten window lights switch on one by one across the facade during blue hour`）”，否则模型只会做整体亮度压暗，显得虚假死板。

---

## 三、四季匹配延时的五大材质演变锚点（Seasonal Transformation Matrix）

在同一固定机位（如古寺庭院、山谷木桥、现代公寓落地窗、林荫大道）完成春夏秋冬 4 季无缝流转时，务必逐季替换以下 5 项物理载体：

| 季节 / Season | 植被与地表覆盖 | 天空与大气散射 | 水体/窗面物理态 | 色相主调 | 推荐 LUT + 环境底噪 |
|---|---|---|---|---|---|
| **春 Spring** | 嫩绿新芽、湿润苔藓、飘落淡粉花瓣 | 柔白薄雾、低对比漫射光 | 细雨涟漪、窗面轻雾 | 青绿 + 柔粉 | `lut_20` + `amb_32` |
| **夏 Summer** | 浓密深翠叶冠、干热石板强投影 | 湛蓝积云、强烈高反差直射光 | 骤雨砸落、炽热反光波纹 | 饱和翠绿 + 亮蓝 | `lut_06` / `lut_27` + `amb_30` |
| **秋 Autumn** | 琥珀红枫与金黄银杏铺满地面 | 澄澈低角度斜阳、微暖空气粒子 | 落叶漂浮静止倒影池面 | 焦糖橙 + 赭石 | `lut_13` / `lut_42` + `amb_40` |
| **冬 Winter** | 洁白积雪覆盖屋脊、枯枝挂冰凌 | 清冷低饱和铅灰或高透冰蓝天 | 窗角冰花霜纹、雾气凝结 | 银白 + 冰青 | `lut_10` / `lut_49` + `amb_60` |

---

## 四、FL2V / I2V 跨昼夜与四季桥接提示词配方（Bridge Prompt Recipes）

### 配方 1：都市玻璃幕墙办公楼「白昼 → 蓝调 → 深夜」延时桥接（MiniMax H3 FL2VA · 124帧）
```text
[integrated_multimodal_description]
0.0s-1.8s: Locked static tripod 24mm architectural view of an uninhabited glass-curtain financial avenue in crisp afternoon sunlight; long shadows stretch rapidly across empty concrete plazas while high cumulus clouds glide overhead.
1.8s-3.7s: Accelerated physical time-lapse transition as sunlight warms to 3200K molten amber and sinks behind the skyline; sky shifts seamlessly into deep cobalt blue hour while warm tungsten interior office grids ignite floor by floor across the towers.
3.7s-5.17s: Deep night settles cleanly onto the exact locked frame; streetlamps cast crisp pools over empty asphalt and luminous neon trails streak silently along distant viaducts, matching the target night frame with zero camera drift and zero crossfade ghosting.
[overall_soundscape]
Smooth evolving stereo time-lapse acoustic bed transitioning from high-altitude city wind into distant low urban hum and subtle electrical shimmer; strictly instrumental environmental ambience.
```

### 配方 2：江南庭院书房窗景「盛夏暴雨 → 深秋红枫 → 瑞雪冬夜」三段式（Seedance 2.0 / LTX-2.5）
```text
Locked static 35mm cinema prime positioned inside a completely empty dark-walnut study looking through a square lattice window onto a stone courtyard. Smooth continuous seasonal time-lapse: dense emerald rain-slicked foliage gradually drains into golden-amber autumn leaves swirling across wet flagstones, then cools swiftly as crystalline frost creeps from the window corners and thick white snow blankets the dark clay eaves under soft pale winter twilight. Exact window frame alignment held rock-steady throughout, zero flicker, zero warping, strictly uninhabited serene architecture.
```

---

## 五、FFmpeg 时间折叠与防频闪母带封装指令（NLE / FFmpeg Recipes）

当你已经分别生成或拍摄了同机位 **4 段匹配延时（春/夏/秋/冬 或 晨/午/暮/夜）**，可用下方 FFmpeg 管线做 **色温平滑过渡 + 帧混合微运动模糊 + 零跳帧输出**：

```bash
# 1. 四季同机位平滑叠化 + 轻微模拟延时拖影 (tblend) 并输出 1080p ProRes/H264
/opt/homebrew/bin/ffmpeg \
  -i clip_01_dawn.mp4 -i clip_02_noon.mp4 -i clip_03_bluehour.mp4 -i clip_04_night.mp4 \
  -filter_complex "\
[0:v]setpts=0.75*PTS,fps=24,format=yuv420p[v0];\
[1:v]setpts=0.75*PTS,fps=24,format=yuv420p[v1];\
[2:v]setpts=0.75*PTS,fps=24,format=yuv420p[v2];\
[3:v]setpts=0.75*PTS,fps=24,format=yuv420p[v3];\
[v0][v1]xfade=transition=smoothleft:duration=0.8:offset=3.2[x1];\
[x1][v2]xfade=transition=fade:duration=1.0:offset=6.4[x2];\
[x2][v3]xfade=transition=dissolve:duration=1.0:offset=9.4[vout]" \
  -map "[vout]" -c:v libx264 -crf 16 -pix_fmt yuv420p matched_day_night_master.mp4
```

> **声画点睛**：在昼转夜的关键 `xfade` 中心帧，铺入 `sfx_198_玻璃微粒时间停滞减速_TimeFreezeTapeStop.wav` 或 `sfx_166_电影光效宽幅扫过_AnamorphicSweep.wav`（增益 `-10 dB`），并将环境底噪由 `amb_58` 平滑交叉淡化至 `amb_56` / `amb_60`，可瞬间将视觉转场质感提升至院线纪录片级别。
