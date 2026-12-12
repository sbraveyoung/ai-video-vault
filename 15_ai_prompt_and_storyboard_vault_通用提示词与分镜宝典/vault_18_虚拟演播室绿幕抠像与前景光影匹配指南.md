# Vault 18 — 虚拟演播室绿幕抠像与前景光影匹配指南
# Virtual Studio Green-Screen Keying & Foreground Lighting Matching Engineering Guide

> **定位 / Scope**：把实拍微距产品、玻璃器皿、工业硬件模型、演播桌面道具或建筑微缩实景（Foreground Plate）通过绿幕/蓝幕抠像，无缝合成进 AI 生成的高级虚拟演播室或宏大建筑空镜底图（Background Plate）时，穿帮往往不是因为“没抠干净”，而是因为**主辅光角度打架、溢绿未清、黑位脱节、景深焦段不匹配与接触阴影缺失**。本手册提供影视级光学匹配公式、抠像去溢色节点流水线与 FFmpeg / DaVinci 实战参数。

---

## 一、主光、辅光与轮廓光角度几何匹配铁律（Key / Fill / Rim Angle Matching）

在把前景实拍静物/道具放进虚拟背景板前，**先拆解背景板的三维光源拓扑**，再在绿幕棚内按完全一致的方位角与仰角复刻布光：

| 光源要素 / Lighting Axis | 背景底图反推诊断法 | 绿幕棚前景复刻规范 | 误差容忍度 |
|---|---|---|---|
| **主光方位角 (Key Azimuth)** | 观察背景柱体/窗框阴影方向，逆推主光入射角度（如右前 `45°`） | 前景主光灯架角度必须与背景完全同侧，色温差控制在 `±200K` 内 | 严禁左右反侧（`±10°` 内） |
| **主光仰角 (Key Elevation)** | 测算背景物体影长与高度比（`tan(θ) = H / L`） | 还原对应灯位高度；影长 `2x` 物高时灯位仰角约 `26°` | `±8°` |
| **光源软硬度 (Key Quality)** | 看背景投影边缘羽化宽度（锐利太阳光 vs 阴天漫射窗光） | 硬光背景用菲涅尔聚光灯；柔光背景加装 `120cm` 八角柔光箱或双层柔光布 | 必须匹配边缘衰减梯度 |
| **暗部辅光色偏 (Ambient Fill)** | 吸管采样背景阴影区 RGB（如雨夜偏青 `#152532`、暖室偏琥珀 `#241B14`） | 前景暗侧用对应色片微弱补光，或放黑色吸光旗板压出同比例暗度（`4:1` 或 `6:1`） | 避免前景暗部发灰发白 |
| **分离轮廓光 (Rim / Backlight)** | 观察背景是否存在大面积落地窗、霓虹灯带或演播室灯箱 | 从前景侧后方 `135°–150°` 打一条与背景同色温的窄轮廓光，同时物理压制绿幕边缘反光 | 不可过曝形成假白边 |

### 绿幕布光隔离红线（Chroma Screen Separation）
1. **安全离幕距**：前景实体道具距离绿幕表面至少 **`2.5m – 3.5m`**，彻底杜绝绿幕反光大面积污染前景玻璃与金属表面。
2. **绿幕独立均匀曝光**：使用两盏对称柔光灯单独照亮绿幕，用示波器（Waveform）确认全屏亮度平坦落在 **`42–50 IRE`**（绿色通道比红蓝高约 `20–25 IRE`），严禁把绿幕打过曝（`>65 IRE` 会造成灾难性全棚溢绿）。

---

## 二、分层抠像与专业溢色抑制管线（Keying & Spill Suppression Pipeline）

**核心工程原则：永远把「核心遮罩（Core Matte）」、「边缘细节遮罩（Edge Matte）」与「去溢色画面（Despill Plate）」拆成独立分支处理，绝不用单一键控器硬拉到底！**

```text
原始绿幕素材 (4:2:2 10-bit Log/Rec.709)
  ├── 分支 A [Core Matte]  ：强力收缩 Alpha 1–2px，彻底清零主体内部半透明孔洞
  ├── 分支 B [Edge Matte]  ：温和抠像，专门保留玻璃半透明折射、薄雾、金属细丝软边缘
  ├── 分支 C [Despill RGB] ：将溢出绿色像素替换为背景平均色相/中性灰（保持亮度不变！）
  └── 合并 Alpha (Max/Add) + 边缘光包裹 (Light Wrap 4–8% 亮度融合) → 叠合至虚拟背景板
```

### 溢色抑制（Spill Suppression）数学法则
- **普通去绿的致命错误**：直接降绿色饱和度会让玻璃边缘与银色金属变成发黑的紫灰色（Magenta Cast）。
- **亮度守恒去绿公式**：`G_clean = min(G, (R + B) * 0.5)`，并把被削减掉的差值 `ΔG = G - G_clean` 按 `0.35–0.50` 系数重新加回亮度或混入背景局部色温（Background Color Spill Replacement），让透明容器边缘自然呈现虚拟演播室的冷青或暖金色折射！

---

## 三、黑位、对比度、胶片颗粒与焦段景深四维融合（Optical Integration）

抠像完成后，决定是否达到“肉眼无法分辨实拍与虚拟”的关键是最后四项微米级物理校准：

### 1. 黑位对齐（Black-Level Matching）
- 在示波器 Parade 视图下关闭饱和度，单独比对前景最暗影区与背景同等距离暗区的 **R / G / B 底层基线**。
- 若背景因大气透视（Aerial Perspective）或胶片抬黑（Lifted Blacks）处于 `IRE 6` 且微偏青（`R:14, G:19, B:23`），而前景黑位死压在 `IRE 0`（`0,0,0`），合成图会立刻呈现“剪贴纸板悬浮感”。必须抬升前景 Lift 曲线精确锁齐背景黑位三通道数值。

### 2. 焦段透视与景深散景匹配（Focal Length & DoF Matching）
- **透视一致**：前景实拍用 `50mm` 镜头拍摄桌面硬件，虚拟演播室背景生成提示词也必须使用 `50mm` 对应视场角（切忌用 `16mm` 超广角畸变背景去配 `85mm` 压缩前景）。
- **物理透镜散景（Lens Blur）**：对清晰生成的 AI 虚拟背景图叠加真实的光学焦外虚化（`Camera Lens Blur`，六边形/圆形光圈叶型），按景深公式设定虚化半径：
  - 前景距镜头 `1.2m`、演播室后墙距镜头 `4.5m`、`50mm f/2.8` → 背景施以 `8–14 px` 柔和光学散景，并在高光灯带处产生真实光斑（Specular Bloom）。

### 3. 接触阴影与地面反射（Contact Shadow & Shadow Catcher）
- 没有任何物体能悬浮在演播桌上！务必构建 **双层阴影**：
  1. **接触暗影（Ambient Occlusion Contact Shadow）**：紧贴物体底座 `0–6 px` 的极深锐利暗缝（不透明度 `75–90%`）；
  2. **定向投影（Directional Cast Shadow）**：沿主光反方向拉出柔和羽化的半透明投影（混合模式 `Multiply`，不透明度 `35–55%`，色相取背景暗部冷暖色而非纯黑）。
- 若虚拟台面为黑曜石、大理石或烤漆演播桌，须将前景垂直翻转做 **菲涅尔衰减倒影（Fresnel Reflection）**：近端清晰、远端线性渐变透明并叠加 `2–4 px` 高斯模糊。

### 4. 统一最终胶片颗粒与色散（Unified Grain & LUT Marriage）
- 前景实拍传感器的噪点与 AI 背景的无噪点平滑画面会产生明显质感割裂。
- **标准终合顺序**：先对前景微调降噪，再把前景与背景合并为单一复合轨，最后**整屏统一套用 1 层 LUT（如 `lut_22` 或 `lut_35`）+ 1 层全局有机细微胶片颗粒（Noise Strength `2–4%`）**，用共同的“光学胶片皮肤”把两层彻底焊死。

---

## 四、FFmpeg 快速绿幕抠像 + 去溢色 + 边缘光包裹自动化原型

适用于自动化批量测试道具透明层与虚拟演播室背景板融合度（正式精修推荐 DaVinci Fusion / Nuke）：

```bash
/opt/homebrew/bin/ffmpeg \
  -i virtual_studio_bg_1080p.mp4 -i fg_prop_greenscreen.mp4 \
  -filter_complex "\
[0:v]gblur=sigma=3.2,format=rgba[bg];\
[1:v]chromakey=color=0x16B83E:similarity=0.14:blend=0.06,despill=type=green:mix=0.45:expand=0.1,format=rgba[fg_key];\
[bg][fg_key]overlay=(W-w)/2:(H-h)/2:shortest=1,\
lut3d='06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_35_高级灰黑金商务_ExecutiveGreyBlackGold.cube',\
noise=alls=3:allf=t+u,format=yuv420p[out]" \
  -map "[out]" -c:v libx264 -crf 16 -pix_fmt yuv420p virtual_studio_composite_test.mp4
```
