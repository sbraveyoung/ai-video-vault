# Vault 13 — 都市医院、法庭等日常无人物空镜导演手册
# Everyday Unoccupied Interior Directing Playbook: Urban, Hospital, Courtroom, Office, Apartment, Train & Jet Sets

> **定位 / Scope**：日常现代戏（都市商战、医疗悬疑、律政庭审、职场博弈、都市情感、高端差旅）的空镜极易拍出“样板间廉价感”或“AI 塑料感”。本手册系统拆解 **7 大高频日常无人空镜空间**的布光光比、摄影机机位高度、焦段透视、**“无人物叙事道具调度（Prop-Only Storytelling）”**与负向纯净约束，配合本资产库真实 LUT 与声景素材即插即用。

---

## 一、七大日常无人空镜空间电影级光学参数矩阵（Optical & Lighting Matrix）

| 空间类型 / Empty Set | 推荐机位高度 (Camera Height) | 主力焦段 (Focal Length) | 关键光比 (Key:Fill Ratio) | 主辅色温差 (Kelvin Split) | 本库推荐 LUT | 本库推荐底噪 (`amb_`) |
|---|---|---|---|---|---|---|
| **医院病房与走廊 (Hospital)** | `1.35m` 临床冷静水平轴 | `28mm / 35mm` 定焦 | `3:1` 柔光箱顶光 + 暗部微青 | 顶灯 `5200K`（微偏绿 `+4G`）vs 监护仪青光 `6800K` | `lut_03` / `lut_54` | `amb_64` / `amb_55` |
| **庄严法庭与证据台 (Courtroom)** | `1.15m` 略低仰拍彰显威严 | `24mm` 对称广角 / `50mm` | `4:1` 侧顶柱光 + 护墙板落影 | 顶窗冷天光 `5600K` vs 核桃木台灯 `3200K` | `lut_09` / `lut_35` | `amb_57` / `amb_70` |
| **现代公寓与阳台厨房 (Apartment)** | `1.20m` 生活平视 / `0.9m` 桌沿 | `35mm / 50mm f/1.8` | `4:1`（日景自然窗光）/ `6:1`（夜景） | 窗外暮蓝 `6500K` vs 落地灯 `2700K` | `lut_16` / `lut_51` | `amb_27` / `amb_66` |
| **商务办公与服务器机房 (Office/Server)** | `1.40m` 建筑中轴线 | `21mm / 28mm` 移轴感 | `5:1` 几何百叶条光 / `8:1` 机柜蓝光 | 玻璃幕墙天光 `5800K` vs LED 阵光 `6200K` | `lut_35` / `lut_18` | `amb_55` / `amb_38` |
| **禅意茶室与实木书房 (Zen/Study)** | `0.85m` 席地低机位 | `50mm / 85mm` 柔和压缩 | `5:1` 障子纸柔散射侧光 | 窗棂散射光 `4800K` vs 炭火暖光 `2400K` | `lut_48` / `lut_02` | `amb_18` / `amb_65` |
| **高铁车厢与深夜地铁 (Rail/Subway)** | `1.30m` 过道对称消失点 | `24mm` 广角（增强速度感） | `6:1` 顶灯阵列周期闪烁 | 车厢荧光 `4600K` vs 窗外隧道钠灯 `2800K` | `lut_01` / `lut_47` | `amb_68` / `amb_56` |
| **私人公务机与跑道 (Private Jet)** | `1.05m` 舱内舷窗轴线 | `28mm / 35mm` 变形宽银幕 | `4:1` 舷窗硬光切片 + 顶棚灯带 | 舱外高空流金 `3400K` vs 舱内米白 `4200K` | `lut_11` / `lut_50` | `amb_19` / `amb_64` |

---

## 二、核心导演心法：无人物空间的“在场感”道具叙事（Prop Storytelling Without Occupants）

空镜之所以有故事张力，靠的不是空荡荡的毛坯样板间，而是**“刚发生过某件事、空间仍残留物理余温”**的静物线索链。严禁在画面中出现任何人物、侧脸、手部、剪影或活体宠物，完全通过以下四类物理状态传递情绪：

### 1. 热力学与流体痕迹（Thermodynamic & Fluid Traces）
- **医院场景**：静脉滴注袋仍在规律滴落的透明液珠、不锈钢器械托盘上未完全蒸发的一层极薄消毒酒精水雾、心电监护屏平稳跳动的绿色波形（配 `sfx_73_心电图警报嘀声_ECGMonitorBeep.wav`）。
- **茶室与公寓**：紫砂壶嘴袅袅升起的细薄白汽（空气动力学上升轨迹）、玻璃杯壁向下滑落的冷凝水珠、红木桌面上留下的半圆水渍光环。
- **商务与法庭**：刚合上却仍夹着黄铜书签的厚重卷宗、黑曜石会议桌上微微发散冷光的未锁屏无字数据折线图平板。

### 2. 几何微失衡法则（Asymmetric Disruption Rule）
完全笔直对齐的家具像房地产效果图；让 **1–2 件道具轻微偏移 `8°–15°`**，瞬间激活戏剧悬念：
- **法庭原告/辩方桌**：整齐摆放的深绿真皮案卷旁，一只黄铜木槌以 `12°` 斜角静置于红木底座边缘，一支钢笔略微滚离文件夹中线。
- **总裁办公室**：十把黑色真皮会议椅中，唯独正对落地窗的首席椅向外侧偏转 `15°`，桌面留有一份拆封的牛皮纸无字档案袋与半杯冷茶。
- **空荡高铁车厢**：靠窗折叠小桌板处于放平状态，上面静置一枚机械怀表与折叠报纸边缘，窗外城市霓虹高速拖影掠过桌面。

### 3. 光影切割与空间纵深（Architectural Light Slicing）
- **百叶窗条纹光（Venetian Blind Slats）**：在医院百叶隔断、律所办公室与夜间公寓中，将硬聚光置于窗外 `35°–45°` 侧逆角度，在墙面与地板投影出高对比平行光栅（英文触发词：`hard afternoon sunlight slicing through aluminum venetian blinds, crisp parallel light stripes across polished terrazzo floor`）。
- **门缝溢光（Door-Gap Spill）**：适用于医疗抢救室门外、深夜法庭走廊与公寓玄关——主空间压暗至 `-2.5 EV`，仅靠半掩玻璃磨砂门缝透出窄条冷青或暖钨丝光柱，拉满电影级悬疑纵深。

---

## 三、分场景导演实战配方（4 套高频空镜拆解）

### 配方 A：深夜空荡医院走廊与重症监护室外景（Medical Suspense）
- **构图法则**：单点透视对称构图，机位低至 `1.30m`，使用 `28mm` 广角锁定尽头一盏轻微闪烁的冷白灯管；前景左侧用磨砂玻璃观察窗边缘做虚化遮挡，制造窥视感。
- **曝光与色彩**：暗部压至 `IRE 10–15`，绿色荧光管偏青调（`Tint +6`），高光严格控制在 `IRE 85` 以下防死白；后期套用 `lut_54_悬疑低饱和橄榄灰调_SuspenseMutedOliveGrey.cube`（强度 `65%`）。
- **声音设计**：底噪 `amb_64`（`-28 LUFS`）叠加极轻远场冷气嗡鸣，每 `1.8s` 叠加经 1200Hz 带通滤波模拟隔门衰减的 `sfx_73` 心电监护滴声。

### 配方 B：庄严无席法庭中轴对称空镜（Legal Drama）
- **构图法则**：`24mm` 建筑平拍，审判席高台居中，两侧深胡桃木护墙板与铜质台灯形成严谨对称；高窗斜射的柱状天光穿过浮尘落在红木法槌底座上。
- **光比控制**：高窗硬光与室内暗部形成 `4:1` 立体雕塑感，台灯局部点亮 `3200K` 暖黄油润高光，强化红木与黄铜纹理对比。
- **后期配色**：套用 `lut_35_高级灰黑金商务_ExecutiveGreyBlackGold.cube`（强度 `55%`）或 `lut_09`（强度 `50%`），配合 `sfx_216_檀木印章落纸沉稳盖印_WoodSealStampThud.wav` 锚定转场落点。

### 配方 C：凌晨金融区空办公楼与服务器机房（Corporate Thriller）
- **构图法则**：玻璃幕墙办公室以 `35mm` 斜 `30°` 构图，将城市雨夜霓虹Bokeh反射在空旷会议长桌上；机房走廊则采用 `21mm` 低机位（`0.95m`），让对称排布的黑色机柜与指示灯形成深邃科技隧道。
- **防塑料感秘籍**：在提示词中必须指定玻璃微划痕、拉丝阳极氧化铝、防静电地板接缝、落地窗雨水挂珠等“微瑕疵”物理词汇（`micro-scratches on brushed anodized aluminum, rain streaks on floor-to-ceiling curtain glass`）。

### 配方 D：私人公务机巡航舷窗与云海暮色（Luxury Travel）
- **构图法则**：`35mm` 沿米白色菱格真皮座椅靠背滑移推进，将焦点顺畅过渡至椭圆形舷窗外的金色云海与翼梢反光；桌台静置水晶杯与未拆封皮质文件夹。
- **配光逻辑**：以舷窗外 `3400K` 日落硬光作为主光横扫过真皮纹理与胡桃木饰板，舱顶隐形漫反射灯带做 `1/4` 软补光，套用 `lut_11` 或 `lut_50`（强度 `50%`）。

---

## 四、严格纯净负面提示词纪律（Strict Clean-Set Negative Protocol）

所有日常室内空镜在提交生图或生视频引擎前，必须同时执行**正向空间锁定**与**负向双重阻断**：

1. **正向措辞铁律**：在英文主提示词中不出现任何职业名词（严禁写“空无一人的医生办公室”中的 `doctor`、“空法官席”中的 `judge`、“无乘客车厢”中的 `passenger`——AI 词向量会因出现该词反向生成出对应角色！）。正确写法应全部替换为建筑与器物词：`empty clinical consultation room`、`unoccupied mahogany judicial bench`、`deserted luxury rail cabin`。
2. **标准负向拦截串（复制至 Negative Prompt 字段）**：
```text
people, person, human, face, hands, fingers, silhouette, shadow of a person, crowd,
doctor, nurse, patient, judge, lawyer, passenger, pilot, staff, pedestrian,
animal, pet, dog, cat, bird, cartoon, mascot, anime character, mannequin, statue,
readable text, letters, numbers, brand logo, watermark, hospital signage, exit sign,
UI overlay, subtitles, plastic 3D render look, warped architecture, bent straight lines
```
3. **FFmpeg 后期建筑直线畸变微校与胶片质感封装参考**：
```bash
/opt/homebrew/bin/ffmpeg -i raw_interior.mp4 \
  -vf "lenscorrection=k1=-0.015:k2=0.002,lut3d='06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_35_高级灰黑金商务_ExecutiveGreyBlackGold.cube',noise=alls=4:allf=t+u" \
  -c:v libx264 -crf 17 -pix_fmt yuv420p graded_interior_master.mp4
```
