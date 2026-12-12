# Vault 48 — `38_` 年代剧/民国/唐宋古风空镜色温、胶片颗粒与 `06_` LUT 匹配矩阵
# Period & Historical Drama Color & Lighting Playbook (`38_` + `06_` + `34_`): Color Temperature, Film Grain & LUT Matrix

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`38_era_period_drama_sets_年代剧与民国古风实景空镜`**（40 项高精静态与动态年代场景，涵盖 1930s 民国上海、1990s 暖阳校园、唐宋红墙宫殿、丝路大漠驿站、维多利亚药房与竹林吊桥），联合 **`06_` 电影 3D LUT** 与 **`34_` 胶片颗粒光晕片门库**，解决多批次 AI 生成素材色温跳跃、黑位发死与数字锐利塑料感三大难题。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、六大年代时空色彩与光学质感匹配矩阵（实盘校验）

不同历史纪元的视觉可信度由三个物理变量锚定：**主色温开尔文区间（Kelvin）、暗部黑位抬升与色偏（Shadow Lift & Tint）、颗粒尺度与红色光晕（Grain Scale & Halation）**。

| 年代时空 | `38_` 实盘验证代表资产 (`38_era_period_drama_sets_年代剧与民国古风实景空镜/...`) | 实测 `mean_luma` / 色温倾向 | 匹配 `06_` `.cube` LUT (`06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/...`) | 推荐 LUT 混合强度 | 匹配 `34_` 胶片颗粒与片门 (`34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/...`) |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **1930s 民国雨夜街巷** | `era_01_1930s_shanghai_rainy_tram_street_9x16.png` / `era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4` | `77.0` / 中性偏冷青 `#527490` | `lut_01_都市短剧青橙电影感_TealAndOrange.cube` | `0.60` | `film_08_16mm粗犷黑白纪实银盐颗粒_16mmGrittyMono_16x9_4s.mp4`（低不透明度 `0.22`） |
| **唐宋朱墙大殿权谋** | `era_05_tang_dynasty_vermilion_throne_hall_16x9.png` | `66.9` / 浓郁暗暖 `#35241A` | `lut_85_丝绒勃艮第戏剧深红质感调_VelvetBurgundyDrama.cube` | `0.68` | `film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4`（横屏缩切或 `10_/tex_01`） |
| **丝路大漠黄昏驿站** | `era_09_silk_road_desert_caravanserai_16x9.png` / `era_broll_13_silk_road_desert_caravanserai_16x9_6s.mp4` | `65.6–70.6` / 暖赭 `#674A3A` | `lut_113_复古图书馆明暗对照调_VintageLibraryChiaroscuro.cube` | `0.65` | `10_textures_and_mattes_质感底纹与遮罩/tex_01_35mm细腻电影胶片颗粒叠层_35mmFilmGrain_16x9.png` (`0.25`) |
| **竹林峡谷武侠山水** | `era_13_bamboo_canyon_suspension_bridge_9x16.png` | `88.4` / 青黛中性 `#27312A` | `lut_16_日系富士清新胶片_FujiPro400H.cube` | `0.55` | `film_01_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_9x16_4s.mp4` (`0.20`) |
| **1990s 暖阳青春回忆** | `era_17_1990s_sunlit_school_corridor_9x16.png` | `125.0` / 高明暖黄 `#B2A182` | `lut_39_复古VHS磁带褪色偏绿_RetroVHSFadedGreen.cube` | `0.45` | `film_15_复古VHS水平追踪扫描飘移_VHSTrackingShimmer_9x16_4s.mp4` (`screen`, `0.28`) |
| **欧陆古典药房/木屋** | `era_21_victorian_walnut_apothecary_room_16x9.png` / `era_broll_05_snowy_northern_cabin_9x16_6s.mp4` | `54.0–55.4` / 琥珀深影 `#4B3626` | `lut_113_复古图书馆明暗对照调_VintageLibraryChiaroscuro.cube` | `0.72` | `gate_02_35mm齿孔胶片片门画框_35mmSprocketGate_16x9.png` (`alpha_over`) |

---

## 二、杜绝“生硬直套 100% LUT”的电影三段式调色管线

直接对 AI 空镜套用 `100%` 强度的 `.cube` LUT 极易导致高光截断（Highlight Clipping）与暗部发黑死块（Crushed Blacks，尤其是 `mean_luma < 60` 的 `era_21` 与 `era_broll_05`）。电影级工业标准必须拆为三层：

1. **一级基础曝光归一化（Exposure & Contrast Normalization）**：
   - 核查侧车 `measured_tech.mean_luma` 与 `contrast_std`；若同一场戏中空镜 A（`mean_luma = 125`）切至空镜 B（`mean_luma = 55`），先用 `eq=gamma=1.08:brightness=0.02` 将暗镜中灰抬升至相近心理亮度区间，避免切镜闪烁。
2. **二级部分混合 3D LUT（Blended 3D LUT, `0.55–0.75`）**：
   - FFmpeg 原生 `lut3d` 默认 `100%` 应用，必须通过 `split` + `lut3d` + `blend=all_expr='A*(1-k)+B*k'`（推荐 $k \in [0.55, 0.75]$）实现电影级柔润混合，保留原始砖瓦木纹肤质般的细腻中间调层次。
3. **三级胶片颗粒与暗角压边（Optical Texture & Gate Finishing）**：
   - 将 `34_` 的 `film_01`（65mm 细颗粒）或 `10_/tex_01`（35mm 颗粒）以 **`overlay` 混合模式、`all_opacity=0.22–0.32`** 叠合，消除 AI 静态画面中平滑色带（Color Banding）；
   - 回忆/闪回镜头可再叠加 `gate_02_35mm齿孔胶片片门画框_35mmSprocketGate_16x9.png`（透明安全区 `[72, 126, 1777, 829]`），瞬间建立时空跨度锚点。

---

## 三、实测年代剧三级调色 + 胶片颗粒 + 片门画框 FFmpeg 命令

以下命令将 `era_broll_09_vintage_sleeper_train_16x9_6s.mp4` 经 `68%` 强度 `lut_113` 调色，叠加 `26%` 强度 `35mm` 电影颗粒并套入 `35mm` 齿孔片门画框，输出严格符合 `BT.709 TV` 规范：

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_09_vintage_sleeper_train_16x9_6s.mp4" \
  -loop 1 -t 6.0 -i "10_textures_and_mattes_质感底纹与遮罩/tex_01_35mm细腻电影胶片颗粒叠层_35mmFilmGrain_16x9.png" \
  -loop 1 -t 6.0 -i "34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_02_35mm齿孔胶片片门画框_35mmSprocketGate_16x9.png" \
  -filter_complex "\
    [0:v]fps=30,scale=1920:1080,eq=gamma=1.04:saturation=0.96,format=gbrp,split=2[orig][for_lut];\
    [for_lut]lut3d='06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_113_复古图书馆明暗对照调_VintageLibraryChiaroscuro.cube'[graded];\
    [orig][graded]blend=all_expr='A*0.32+B*0.68'[lut_mix];\
    [1:v]fps=30,scale=1920:1080,format=gbrp[grain];\
    [lut_mix][grain]blend=all_mode=overlay:all_opacity=0.26,format=rgba[with_grain];\
    [2:v]fps=30,scale=1920:1080,format=rgba[gate];\
    [with_grain][gate]overlay=0:0:shortest=1,format=yuv420p[vout]" \
  -map "[vout]" -map 0:a -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart /tmp/period_drama_grade_demo.mp4
```

### 批量预览与现成工具直调
- **一键多 LUT 对比色卡生成**：使用 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_lut_contact_previewer.py` 或 `batch_lut_preview_and_grade.py`，在选定单集主色调前先输出 9 宫格 LUT 对比图。
- **开箱即用 Shell 链路与 NLE 骨架**：年代剧冷开场时间线可直接导入 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_19_竖屏年代古风剧冷开场与片头_PeriodDramaColdOpenTitle.xml`；黑白色调胶片链路可复用 `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/ffpreset_25_noir_silver_gelatin_monochrome.sh`。

---

## 四、年代剧色彩一致性与防穿帮 QA 门（Color QA Gate）

1. **色彩空间锁定**：`lut3d` 前后若混入 `yuvj420p`（Full Range）会导致黑位骤降发堵；输出务必验证 `color_space=bt709` 且 `color_range=tv`。
2. **现代元素视觉清零**：在选配 `38_` 民国/唐宋场景配套的 `42_` 字幕条与 `44_` 转场时，严禁混入赛博霓虹青/故障扫描线，必须对应选择 `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm`、`44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_19_复古35mm黑底胶片片头条_Vintage35mmFilmLeader_9x16.webm` 与 `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_08_国风玉翠水墨卷轴标_JadeInkScrollTab_16x9.webm`。
3. **颗粒防抖动编码码率**：叠加动态胶片颗粒会显著增加 H.264 帧间码率需求，严禁把 `-crf` 放宽至 `24+`（会导致颗粒糊成马赛克块），成片渲染务必控制在 `-crf 16` 至 `-crf 18`。
