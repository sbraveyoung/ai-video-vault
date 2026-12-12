# Vault 66 — 年代剧、民国悬疑与盛唐古风视觉连续性圣经（`38_` + `06_` + `34_`）
# Period, Republic-Era & Historical Drama Visual Continuity Bible

> **适用域与合规红线 / Scope & Guardrails**：针对 `38_` 24 座历史/民国/古风无人物空镜（`era_01..24`）及 16 条动态 B-Roll（`era_broll_01..16`），建立从 **色彩科学（`06_` 3D `.cube` LUT）→ 化学乳剂模拟（`34_` 颗粒/绯红高光晕/片门）→ 声场与四轨配乐（`36_` + `40_`）** 的跨镜头视觉连续性规范。全链路保持零真实历史名人、零人物出镜、BT.709 TV Range 色彩锁定。

---

## 一、年代剧视觉断层的三大根因与治理闭环

在 AI 生成或跨镜头混剪民国上海、盛唐宫殿、80/90 年代砖院与维多利亚密室时，观众出戏往往源自三类“数字塑料感”：
1. **数码锐度与黑位失控**：现代 AI 出图暗部死黑至 IRE 0 且边缘过度锐化，缺少光学镜头暗部微抬（Black Lift `IRE 4–7`）与高光柔顺滚降（Highlight Roll-off）。
2. **色温跨镜漂移**：同一集里上一镜钨丝灯色温 `2800K`、下一镜白平衡跑偏到 `5600K`，破坏年代时空统一感。
3. **静止底图缺乏时间呼吸**：直接把 PNG 静帧拉成 4 秒镜头而不叠 `34_` 胶片乳剂运动颗粒与微幅片门抖动，会立刻暴露“PPT 贴图感”。

**统一解决方案**：为每一年代群组锁定固定三联契约——**主 3D LUT（强度 `0.65–0.80`） + 固定 `34_` 乳剂管线（`grade_pipe_01..08`） + 匹配画幅的片门/暗角遮幅**。

---

## 二、四大年代视觉时代群组配色与胶片乳剂映射矩阵

> 以下全部路径与参数均为磁盘实测核验值，可直接与 `vault_json_10_period_era_24set_continuity_matrix.json` 联动驱动 `26_` 自动渲染引擎。

| 时代群组 (Era Cluster) | 代表实景与动态空镜（`38_`） | 核心 `06_` 3D LUT | 强制 `34_` 颗粒与光晕管线 | 推荐 `34_` 片门画框 |
| :--- | :--- | :--- | :--- | :--- |
| **1920s–1930s 民国沪上/复古剧院** | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_01_1930s_shanghai_rainy_tram_street_9x16.png` · `era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4` · `era_07_1920s_stained_glass_gramophone_salon_9x16.png` · `era_19_vintage_marble_bank_hall_brass_16x9.png` | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube` · `lut_75_胶片暖红高光光晕质感预设_WarmHalationCinema.cube` | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/grade_pipe_01_35mm_tungsten_halation.sh` · `film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4` | `34_.../gate_01_35mm齿孔胶片片门画框_35mmSprocketGate_9x16.png` |
| **盛唐宫廷 / 烟雨江南 / 悬崖古塔** | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_05_tang_dynasty_vermilion_throne_hall_16x9.png` · `era_broll_11_tang_vermilion_throne_hall_16x9_6s.mp4` · `era_06_misty_jiangnan_stone_arch_bridge_9x16.png` · `era_22_moongate_snowy_plum_garden_9x16.png` | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_115_朱红丝绸宫廷夜宴调_CrimsonSilkPalaceNight.cube` · `lut_98_烟雨翠竹新中式水墨影调_MistyBambooInk.cube` | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/grade_pipe_07_golden_hour_warm_35mm.sh` · `film_03_35mm日光250D银盐胶片颗粒_35mm250DDaylight_9x16_4s.mp4` | `34_.../gate_12_院线239圆角放映机遮幅_Cinema239RoundedMask_16x9.png` |
| **1970s–1990s 胶片怀旧/暗房/广播间** | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_03_1980s_sunlit_brick_courtyard_9x16.png` · `era_11_1970s_analog_radio_broadcast_booth_16x9.png` · `era_17_1990s_sunlit_school_corridor_9x16.png` · `era_23_vintage_red_safelight_darkroom_9x16.png` | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_110_怀旧校园黄金时刻暖调_NostalgicCampusGoldenHour.cube` · `lut_74_典藏历史泛黄棕褐档案胶片_ArchivalSepiaFilm.cube` | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/grade_pipe_04_vintage_super8_nostalgia.sh` · `film_13_超8毫米放映机尘埃划痕_Super8DustScratches_9x16_4s.mp4` | `34_.../gate_05_超8毫米单齿孔复古片门_Super8SingleSprocket_9x16.png` |
| **哥特密室 / 维多利亚药房 / 钟表工坊** | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_04_antique_brass_clockmaker_workshop_16x9.png` · `era_08_candlelit_gothic_cathedral_nave_16x9.png` · `era_14_subterranean_oak_wine_cellar_9x16.png` · `era_21_victorian_walnut_apothecary_room_16x9.png` | `06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_113_复古图书馆明暗对照调_VintageLibraryChiaroscuro.cube` · `lut_85_丝绒勃艮第戏剧深红质感调_VelvetBurgundyDrama.cube` | `34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/grade_pipe_02_16mm_gritty_docu.sh` · `film_06_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_16x9_4s.mp4` | `34_.../gate_04_16mm圆角投影片门遮幅_16mmRoundedGate_16x9.png` |

---

## 三、物理级“35mm 钨丝红晕 + 银盐颗粒 + 片门微颤”合成数学

许多剪辑师把胶片颗粒叠在 LUT 之前，这是**顺序错误**——在真实胶片冲印链路中，光学红晕（Halation）发生在曝光乳剂底层反射阶段，3D 印片 LUT 塑造色阶，最后由物理银盐颗粒包裹整个 Rec.709 画面。标准节点顺序如下：

1. **Step 1 · 静态转动态慢推（Ken Burns / `38_` B-Roll 接入）**：若使用 PNG 静帧（如 `era_01`），采用 `1.00 -> 1.07` 极缓慢匀速推镜，避免与后续 `era_broll_01` 切镜时产生动静割裂。
2. **Step 2 · 3D `.cube` 色彩科学映射（强度混合 `0.72`）**：用 `split` 将原画与 `lut3d` 输出按 `blend=all_expr='A*0.28+B*0.72'` 柔和融合，避免皮肤/木纹/朱红漆面色块断裂。
3. **Step 3 · 绯红高光晕（`screen_blend` 于 `format=gbrp` 线性 RGB）**：将 `film_11` 或 `film_12` 在 RGB 平面以 `0.28–0.38` 透明度做滤色叠加，给路灯、烛火、油纸伞高光边缘镶上真实化学红橙光环。
4. **Step 4 · 35mm 颗粒叠层（`overlay` 混合模式，强度 `0.22–0.32`）**：使用 `film_05`（500T 夜景）或 `film_03`（250D 日景）的灰底中性颗粒，保证画面暗部不过度噪点化、亮部通透。
5. **Step 5 · 复古片门/遮幅 Alpha 压边（`alpha_over`）**：最后叠加 `gate_01..16` 透明 PNG，保证字卡和片门齿孔不被颗粒污染。

---

## 四、实测 FFmpeg 民国雨夜 35mm 全链调色与颗粒合成管线

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export FFMPEG=/opt/homebrew/bin/ffmpeg

# 方式 A：直接调用 34_ 预置 35mm 钨丝红晕 Shell 管线处理民国动态空镜
bash "$ROOT/34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/grade_pipe_01_35mm_tungsten_halation.sh" \
  "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4" \
  /tmp/era01_pipe01_out.mp4

# 方式 B：精确 72% LUT + GBRP 绯红高光晕 + 500T 颗粒 + 35mm 片门四层可控母带
$FFMPEG -y \
  -i "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4" \
  -stream_loop -1 -i "$ROOT/34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_11_钨丝绯红高光晕光扫掠_TungstenCrimsonHalation_9x16_4s.mp4" \
  -stream_loop -1 -i "$ROOT/34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/film_05_35mm钨丝500T暗夜胶片颗粒_35mm500TTungsten_9x16_4s.mp4" \
  -i "$ROOT/34_ai_film_grain_halations_and_gate_weaves_胶片颗粒光晕与片门画框库/gate_01_35mm齿孔胶片片门画框_35mmSprocketGate_9x16.png" \
  -filter_complex "\
    [0:v]split=2[orig][tolut];\
    [tolut]lut3d=file='$ROOT/06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube'[lutted];\
    [orig][lutted]blend=all_expr='A*0.28+B*0.72',format=gbrp[base_rgb];\
    [1:v]trim=0:6,setpts=PTS-STARTPTS,format=gbrp[hal_rgb];\
    [base_rgb][hal_rgb]blend=all_mode=screen:all_opacity=0.32[with_hal];\
    [2:v]trim=0:6,setpts=PTS-STARTPTS,format=gbrp[grain_rgb];\
    [with_hal][grain_rgb]blend=all_mode=overlay:all_opacity=0.26,format=rgba[graded_rgba];\
    [3:v]format=rgba[gate];\
    [graded_rgba][gate]overlay=0:0:shortest=1,\
    scale=1080:1920,format=yuv420p[vout]" \
  -map "[vout]" -t 6 -r 30 -c:v libx264 -profile:v high -crf 17 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/era01_shanghai_35mm_master.mp4
```

---

## 五、年代剧跨镜质检与转场连贯守则（Continuity Guardrails）

1. **字幕字体锁定**：民国与旧报题材必须匹配 `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_27_民国旧报复古铅字_9x16.ass`；盛唐/古风权谋匹配 `12_.../preset_20_古风金墨卷轴_9x16.ass`，严禁混用现代荧光黄描边字幕。
2. **真透明物理遮挡切镜**：时代时空切换优先使用 `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm`（古风）或 `alpha_trans_19_复古35mm黑底胶片片头条_Vintage35mmFilmLeader_9x16.webm`（民国/70–90年代），让画面自然在全遮挡帧处（`visual_cut_peak_sec`）无缝换景。
3. **色域防发灰**：3D LUT 输出若未经 `-colorspace bt709 -color_range tv` 显式打标，在 iOS 微信与抖音播放端会出现明显的对比度漂移；出片后须经 `50_/ai_prepublish_qc_gate.py` 验签通过。
