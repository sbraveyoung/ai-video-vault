# 通用自然空镜 AI 生图与图生视频（I2V）运镜提示词库

本手册专为 **100% 无人物、无文字、可跨题材无限复用** 的自然风光、空建筑空间与抽象微距质感素材编写，覆盖本素材包 `01_images_图片素材/nature_scenery_自然风光与通用空镜/`（`nat_01`–`nat_64`）及对应动态空镜（`broll_01`–`broll_32`），可直接用于 **Seedance 2.0 / MiniMax H3 / Wan 2.5 / LTX-2 / ComfyUI / Midjourney / Nano Banana Pro**。

---

## 一、高复用「无人空镜」AI 生图万能公式

一套可长期跨项目复用的通用底图，核心原则是 **干净构图、明确光影主方向、充足留白区、零人物零文字干扰**。

```text
[画幅与机位景别] + [核心环境主体与材质细节] + [光线时刻与大气媒介] + [色彩基调与胶片质感] + [无人物/无文字红线约束]
```

### 1. 五大核心模块词库（中英双语对照）

| 模块 | 中文方向 | 推荐英文提示词片段（可直接拼接） |
|---|---|---|
| **机位与画幅** | 竖屏史诗广角 / 横屏纪录片 / 航拍俯视 / 极致微距 | `vertical 9:16 composition` / `horizontal 16:9 widescreen cinema still` / `high-angle aerial drone view` / `ultra-sharp macro photography, shallow depth of field` |
| **自然大气媒介** | 丁达尔光束 / 翻涌云海 / 晨雾微雨 / 焦散波纹 | `volumetric Tyndall sunbeams` / `rolling sea of white clouds` / `drifting silver valley mist` / `luminous water caustic light networks` |
| **建筑与抽象材质** | 极简白墙光影 / 液态流金丝绸 / 黑金大理石 / 青绿宣纸水墨 | `minimalist white plaster gallery wall with geometric skylight shadows` / `flowing liquid champagne-gold obsidian silk folds` / `Nero Portoro obsidian marble with shimmering gold veins` / `Song Dynasty malachite blue-green ink wash on cream Xuan paper` |
| **影调与镜头质感** | 中画幅电影感 / 蓝调时刻 / 黄金日落 / IMAX 纪录片 | `shot on medium format cinema camera, natural film grain` / `quiet blue-hour dawn` / `warm low-angle golden hour backlighting` / `National Geographic IMAX documentary clarity` |
| **零污染硬约束** | **必加底线词**（防 AI 自行加人加字） | `strictly no people, no humans, no faces, no animals, no cars, no brand logos, no text, no calligraphy, no watermark` |

---

## 二、图生视频（I2V / Ref2VA）运镜与自然物理动态提示词库

将本包 `nat_01`–`nat_64` 静帧作为首帧输入视频模型时，**严禁在 5 秒镜头里叠加过多镜头动作**，建议遵循「**1 个主运镜 + 2 个细腻环境微动态**」原则：

| 镜头类型 | 英文 I2V 运镜核心词 | 适用底图示例（本包现成） | 避坑提醒 |
|---|---|---|---|
| **缓慢推进（Dolly In）** | `Slow smooth cinematic dolly-in, locked horizon, steady gimbal motion` | `nat_02` 迷雾森林、`nat_15` 翡翠竹海、`nat_33` 未来走廊 | 速度写 `very slow / gentle`，避免畸变拉伸 |
| **航拍滑行（Aerial Glide）** | `Gentle forward aerial drone glide high above the terrain, steady horizon` | `nat_01` 日照金山、`nat_03` 海岸悬崖、`nat_24` 云端日出、`nat_42` 高山茶园、`nat_53` 盘山公路 | 避免写 `fast FPV`，稳态推进更显高级 |
| **固定机位延时感（Static Time-lapse）** | `Locked-off static tripod shot, clouds/mist/water flowing gracefully in real time` | `nat_06` 极光雪原、`nat_09` 镜面盐湖、`nat_19` 跨海大桥光轨、`nat_41` 挪威峡湾 | 固定镜头最稳定，后期剪映叠加 3%–5% 缓慢缩放即可出大片感 |
| **微距呼吸推焦（Macro Rack Focus）** | `Subtle micro push-in with dreamy shallow depth of field, delicate light shimmer` | `nat_13` 雨夜车窗散景、`nat_36` 液态流金丝绸、`nat_39` 翠叶露珠、`nat_45` 枫叶雨滴 | 控制幅度极小，重点让光斑/水珠反光流动 |
| **大气粒子与水流动态** | `Soft volumetric sunbeams shimmering, swirling ground mist drifting slowly, ripples gliding across water` | `nat_04` 深山飞瀑、`nat_07` 江南烟雨、`nat_21` 桂林喀斯特、`nat_47` 荧光溶洞 | 把动态写在「雾、浪、叶、云、光」上，山体建筑保持稳固 |

---

## 三、12 组一键出片「底图 + I2V 提示词 + 特效 + LUT + 环境音」黄金组合表

以下组合均 **严格对应本素材包内现有文件**，在剪映/PR 中直接叠加即可 10 秒成片：

| 场景主题 | 绑定本包底图 | I2V 运镜提示词（直接复制） | 叠层 VFX（滤色） | 推荐调色 LUT | 绑定环境底噪 |
|---|---|---|---|---|---|
| **1. 史诗励志日出** | `nat_01_日照金山云海翻涌_9x16.png` | `Slow aerial push-in toward glowing golden alpine peaks, sea of white clouds rolling gently below, warm sunrise light rays shifting` | `anim_02_流光金色粒子` + `anim_10_丁达尔体积光束` | `lut_05_自然风光落日流金` | `amb_06_高山峡谷凛冽寒风` |
| **2. 治愈森林清晨** | `nat_02_迷雾森林丁达尔晨光_9x16.png` | `Gentle slow dolly forward along mossy pine forest, golden sunbeams swaying softly, translucent forest mist drifting across ferns` | `anim_10_丁达尔体积光束` + `anim_30_微尘浮游阳光粒子` | `lut_06_森系雨林苍翠胶片` | `amb_01_山林清脆鸟鸣与微风树叶` |
| **3. 江南烟雨国风** | `nat_07_江南烟雨石桥水巷空镜_16x9.png` | `Static poetic cinema shot, fine rain ripples spreading continuously across calm jade canal, willow branches swaying lightly in misty breeze` | `anim_07_真实斜风细雨` + `anim_11_地面缭绕流动白雾` | `lut_12_江南水墨青灰低饱和` | `amb_02_温柔细雨淅沥环境音` |
| **4. 古风红墙飞雪** | `nat_14_古风朱红宫墙飞雪空镜_9x16.png` | `Slow steady tilt down across vermilion palace wall and snow-dusted roof eaves, delicate white snowflakes drifting diagonally in cold air` | `anim_08_唯美漫天飘雪景深雪花` | `lut_02_古风仙侠温润胶片` | `amb_11_暴风雪凛冽呼啸风声` |
| **5. 丝路大漠孤烟** | `nat_05_大漠孤烟金色沙丘落日_9x16.png` | `Slow cinematic side tracking shot along golden desert dune crest at sunset, fine sand grains drifting gently off sharp wind ripples` | `anim_12_火星余烬飞舞`（降不透明度 35%） | `lut_17_大漠敦煌暖金赭石` | `amb_13_荒漠戈壁风沙吹拂` |
| **6. 深海蓝洞秘境** | `nat_12_海底珊瑚阳光折射空镜_16x9.png` | `Weightless slow underwater camera drift gliding over colorful coral reef, shimmering golden caustic sun rays dancing through deep blue water` | `anim_19_水下阳光焦散波纹光影` | `lut_18_深海静谧冷蓝` | `amb_12_深海水下低频暗流` |
| **7. 日系清新春日** | `nat_10_樱花纷飞古道春光空镜_9x16.png` | `Gentle dreamy push-in down cherry blossom canopy path, pale pink petals drifting lazily through warm afternoon sunlight` | `anim_09_古风粉色樱花花瓣飘落` | `lut_20_春日樱粉柔光` / `lut_16_日系富士清新胶片` | `amb_14_清晨草甸微风虫鸣` |
| **8. 都市雨夜情绪** | `nat_13_雨夜车窗霓虹散景微距_9x16.png` | `Locked macro close-up on wet glass window at night, fresh raindrops rolling slowly down the pane while warm amber and cyan city bokeh glows softly` | `anim_38_柔和雨滴镜头水珠反光` | `lut_07_赛博夜景霓虹增强` | `amb_02_温柔细雨淅沥环境音` |
| **9. 黑金奢华片头** | `nat_36_微距液态流金丝绸质感背景_9x16.png` | `Ultra-smooth macro slow motion, liquid champagne-gold and obsidian satin fabric undulating gracefully with gliding metallic specular highlights` | `anim_25_电影宽幅金色边框流光` | `lut_11_黑金奢华商业质感` | `amb_19_高空云端气流呼啸`（低电平铺底） |
| **10. 宇宙科普星云** | `nat_40_深邃星空紫蓝星云抽象背景_9x16.png` | `Slow hypnotic deep-space forward drift through luminous violet and teal nebula clouds, distant stars twinkling subtly in crisp cosmos` | `anim_22_梦幻紫蓝星尘上升微粒` | `lut_14_赛博紫青高饱和夜景` | `amb_12_深海水下低频暗流` |
| **11. 纪实冷峻黑滩** | `nat_43_冰岛黑沙滩白浪玄武岩_9x16.png` | `Steady moody wide shot on volcanic black sand beach, lacy white ocean surf rolling slowly in and receding across glossy wet sand under drifting mist` | `anim_11_地面缭绕流动白雾` | `lut_19_黑白高反差纪实` | `amb_03_海岸浪花拍岸循环` |
| **12. 极简知识留白** | `nat_35_极简光影美术馆白墙展厅_16x9.png` | `Imperceptibly slow lateral slide across minimalist concrete gallery wall, crisp diagonal skylight sunbeam shifting gradually across smooth surface` | `anim_30_微尘浮游阳光粒子` | `lut_15_高调清新奶油治愈风` | `amb_18_静谧茶室沸水咕嘟声` |

---

## 四、AI 空镜生图与图生视频高频排错速查

1. **画面意外出现路人、飞鸟或杂乱文字**：检查提示词中是否写了 `bustling`、`street signs`、`temple plaque`、`calligraphy`、`village life` 等隐含人类活动的词；一律替换为 `completely empty`、`uninhabited wilderness`、`blank scrolls`、`no signage`。
2. **图生视频主体形变或地平线歪斜**：把运镜词简化为 `steady locked horizon, subtle 5% slow push-in`，避免同时要求 `orbit + zoom + tilt`。
3. **无 AI 视频额度时的零成本平替方案**：直接把本包 1080p 高清 `nat_*.png` 拖入剪映/PR，关键帧做 **100% → 108% 缓速推进** + 叠加本包 `anim_02`–`anim_40`（滤色）+ `lut_01`–`lut_20` + `amb_01`–`amb_20`，即可得到与 `08_broll_videos_动态自然空镜视频/` 同等级的 60fps 电影动态空镜。
