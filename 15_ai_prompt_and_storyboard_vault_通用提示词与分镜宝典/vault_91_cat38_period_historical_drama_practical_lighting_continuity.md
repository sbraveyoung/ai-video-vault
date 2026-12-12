# Vault 91 — `38_` 年代剧与古风实景实用光色温与跨镜调色连续性手册
# Category 38 Period & Historical Drama Practical Lighting & Color Continuity

> **适用域与合规红线 / Scope & Guardrails**：民国谍战、古风宫廷、晚清药铺与复古列车题材最容易“一镜穿帮”——前镜还是 2200 K 暖黄煤油灯，后镜突然蹦出 6500 K 现代冷白 LED 光晕，瞬间毁掉年代沉浸感。本手册围绕 `38_era_period_drama_sets_年代剧与民国古风实景空镜`（40 项零人物资产：24 张高定静帧 `era_01..24_*.png` + 16 支 6s 动态空镜 `era_broll_01..16_*.mp4`），联合 `06_` 电影感 3D LUT 与 `34_` 银盐颗粒红晕层，建立跨年代实景的**实用光源（Practical Lighting）色温锚定与连戏调色体系**。

---

## 一、五大历史年代实用光源色温与光学材质对照表

年代戏严禁使用脱离时代的“无源漫射均匀亮光”，所有光影必须能追溯到画面内的**实体实用光源（Practicals）**：

| 时代与空间簇 | 实体实用光源 | 物理色温 (`K`) | `38_` 实盘空镜资产 | 必配 `06_` 电影 LUT（强度 `0.68–0.78`） | `34_` 胶片乳剂与红晕层 |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **民国雨夜电车与留声机沙龙** | 钨丝路灯、电车头灯、彩绘玻璃台灯 | `2700–3200 K`（冷青雨雾反差） | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4` · `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_04_1920s_gramophone_salon_9x16_6s.mp4` | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_113_复古图书馆明暗对照调_VintageLibraryChiaroscuro.cube` | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4` |
| **唐宋朱墙宫殿与夜泊灯船** | 蜂蜡红烛、纱罩宫灯、青铜油灯 | `1850–2300 K` | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_11_tang_vermilion_throne_hall_16x9_6s.mp4` · `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_07_lantern_riverside_tea_dock_9x16_6s.mp4` | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_115_朱红丝绸宫廷夜宴调_CrimsonSilkPalaceNight.cube` | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` |
| **维多利亚胡桃木药房与制表坊** | 绿色玻璃银行灯、黄铜煤气壁灯 | `2400–2900 K` | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_16_victorian_apothecary_room_16x9_6s.mp4` · `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_10_antique_clockmaker_workshop_16x9_6s.mp4` | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube` | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_06_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_16x9_4s.mp4` |
| **江南烟雨石桥与踏雪梅园** | 阴雨漫射天光、廊下灯笼点缀 | `5400–6200 K`（柔青灰调） | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_03_misty_jiangnan_arch_bridge_9x16_6s.mp4` · `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_08_moongate_snowy_plum_garden_9x16_6s.mp4` | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_82_京都苔雨幽绿静谧胶片调_KyotoMossRain.cube` | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` |
| **红灯暗房与地下橡木酒窖** | 暗房安全红灯（`635 nm`）、拱顶烛台 | `1600–2000 K` | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_23_vintage_red_safelight_darkroom_9x16.png` · `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_14_subterranean_oak_wine_cellar_9x16.png` | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_38_哥特暗黑冷青低光_GothicDarkColdCyan.cube` | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_13_超8毫米放映机尘埃划痕_Super8DustScratches_9x16_4s.mp4` |

---

## 二、跨镜头调色连续性三锚点校准法（3-Anchor Continuity Protocol）

当同一场戏需要混剪 `38_` 实景空镜、`27_` 线索特写静帧与 `08_` 自然气象空镜时，必须用以下三道锚点锁死视觉统一：

1. **黑位底座锚点（Black Floor Lock）**：全序列阴影黑位统一抬升或锁定在 IRE `5–8%`（BT.709 TV Range `Y ≈ 24–30`），禁止出现前镜黑得死沉、后镜阴影泛灰的“跳黑”现象。
2. **高光滚降与红晕（Highlight Roll-Off + Halation）**：给全片 `global_lut` 挂同一款主调色 `.cube`（`stage: "pre_overlays"`），并在 `post_lut` 叠加全片一致的 `34_` 500T 颗粒（`screen_blend` / `overlay_blend` 强度 `0.15–0.20`），把不同来源的静态图与视频“焊”进同一卷物理银盐底片。
3. **跨时代双色温分隔（Era Chromatic Partitioning）**：若短剧存在“1936 闪回 vs 现代案卷”双线叙事，固定将**过去线锁定暖琥珀（`lut_09` + 500T 颗粒）**，将**现在线锁定冷青蓝（`lut_38` / `lut_116` + 干净数字锐度）**，观众无须字幕即可在 0.3 秒内读懂时间线切换。

---

## 三、关联结构化数据与实测 FFmpeg 年代连戏调色管线

全库已提供机器可读的 24 景年代连戏矩阵：`15_ai_prompt_and_storyboard_vault_通用提示词与分镜宝典/vault_json_10_period_era_24set_continuity_matrix.json`，可直接查得每个 `38_` 场景对应的声音、LUT 与连戏提示词。

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export FFMPEG=/opt/homebrew/bin/ffmpeg

# 年代戏连戏调色：38_ 唐代宫殿空镜 + 朱红宫廷 LUT(0.75) + 34_ 500T 胶片颗粒(gbrp screen 0.16)
$FFMPEG -y \
  -i "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_11_tang_vermilion_throne_hall_16x9_6s.mp4" \
  -stream_loop -1 -i "$ROOT/34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_06_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_16x9_4s.mp4" \
  -filter_complex "\
    [0:v]trim=0:6,setpts=PTS-STARTPTS,scale=1920:1080,format=gbrp,split=2[orig][g];\
    [g]lut3d=file='$ROOT/06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_115_朱红丝绸宫廷夜宴调_CrimsonSilkPalaceNight.cube'[graded];\
    [orig][graded]blend=all_expr='A*0.25+B*0.75'[lutmix];\
    [1:v]trim=0:6,setpts=PTS-STARTPTS,scale=1920:1080,format=gbrp[grain];\
    [lutmix][grain]blend=all_mode=screen:all_opacity=0.16,format=yuv420p[vout]" \
  -map "[vout]" -t 6 -r 30 -c:v libx264 -profile:v high -crf 17 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/period_palace_graded_6s.mp4
```
