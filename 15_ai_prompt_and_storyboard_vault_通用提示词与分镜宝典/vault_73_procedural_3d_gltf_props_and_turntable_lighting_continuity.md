# Vault 73 — 程序化 3D 道具建模（glTF 2.0）与 360° 旋转展示布光连续性（`05_` + `13_`）
# Procedural 3D Prop Modeling (glTF 2.0) & Turntable Lighting Continuity

> **适用域与合规红线 / Scope & Guardrails**：本手册打通 `05_3d_models_3D模型` **105 套无人物精密硬表面 3D 道具资产（每套均含 `.glb` + `.obj` + `.mtl` + `_preview.png` 共 420 文件）** 与 `13_3d_turntables_3D模型动态旋转视频` **64 条免三维直叠 360° 旋转渲染视频（含黑底 MP4 与 VP9 真透明 WebM）** 的联合运用规范。严格遵守 **`video-character-guard`**：所有 3D 资产均为建筑构件、机械钟表、仪器、宝石、器皿与展台，绝不包含任何三维人物、五官或卡通生物模型。

---

## 一、什么时候直用 `13_` 免渲染旋转层，什么时候导入 `05_` `.glb` 重打光

在短视频与中视频工业管线中，盲目打开 Blender 重渲 3D 会浪费 10 倍时间，但直接硬贴色温不匹配的旋转视频又会显得“抠图悬浮”。双轨决策准则如下：

| 生产需求场景 | 首选通道 | 核心优势与注意事项 | 本库实盘代表资产 |
| :--- | :--- | :--- | :--- |
| **科普要点插画、章节角标、电商快剪（2–5 秒）** | **`13_` 真透明 WebM (`alpha_over`)** | 零 3D 渲染开销，单遍 FFmpeg `-c:v libvpx-vp9` 直叠，支持任意画幅缩放置角 | `13_3d_turntables_3D模型动态旋转视频/turn_49_科幻全息数据魔方360旋转_9x16_1080x1920_透明通道.webm` · `turn_51_古董黄铜袖珍罗盘360旋转_16x9_1920x1080_透明通道.webm` |
| **发光能量体、全息地球、赛博水晶叠加** | **`13_` 黑底 MP4 (`screen_blend`)** | 转入 `format=gbrp` RGB 滤色混合，自然保留辉光光晕与边缘光环 | `13_.../turn_02_全息科技地球仪360旋转_1080x1080.mp4` · `turn_23_赛博全息能量核心360旋转_1080x1080.mp4` |
| **需要自定义机位运动、景深焦点与实景匹配反射** | **`05_` `.glb` 导入 Blender / Three.js** | 完整 PBR Metallic-Roughness 材质槽，可挂接与底景同色温 HDRI 环境光与投影捕手（Shadow Catcher） | `05_3d_models_3D模型/model_04_电商极简多阶产品展台_ProductPodiumStage.glb` · `model_97_精密咬合钟表齿轮组_InterlockingClockworkGearCluster.glb` |

---

## 二、glTF 2.0 PBR 材质与三点布光连续性校准表

将 `05_` `.glb` 道具合成进 `01_` / `38_` / `19_` 实景空镜，或对 `13_` 旋转视频执行后期调色匹配时，必须对齐四项物理光学锚点：

1. **主光方位角（Key Azimuth）一致**：检查底图高光与阴影落向（例如 `38_/era_04_antique_brass_clockmaker_workshop_16x9.png` 为左侧暖窗主光），在 Blender 或合成层同步设定主光方向；若使用 `13_` 视频且高光方向相反，可直接加 `hflip` 镜像翻转匹配受光侧！
2. **金属度/粗糙度色温约束**：
   - 古董黄铜 / 鎏金类（`model_94_古风六角宫廷灯笼_HexagonalPalaceLantern.glb`、`model_97` 齿轮、`turn_51` 罗盘）：主光色温锁定 **`3000–3600K`**，暗部填充微冷青（`6500K` 15% 强度）提升金属体积反差；
   - 玻璃 / 翡翠 / 烧瓶类（`model_96_几何翡翠玉印章_GeometricJadeSealBlock.glb`、`model_98_高硼硅锥形实验烧瓶_BorosilicateErlenmeyerLabFlask.glb`）：必开轮廓背光（Rim Light `120°–150°`）勾勒边缘折射亮线。
3. **接触阴影（Contact Shadow）接地法则**：将无阴影的 `13_` 透明旋转道具直接叠在 `19_` 展台上时，必须在其底部合成一层压缩椭圆柔化黑影（`alpha 0.35–0.45`，高斯模糊 `r=24`），才能消除“漂浮贴纸感”。
4. **同款 LUT 末端统合**：道具层与底景层合并后，务必在**合并后的单一总轨**再挂载 `06_` 3D `.cube` LUT（强度 `0.60–0.75`）与 `34_` 轻微颗粒，使 3D 表面噪点密度与实景画面融为一体。

---

## 三、实测工作流：Blender 程序化展台脚本 + FFmpeg 透明 3D 道具无缝叠景

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
export FFMPEG=/opt/homebrew/bin/ffmpeg

# 方式 A：查阅本库 Blender 程序化多阶展台与三点布光生成脚本参数
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/blender_procedural_stage_generator.py" --help

# 方式 B：将 13_ 透明 360° 古董黄铜罗盘精准叠加在 38_ 钟表匠工坊空镜上（含同步 LUT 统色与柔化投影）
$FFMPEG -y \
  -i "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_10_antique_clockmaker_workshop_16x9_6s.mp4" \
  -stream_loop -1 -c:v libvpx-vp9 -i "$ROOT/13_3d_turntables_3D模型动态旋转视频/turn_51_古董黄铜袖珍罗盘360旋转_16x9_1920x1080_透明通道.webm" \
  -filter_complex "\
    [0:v]trim=0:6,setpts=PTS-STARTPTS,scale=1920:1080,format=rgba[bg];\
    [1:v]trim=0:6,setpts=PTS-STARTPTS,scale=960:540,format=rgba,split=2[prop][prop_sh];\
    [prop_sh]colorchannelmixer=rr=0:gg=0:bb=0:aa=0.40,scale=960:110,boxblur=18:2[shadow];\
    [bg][shadow]overlay=x=(W-w)/2:y=770[bg_sh];\
    [bg_sh][prop]overlay=x=(W-w)/2:y=260,\
    lut3d=file='$ROOT/06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_113_复古图书馆明暗对照调_VintageLibraryChiaroscuro.cube',\
    format=yuv420p[vout]" \
  -map "[vout]" -t 6 -r 30 -c:v libx264 -profile:v high -crf 17 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/clockmaker_3d_compass_comp.mp4
```

---

## 四、`05_` 与 `13_` 高频配对速查表

| 叙事 / 栏目主题 | `05_` 源 3D 模型 (`.glb`) | `13_` 免渲染旋转视频 (MP4 / WebM) | 最佳搭配底景 |
| :--- | :--- | :--- | :--- |
| **律政/商战悬疑** | `05_3d_models_3D模型/model_99_车削工艺国际象棋国王_LatheTurnedChessKingPiece.glb` | `13_.../turn_50_车削工艺国际象棋国王360旋转_9x16_1080x1920_透明通道.webm` · `turn_43_法庭实木法槌与底座360旋转_16x9_1920x1080.mp4` | `01_.../set_03_grand_courtroom_empty_16x9.png` |
| **古风/历史探索** | `05_.../model_96_几何翡翠玉印章_GeometricJadeSealBlock.glb` · `model_94_古风六角宫廷灯笼_HexagonalPalaceLantern.glb` | `13_.../turn_52_古代青铜浑天仪360旋转_16x9_1920x1080_透明通道.webm` · `turn_42_古风六角宫廷灯笼360旋转_9x16_1080x1920.mp4` | `38_.../era_16_ancient_bronze_armillary_observatory_9x16.png` |
| **科技/商业发布** | `05_.../model_03_赛博全息能量核心魔方_CyberEnergyCore.glb` · `model_04_电商极简多阶产品展台_ProductPodiumStage.glb` | `13_.../turn_49_科幻全息数据魔方360旋转_9x16_1080x1920_透明通道.webm` · `turn_44_三棱光学分光棱镜360旋转_16x9_1920x1080.mp4` | `19_.../vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4` |
