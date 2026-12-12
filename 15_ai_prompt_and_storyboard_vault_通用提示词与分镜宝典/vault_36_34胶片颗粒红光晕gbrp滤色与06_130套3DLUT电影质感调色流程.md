# Vault 36 — `34_` 胶片颗粒、红光晕（`gbrp` 滤色）与 `06_` 130 套 3D LUT 电影质感调色流程
# Film Emulation (`34_`), Crimson Halation (`gbrp` Screen) & 130-LUT Grading Pipeline (`06_`)

> **核心目标**：消除 AI 生成视频与数码素材常见的“塑料锐化感、高亮死白、暗部断层”三大数码味，建立完整的**「Rec.709 底座 -> `06_` 130 套四面体 3D LUT -> `gbrp` 绯红高光晕光（Halation）-> `34_` 真实银盐颗粒（`film_01..20`）-> 亚像素片门微抖与片门画框（`gate_01..16`）-> BT.709 TV Range 封装」**六阶电影胶片化工业流水线。

---

## 一、六阶电影胶片化管线数学原理（Why `gbrp` Matters）

1. **Stage 1 · 3D LUT 四面体插值调色**：使用 `lut3d=file='<path>':interp=tetrahedral`，强度建议通过 `blend` 控制在 `0.60–0.85` 之间，避免暗部色块撕裂。
2. **Stage 2 · 切换至 `format=gbrp` 线性 RGB 色彩空间**：**严禁在 YUV (`yuv420p`) 下执行 `screen` 或 `overlay` 混合！** YUV 空间的黑位 `Y=16` 与色度中值 `128` 会导致整个画面被抬黑发灰并产生绿紫偏色；进入 `gbrp` 后黑位绝对归零（`R=G=B=0`），所有光学叠层严格物理保真。
3. **Stage 3 · 双高斯绯红高光光晕（Crimson-Orange Halation）**：真实电影负片高光穿透乳剂层在防光晕背层反射形成红橙光晕。算法提取 `R > 195`（大半径 `gblur sigma=18`）与 `G > 222`（中半径 `sigma=11`），`B = 0`，经 `mergeplanes=0x102000:gbrp` 合成光晕层后，以 `blend=all_mode=screen:all_opacity=0.30..0.40` 叠加回原画面。
4. **Stage 4 · 真实银盐胶片颗粒叠层（`34_/film_01..20`）**：将 4 秒无缝循环颗粒视频转入 `gbrp` 后以 `overlay`（`opacity 0.25–0.40`）叠加，让静帧空镜、AI 视频与实拍画面拥有统一的物理微粒呼吸。
5. **Stage 5 · 亚像素片门微抖（Gate Weave）与片门框（`gate_01..16`）**：先放大 `+8px` 冗余边缘，再用双正弦无理频比 `1.3*sin(2*PI*t*1.7) + 0.5*cos(2*PI*t*5.1)` 裁剪回 `1080p`，模拟机械片门真实微震；可选叠放 `gate_01..16` 齿孔/圆角/2.39 遮幅。
6. **Stage 6 · 强制 BT.709 TV Range 回转封装**：使用 `scale=in_color_matrix=bt709:out_color_matrix=bt709:in_range=full:out_range=tv` 与 `setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p`，杜绝手机端播放发灰或过曝。

---

## 二、`34_` 八大开箱即用电影胶片调色脚本（`grade_pipe_01..08`）

| 一键管线脚本 (`34_ai_film_grain_halations_and_gate_weaves...`) | 内置基底 LUT (`06_`) | 颗粒与光学层 (`34_`) | 典型视觉风格与适用题材 |
|---|---|---|---|
| `grade_pipe_01_35mm_tungsten_halation.sh` | `lut_09` 2383暖调胶片 | `film_05/06` 500T暗夜颗粒 + 红光晕 | 都市悬疑、法庭审讯、夜景情感短剧主力 |
| `grade_pipe_02_16mm_gritty_docu.sh` | 纪实高对比 LUT | `film_07/08` 16mm粗犷纪实颗粒 + 微抖 | 历史档案、罪案调查、密室金库纪实感 |
| `grade_pipe_03_wong_kar_wai_neon_dream.sh` | 霓虹雨夜青橙/洋红 | `film_11/12` 绯红晕光 + `film_19/20` 暖光频闪 | 复古港风、霓虹餐吧、雨夜赛博情绪大片 |
| `grade_pipe_04_vintage_super8_nostalgia.sh` | 怀旧暖褐胶片 | `film_13/14` 超8尘埃划痕 + 强片门微抖 | 回忆闪回、古董书店、传统药房年代叙事 |
| `grade_pipe_05_imax_clean_blockbuster.sh` | 商业高精度还原 | `film_01/02` 65mm极细颗粒（无红晕污浊） | 豪门商战、科技发布、高奢TVC、财经中视频 |
| `grade_pipe_06_noir_silver_monochrome.sh` | 银留黑白高反差 | `film_07/08` 银盐黑白 + 暗角晕光 | 黑色探案、审讯独白、档案揭秘 |
| `grade_pipe_07_golden_hour_warm_35mm.sh` | 黄金时刻日光暖调 | `film_03/04` 250D日光颗粒 + 柔和暖光晕 | 日光公寓、校园黄昏、竹林茶室、文旅纪录 |
| `grade_pipe_08_vhs_retro_camcorder.sh` | 复古磁带色偏 | `film_15/16` VHS水平追踪扫描飘移 | 监控录像、九十年代旧影像回忆、伪纪录片 |

---

## 三、`06_` 新增 30 套场景专属 3D LUT（`lut_101..130`）全索引

本库 `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/` 现已扩容至 **130 套 `.cube` LUT**。其中 `lut_01..100` 覆盖电影大师与四季通调，`lut_101..130` 专为日常短剧实景（`01_/set_01..32`）与微距道具（`27_`）精调：

| 编号段 | 专属色彩科学体系 | 精准匹配场景 (`01_/set_*` & `27_`) | 推荐强度 |
|---|---|---|---|
| `lut_101`–`lut_104` | 医院冷青 / 法庭红木 / 审讯钨丝 / 总裁蓝金 | `set_01..05`, `set_28`, `set_29` | `0.70–0.80` |
| `lut_105`–`lut_109` | 日光奶油 / 雨夜青琥珀 / 大理石冷白 / 高铁锐利 / 私人飞机玫瑰金 | `set_06..10`, `set_17` | `0.65–0.75` |
| `lut_110`–`lut_115` | 校园黄金 / 科幻青蓝 / 竹林翡翠 / 复古明暗 / 宴会香槟 / 宫廷朱红 | `set_11..16` | `0.70–0.85` |
| `lut_116`–`lut_120` | 金库冷钢 / 冬雪冰蓝 / 暮色品红 / 博物馆石灰 / 复古八零霓虹 | `set_18..22` | `0.70–0.85` |
| `lut_121`–`lut_125` | 温室祖母绿 / 旧书店琥珀 / 酒店洞石暖 / 午夜地铁钠灯 / 烘焙咖啡棕 | `set_23..27` | `0.65–0.80` |
| `lut_126`–`lut_128` | 本草药房褐调 / 艺术阁楼粉彩 / 玄武岩温泉冷灰 | `set_30..32` | `0.70–0.80` |
| `lut_129`–`lut_130` | **微距悬疑烛光暗暖调** / **超清商业广告 Rec.709 增强调** | 全量 `27_/insert_01..32` 与高奢商业特写 | `0.60–0.75` |

---

## 四、一键调用与自定义片门画框叠加工艺

### 1. 直接运行 `grade_pipe_01`（自动识别横竖屏并加载对应颗粒）
```bash
HALATION_OPACITY=0.34 GRAIN_OPACITY=0.30 \
  bash "34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/grade_pipe_01_35mm_tungsten_halation.sh" \
  /tmp/raw_cut.mp4 /tmp/graded_35mm_cut.mp4
```

### 2. 叠加 `gate_01..16` 齿孔/圆角胶片片门画框（RGBA `alpha_over`）
```bash
/opt/homebrew/bin/ffmpeg -y \
  -i /tmp/graded_35mm_cut.mp4 \
  -i "34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_04_16mm圆角投影片门遮幅_16mmRoundedGate_16x9.png" \
  -filter_complex "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[vout]" \
  -map "[vout]" -map "0:a?" -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a copy -movflags +faststart /tmp/graded_with_16mm_gate.mp4
```
> **安全区提示**：叠加 `gate_01..06`（带齿孔或粗黑边）时，务必先读取对应 `.meta.json` 的 `measured_tech.transparent_viewport_bbox`，确保字幕与主视觉严格落在透明安全窗口内。
