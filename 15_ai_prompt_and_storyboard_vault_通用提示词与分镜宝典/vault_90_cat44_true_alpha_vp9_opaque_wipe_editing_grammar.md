# Vault 90 — `44_` 真透明 VP9 实体遮挡转场（Opaque Wipe）剪辑语法与工程手册
# Category 44 True-Alpha VP9 Opaque Wipe Editing Grammar & Compositing

> **适用域与合规红线 / Scope & Guardrails**：普通黑底滤色光效转场（`screen_blend`）只能叠加亮部发光，一旦用于高亮度日景或白底商业片就会发虚漏底；而**实体不透明遮挡转场（True-Alpha Opaque Wipe）**通过一帧内 100% 实体覆盖全屏（`Alpha = 255`），把 Shot A → Shot B 的硬切严丝合缝藏在雕花宫门、金库钢闸、大理石板、水墨幕帘或 35mm 胶片条背后。本库 `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库` 收录 **40 支（20 对 9:16 + 16:9）真 `yuva420p` 透明通道 VP9 WebM 转场（`alpha_trans_01..40_*.webm`）**，全库严格零人物合规（`contains_people: false`、`contains_vocals: false`）。

---

## 一、VP9 Alpha 解码死线与全屏覆盖峰值切点法则

操作 `44_` 透明 WebM 转场必须严格遵守两条不可妥协的底层铁律：

1. **输入前强制 `-c:v libvpx-vp9`**：FFmpeg 默认内置的 `vp9` 原生解码器会自动丢弃 WebM 的 `BlockAdditions` Alpha 平面，把真透明通道变成死黑底！**必须在 `-i <file>.webm` 之前显式声明 `-c:v libvpx-vp9`**，解码后的像素格式才会保持 `yuva420p`，再经 `format=rgba` 与主画布精准叠合。
2. **全屏遮挡峰值切点（`visual_cut_peak_sec`）零重叠硬切**：
   - 设 Shot A 结束时刻（即 Shot A → Shot B 的硬切时间点）为 `t_cut`；
   - 读取转场侧车 `<alpha_trans>.webm.meta.json` 中的 `measured_tech.visual_cut_peak_sec`（记为 `t_peak`，即实体叶片/墨迹完全封死画面 100% 像素的精确时刻）；
   - 将转场层精确摆放于 `t_start = max(0.0, t_cut - t_peak)`，并且 **Shot A 与 Shot B 之间采用 `micro_xfade: 0.0` 干净硬切**——因为切点完全被 `Alpha = 255` 的实体遮挡掩护，既无半透明重影（Double Exposure Ghosting），又保留干脆利落的物理动势。

---

## 二、`44_` 八大题材实体转场剪辑语法选型表

| 视觉题材与叙事功能 | 竖屏 `9:16` 实盘路径 (`44_`) | 横屏 `16:9` 实盘路径 (`44_`) | 适用情感与拟音配对 (`41_`) |
| :--- | :--- | :--- | :--- |
| **古风宫廷 / 换场启幕** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm` | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_02_中式雕花宫门对开_ChinesePalaceDoors_16x9.webm` | 进殿、跨越时空；配 `foley_44` 沉重宫门吱呀开 |
| **硬核安防 / 密室断电** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_03_拉丝钢金库机械快门_BrushedSteelVaultShutter_9x16.webm` | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_04_拉丝钢金库机械快门_BrushedSteelVaultShutter_16x9.webm` | 电梯密室、金库安保；配 `foley_46` 铁门闸咣当 |
| **水墨散文 / 匠艺流转** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_07_水墨豪放斜扫笔触_SumiInkBrushCurtain_9x16.webm` | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_08_水墨豪放斜扫笔触_SumiInkBrushCurtain_16x9.webm` | 榫卯木作、宣纸诗意；轻柔过渡，不抢旁白 |
| **高奢香氛 / 石台换景** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_23_奢华香槟大理石斜切合拢_ChampagneMarblePanels_9x16.webm` | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_24_奢华香槟大理石斜切合拢_ChampagneMarblePanels_16x9.webm` | 高奢商业、建筑美学；斜切石板与台面材质呼应 |
| **胶片纪实 / 时代倒带** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_19_复古35mm黑底胶片片头条_Vintage35mmFilmLeader_9x16.webm` | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_20_复古35mm黑底胶片片头条_Vintage35mmFilmLeader_16x9.webm` | 年代闪回、旧账本回溯；配 `foley_63` 胶片机启动 |
| **光学仪器 / 精密聚焦** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_27_战术哑光板岩镜头光圈叶片_TacticalIrisAperture_9x16.webm` | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_28_战术哑光板岩镜头光圈叶片_TacticalIrisAperture_16x9.webm` | EUV 光刻、精密制表、相机光学；配 `foley_61` 快门声 |
| **科技数据 / 赛博切换** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_15_赛博霓虹碳纤维六角蜂巢_CyberCarbonHexWipe_9x16.webm` | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_16_赛博霓虹碳纤维六角蜂巢_CyberCarbonHexWipe_16x9.webm` | 海底光缆、AI 引擎拆解、热岛数据切换 |
| **极速悬疑 / 凌厉切章** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_35_极速动感黑曜石竖条扫屏_MotionBlurObsidianBars_9x16.webm` | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_36_极速动感黑曜石竖条扫屏_MotionBlurObsidianBars_16x9.webm` | 悬疑高潮急转、预告片快切 |

---

## 三、剪辑频率克制法则与色彩融合

1. **全片限量原则**：一支 50–65 秒的短剧或科普片中，实体不透明转场（Opaque Wipe）仅应出现在 **幕与幕的大切换处（全片 2–3 次）**；普通镜头衔接仍使用干净硬切（Cut）或短溶叠化，避免频繁开关门造成视觉疲劳。
2. **边缘反锯齿与预乘 Alpha**：`44_` 全部素材在渲染时均采用 Straight Alpha 编码并设置 `-auto-alt-ref 0`，FFmpeg `overlay` 叠合时默认按直通 Alpha 计算，严禁误加 `format=rgb24` 丢失 Alpha 通道。
3. **声画同步微调**：在 `26_` `.edit.json` 中使用 `44_` 静音视觉转场时，务必设置 `"micro_xfade": 0.0, "use_audio": false`，再通过 `audio.sfx` 单独挂载同材质 `41_` 拟音并开启 `"align_peak": true`，可控性远高于绑定自带音轨。

---

## 四、实测 FFmpeg 真透明 VP9 实体转场精准缝合管线

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export FFMPEG=/opt/homebrew/bin/ffmpeg

# Shot A (0-3.0s) 硬切 Shot B (3.0-6.0s)，t_cut = 3.0s；
# 实体转场 alpha_trans_01 峰值 t_peak = 0.50s -> 转场起点 t_start = 2.50s
$FFMPEG -y \
  -i "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4" \
  -i "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_07_lantern_riverside_tea_dock_9x16_6s.mp4" \
  -c:v libvpx-vp9 -i "$ROOT/44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm" \
  -filter_complex "\
    [0:v]trim=0:3.0,setpts=PTS-STARTPTS,scale=1080:1920,fps=30,format=rgba[a];\
    [1:v]trim=0:3.0,setpts=PTS-STARTPTS,scale=1080:1920,fps=30,format=rgba[b];\
    [a][b]concat=n=2:v=1:a=0[base];\
    [2:v]fps=30,scale=1080:1920,format=rgba,setpts=PTS+2.50/TB[tr];\
    [base][tr]overlay=0:0:eof_action=pass:enable='between(t,2.50,3.60)',format=yuv420p[vout]" \
  -map "[vout]" -t 6.0 -c:v libx264 -profile:v high -crf 18 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/vp9_opaque_wipe_test.mp4
```
