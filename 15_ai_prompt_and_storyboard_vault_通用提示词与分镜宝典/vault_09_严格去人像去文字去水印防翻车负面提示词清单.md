# Vault 09 — 严格去人像、去文字、去水印防翻车负面提示词清单
# Strict Zero-People, Zero-Text, Zero-Watermark & Anti-Artifact Negative Prompt & Constraint Guide

> **定位 / Scope**：通用视觉资产库与商用空镜生产线最致命的三类废片根因：**（1）意外闯入畸形路人/剪影/肢体；（2）招牌/字幕/乱码水印污染画面；（3）AI 塑料光泽、镜头果冻畸变与帧间闪烁**。本清单提供跨 **Nano Banana Pro、Flux、Veo 3.1、Seedance 2.0、MiniMax H3、LTX-2.5** 六大引擎的分级负向词包、正向替代话术（应对不支持负向栏的模型）以及自动化验收红线。

---

## 一、两大阵营防翻车机制的本质差异

许多创作者把 Stable Diffusion 时代的负向词原封不动贴进现代模型，结果反而触发“**粉红大象效应（Pink Elephant Paradox）**”——越强调 `no people, no text`，模型注意力反而把“人”和“字”画进画面！

| 模型引擎 / Engine | 是否支持独立 Negative Prompt | 正确清洗策略 / Best Practice |
|---|---|---|
| **Nano Banana Pro (Gemini 3 Pro)** | 不支持独立栏（纯正向指令解析） | **绝不在正文堆砌 `no face, no man, no woman`**；改为肯定式空间状态词：`completely uninhabited landscape, deserted pristine architecture, blank weathered timber surfaces, spotless unbranded glass` |
| **Flux (Dev / Pro / Schnell / Klein)** | 低 Guidance (`2.5–3.5`) 下负向槽权重极弱 | 90% 靠正向洁净场景句（`empty untouched wilderness, clean blank signage-free facades`），10% 配合 ComfyUI CFG 负向微调 |
| **LTX-Video 2.3 / 2.5 / Wan / ComfyUI** | 原生强支持独立 Negative Prompt 槽 | **正向纯净描述 + 独立精炼 Negative Prompt 模块组合**（见下文分级词包） |
| **MiniMax H3 / Veo 3.1 / Seedance 2.0** | 部分界面支持负向词，主槽靠自然语言约束 | 正向锁定无人物物理世界 + 末尾一句简洁环境声明（`completely empty environment with zero people, zero signage, zero human voices`） |

---

## 二、五大模块化独立 Negative Prompt 精准词包（可直接拷贝至负向栏）

适用于 **ComfyUI（LTX-2.3/2.5、Wan、SDXL、Flux CFG>1）** 及所有支持负向提示词参数的平台，按需组合粘贴：

### 模块 N1：绝对去人像 / 去肢体 / 去剪影（Strict Zero-Human Block）
```text
people, person, human, portrait, face, head, silhouette, crowd, pedestrian, tourist, hiker, worker, figure, body, hands, fingers, arm, legs, shadow of a person, statue of human, mannequin, reflection of person, driver, cyclist, swimmer, boat passenger, human eyes, skin texture
```

### 模块 N2：绝对去文字 / 去乱码招牌 / 去水印（Strict Zero-Text & Zero-Watermark Block）
```text
text, letters, typography, calligraphy, chinese characters, kanji, alphabet, numbers, watermark, logo, brand name, signature, stamp, subtitle, caption, UI overlay, timecode, date stamp, neon sign text, billboard, street sign, license plate, shop signboard, banner lettering, QR code, frame border, letterbox bars
```

### 模块 N3：绝对去声音人声与杂音（Audio/Multimodal Negative Block — H3 / Veo / LTX）
```text
human voice, speech, talking, dialogue, narration, whispering, singing, vocals, lyrics, choir, crowd chatter, footsteps, laughter, breathing, coughing, siren, harsh microphone clipping, loud static distortion, abrupt audio cut
```

### 模块 N4：视频动态防畸变与防闪烁（Anti-Morphing & Anti-Flicker Video Block）
```text
morphing, melting geometry, flickering, temporal jitter, strobing light, warping horizon, bent straight lines, camera shake, rolling shutter wobble, jelly effect, ghosting, double exposure, crossfade smear, sudden jump cut, teleporting objects, unnatural reverse gravity, frozen static frame, slideshow transitions
```

### 模块 N5：去廉价 CG 塑料感与过度 HDR（Anti-Plastic & Realism Block）
```text
3D render look, plastic gloss, waxy surface, oversaturated neon soup, cheap CGI, video game screenshot, Unreal Engine flat lighting, harsh artificial HDR halo, over-sharpened ringing edges, chromatic aberration overload, blurry muddy midtones, banding artifacts, JPEG compression blocks, cartoon, anime, oil painting, illustration
```

### 终极一键合并版（All-in-One Universal Clean Empty-Shot Negative）
```text
people, person, human, face, hands, silhouette, crowd, pedestrian, figure, text, letters, typography, watermark, logo, signature, subtitle, billboard, signboard, calligraphy, UI overlay, frame border, morphing, flickering, warping, camera shake, ghosting, plastic CGI look, oversaturated HDR, blurry artifacts, compression noise
```

---

## 三、正向“零粉红大象”洁净替代词典（Positive-Only Clean Substitution）

当使用 **Nano Banana Pro / Flux / Veo 3.1** 等更吃正向语义的引擎时，用右列“天然无人无字词”替换左列“高危触发词”：

| 高危隐含词（极易招出人或字！） | 为什么会翻车？ | 安全正向替换词（100% 干净可控） |
|---|---|---|
| `busy Tokyo cyber street` | `busy` 和 `street` 强关联路人、车流与满街汉字灯箱 | `deserted nocturnal futuristic canyon corridor with abstract geometric cyan-amber architectural light bars` |
| `ancient Chinese market alley` | `market` 必然生成摊贩、招牌旗幡与畸形汉字 | `completely uninhabited misty Jiangnan bluestone residential alley, plain whitewashed courtyard walls, uninscribed dark wood eaves` |
| `cozy coffee shop tabletop` | 易招出服务员虚影、咖啡杯 logo 与菜单黑板字 | `minimalist empty warm travertine tabletop bathed in golden afternoon window light, plain unbranded stoneware vessel` |
| `luxury skincare bottle on podium` | 瓶身正面几乎 100% 会生成乱码英文化妆品标签 | `completely empty sculptural travertine studio podium surrounded by shimmering water caustics, clean center staging space` |
| `modern office conference room` | 易出现穿西装开会虚影或墙面大屏乱码图表 | `uninhabited minimalist penthouse obsidian-table interior at golden hour, clean dark smoked-oak architectural walls` |
| `scenic hiking trail / boardwalk` | `hiking` 强触发背影徒步者与景区木牌路标 | `untouched primeval moss-covered forest stream bed with natural boulders and mist-veiled ancient cedars` |
| `neon cyberpunk billboard skyline` | `billboard` 是乱码文字灾难制造机 | `monolithic rain-streaked brutalist glass skyscrapers illuminated by pure horizontal linear LED ribs and atmospheric volumetric haze` |

---

## 四、高危场景专项“防翻车补丁”（Domain-Specific Anti-Glitch Patches）

1. **水面倒影防“幻影人脸/双日”**：
   - 在写湖泊/雨坑倒影时，明确指定反射物为单一几何或气象对象：`mirror-like water surface reflecting only the snow mountain ridge and glowing sunset clouds, clean undisturbed symmetry`。
2. **古建匾额与灯笼防“鬼画符”**：
   - 凡是古建筑牌坊、亭阁、纸灯笼，主动规定表面为纯色材质：`plain translucent ivory oiled-paper lantern with no markings, blank weathered dark cedar lintel beam`。
3. **书房/桌面防“悬空假手与乱码纸张”**：
   - 书房、茶台、工作台空镜切忌出现“正在倒茶 / 正在写字”的动宾动作（否则必然强行塞入畸形手部！），应改为物理惯性状态：`freshly brewed hot tea rising in gentle silver steam from a stationary celadon teapot, blank unrolled textured cream Xuan paper resting flat`。
4. **航拍公路与海岸防“畸形小车/蚂蚁游人”**：
   - 航拍公路、海滩、草原时，务必标明 `completely empty winding mountain asphalt road with zero vehicles`、`pristine untouched black volcanic sand beach with smooth wind ripples and zero footprints`。
5. **AI 视频音轨防“灵异喃喃低语（Gibberish Whispering）”**：
   - MiniMax H3 / Veo 3 在夜间、森林、室内场景有时会自动脑补出诡异的模糊人声低语！预防手段：**明确指定全部物理发声体**（如 `rain tapping clay tiles, wind brushing pine needles, low mechanical refrigerator hum`），并显式追加 `strictly instrumental and environmental acoustics only, complete absence of human presence or vocalization`。

---

## 五、生产入库前自动化质检红线（5-Point Pre-Ingest QA Gate）

任何批量生成的图片或空镜视频进入正式素材库前，必须通过以下五项检查：
1. **边缘扫描（Edge Audit）**：重点检查画面四个角落 `8%` 区域有无截断的半个水印、虚化路人肩影或乱码路牌边角。
2. **镜面/水面复核（Reflection Audit）**：放大检查玻璃幕墙、黑曜石展台、湖面水洼内有无异常畸形倒影。
3. **三帧抽检（Temporal Frame Check）**：视频抽检首帧（`0.1s`）、中帧（`50%`）、尾帧（`dur - 0.1s`），确认无中段突发几何融化、天空色温闪跳或物体凭空闪现。
4. **色域与黑位核验（Range Audit）**：确保 `yuv420p` BT.709 输出无全黑死帧、无过曝白斑（平均亮度 `luma` 处于 `18–235` 健康区间，无异常色带断层）。
5. **音频静音与人声筛查（Audio Audit）**：确认 48kHz 立体声无爆音削波（Peak `≤ -1.0 dBFS`）、有效电平 `RMS > 0.03`，且全程零人声杂质。
