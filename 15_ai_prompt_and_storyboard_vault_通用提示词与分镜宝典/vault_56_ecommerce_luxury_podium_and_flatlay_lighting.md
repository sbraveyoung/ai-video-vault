# Vault 56 — `19_` 俯拍台面、虚拟演播室与商业商品展台抠像光影统一技法
# Commercial Product Podium, Overhead Flatlay & Virtual Set Lighting Unification (`19_`)

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面`**（全库 52 项商业级静帧与动态背景板：含俯拍材质桌面 `plate_01..25`、高奢玄武岩/大理石商品展台 `pro_podium_*`、动态无影弧棚与虚拟演播背景 `vset_*`）。深度拆解商业电商、高奢商品展示与知识访谈绿幕合成中如何消除“贴片感”，实现 **主光方向一致、接触阴影自然、溢色抑制（Despill）与反光倒影统一**。零人物绘制合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、`19_` 三大商业背景板集群与光影特征索引（实盘校验）

合成商业商品（如实拍抠图产品、3D 渲染件 `05_`/`13_`）或外部实拍访谈绿幕时，第一要务是匹配**背景板原有光源角度、材质反射率与色温**：

| 商业场景集群 | 实盘验证路径 (`19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/...`) | 画幅 / 规格 | 材质与主光特征 | 最佳配套资产与用途 |
| :--- | :--- | :---: | :--- | :--- |
| **俯拍手作与桌搭台面** (`Overhead Flatlay`) | `plate_01_暖胡桃木手作俯拍桌面_WalnutCraftDesk_16x9.png`、`plate_25_overhead_walnut_desk_flatlay_16x9.png` | `16:9` PNG | 温润哑光木纹、柔顶侧散射光 (`4200K`) | 开箱评测、手账笔记、文创/数码俯拍道具叠加 |
| **高定珠宝绒面展盘** (`Luxury Flatlay`) | `plate_17_高定暗绿绒面珠宝俯拍展盘_EmeraldVelvetFlatlay_9x16.png` | `9:16` PNG | 祖母绿吸光丝绒、聚光中心高反差 | 珠宝腕表、香氛瓶、高客单价竖屏种草 |
| **高奢立体商品展台** (`Pro Podium`) | `pro_podium_02_volcanic_basalt_ember_9x16.png` | `9:16` PNG | 暗黑火山玄武岩 + 底部暖琥珀余烬轮廓光 | 护肤精华、科技硬件、潮玩/3D 奖杯展台 |
| **声学访谈与无影弧棚** (`Virtual Set`) | `plate_09_暖调原木声学格栅访谈背景_AcousticWoodSlatStudio_16x9.png`、`vset_05_香槟金无影弧棚柔光漂移_ChampagneCycDrift_16x9_6s.mp4` | `16:9` PNG / 30fps MP4 | 纵深背景虚化、柔光灯带动态缓慢漂移 | 外部绿幕口播抠像替换、发布会品牌背景 |

---

## 二、商业合成“去贴片感”四层光学统一公式（Four-Layer Integration）

把一个透明前景商品/对象直接 `overlay` 到 `19_` 台面上看起来一定像廉价海报，原因在于缺少四层物理交互：

1. **Layer 1：双层物理接触阴影（Ambient Occlusion + Cast Shadow）**
   - **近贴环境光遮蔽影（Contact AO）**：紧贴物体底部 8–15px 范围内高浓度（`alpha = 0.65`）、极小模糊半径（`gblur=sigma=4`），锚定“物体确实压在台面上”的重量感；
   - **定向投射软影（Directional Cast Shadow）**：顺背景主光反方向偏移 `(dx, dy)`，低浓度（`alpha = 0.30`）、大模糊半径（`gblur=sigma=24`）。
2. **Layer 2：高光面微弱倒影（Subtle Surface Reflection）**
   - 面对高光大理石、玻璃台面或无影弧棚（`vset_05`），将前景物体垂直翻转（`vflip`）、纵向压扁 `0.45×`、施加垂直衰减渐变透明与 `gblur=sigma=6`，以 `opacity = 0.18` 叠于台面下方，瞬间提升高奢商业质感。
3. **Layer 3：绿幕抠像防溢色与边缘包光（Despill + Light Wrap）**
   - 外部实拍绿幕接入 `plate_09` 或 `vset_05` 时，使用 `chromakey=0x00B140:0.16:0.08` 后**必须追加 `despill=green:mix=0.5`** 清除发丝/肩部绿边；再提取背景高光模糊层以 `screen` 方式微弱包裹前景边缘（`Light Wrap 6–10%`），彻底消除硬抠边。
4. **Layer 4：统一后处理（Global Micro-Contrast & Color Unification）**
   - 前景与背景合并后，共同经过同一套微弱调色或 `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/ffpreset_33_commercial_crisp_micro_contrast.sh`，让两者的黑位、白点与噪点纹理融为一体。

---

## 三、实测商业展台双层阴影 + 柔光浮现 + 香氛音效 FFmpeg 管线

以下实战命令将 `13_` 透明旋转道具叠加至 `19_` 玄武岩展台（`pro_podium_02`），自动构建 **深色贴地 AO 影 + 宽幅软投射影 + 底部暖色轮廓光色调融合 + 高奢香氛音效与 `40_` 时尚深屋配乐**：

```bash
/opt/homebrew/bin/ffmpeg -y \
  -loop 1 -t 4.0 -i "19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/pro_podium_02_volcanic_basalt_ember_9x16.png" \
  -c:v libvpx-vp9 -i "13_3d_turntables_3D模型动态旋转视频/turn_15_玉石莲花底座360旋转_1080x1080_透明通道.webm" \
  -i "02_audio_音频素材/sfx_高频音效/sfx_201_奢华香水喷雾细腻水雾_PerfumeMistSpray.wav" \
  -i "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_harmony_pad.wav" \
  -filter_complex "\
    [0:v]fps=30,scale=1080:1920,format=rgba[bg];\
    [1:v]fps=30,scale=640:640:flags=bilinear,format=rgba,\
      colorbalance=rs=0.05:gs=0.02:bs=-0.04,split=3[fg][sh_ao][sh_cast];\
    [sh_ao]colorchannelmixer=rr=0:gg=0:bb=0:aa=0.62,scale=560:54,gblur=sigma=5[ao];\
    [sh_cast]colorchannelmixer=rr=0:gg=0:bb=0:aa=0.28,scale=680:130,gblur=sigma=22[cast];\
    [bg][cast]overlay=x=215:y=1145:shortest=1[s1];\
    [s1][ao]overlay=x=260:y=1178:shortest=1[s2];\
    [s2][fg]overlay=x=220:y=590:shortest=1,\
      unsharp=5:5:0.45:5:5:0.0,format=yuv420p[vout];\
    [2:a]adelay=800|800,volume=-8dB[sfx];\
    [3:a]atrim=0:4.0,afade=t=in:st=0:d=0.4,afade=t=out:st=3.2:d=0.8,volume=-6dB[bgm];\
    [bgm][sfx]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=8[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -profile:v high -crf 16 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart /tmp/luxury_podium_demo.mp4
```

### AI 商业展台批量替换与多机位 NLE 模板
- **本地 MPS 精确保留商品轮廓换展台**：使用 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_18_mac_mps_flux_canny_luxury_product_podium_swap.json`（Flux Canny 边缘强约束换景，商品外形零形变）；
- **微距道具棚拍布光控制**：使用 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/wf_23_mac_mps_macro_prop_clue_studio_lighting_control.json`；
- **电商三机位展台剪辑骨架**：直接载入 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_17_竖屏电商产品展台三机位展示_EcommercePodium3Angle.xml`。

---

## 四、商业展台合成质检门（Commercial Compositing QA）

1. **黑位基准对齐（Black Level Matching）**：分别采样前景暗部与背景暗部的最低亮度值，两者差值应 `<= 8`（8-bit 刻度）；前景纯黑而背景灰黑是最典型的“假抠图穿帮”。
2. **俯拍透视严格平行**：向 `plate_01`/`plate_17`/`plate_25` 这类 `90°` 垂直俯拍（Flatlay）背景叠加道具时，严禁混入 `30°` 斜拍透视的产品图，否则大脑立刻识别空间穿帮。
3. **高奢视频码率保真**：绒面、木纹与弧棚渐变极易在低码率下产生色带，商业展示类成片推荐 `-crf 16` 且保留微弱 `noise=alls=2:allf=u` 抗色带抖动。
