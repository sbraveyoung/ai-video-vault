# Vault 07 — 高端电商产品展台与微距材质合成光影指南
# Luxury E-Commerce Product Podium, Macro Materiality & Studio Compositing Lighting Playbook

> **定位 / Scope**：面向高端美妆护肤、珠宝腕表、3C 数码、食品茶饮与轻奢家居短视频商业广告，提供**严格无人物、无手模、无乱码品牌标签**的**空展台底图生成、微距物理材质动态、影棚布光方向标准及后期抠图合成光影匹配（Shadow & Reflection Catching）**实战手册。

---

## 一、商业级布光与反射物理词库（Studio Lighting Matrix）

普通电商 AI 图之所以一眼“假大空”，是因为缺少真实影棚的**光比控制（Key-to-Fill Ratio）**与**可控软箱倒影（Stripbox Specular Reflections）**。以下 6 种专业商业棚拍布光词汇可直接提升质感两档：

| 布光流派 / Lighting Style | 英文精准棚拍提示词 | 最佳品类 | 匹配本库 LUT |
|---|---|---|---|
| **黑金轮廓硬光 (Rim & Obsidian)** | `pitch-black studio void, precision narrow warm-gold stripbox rim lighting tracing sharp chamfered edges, subtle mirror-black acrylic base reflection` | 珠宝、腕表、高端数码、男香、黑金精华 | `lut_50` / `lut_11` |
| **通透水光美妆柔光 (Luminous Caustics)** | `high-key luminous beauty studio, bright clean pearl-white cyclorama, crisp sunlit glass-water caustic ripples dancing across frosted travertine plinth` | 护肤精华、玻尿酸、面霜、洁面、香氛 | `lut_60` / `lut_15` |
| **侘寂莫兰迪斜阳 (Architectural Sun)** | `warm natural afternoon sunlight filtering through unseen palm frond or architectural louvers onto raw cream limestone and matte plaster podium` | 极简家居、小众香薰、有机茶饮、陶器 | `lut_59` / `lut_51` |
| **食欲暖光焦散 (Appetizing Warm Glow)** | `rich warm tungsten key light at 45 degrees with crisp specular highlights, soft curling aromatic steam backlit against dark warm mahogany backdrop` | 咖啡、烘焙、精酿、茶饮、高端食品 | `lut_52` / `lut_13` |
| **冷冽科技悬浮光 (Cyber Studio Rim)** | `sleek dark matte-slate studio, sharp cool ice-blue and neutral white volumetric light blades grazing anodized brushed titanium podium` | 手机、耳机、电竞外设、新能源器件 | `lut_35` / `lut_56` |
| **液体爆破高速定格 (Splash Freeze)** | `1/8000s high-speed studio flash freezing translucent crystal water crown splash or silky cream wave suspended cleanly in midair around empty center` | 补水护肤、饮品、清爽洗护、冰饮 | `lut_60` / `lut_43` |

---

## 二、预留“产品黄金合成位”的 8 套空展台提示词（Compositing-Ready Empty Podiums）

> **核心工程原则**：生成的展台必须明确写出 `completely empty center top surface ready for product placement, zero objects on pedestal`，避免 AI 自己在台面上瞎摆一个畸形瓶子导致后期还要费力抹除！

### 展台 01：镜面黑水与六角黑曜石奢品展台（9:16 & 16:9 通用）
- **中文场景**：镜面静水中央矗立一块切割锋利的深灰黑曜石六角矮台，台面完全清空，暖金色线性顶光缓慢扫过石面切角，水面微漾金色涟漪。
- **生图 + 运镜双语提示词**：
  > `Commercial luxury studio shot of a minimalist carved matte-obsidian hexagonal pedestal standing in a shallow pool of mirror-still pitch-black water. The flat top surface of the stone pedestal is completely empty and clean for product placement. Warm champagne-gold stripbox rim lighting glides smoothly across the sharp beveled stone edges while delicate concentric water ripples radiate gently across the dark mirror base. Shot on 85mm macro prime lens, velvety dark background, zero products, zero text, zero people.`
- **后期合成参数**：贴入抠好的产品图后，下方复制产品图层垂直翻转 → 添加 `Gaussian Blur (3px)` + `Wave Warp (微幅横向波纹)` + 透明度 `26%` → 在产品底部边缘叠加椭圆纯黑接触阴影（Contact Shadow，羽化 `18px`，不透明度 `72%`）。

### 展台 02：纯净水波光斑白洞石护肤展台（美妆/补水王牌）
- **双语提示词**：
  > `High-key luxury skincare studio backdrop featuring a clean sculptural circular white travertine stone plinth rising slightly above crystal-clear shallow turquoise-tinted water. Crisp sunlit aquatic caustic light patterns dance gracefully across the porous cream stone texture and luminous pale ivory studio backdrop. Top surface completely empty and unobstructed, fresh sparkling dewdrops along lower water rim, 50mm studio lens, pristine commercial clarity, zero bottles, zero logos.`

### 展台 03：拉丝钛金属极简科技悬浮磁台（3C 数码/腕表）
- **双语提示词**：
  > `Sleek futuristic product staging studio with a precision CNC-machined dark brushed-titanium cylindrical podium floating subtly above a recessed cool-white glowing halo ring on matte charcoal slate. Ultra-clean geometric architectural lighting, subtle soft cyan edge reflection, slow 30-degree orbital camera glide, completely empty top staging surface, crisp industrial macro grain, zero devices, zero text.`

### 展台 04：柔雾莫兰迪丝绸褶皱香氛展台（轻奢/礼盒）
- **双语提示词**：
  > `Minimalist editorial luxury tabletop staging featuring an empty smooth pale-blush matte ceramic circular riser nestled amidst flowing champagne-taupe and dusty-rose silk satin folds. Soft diffused window light sculpts delicate fabric highlights and gentle Morandi shadow transitions. Subtle slow breeze ripples the silk edges in 60fps slow motion, clean empty center staging zone, zero items, zero hands.`

### 展台 05：原生态青苔溪石草本精华展台（植物成分/国货美妆）
- **双语提示词**：
  > `Natural botanical commercial stage inside a sunlit misty studio setting. A flat dark volcanic basalt stepping stone surrounded by plush wet emerald moss, translucent fern fronds, and a trickling mirror-clear stream bed. Bright diagonal golden morning sunbeams illuminate tiny floating mist droplets while keeping the center basalt flat surface completely empty and crisp for product compositing.`

### 展台 06：高奢冰雕水晶折射展台（夏季饮品/冷感香水）
- **双语提示词**：
  > `Ultra-sharp commercial studio close-up of a heavy hand-cut translucent glacial ice block podium resting on frosted cool-slate glass. Crisp prismatic white and pale-cyan studio backlights ignite crystalline internal ice fractures and cold vapor mist drifting slowly downward off the sharp edges. Top flat ice plane completely empty, refreshing high-contrast cold luxury atmosphere, zero products.`

### 展台 07：复古法式暖阳大理石咖啡吧台（食品/茶饮/烘焙）
- **双语提示词**：
  > `Warm editorial tabletop background showing a polished cream Calacatta marble counter slab bathed in rich golden late-afternoon window sunlight. Crisp warm diagonal shadow bars from off-screen window mullions cross the veined stone surface alongside subtle blurred golden bokeh lights in the warm dark walnut background. Completely empty clear foreground marble staging area, high-saturation appetizing golden glow.`

### 展台 08：东方宣纸水墨砚石茶席展台（新中式礼盒/瓷器）
- **双语提示词**：
  > `Refined modern Eastern luxury staging featuring a dark matte split-slate rectangular display plinth resting atop softly lit warm parchment silk. Minimalist silhouetted bamboo branch shadows sway gently across the pale cream background screen while a whisper of delicate white sandalwood incense curls upward on the far left third. Center slate surface completely empty and sharply focused.`

---

## 三、微距材质空镜库（6 大高转化率质感穿插镜头）

商业带货视频在展示产品主体前后，穿插 `0.8s–1.5s` 的**极微观材质成分空镜**，能直接拉高点击率与客单价感知（完播率提升 25%+）：

| 材质类型 / Material | 微距动态提示词（100mm Macro, Zero People） | 配套拟音 SFX |
|---|---|---|
| **透明精华水珠流淌** | `100mm macro 120fps slow-motion close-up of viscous crystal-clear skincare serum droplets sliding smoothly down a curved frosted glass edge, catching luminous pearlescent specular highlights` | `sfx_203` 玻璃滴管轻滴 |
| **绸缎流金乳液波纹** | `Ultra-macro top-down slow motion of silky luminous pearl-white skincare cream swirling in smooth velvety sculptural ribbons under soft clean studio rim light` | `sfx_204` 丝绸轻盈摩挲 |
| **冰块坠入琥珀液体** | `High-speed 120fps macro shot of crystal-clear hand-cut ice cubes splashing dramatically into golden-amber sparkling tea inside clean unbranded crystal glass, glowing effervescent micro-bubbles rising` | `sfx_207` 冰块入杯 + `sfx_208` 气泡嘶嘶 |
| **24K金箔液体熔融** | `100mm macro top-down abstract fluid shot of shimmering molten 24k champagne-gold liquid metallic ribbons folding gracefully over deep velvet obsidian oil, ultra-sharp luxury reflections` | `sfx_205` 珠宝微距璀璨高光 |
| **高密织物/羊绒纤维微距** | `Extreme macro slider glide millimeters above ultra-soft woven ivory cashmere fabric fibers bathed in warm raking golden afternoon light, revealing cozy tactile micro-texture` | `sfx_204` 丝绸面料滑过 |
| **现磨咖啡金黄油脂拉丝** | `100mm macro slow-motion pouring shot of thick velvety golden-brown espresso crema cascading smoothly from a clean brushed-steel portafilter spout, rich aromatic micro-foam glow` | `sfx_209` 陶瓷咖啡杯轻放 |

---

## 四、后期实拍产品合成“以假乱真”四步光影校对法

1. **主光方向严格一致（Key Light Angle Match）**：如果产品实拍图高光在右侧，务必将生成的 AI 展台底图水平翻转（Horizontal Flip）或直接在提示词写明 `key light from camera right`，否则大脑 0.2 秒就会察觉“假贴图”。
2. **两层接触阴影缺一不可**：
   - **硬接触影（Ambient Occlusion Shadow）**：紧贴产品底部的 `2–4px` 极深黑影（不透明度 `80%–90%`），彻底消除“悬浮飘起感”。
   - **方向投射影（Cast Shadow）**：沿主光反方向拉长羽化（羽化 `25–45px`，叠加模式 `Multiply / 正片叠底`，不透明度 `35%–50%`）。
3. **边缘环境溢光（Light Wrap）**：将展台背景图层复制一份置于产品上方 → 强模糊（`20px`）→ 仅裁切至产品边缘内缩 `3–6px` → 混合模式改为 `Screen / 滤色`，不透明度 `12%–22%`，让展台冷暖光自然包住产品边缘。
4. **统一最后一道 3D LUT + 轻微胶片颗粒**：把产品图层与 AI 展台预合成（Pre-comp）后，在最顶层统一套用 `lut_50`（黑金奢品）、`lut_52`（高饱和美食）、`lut_59`（莫兰迪家居）或 `lut_60`（商业护肤通透白），再叠加 `3%–5%` 的微颗粒，彻底抹平实拍与 AI 生成的清晰度断层。
