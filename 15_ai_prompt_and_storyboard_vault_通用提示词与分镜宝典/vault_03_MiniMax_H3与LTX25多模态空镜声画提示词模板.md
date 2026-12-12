# Vault 03 — MiniMax H3 与 LTX-2.5 多模态空镜声画提示词模板
# Multimodal Audiovisual Empty-Shot Prompt Templates for MiniMax H3 & LTX-Video 2.3 / 2.5

> **定位 / Scope**：聚焦本机 ComfyUI（Apple Silicon MPS / CUDA）与云端多模态视频双主力——**MiniMax H3（原生音画同步 T2VA / I2VA / FL2VA / Ref2VA）** 与 **LTX-Video 2.3 / 2.5（开源单镜与多镜头精准切镜引擎）**，严格遵守两款模型的官方结构化语法规范，提供**完全无人物、无人声、纯物理环境音与器乐配乐**的声画一体化空镜模板。

---

## 一、MiniMax H3 官方声画结构规范（严格字段与工程参数）

### 1. H3 本机工程硬约束（必须达标，否则 OOM 或画幅裁切报错）
- **画幅分辨率**：宽高必须同时为 **`32` 的整数倍**（如横屏 `1280×704` / `960×544` / `832×480`，竖屏 `704×1280` / `544×960` / `480×832`）。
- **总帧数公式**：严格落在 **`17k + 5`**（如 `73` 帧 ≈ 3.0s、`90` 帧 ≈ 3.75s、`124` 帧 ≈ 5.16s、`141` 帧 ≈ 5.87s、`158` 帧 ≈ 6.58s、`192` 帧 ≈ 8.0s，以 24fps 计）。
- **基础模式三段固定字段顺序（T2VA / I2VA / FL2VA / L2VA）**：
  1. `integrated_multimodal_description`：按时间轴（精确匹配总时长 `4–15s`）同步描写构图、环境物体、物理动态、镜头运动以及**对应时刻发生的物理拟音**。
  2. `overall_soundscape`：统一描述整个镜头的声场空间、环境底噪、频率质感（严禁出现人声对话与人群嘈杂）。
  3. `non_diegetic_music`：描述画面外纯器乐配乐的乐器编配、速度与情绪动态（或明确写 `None. Pure natural environmental soundscape only.` 以便后期叠加本库 `bgm_01..80`）。
- **全参考模式六段固定字段顺序（Ref2VA）**：
  1. `subject_definitions`（用 `<Picture 1>`, `<Video 1>`, `<Audio 1>` 严格锁定场景物体/器物/光影/音色，禁止出现人物定义）
  2. `summary`
  3. `retention_analysis`（明确保留参考图的哪些建筑、材质、配色，以及改变哪些运镜/气象）
  4. `detailed_description`
  5. `overall_soundscape`
  6. `non_diegetic_music`

---

### 2. MiniMax H3 即用双语空镜模板（Base Mode & Ref2VA）

#### 模板 H3-01：T2VA 雨夜青石古院雷光空镜（6.0s / 141帧）
> **中文场景**：古风悬疑无人物开场，暴雨拍打青瓦与积水石阶，第 3 秒远雷划破夜空，第 4.5 秒檐角铁马轻鸣。

```yaml
integrated_multimodal_description: |
  0.0s-2.0s: A wide low-angle static-to-slow-push shot inside an uninhabited ancient Chinese stone courtyard during a heavy midnight downpour. Rain sheets cascade continuously off curving dark clay eaves into deep puddles across wet slate paving, creating dense intersecting silver ripples illuminated by a single warm amber paper lantern swaying gently on the wooden pillar to the left. Steady layered rainfall patters loudly on tile roofs and splashes against stone flags.
  2.0s-4.0s: The camera glides slowly forward toward the recessed dark timber doorway as a sudden bright blue-white lightning flash briefly illuminates the wet mossy courtyard walls and gnarled courtyard pine silhouette, immediately followed by a deep rolling crack of distant thunder echoing off surrounding stone architecture.
  4.0s-6.0s: As the lightning fades back into deep moody slate-blue shadows and warm lantern reflections, a gust of night wind ripples the puddle surface and rings a weathered bronze wind-bell beneath the eave with two crisp metallic chimes, settling smoothly into a tranquil dark frame.

overall_soundscape: |
  Dense natural stereo courtyard rainstorm with distinct close-up stone splash transients, hollow ceramic roof-tile resonance, a deep reverberant mid-clip distant thunder roll, and delicate high-frequency bronze wind-chime overtones. Completely natural acoustic space with zero human voices and zero city traffic.

non_diegetic_music: |
  None. Pure immersive diegetic rainstorm soundscape ready for external NLE score layering.
```

#### 模板 H3-02：FL2VA 首尾帧无缝转场——枯木寒冬融雪入春（6.6s / 158帧）
> **中文场景**：首帧 `<First Frame>` 为覆雪枯枝溪石，尾帧 `<Last Frame>` 为嫩绿青苔春日溪流，H3 自动补全冰裂融化与光影升温全过程。

```yaml
integrated_multimodal_description: |
  0.0s-2.2s: Beginning directly from the supplied first frame, a locked medium-wide cinema tripod shot captures a frozen alpine stream bordered by dark wet boulders and snow-dusted bare branches under pale winter blue light. Crisp sub-zero wind whispers softly as fine hairline cracks audibly snap through the thin translucent surface ice.
  2.2s-4.6s: Smooth time-lapse atmospheric transition unfolds while the camera remains completely steady. Warm golden sunlight rapidly sweeps diagonally across the riverbed; snow patches melt away into sparkling fast-flowing turquoise water, ice plates dissolve downstream, and soft morning vapor rises from sunlit wet granite as rushing stream currents swell in acoustic fullness.
  4.6s-6.6s: Lush emerald moss blooms across the boulder surfaces and fresh pale-green spring buds unfurl along the foreground branches, converging cleanly into the exact warm luminous composition of the supplied last frame accompanied by bright babbling brook water and soft spring breeze.

overall_soundscape: |
  Seamless sonic evolution from cold hushed wind and crisp ice-fracture clicks into rich, sparkling stereo mountain brook flow and gentle sunlit breeze rustling fresh foliage. Strictly zero speech or vocal sounds.

non_diegetic_music: |
  Sparse minimalist acoustic piano arpeggio entering softly at 2.5s in C major, warming gently toward a hopeful open fifth chord at 6.6s.
```

#### 模板 H3-03：Ref2VA 器物参考转场——青瓷茶盏光影流转（5.2s / 124帧）
> **中文场景**：锁定 `<Picture 1>`（静物青瓷茶盏图）的造型与釉面，用 `<Audio 1>`（环境声参考）驱动桌面斜阳推进与茶雾流动。

```yaml
subject_definitions: |
  <Picture 1>: A handcrafted Song-style celadon stoneware teacup with subtle crackle glaze resting on a dark split-slate coaster.
  <Audio 1>: Calm wooden tea-room silence with soft distant rain and delicate liquid pouring resonance.

summary: |
  A 5.2-second macro slow-slider studio empty shot keeping the exact celadon teacup from <Picture 1> stationary while warm afternoon window light sweeps across its glaze and wisps of hot tea steam drift upward, synchronized with the tranquil acoustic mood of <Audio 1>.

retention_analysis: |
  Preserve the exact silhouette, pale jade-grey celadon glaze hue, fine ice-crackle surface texture, and dark slate base from <Picture 1>. Replace the static background light with dynamic moving venetian-blind sunbeams and delicate rising volumetric steam while strictly maintaining an uninhabited tabletop with zero hands or people.

detailed_description: |
  0.0s-2.5s: Starting in a tight 85mm macro close-up on the celadon teacup from <Picture 1>, the camera executes an ultra-smooth motorized lateral slide from left to right. Soft translucent ribbons of white tea vapor curl gracefully out of the warm rim, catching crisp diagonal amber sunlight entering from off-screen left.
  2.5s-5.2s: As the lens finishes its gentle lateral glide and settles into a balanced rule-of-thirds frame, golden window-louver shadows drift slowly across the dark slate grain, igniting fine specular highlights along the curved jade rim. Quiet ambient room resonance inspired by <Audio 1> underscores the meditative stillness.

overall_soundscape: |
  Intimate close-miked room silence modeled on <Audio 1>, featuring soft muffled exterior drizzle and ultra-subtle warm ceramic tabletop atmosphere. Zero human voices or footsteps.

non_diegetic_music: |
  Single sustained guqin harmonic overtone fading gently at 0.5s and decaying naturally into silence.
```

---

## 二、LTX-Video 2.3 / 2.5 官方单镜与多镜头提示词规范

LTX 2.3 / 2.5 强调**现在时态（Present Tense）**、**连贯视觉段落（4–8 句自然流）**以及**无人物化重构后的六大核心要素**：
1. **Shot Establishment（景别与机位定场）**
2. **Scene & Setting（光影、色盘、表面材质与空气介质）**
3. **Physical Action / Motion（严格现在时态动词描写自然动态）**
4. **Hero Object / Architecture Definition（用核心山体/建筑/器物替代人物定义）**
5. **Camera Treatment（精准机位运动与落幅）**
6. **Non-Vocal Audio（纯自然声景 / 纯器乐描述）**

### 1. LTX 2.3 / 2.5 Single-Shot 空镜模板（单镜长拍 5–8s）

#### 模板 LTX-01：极光雪原冰湖倒影（Single-Shot）
> **Prompt (EN, Present Tense, 1 Flowing Paragraph)**：
> A sweeping wide establishing shot captures a completely deserted Arctic frozen valley at midnight under an active emerald and violet aurora borealis. Jagged obsidian mountain silhouettes frame a half-thawed mirror-still glacial lake whose dark glassy surface reflects undulating curtains of luminous green sky light while delicate crystalline snow dust drifts low across the icy shore. Crisp indigo moonlight highlights rough snow crusts and translucent blue ice shelves along the foreground edge. The camera glides slowly forward at a low altitude over the shimmering water, gradually tilting upward to center the billowing celestial ribbons across the star-filled sky. Clean stereo natural audio features the hushed sweep of cold polar air and faint distant sub-ice groaning resonance, accompanied by a slow minimalist synth shimmer pad with zero human voices.

#### 模板 LTX-02：微距黑金表盘/珠宝折射光（Single-Shot 商业空镜）
> **Prompt (EN, Present Tense, 1 Flowing Paragraph)**：
> An ultra-sharp 100mm macro close-up frames a faceted obsidian crystal prism resting on matte brushed dark titanium inside a pitch-black luxury studio. Controlled warm champagne-gold key lighting sweeps smoothly from left to right across the polished bevel edges, igniting razor-thin specular glints and soft amber caustic refractions onto the fine metallic grain below. Tiny luminous golden dust motes float lazily through the narrow volumetric light beam in slow motion. Mounted on a precision motorized slider, the camera executes an imperceptibly slow clockwise micro-arc around the prism while holding crisp focus on the gleaming center facet. Subtle pristine studio air tone accompanies a soft crystalline glass-harp shimmer chord that resonates gently without any speech or percussion.

---

### 2. LTX 2.5 Multi-Shot 多镜头精准切镜模板（Explicit Named Cuts）

LTX-2.5 独有能力：在一条 prompt 内使用明确剪辑术语（`Hard cut to`, `Match cut to`, `Smooth dissolve to`）串接 `2–3` 个空间连贯空镜，并声明音频延续性（`Audio continuity`）。

#### 模板 LTX-M01：赛博雨夜三连空镜剪辑（10s Multi-Shot）
```text
[Shot 1 — 0s to 3.5s] High-angle aerial establishing shot looking straight down at a deserted rain-drenched futuristic intersection at night. Wet obsidian asphalt mirrors abstract electric-cyan and burnt-amber light grids from surrounding glass towers as dense mist drifts slowly between rooftops. The drone camera descends steadily toward the glistening street surface. Audio: steady nocturnal rain wash and low distant urban transformer hum, zero voices.

Hard cut to:

[Shot 2 — 3.5s to 7.0s] Low-angle macro ground-level shot centimeters above a dark rain puddle along the exact same wet curb. Heavy raindrops strike the mirror-like water surface in crisp slow-motion ripples, distorting the reflected neon amber and cyan light bars into shimmering liquid geometry. The camera holds completely locked on a tripod with razor-shallow depth of field. Audio continuity: the distant rain immediately shifts to crisp close-up water splash transients while the low urban hum remains underneath.

Match cut to:

[Shot 3 — 7.0s to 10.0s] Smooth lateral tracking shot moving right along a sleek rain-streaked glass skybridge corridor bathed in matching cyan-and-amber backlight. Raindrops slide diagonally down the panoramic glass panes against blurred towering city lights outside. The camera glides at constant calm velocity into deep symmetrical corridor perspective. Audio continuity: rain sound softens into muffled interior glass pattering as a deep pulsing analog synth bass swells gently to close the sequence.
```

---

## 三、H3 与 LTX 声画工程联动最佳实践（Hybrid Workflow）

1. **首帧定锚原则**：优先用 Nano Banana Pro 或 Flux 生成高质量 `16:9` / `9:16` 首帧空镜底图（无文字、无人物），再送入 **H3 I2VA / FL2VA** 或 **LTX-2.5 I2V** 驱动动态，成片稳定性比纯 T2V 提升 `3–5` 倍。
2. **本地 MPS 显存防爆口诀**：Apple Silicon 统一内存设备跑 H3 / LTX 时，先用 `832×480`（或 `480×832`）+ `90` 帧试片确认运镜物理正确，再升档 `1280×704` + `141` 帧精出，最后在后期叠加轻量胶片颗粒（`tex_01..46`）与 3D LUT（`lut_01..60`）即可达到 4K 观感。
3. **音轨替代策略**：H3 / LTX 生成的视频自带音频极适合当**基础拟音参考轨（Guide Track）**；在最终剪辑混音时，可将原视频音轨拉低至 `-14 dB ~ -18 dB` 保留画面同步细微动态，再叠加本库 48kHz 无损 `amb_01..70`（环境铺底）、`bgm_69..80`（Full-Mix/Underbed 双版本）和精准卡点 `sfx_01..240`。
