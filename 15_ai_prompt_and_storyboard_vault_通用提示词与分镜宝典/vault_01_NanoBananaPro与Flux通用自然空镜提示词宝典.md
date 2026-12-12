# Vault 01 — Nano Banana Pro 与 Flux 通用自然空镜提示词宝典
# Universal People-Free Scenery & Empty-Shot Prompt Playbook for Nano Banana Pro (Gemini 3 Pro Image) & Flux

> **定位 / Scope**：本手册面向无人物、无正脸、无固定角色名、无文字水印的**通用电影级自然空镜、建筑环境与氛围底图**生成工作流，完整覆盖 **Nano Banana Pro（Gemini 3 Pro Image）** 与 **Flux（Dev / Pro / Schnell / Klein）** 两大主力生图引擎的语义解析差异、光学参数词典、构图安全区与即拷即用双语配方。

---

## 一、两大引擎底层语义差异与工程选型（Engine Comparison）

| 维度 / Dimension | Nano Banana Pro (Gemini 3 Pro Image) | Flux (Dev / Pro / Klein GGUF/FP8) |
|---|---|---|
| **提示词解析架构** | 多模态大语言模型原生理解，擅长长句逻辑、物理因果与光影空间关系 | T5-XXL + CLIP-L 双编码器，对具体名词、材质纹理、光学焦段与构图层次响应极强 |
| **最佳句式结构** | 完整自然英文句子（主语环境 + 光线物理 + 镜头视角 + 氛围细节 + 禁令句） | 紧凑电影场记短句链（景别焦段 → 主景结构 → 材质微观 → 光色分层 → 胶片质感） |
| **画幅与分辨率** | 原生支持 `1K / 2K / 4K`，推荐 `16:9`（视频号/横屏）与 `9:16`（抖音竖屏） | 严格遵循 `64` 倍数（`1920x1088`、`1088x1920`、`1344x768`、`768x1344`） |
| **核心优势场景** | 复杂气象物理（体积云、丁达尔光、雨雾折射）、精确空间透视、多图参考改光 | 极致皮肤外材质细节（青苔、石纹、水面焦散、金属拉丝）、高对比胶片颗粒 |
| **负向控制机制** | **不支持独立 negative prompt 栏**，需在正文中以自然语义约束环境纯净（如 `completely uninhabited, deserted architectural space, clean sky without signage`） | Dev/Schnell 在低 CFG（`guidance 2.5–3.5`）下几乎忽略负向词，同样以正向纯净构图描述为主，配合 ComfyUI 条件清噪 |

---

## 二、万能六段式自然空镜提示词公式（6-Layer Universal Formula）

```text
[L1 景别与光学焦段 Lens & Framing]
+ [L2 核心环境与地貌架构 Environment & Landmarks (Zero People)]
+ [L3 前中后三层空间景深 Foreground / Midground / Background]
+ [L4 物理光源与色彩分层 Lighting Physics & Color Palette]
+ [L5 表面微观质感与动态凝固 Micro-Textures & Frozen Motion]
+ [L6 胶片成像与纯净约束 Film Stock & Clean-Frame Constraint]
```

### 1. 光学焦段与视觉情绪速查表（Optical Lens Matrix）

| 焦段 / Focal Length | 空间透视特性 | 典型空镜用途 | 英文精准触发词 / English Tokens |
|---|---|---|---|
| **14mm–21mm 超广角** | 强烈近大远小、宏大天地压迫感 | 峡谷、极光、古殿穹顶、赛博高楼仰拍 | `16mm ultra-wide anamorphic lens, dramatic foreground convergence, vast sky` |
| **24mm–35mm 纪实广角** | 自然空间叙事、代入感强 | 雨夜古巷、森林小径、海崖日出、书房空镜 | `28mm cinema prime lens, immersive environmental depth, natural perspective` |
| **50mm 标准定焦** | 接近人眼视角、克制冷静 | 日系静物窗景、极简美术馆走廊、茶室桌案 | `50mm f/1.4 prime lens, balanced geometric framing, gentle natural bokeh` |
| **85mm–135mm 中长焦** | 强烈空间压缩、层次叠嶂 | 远山云海层峦、秋日红枫溪流、城市霓虹压缩景 | `105mm telephoto compression, layered misty mountain ridges, creamy depth falloff` |
| **100mm Macro 微距** | 极致表面纹理、超浅景深 | 晨露荷叶、冰晶融化、茶汤涟漪、琥珀光斑 | `100mm macro lens f/2.8, razor-thin focus plane, crystalline micro-texture` |

---

## 三、双平台构图留白与安全区规范（Composition & Safe Zones）

为了确保生成的空镜底图能直接导入剪映 / Premiere / DaVinci 叠加标题、字幕、花字和 LUT，生图阶段必须主动控制**视觉重心与留白区**：

1. **抖音 9:16 竖屏空镜（1080×1920）**：
   - 上部 `0%–18%` 留出干净天空/云雾/暗部虚空（避开状态栏与顶部标题）。
   - 右侧 `84%–100%` 避免放置核心视觉锚点（避开点赞/评论/转发图标）。
   - 下部 `72%–100%` 保持低反差深色或柔和渐变（用于承载字幕条与吸睛金句）。
   - 推荐英文词：`vertical 9:16 framing, generous negative space in upper sky and lower shadow foreground for clean typography layout`。
2. **视频号 16:9 横屏空镜（1920×1080）**：
   - 采用经典三分法（Rule of Thirds），将核心山峰/古亭/光束置于左 1/3 或右 1/3 交点，另一侧保留干净大气透视（Aerial Perspective）承接章节标题卡。
   - 推荐英文词：`widescreen 16:9 anamorphic 2.39:1 feel, rule-of-thirds composition, calm atmospheric negative space on left third`。

---

## 四、10 套高复用双语电影空镜核心配方（Ready-to-Use Recipes）

### 配方 01：江南青瓦雨巷晨雾（古风/治愈系首图）
- **中文意图**：无人江南古镇青石板雨巷，马头墙薄雾缭绕，檐角水珠滴落，冷青与暖灯笼微光对比，适合接 `lut_12` 或 `lut_48`。
- **Nano Banana Pro 提示词**：
  > A serene, completely uninhabited Jiangnan ancient cobblestone alley at misty blue-hour dawn. Rain-slicked dark stone flagstones reflect the faint warm amber glow of paper lanterns hanging beneath curving black-tiled eaves. Thin silver morning fog drifts between whitewashed courtyard walls covered with patches of velvet green moss. Shot on a 28mm cinema lens at eye level with strong leading-line perspective disappearing into soft haze. Ultra-detailed wet stone micro-reflections, natural overcast diffused light, 35mm film grain texture, clean architectural frame with zero people, zero signage, and zero watermarks.
- **Flux 精炼提示词**：
  > `28mm cinema wide shot, deserted Jiangnan ancient stone alley at misty dawn, glistening wet bluestone paving, curving dark clay roof tiles, peeling white courtyard walls with damp moss, distant warm amber lantern reflections on puddles, cool slate-blue atmospheric fog, deep leading lines, subtle 35mm Kodak film texture, crisp architectural detail, tranquil empty environment`

### 配方 02：雪山日照金山航拍（史诗开场/情感升华）
- **中文意图**：高海拔巍峨雪山群峰在日出第一缕金光下被染成赤金，山谷云海翻涌，强烈冷暖反差，适配 `lut_05` / `lut_46`。
- **Nano Banana Pro 提示词**：
  > An epic high-altitude aerial vista of jagged snow-capped Himalayan mountain peaks at the exact first minute of sunrise. Brilliant molten gold and crimson alpenglow ignites the upper granite ridges and wind-sculpted snow cornices, while the deep glacial valleys below remain submerged in cool sapphire shadow and a rolling sea of dense white clouds. Captured on a 35mm medium-format aerial camera with crisp atmospheric clarity, dramatic dynamic range, sharp crystalline ridge snow texture, completely pristine wilderness with untouched horizon.
- **Flux 精炼提示词**：
  > `aerial medium format landscape, razor-sharp snow-capped alpine peaks, glowing crimson-gold alpenglow on summit ridges, deep cobalt shadow valley filled with billowing sea of clouds, volumetric sunrise shafts, crisp geological snow crevices, National Geographic cinematography, rich tonal range, untouched mountain wilderness`

### 配方 03：原始翡翠雨林丁达尔光束（自然疗愈/纪录片）
- **中文意图**：清晨热带或北欧原始森林，巨大蕨类与苔藓古树间射入成束金色丁达尔光柱，溪水青碧，适配 `lut_06` / `lut_53`。
- **Nano Banana Pro 提示词**：
  > Inside an untouched ancient temperate rainforest at early morning. Towering cedar trunks draped in emerald hanging moss frame a crystal-clear turquoise brook flowing over smooth dark river stones. Distinct golden volumetric god rays pierce diagonally through dense upper canopy mist, illuminating floating moisture particles and dewy fern fronds in the foreground. Shot on a 24mm cinema prime lens with rich emerald-jade midtones, deep organic shadows, natural specular sparkle on wet leaves, ultra-photorealistic documentary look.
- **Flux 精炼提示词**：
  > `24mm wide interior forest shot, ancient moss-draped giant cedars, dense dewy emerald ferns in foreground, clear jade stream over smooth wet boulders, dramatic diagonal golden Tyndall light beams piercing morning mist, backlit suspended dew particles, rich deep forest greens, Hasselblad color science, natural documentary realism`

### 配方 04：赛博雨夜高架桥俯拍空镜（科幻/商战悬疑）
- **中文意图**：无人赛博未来大都市雨夜，湿滑高架道路反光，冷青与霓虹琥珀雾气交织，严格去除杂乱文字招牌，适配 `lut_47` / `lut_34`。
- **Nano Banana Pro 提示词**：
  > A sweeping high-angle nocturnal vista of a rain-drenched futuristic megacity canyon with zero pedestrians and zero readable signage. Multi-level elevated expressways curve through monolithic brutalist glass skyscrapers shrouded in low rain clouds. Abstract geometric light strips in electric cyan and molten amber reflect as shimmering ribbons across wet obsidian asphalt. Volumetric haze diffuses distant architectural floodlights, shot on a 35mm anamorphic lens with subtle horizontal flare, moody high-contrast cyberpunk cinematography.
- **Flux 精炼提示词**：
  > `high-angle 35mm anamorphic night shot, rain-slicked futuristic metropolis canyon, monolithic dark glass towers, sweeping multi-tier wet highways, abstract cyan and burnt-amber architectural light bars, thick atmospheric rain mist, glowing puddle mirror reflections, empty streets, Blade Runner lighting atmosphere, subtle anamorphic bokeh`

### 配方 05：极简侘寂清水混凝土光影墙（高级电商/知识科普底图）
- **中文意图**：安静美术馆或建筑空间内，午后斜阳透过百叶/格栅在微水泥弧形墙面投下锐利几何光影，大片留白适合叠字，适配 `lut_59` / `lut_60`。
- **Nano Banana Pro 提示词**：
  > Minimalist Wabi-Sabi architectural interior featuring a curved travertine and micro-cement wall bathed in warm late-afternoon sunlight. Crisp diagonal geometric light shafts cast from unseen high clerestory louvers stretch across raw plaster micro-textures and a smooth limestone plinth in the lower corner. Soft warm greige and chalky ivory Morandi palette, serene gallery silence, shot on a 50mm tilt-shift architectural lens with dead-straight verticals and spacious clean wall negative space.
- **Flux 精炼提示词**：
  > `50mm tilt-shift architectural photography, minimalist Wabi-Sabi curved micro-cement wall, crisp diagonal golden afternoon window light shadows, subtle tactile lime-plaster grain, matte travertine floor edge, muted Morandi ivory-taupe tones, calm gallery silence, generous clean negative space`

### 配方 06：秋日银杏古寺石阶（唯美情绪/古风转场）
- **Nano Banana Pro / Flux 通用浓缩词**：
  > `85mm telephoto compression, deserted ancient mountain temple stone steps carpeted in luminous golden ginkgo leaves, weathered vermilion wooden corridor pillars softly framed in foreground bokeh, warm backlit autumn foliage glowing against deep cedar shadows, serene poetic stillness, Kodak Portra warm film texture, zero crowds`

### 配方 07：深空星云与冰晶行星环（硬核科幻/科普片头）
- **Nano Banana Pro / Flux 通用浓缩词**：
  > `ultra-wide deep-space astronomical cinematography, vast translucent planetary ice rings backlit by a distant cold white star, intricate luminous cobalt-indigo and silver cosmic nebula dust clouds in deep space, razor-sharp floating ice boulders in foreground parallax, extreme contrast obsidian space void, IMAX 70mm clarity`

### 配方 08：北欧极地黑沙滩海浪冰钻（冷峻高级/情绪留白）
- **Nano Banana Pro / Flux 通用浓缩词**：
  > `24mm low-angle coastal shot, volcanic jet-black sand beach in Iceland at twilight, translucent sculptural chunks of glacial blue ice resting on wet mirror-like black sand, silky long-exposure white ocean surf wrapping around ice facets, pale steel-blue overcast sky, crisp cold Nordic minimalism, high dynamic range`

### 配方 09：大漠孤烟风蚀雅丹落日（苍凉史诗/国风大剧）
- **Nano Banana Pro / Flux 通用浓缩词**：
  > `35mm cinema wide vista, wind-carved terracotta Yardang rock formations rising from rippled golden desert sand dunes at low golden hour, long dramatic slate shadows stretching across s-curve dune crests, glowing ochre dust veil suspended in dry desert air, sweeping epic desolation, ARRI Alexa 65 dynamic range`

### 配方 10：微距黑曜石水滴与金箔涟漪（高端产品/片头过渡）
- **Nano Banana Pro / Flux 通用浓缩词**：
  > `100mm macro studio photography, single crystal-clear water droplet suspended moments above a mirror-smooth dark obsidian water surface, concentric circular ripples catching warm champagne-gold rim lighting, subtle floating gold leaf micro-flakes in deep velvet black background, razor-sharp specular highlights`

---

## 五、批量出图工程防翻车清单（Production QA Checklist）

1. **防AI塑料感（Anti-CGI Plasticity）**：始终加入具体材质微瑕疵（`weathered limestone grain`, `micro-scratches on brushed brass`, `uneven moss patches`, `natural atmospheric haze`），杜绝滥用 `8k, masterpiece, ultra realistic` 等空洞堆砌词。
2. **防杂乱乱码文字**：在城市/古镇/商业场景中严禁出现 `neon signs / billboards / shopfronts`，改用 `abstract architectural light strips / blank weathered timber eaves / unbranded minimalist glass facades`。
3. **跨镜头色彩一致性**：同一条短片的所有空镜生图均锚定**同一色温基准**（例如统一 `blue hour 5200K mist` 或 `golden hour 3400K backlight`），后期再统一套用本资产库 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/` 中的同款 3D LUT（推荐强度 `45%–75%`）。
4. **为 I2V 图生视频预留运动势能**：给 Veo 3 / Seedance 2 / H3 / LTX 当首帧的图片，画面中应自带“天然可动介质”（飘雾、水面、树梢、火光、落叶、流云、光束尘埃），避免死寂僵硬的全静态水泥块构图。
