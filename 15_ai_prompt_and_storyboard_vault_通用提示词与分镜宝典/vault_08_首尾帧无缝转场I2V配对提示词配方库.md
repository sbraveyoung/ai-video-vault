# Vault 08 — 首尾帧无缝转场 I2V 配对提示词配方库
# First-Frame to Last-Frame (FL2V / I2V) Seamless Morph & Transition Prompt Cookbook

> **定位 / Scope**：专门攻克 **Veo 3.1 / Seedance 2.0 / MiniMax H3 (FL2VA) / LTX-2.5** 的“**首尾帧无缝转场（First-to-Last-Frame Interpolation）**”核心技法。彻底解决首尾帧生视频时常见的“硬淡入淡出（Cross-Fade 鬼影）”、“中间帧几何崩塌”与“运镜速度抽搐”三大痛点，沉淀 **8 大万能物理转场逻辑** 与 **12 组即用无人物首尾帧配对公式**（完整 120 组结构化数据见同目录 `i2v_transition_pairs_120.json`）。

---

## 一、首尾帧转场不穿帮的底层物理法则（Geometry Continuity Law）

AI 视频模型在 `First Frame (A)` 与 `Last Frame (B)` 之间生成过渡时，如果两张图毫无几何或光影锚点，模型只会偷懒做一个廉价的透明度叠化（Dissolve）。真正高级的电影级“物理一镜到底转场”必须至少锁定以下 **四大连续性锚点之一**：

| 锚点机制 / Anchor Type | 物理过渡原理 | 失败反例（会变廉价叠化） | 成功正例（丝滑物理变形） |
|---|---|---|---|
| **1. 视点同轴穿透 (Axial Push-Through)** | 镜头穿过首帧的拱门/窗框/云雾/水幕/黑洞，平滑进入尾帧空间 | 首帧远景山脉 → 尾帧近景茶杯（无穿透媒介） | 首帧古建圆形月洞门推近穿暗 → 尾帧穿过洞门现盛夏竹海 |
| **2. 几何轮廓匹配 (Match-Shape Morph)** | 首帧核心圆/线/倒影的屏幕坐标与尾帧核心轮廓完全重合 | 首帧左下角圆月 → 尾帧右上角咖啡杯 | 首帧正中满月倒影 → 涟漪扩散化为尾帧正中圆润青瓷茶盏 |
| **3. 遮挡物自然扫屏 (Natural Wipe Occlusion)** | 飞鸟暗影、翻涌浓雾、飘落枫叶、极速摇镜/车影短暂占满屏幕完成切换 | 无遮挡直接生硬切换冬夏 | 首帧秋林横移 → 浓密金叶/树干贴近镜头满屏扫过 → 尾帧露出白雪冬林 |
| **4. 原地光影气象演进 (Locked-Camera Time Morph)** | 机位和核心地貌 100% 锁定，仅光色、季节、昼夜、水冰状态平滑演化 | 首尾帧地平线高度差 20% 以上 | 同地平线雪山日落（首）→ 暮蓝渐暗星河升起（尾） |

---

## 二、首尾帧三件套编写模板（FL2V Production Blueprint）

每一组高质量 FL2V 任务由 3 条精准提示词组成：
1. **`first_frame_prompt`**（Nano Banana Pro / Flux 出首图，锚定起始构图与留出运动通道）
2. **`last_frame_prompt`**（Nano Banana Pro / Flux 出尾图，保持一致焦段、地平线或中心几何坐标）
3. **`bridge_motion_prompt`**（送入 Seedance 2.0 / MiniMax H3 FL2VA / Veo 3.1，按 `0–1.5s / 1.5–3.5s / 3.5–5.0s` 描述中间物理演变，严禁出现“fade / morph / dissolve”等偷懒词，改用真实物理动词！）

---

## 三、12 组顶级无人物电影感首尾帧配对实战配方

### 配方 01：古建月洞门穿切四季（冬雪庭院 → 春樱园林）
- **转场机制**：Axial Push-Through（同轴穿透遮挡）｜**推荐时长**：`5.0s`｜**SFX**：`sfx_214` / `sfx_200`
- **First Frame (EN)**：`Symmetrical 28mm wide shot inside a snow-dusted ancient Chinese courtyard looking straight toward a centered circular stone moon-gate archway draped with frosty bare branches, pale cold winter blue light, clean snow path leading into the archway, zero people.`
- **Last Frame (EN)**：`Symmetrical 28mm wide shot inside a radiant spring classical garden framed just beyond a stone archway, vibrant pink cherry blossoms swaying above an emerald lotus pond bathed in warm golden morning sunbeams, zero people.`
- **Bridge Motion Prompt (EN)**：`Smooth continuous motorized dolly push-in advancing steadily straight through the center of the snow-framed circular stone moon-gate. As the dark stone arch rim passes close across the lens edges at 2.5s, cold falling snow particles swirl seamlessly into drifting pink cherry blossom petals while frosty light warms organically into golden spring sunshine, emerging smoothly into the sunlit garden of the last frame with unbroken forward momentum.`

### 配方 02：水面圆月倒影 → 奢品展台黑曜石圆盘（几何同心匹配）
- **转场机制**：Match-Shape Morph（中心圆形坐标精确重合）｜**推荐时长**：`5.0s`｜**SFX**：`sfx_180` / `sfx_205`
- **First Frame (EN)**：`Locked 90-degree top-down shot of a crisp luminous full moon reflected dead-center inside a mirror-still pitch-black mountain lake at midnight, faint indigo ripples near outer frame edges.`
- **Last Frame (EN)**：`Locked 90-degree top-down studio shot of a gleaming circular black-obsidian and champagne-gold minimalist display plinth dead-center on matte dark stone, empty top surface catching crisp warm rim light.`
- **Bridge Motion Prompt (EN)**：`Slow hypnotic downward crane descent toward the centered moon reflection on dark water. A single crystal droplet strikes dead center at 2.0s, sending expanding circular silver ripples that smoothly sculpt and crystallize the glowing lunar disc into the polished champagne-gold rim and solid obsidian circle of the luxury studio plinth, resolving cleanly into razor-sharp studio lighting.`

### 配方 03：白昼金融摩天楼 → 赛博霓虹雨夜（锁定机位昼夜圣杯）
- **转场机制**：Locked-Camera Time Morph（完全锁定构图）｜**推荐时长**：`6.0s`｜**SFX**：`sfx_191` / `sfx_225`
- **First Frame (EN)**：`Locked 24mm high-angle architectural vista of a modern steel-and-glass financial skyscraper canyon under crisp bright afternoon sunlight and blue sky with clean white clouds, empty elevated highways below, zero text signs.`
- **Last Frame (EN)**：`Exact same locked 24mm high-angle architectural vista transformed into a dramatic rain-drenched nocturnal cyberpunk canyon shrouded in mist, abstract electric-cyan and molten-amber architectural light bars glowing off wet reflective dark glass and highways, zero pedestrians.`
- **Bridge Motion Prompt (EN)**：`Completely locked tripod holy-grail time-lapse transition. The afternoon sun plunges rapidly across the glass facades, stretching warm orange shadows before plunging into deep twilight indigo. Heavy rain clouds sweep swiftly through the towers as interior and facade abstract cyan-and-amber LED bands ignite floor by floor, rain slicks the dark roadways into glowing mirrors, locking cleanly into the moody neon rainstorm final frame.`

### 配方 04：枯墨宣纸水墨晕染 → 真实山水实景（虚实破壁转场）
- **转场机制**：Texture-to-Reality Depth Emergence｜**推荐时长**：`5.5s`｜**SFX**：`sfx_213` / `sfx_219`
- **First Frame (EN)**：`Top-down flat-lay macro shot of coarse warm cream Xuan paper where fresh wet black and malachite-cyan Chinese calligraphy ink forms silhouetted misty mountain ridge strokes across the horizontal center.`
- **Last Frame (EN)**：`Ultra-wide aerial cinema shot of real layered misty karst jade mountains rising above a rolling sea of white morning clouds under pale Song-dynasty cyan-slate dawn light, exact same ridge silhouette alignment, zero people.`
- **Bridge Motion Prompt (EN)**：`Fluid camera tilt transitioning smoothly from top-down paper flat-lay into a low-angle forward aerial glide. As the wet ink ridges spread gently across textured fibers, the paper grain lifts organically into billowing three-dimensional white valley mist while the dark ink strokes rise vertically into towering wet mossy limestone cliffs, emerging smoothly into photorealistic mountain wilderness.`

### 配方 05：极速穿云层俯冲 → 热带珊瑚海面（穿雾自然遮挡）
- **转场机制**：Natural Cloud Wipe｜**推荐时长**：`5.0s`｜**SFX**：`sfx_163` / `sfx_200`
- **First Frame (EN)**：`High-altitude aerial drone shot gliding smoothly over an endless sunlit white sea of thick cumulus clouds beneath a deep sapphire noon sky.`
- **Last Frame (EN)**：`Low-altitude aerial drone shot skimming smoothly over crystal-clear turquoise tropical coral reef waters and silky white ocean waves sparkling under bright summer sun, zero boats.`
- **Bridge Motion Prompt (EN)**：`Smooth accelerating aerial dive pitching downward and plunging directly into the billowing sunlit cloud deck. Dense luminous white mist briefly fills the entire lens frame between 2.0s and 2.8s before breaking cleanly out below the cloud ceiling, smoothly leveling out into a steady low-altitude glide over the sparkling turquoise ocean shallows.`

### 配方 06：高楼落地窗雨滴特写 → 深海气泡光网（微距水介质匹配）
- **转场机制**：Water-Drop Refraction Match｜**推荐时长**：`5.0s`｜**SFX**：`sfx_179` / `sfx_168`
- **First Frame (EN)**：`100mm macro close-up of crystal raindrops sliding down a cold blue-lit glass window pane with soft defocused cobalt city bokeh lights behind.`
- **Last Frame (EN)**：`Underwater 35mm wide shot looking gently upward beneath crystal-clear cobalt ocean water filled with drifting luminous silver air bubbles and shimmering golden-cyan caustic sun webs.`
- **Bridge Motion Prompt (EN)**：`Slow macro dolly push-in directly into the largest glowing raindrop on the glass. As the droplet fills the optical frame with fluid refraction at 2.3s, gravity subtly reverses—the sliding rain beads detach into weightless buoyant silver bubbles rising upward through radiant underwater cobalt light rays.`

### 配方 07：微距咖啡拉花漩涡 → 宇宙深空旋涡星系（宏观微观同构）
- **转场机制**：Spiral Geometry Match Cut｜**推荐时长**：`5.5s`｜**SFX**：`sfx_198` / `sfx_230`
- **First Frame (EN)**：`90-degree top-down 100mm macro shot of creamy golden-caramel milk swirling into dark velvety espresso inside a pitch-black matte ceramic cup, hypnotic spiral foam vortex centered in frame.`
- **Last Frame (EN)**：`Ultra-wide deep-space astronomical cinema shot of a luminous golden-blue spiral galaxy rotating majestically in the exact center of a pitch-black star-studded cosmic void.`
- **Bridge Motion Prompt (EN)**：`Continuous subtle clockwise camera rotation coupled with a smooth slow pull-back. The rotating creamy caramel espresso spiral continues spinning cleanly at identical angular velocity while fine micro-bubbles brighten into glittering star clusters and dark coffee edges expand seamlessly into infinite deep-space cosmos.`

### 配方 08：微距火焰余烬升腾 → 金色秋枫飘落（粒子色彩同构）
- **First Frame (EN)**：`85mm close-up of bright glowing orange-gold wood campfire embers floating lazily upward against velvety dark nighttime forest bokeh, shallow depth of field.`
- **Last Frame (EN)**：`85mm medium shot of luminous crimson and molten-gold autumn maple leaves fluttering gently across a warm sunlit forest trail with soft dark cedar bokeh behind.`
- **Bridge Motion Prompt (EN)**：`Smooth gentle upward tilt following rising glowing orange sparks. As warm golden morning daylight sweeps across the frame from left to right at 2.4s, the bright drifting ember sparks gracefully unfold into translucent backlit scarlet and amber maple leaves drifting lazily on crisp autumn breeze.`

### 配方 09–12 速查精编（可直接调用 `i2v_transition_pairs_120.json` 全量库）
- **配方 09（机房光纤蓝线 → 城市夜景高速公路车流光轨）**：对称透视线完全重合，`push-in` 加速穿出暗部光栅，切入高空车流延迟光轨（`sfx_223` + `sfx_146`）。
- **配方 10（冰川蓝冰裂隙微距 → 奢华钻石切割棱镜展台）**：锋利折光棱面几何同构，`clockwise macro orbit` 将冷蓝冰壁旋转化为黑金珠宝水晶棱面（`sfx_170` + `sfx_205`）。
- **配方 11（沙漠S形沙丘阴影 → 侘寂建筑弧形微水泥光墙）**：S形明暗交界线屏幕坐标锁定，`lateral slider` 横移滑入极简建筑室内光墙（`sfx_164` + `sfx_239`）。
- **配方 12（古寺铜钟微距震动 → 深秋湖面涟漪扩张）**：圆环波纹同心扩展，声波视效借钟壁反光过渡至雾气湖心波纹（`sfx_218` + `sfx_180`）。

---

## 四、首尾帧生视频五大调优避坑参数（FL2V Tuning Checklist）

1. **焦段与画幅 100% 锁死**：首尾两图必须使用完全相同的宽高比（同 `16:9` 或同 `9:16`）与接近的视角焦段，严禁首图 `14mm` 广角配尾图 `135mm` 长焦导致画面中间剧烈胀缩。
2. **禁止在 Bridge Prompt 中写“变魔术/突然变成”**：不要写 `magically transforms into / morphs into / crossfades to`，永远写物理运动媒介（`passes through dense mist`, `ripples expand and sculpt`, `sunlight sweeps across melting frost`）。
3. **最佳过渡时长黄金值**：单次转场控制在 **`4.5s–6.0s`**（H3 选 `124` 或 `141` 帧，Seedance/Veo 选 `5s`），时长短于 `3s` 会加速抽搐，长于 `8s` 易在中段发散走偏。
4. **剪辑二次提速曲线（Speed Ramping）**：生成 `5.0s` 平滑转场后，导入剪映/PR 在中段 `1.8s–3.2s` 叠加 `2.5x–3.5x` 贝塞尔变速曲线（慢-极快-慢），再在极快峰值处精确对齐一条 `whoosh` 音效（`sfx_163` / `sfx_200`），瞬间拥有万元级商业片转场质感！
