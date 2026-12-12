# Vault 76 — 无缝 60fps 循环动态背景与虚拟演播厅布光合成指南（`09_` + `19_`）
# Seamless 60fps Cyclic Motion Backgrounds & Keyed Virtual Studio Lighting

> **适用域与合规红线 / Scope & Guardrails**：本手册系统阐述 `09_motion_backgrounds_动态循环背景视频` **64 条 6 秒完美首尾无缝循环抽象背景（`mbg_01..64`）** 与 `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面` **52 项静态俯拍台面/展台（`plate_01..32`, `pro_podium_01..05`）与动态虚拟影棚循环（`vset_01..16`）** 的协同合成工艺。覆盖循环无缝接点数学、绿幕前景色彩溢色抑制（Despill）、光影方向匹配与景深虚化分层。

---

## 一、完美无缝循环（Seamless Cyclic Loop）与防接缝跳变验证

在长达 3–10 分钟的知识口播、播客视频或图表演示中，直接把非循环视频用 `-stream_loop -1` 重复拼接会在每 6 秒处出现明显的画面跳帧闪动。`09_` 的 `mbg_01..64` 与 `19_` 的 `vset_01..16` 全部基于**周期相位函数（`2π` 闭合正弦/环面噪声）**生成，首帧 $F_0$ 与末帧 $F_{N-1}$ 具备连续运动导数。

### 工业级无损延长循环法则
- **严禁重编码拼接**：利用 `-stream_loop -1` 在解码器入口侧无缝喂给滤镜图，同时在循环支路上**显式接 `trim=0:<target_sec>,setpts=PTS-STARTPTS`**，避免时间基累计误差导致第 5 轮循环起出现 1 帧卡顿。
- **60fps 光流升频选项**：若项目主交付规格为 B 站/抖音 60fps（如 `50_/pub_profile_07_bilibili_16x9_1080p60.json`），对 `mbg_` / `vset_` 可直接使用 `25_glsl_shaders_and_ffmpeg_filters_着色器与FFmpeg特效预设库/ffmpeg_02_60fps_smooth_interpolation.sh` 升频至真 60fps，保持丝绸、极光与光环丝滑流动。

---

## 二、虚拟演播厅（`19_`）× 循环背景（`09_`）题材布光与色调速查表

| 节目形态 | `19_` 虚拟演播厅 / 俯拍台面（实盘路径） | `09_` 互补循环动态背景 | 主光色温 & 推荐暗角虚化 | 匹配调色 `06_` LUT |
| :--- | :--- | :--- | :--- | :--- |
| **深度播客 / 专栏访谈 (16:9)** | `19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_02_原木格栅访谈演播厅呼吸灯_WoodSlatBreathLoop_16x9_6s.mp4` · `plate_30_virtual_podcast_wood_studio_16x9.png` | `09_motion_backgrounds_动态循环背景视频/mbg_44_极简暖灰泥建筑窗影流动循环_PlasterWindowShadow_16x9_6s.mp4` | 左侧 `3400K` 柔光箱 + 背景 `gblur=sigma=3.5` 模拟 f/2.0 | `06_.../lut_80_暖金人文纪录片平衡色调_GoldenDocumentaryBalance.cube` |
| **科技发布 / 硬核科普 (16:9)** | `19_.../vset_04_蓝金全息科学演播厅光环_HoloScienceRings_16x9_6s.mp4` · `vset_08_极简科技白棚冷光呼吸墙_CleanTechWhiteWall_16x9_6s.mp4` | `09_.../mbg_48_神经脉络青靛网格光网循环_NeuralPlexusGrid_16x9_6s.mp4` · `mbg_27_全息玻璃折射网格循环_HoloGlassRefractGrid_16x9_6s.mp4` | `5600K` 中性冷白 + 青蓝轮廓边光 | `06_.../lut_111_科幻实验室纯净青蓝调_SciFiLabCleanCyan.cube` |
| **财经新闻 / 国际政经 (16:9)** | `19_.../vset_01_深色玻璃新闻演播厅流光_NewsroomGlassLoop_16x9_6s.mp4` · `vset_07_金融财经大屏玻璃网格律动_FinanceGlassGrid_16x9_6s.mp4` | `09_.../mbg_20_暗金科技金融数据光脉_DarkGoldFinancePulse_16x9_6s.mp4` · `mbg_56_暗色金融抽象矩阵脉动循环_DarkFinanceMatrix_16x9_6s.mp4` | `5000K` 高反差顶柔光，背景压低 `-0.08` 亮度 | `06_.../lut_104_摩天总裁蓝金商战调_SkyscraperCEOBlueGold.cube` |
| **国风文化沙龙 (16:9)** | `19_.../vset_06_新中式雕花格栅禅光流动_ChineseLatticeGlow_16x9_6s.mp4` · `plate_12_新中式镂空雕花格栅文化沙龙_ChineseLatticeSalon_16x9.png` | `09_.../mbg_50_传统水墨云岚宣纸气韵循环_SumiInkXuanPaper_16x9_6s.mp4` | `3800K` 暖玉侧光 + 轻微宣纸肌理 | `06_.../lut_98_烟雨翠竹新中式水墨影调_MistyBambooInk.cube` |
| **竖屏高奢/知识直播间 (9:16)** | `19_.../vset_14_竖屏黑曜石奢华金光舞台_ObsidianGoldStage_9x16_6s.mp4` · `vset_13_竖屏奶油弧墙晨光柔动_CreamArchLight_9x16_6s.mp4` | `09_.../mbg_37_液态香槟丝绸波纹循环_LiquidChampagneSilk_9x16_6s.mp4` · `mbg_39_拉丝黑曜石熔金波浪循环_ObsidianMoltenGold_9x16_6s.mp4` | `4000K` 高光聚光 + 极细黑柔焦 | `06_.../lut_99_香槟鎏金高奢柔和光泽调_ChampagneLuxuryGlow.cube` |

---

## 三、外部实拍绿幕前景接入虚拟影棚的“去假感”五步法

当用户将外部实拍绿幕物体或桌面道具（合规说明：素材库本身不含真人；此处针对用户自有合规实拍素材接入）合成进 `19_` 虚拟演播厅时，直接粗暴抠像必然出现绿边锯齿与景深割裂，必须严格执行五步光学融合：
1. **双阈色度键 + 溢色抑制（`chromakey` + `despill`）**：先以 `chromakey=0x00B140:0.12:0.08` 抠除绿背景，紧接 `despill=type=green:mix=0.45:expand=0.1` 清除边缘残留绿反光。
2. **边缘微羽化与光裹（Light Wrap）**：将 `19_` 虚拟影棚背景模糊 `gblur=sigma=22` 后以 `10–15%` 极低强度反裹进前景边缘像素，模拟真实影棚背墙反光溢出到物体轮廓上的物理现象。
3. **光学景深剥离**：真实焦段下虚拟演播厅背墙位于焦点后方 2–4 米，应对 `vset_` 施加 `gblur=sigma=2.5..4.5` 轻微焦外虚化，瞬间拉开主体立体层次。
4. **共享暗角与颗粒统合**：在前景与 `vset_` 合并后的总轨上统一施加轻微暗角（`vignette=PI/6`）与 `34_` 微量 65mm 细腻颗粒（`film_02_65mm大画幅细腻电影胶片颗粒_65mmFineGrain_16x9_4s.mp4`，`opacity=0.15`）。
5. **虚拟影棚声场匹配**：演播厅音频务必绑定 `36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场/ir_03_podcast_wood_booth_0.50s.wav`（`RT60 = 0.407 s`）让声音与木格栅/玻璃演播间听感吻合。

---

## 四、实测 FFmpeg 虚拟演播厅 30s 无缝循环 + 焦外虚化 + 图表/信息框合成示范

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export FFMPEG=/opt/homebrew/bin/ffmpeg

# 将 6s 虚拟演播厅无缝循环延展至 18s + 模拟 f/2.0 柔和焦外 + 叠加 22_ 透明 3 节点流程图 + 42_ 栏目字幕条
$FFMPEG -y \
  -stream_loop -1 -i "$ROOT/19_compositing_plates_and_virtual_sets_抠像虚拟演播厅与俯拍台面/vset_02_原木格栅访谈演播厅呼吸灯_WoodSlatBreathLoop_16x9_6s.mp4" \
  -c:v libvpx-vp9 -i "$ROOT/22_infographic_and_data_videos_数据图表与科普动效视频/info_66_极简三节点箭头流程图_AlphaProcessChevron3_16x9_4s.webm" \
  -c:v libvpx-vp9 -i "$ROOT/42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_10_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_16x9.webm" \
  -filter_complex "\
    [0:v]trim=0:18,setpts=PTS-STARTPTS,scale=1920:1080,gblur=sigma=2.8,format=rgba[studio];\
    [1:v]format=rgba,setpts=PTS-STARTPTS+2.0/TB[flow];\
    [studio][flow]overlay=0:0:eof_action=pass:enable='between(t,2.0,6.0)'[s1];\
    [2:v]format=rgba,setpts=PTS-STARTPTS+1.0/TB[l3rd];\
    [s1][l3rd]overlay=0:0:eof_action=pass:enable='between(t,1.0,5.0)',\
    vignette=PI/6,format=yuv420p[vout]" \
  -map "[vout]" -t 18 -r 30 -c:v libx264 -profile:v high -crf 18 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/virtual_studio_loop_18s.mp4
```

---

## 五、俯拍台面（`plate_01..28`）微距动画化技巧

对于静态俯拍台面（如 `19_.../plate_01_暖胡桃木手作俯拍桌面_WalnutCraftDesk_16x9.png`、`plate_26_overhead_black_slate_culinary_9x16.png`），配合 `32_/camcurve_23_smooth_kenburns_diag_tl_br.json` 做 `1.02 -> 1.09` 对角线极缓滑轨推镜，再在画面斜角叠一层 `04_.../anim_86_暖金烛光萤火飘浮叠加_WarmCandleFireflies_16x9_5s.mp4`（`gbrp` `screen` `0.25`），即可零 3D 渲染获得堪比高价商业棚拍的动态质感。
