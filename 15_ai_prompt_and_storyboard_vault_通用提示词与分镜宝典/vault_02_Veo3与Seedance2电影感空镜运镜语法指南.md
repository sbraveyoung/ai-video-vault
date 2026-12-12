# Vault 02 — Veo 3 与 Seedance 2 电影感空镜运镜语法指南
# Cinematic Camera Choreography & Empty-Shot Motion Grammar for Veo 3.1 & Seedance 2.0

> **定位 / Scope**：拆解 **Google Veo 3 / 3.1** 与 **Seedance 2.0（即梦/豆包视频引擎）** 在**纯自然空镜、建筑穿梭、微距材质与无人物叙事镜头**上的底层物理运动规律、专业好莱坞运镜动词词典、速度曲线控制与防畸变（Anti-Morphing）工程技巧。

---

## 一、Veo 3.1 与 Seedance 2.0 运镜响应核心差异

| 维度 / Dimension | Google Veo 3 / 3.1 | Seedance 2.0 (1.0 / 2.0 / 2.5) |
|---|---|---|
| **最佳语言风格** | 纯正英文电影摄影机语言（镜头轨道 + 物理动力学 + 同步原生环境声） | 中英双语皆强，对中文导演调度指令（如“低机位缓推穿雾”“一镜到底俯冲”）理解极佳 |
| **物理与惯性表现** | 流体力学（水流、烟雾、云海、布料飘动）与镜头焦距透视极度真实 | 复杂复合运镜（推拉摇移升降组合、环绕变速、一镜到底多景切换）稳定性突出 |
| **最佳单镜时长** | `5s–8s` 单一主运镜动作（速度恒定或温和渐入渐出） | `5s`（黄金单镜）或 `10s`（双段节奏：缓起 → 加速穿切/揭示） |
| **音频联动能力** | 原生同步生成高质量环境音与物理拟音（明确写 `diegetic sound only, no speech`） | 偏视觉节奏主导，建议明确光影拍点，后期配本库 48kHz 立体声 `amb_01..70` + `sfx_01..240` |
| **高风险翻车点** | 同一镜头塞入超过 2 种相反方向运动（如既左摇又右推）易导致背景撕裂 | 极高速 FPV 穿过多层镂空物体时边缘偶发果冻效应，需声明 `locked shutter, minimal motion smear` |

---

## 二、好莱坞 16 种电影级空镜运镜语法词典（Camera Grammar Dictionary）

在编写视频提示词时，**禁止使用模糊词**（如 `nice camera movement / cool shot`），必须精确指定 **运动载体（Rig）+ 方向（Vector）+ 速度（Tempo）+ 视觉揭示（Reveal）**：

| 运镜类型 / Shot Move | 中文导演术语 | 精准英文语法 / Exact English Syntax | 情绪作用与最佳场景 |
|---|---|---|---|
| **Slow Push-In** | 沉稳缓推 | `slow, steady motorized dolly push-in along the central axis` | 制造凝视感、悬疑逼近、产品聚焦 |
| **Pull-Back Reveal** | 宏大拉远揭示 | `smooth slow backward dolly pull-out revealing the vast surrounding landscape` | 从局部微距/窗框拉出震撼全景 |
| **Crane / Jib Rise** | 摇臂升格俯瞰 | `graceful crane-up ascending past foreground branches to reveal the sunlit valley` | 破局感、豁然开朗、章节开篇 |
| **Crane Descend** | 摇臂下沉落地 | `slow vertical jib descent from misty sky down toward rain-slicked courtyard` | 切入场景、定调氛围、悬疑下潜 |
| **Lateral Truck / Slider** | 水平滑轨横移 | `silky horizontal lateral tracking glide from left to right with strong foreground parallax` | 凸显纵深层次、建筑长廊、林间光束 |
| **180° / 360° Orbit** | 弧形环绕运镜 | `continuous smooth orbital arc rotating 90 degrees clockwise around the central sculpture` | 电商展台、孤峰宝塔、悬浮晶体 |
| **Low-Angle Glide** | 贴地低机位滑行 | `ultra-low ground-skimming gimbal glide centimeters above wet cobblestones` | 史诗压迫感、水面倒影、雨夜张力 |
| **Top-Down God's Eye** | 垂直上帝俯拍 | `locked 90-degree top-down nadir drone shot drifting slowly forward` | 蜿蜒公路、海浪拍岸、森林雾带、几何建筑 |
| **FPV Swoop Dive** | 穿越机俯冲拉起 | `controlled cinematic aerial dive skimming down a canyon ridge and leveling out over water` | 黄金前3秒视觉冲击、航拍大片 |
| **Rack Focus** | 焦点前后转移 | `static locked tripod frame, smooth cinematic rack focus shifting from dewy foreground leaf to distant misty temple` | 零晕眩高级转场、静谧叙事衔接 |
| **Dutch Tilt Drift** | 微微倾斜缓移 | `subtle 8-degree Dutch angle slow creep forward through flickering corridor shadows` | 悬疑不安、赛博危机、心理失衡 |
| **Whip Pan** | 极速甩镜转场 | `steady frame holding 3 seconds then executing a crisp high-speed horizontal whip pan to the right` | 匹配剪辑（Match Cut）的天然转场尾帧 |
| **Pedestal Reveal** | 垂直遮挡揭示 | `vertical pedestal rise emerging smoothly from behind a dark foreground stone wall` | 极简高级的“掀帘式”场景登场 |
| **Macro Slider Drift** | 微距电动微滑 | `millimeter-precision macro slider drift across glistening dew crystals` | 奢品珠宝、茶汤、护肤精华微距质感 |
| **Hyperlapse Glide** | 移动延时滑行 | `smooth architectural hyperlapse gliding straight forward as fast clouds and sunbeams race across the glass facade` | 城市日夜流转、商业科技感 |
| **Locked Static Zen** | 绝对固定禅意机位 | `completely locked-off tripod shot, zero camera shake, only natural wind rippling tall grass and drifting clouds` | 极致高级感、适合叠大片字幕与长篇解说 |

---

## 三、三段式时间轴运镜写作法（Timeline Motion Beat Formula）

为了让 Veo 3.1 与 Seedance 2.0 在 `5s–8s` 内不飘移、不失焦，建议将运动拆解为 **起幅（0–1.5s）→ 中段物理演进（1.5–4.5s）→ 落幅定格（4.5–6s）**：

```text
[0–1.5s Framing Anchor]   固定起点空间关系与前景遮挡物
[1.5–4.5s Core Kinetic]   单一主运镜 + 环境内部次级微动（水波、飘雾、落叶、光线漂移）
[4.5–6.0s Settling Beat]  运镜平缓减速，锁定最终构图焦点，方便剪辑点切入下一镜
```

---

## 四、8 套双平台电影空镜实战运镜模板（Bilingual Shot Recipes）

### 模板 01：古风竹林云海“穿遮挡揭示”（Veo 3.1 推荐 6s）
- **场景逻辑**：前景暗色竹叶 → 滑轨上移兼缓推 → 揭示金色晨曦中的悬崖孤亭与翻涌云海。
- **Veo 3.1 Prompt (EN)**：
  > Opening tightly framed behind silhouetted dark wet bamboo leaves in misty dawn air. The cinema camera executes a smooth, slow diagonal crane-up and push-in, emerging past the dewy foreground foliage to reveal an ancient curving timber pavilion perched on a sheer mossy cliff above a vast rolling sea of white clouds. Golden morning sunbeams gradually break across the cloud ocean as fine mist drifts past the wooden eaves. Shot on 35mm anamorphic lens, natural motion blur, crisp geological and timber detail, completely empty landscape with zero people. Diegetic audio only: gentle bamboo rustling in mountain wind and distant canyon air, no music, no voices.

### 模板 02：赛博雨夜高架一镜到底低空滑行（Seedance 2.0 推荐 5s–8s）
- **Seedance 2.0 中文提示词**：
  > 电影宽银幕暗夜空镜，完全无人无文字招牌。镜头从距湿滑黑曜石路面仅 30 厘米的超低机位平稳高速向前滑行，两侧高耸的玻璃幕墙摩天楼在浓重雨雾中闪烁冷青色与熔岩琥珀色几何光带，积水路面如镜面般倒映流动光纹，细密雨丝斜穿过前景光晕。画面匀速稳定推进，镜头无晃动畸变，高对比银翼杀手光影质感，4K 电影摄影机成片。
- **Seedance 2.0 / Veo 英文等效词**：
  > `Ultra-low gimbal shot gliding smoothly forward 30cm above rain-slicked obsidian asphalt in a deserted futuristic megacity canyon. Towering monolithic glass skyscrapers disappear into heavy mist, casting abstract electric-cyan and molten-amber light ribbons onto mirror-like wet road reflections. Fine diagonal rain streaks pass through atmospheric light beams. Steady tracking velocity, zero camera wobble, zero pedestrians, zero readable signs.`

### 模板 03：山谷冰川湖泊上帝视角慢漂（自然大片 / 字幕底板）
- **双语配方**：
  > `Locked 90-degree top-down nadir drone shot drifting smoothly forward over an alpine glacial turquoise lake meeting dark volcanic pine forest. Gentle translucent turquoise ripples lap slowly against black shoreline stones while thin ribbons of silver morning mist curl across the dark evergreen canopy. Constant serene drift speed, ultra-crisp 4K aerial optics, zero boats, zero people. Diegetic sound: soft water lapping and faint high-altitude breeze.`

### 模板 04：微距古茶台茶烟光柱（静物情绪 / 焦段转移）
- **双语配方**：
  > `Locked tripod medium close-up in a silent dark-wood tea room. A single crisp shaft of warm late-afternoon sunlight cuts diagonally through the shadowed interior, illuminating delicate silver-white incense and hot tea steam curling upward in hypnotic slow-motion eddies from a rough celadon ceramic teapot on a weathered slate slab. Over 5 seconds, the lens executes a silky rack focus from the glowing rising steam spirals to the glistening glaze texture of the teacup. Zero hands, zero people, tranquil tactile stillness.`

### 模板 05：沙漠风暴日落长焦压缩推进（史诗转场）
- **双语配方**：
  > `135mm telephoto lens mounted on a stabilized tracking rig slowly pushing across sweeping wind-sculpted Saharan sand dunes at sunset. Fine golden sand grains stream horizontally off sharp S-curve dune ridges like liquid fire under low crimson-amber backlight, while deep indigo shadows anchor the troughs. Cinematic 24fps cadence, subtle heat-haze shimmer on the distant horizon, untouched desert vastness.`

### 模板 06：高端展台黑曜石旋转环绕（电商主视觉空镜）
- **双语配方**：
  > `Smooth 60-degree motorized orbital arc circling clockwise around an empty minimalist black-marble hexagonal product pedestal standing in a shallow pool of mirror-still black water. Warm champagne-gold volumetric rim lights sweep gracefully across the polished stone bevels as micro water ripples expand outward from the base. Precision commercial studio lighting, velvety black void background, clean center staging area ready for product compositing.`

### 模板 07：四季更迭森林走廊稳步前移（延时情绪 / 章节片头）
- **双语配方**：
  > `Smooth forward gimbal hyperlapse advancing steadily down a symmetrical avenue of ancient maple trees in an empty mountain park. Brilliant scarlet and amber autumn leaves detach and spiral gently downward in crisp sunlit gusts as dappled sunbeams shift across the moss-edged stone pathway. Locked horizon level, rich filmic contrast, zero people.`

### 模板 08：深海阳光折射海面仰拍（梦境感 / 抽象转场）
- **双语配方**：
  > `Underwater cinema wide shot angled slightly upward beneath crystal-clear cobalt ocean water, drifting gently forward in weightless buoyancy. Shimmering golden-cyan caustic light webs dance across undulating translucent wave undersides while microscopic silver air bubbles drift lazily upward toward the sunlit surface. Hypnotic slow-motion fluid physics, pure oceanic serenity.`

---

## 五、Veo 3 / Seedance 2 五大物理防崩坏铁律（Anti-Morphing Rules）

1. **单镜头运动自由度 ≤ 2**：例如 `push-in + slight tilt-up` 是黄金组合；切忌同时写 `orbit + zoom out + pan left + tilt down`，会导致几何拓扑撕裂。
2. **明确前景视差物（Parallax Anchor）**：横移（Truck）和升降（Crane）镜头必须交代前景遮挡元素（暗部树枝、窗棂、石栏杆、薄雾层），AI 引擎才能解算出真实的 3D 景深视差，避免拍成“平面照片平移”。
3. **锁定相机物理特性**：加入 `180-degree shutter natural motion blur, stabilized Steadicam / motorized slider, locked horizon` 可消除廉价 AI 常见的“抽搐微抖”与“水波纹扭曲”。
4. **控制次级元素速率**：明确写 `slow-motion 60fps feel`（火苗、浪花、落叶、雨滴）或 `gentle slow drift`（云海、薄雾），大幅降低帧间闪烁（Temporal Flicker）。
5. **Veo 3 原生音频纯净控制**：如需要后期完全使用本库专业音轨，务必在 Veo 3 提示词末尾加 `ambient natural soundscape only, zero human speech, zero crowd noise, zero background music` 或直接静音轨替换。
