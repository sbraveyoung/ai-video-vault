# Vault 57 — `22_` 84 套数据图表（桑基/瀑布/雷达/漏斗/甘特）财经与科普叙事视觉语法
# Data Infographic & Explainer Visual Grammar (`22_`): Sankey, Waterfall, Radar, Funnel & Gantt Narrative Architecture

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`22_infographic_and_data_videos_数据图表与科普动效视频`**（全库 84 项高帧率 `60fps` 滤色叠层 MP4 与真透明 VP9 WebM 数据可视化资产，覆盖柱状/折线/环表/网络拓扑/桑基现金流/金融瀑布桥/六维雷达/甘特排期/五阶转化漏斗/树状资本矩阵），建立 **论点逻辑 → 图表视觉选型 → 背景压暗留白 → 数字动态烧录** 的财经与硬核科普视觉语法。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、财经与科普“论点→图表”视觉语法选型矩阵（实盘校验）

数据可视化不是装饰画——**用错图表类型会直接切断观众认知链路**（例如用雷达图讲时间趋势，或用饼图讲多级现金流）。以下为全库 `22_` 实盘资产的精确语义映射表：

| 叙事论点类型 | 唯一推荐图表 | 实盘验证路径 (`22_infographic_and_data_videos_数据图表与科普动效视频/...`) | 画幅 / 规格 | 合成模式 | 最佳停留时长 |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **资金流向 / 收入拆解** | **桑基流向图** (`Sankey`) | `info_33_多流向桑基现金流图_SankeyCashFlow_9x16_4s.mp4` / `info_34_多流向桑基现金流图_SankeyCashFlow_16x9_4s.mp4` | `9:16` / `16:9` `60fps` | `screen_blend` | `4.0–6.0s` |
| **利润增减归因桥** | **金融瀑布图** (`Waterfall`) | `info_37_金融利润桥瀑布图_WaterfallProfitBridge_9x16_4s.mp4` / `info_38_金融利润桥瀑布图_WaterfallProfitBridge_16x9_4s.mp4` | `9:16` / `16:9` `60fps` | `screen_blend` | `4.0–6.0s` |
| **多维能力 / 方案对比** | **五/六维雷达图** (`Radar`) | `info_14_五维青蓝雷达多边形图_RadarPolygon5Axis_16x9_5s.webm`、`info_15_五维紫金双层对比雷达图_DualRadar5Axis_9x16_5s.mp4`、`info_35_六维能力雷达蛛网图_Radar6AxisExpand_9x16_4s.mp4`、`info_36_六维能力雷达蛛网图_Radar6AxisExpand_16x9_4s.mp4` | `16:9` / `9:16` | `alpha_over` / `screen_blend` | `4.5–5.5s` |
| **转化流失 / 筛选层级** | **五阶转化漏斗** (`Funnel`) | `info_41_五阶转化漏斗递减图_ConversionFunnel5Stage_9x16_4s.mp4` / `info_42_五阶转化漏斗递减图_ConversionFunnel5Stage_16x9_4s.mp4` | `9:16` / `16:9` `60fps` | `screen_blend` | `4.0–5.0s` |
| **项目排期 / 周期演进** | **多轨甘特图** (`Gantt`) | `info_39_多轨甘特里程碑排期图_GanttMilestoneBars_9x16_4s.mp4` / `info_40_多轨甘特里程碑排期图_GanttMilestoneBars_16x9_4s.mp4` | `9:16` / `16:9` `60fps` | `screen_blend` | `4.0–5.5s` |
| **增长趋势 / 竞速排名** | **柱状 / 竞速条** (`Bar`) | `info_01_霓虹青蓝递增柱状图_RisingBarChart_16x9_5s.mp4`、`info_59_悬浮四栏柱状竞速对比卡_AlphaBarRace4Col_9x16_4s.webm` | `16:9` / `9:16` | `screen_blend` / `alpha_over` | `4.0–5.0s` |
| **份额结构 / 关联网络** | **环表 / 树图 / 拓扑图** | `info_10_75占比翡翠环形仪表盘_RingGauge75_9x16_4s.mp4`、`info_45_比例嵌套树状资本矩阵_TreemapCapitalBlocks_9x16_4s.mp4`、`info_19_星空节点拓扑网络图_NodeNetworkGraph_16x9_5s.mp4` | `9:16` / `16:9` | `screen_blend` | `4.0–5.0s` |

---

## 二、高可读性信息图合成“三阶层次法”（Background Scrim Architecture）

将发光的青蓝/鎏金图表（`screen_blend`）直接叠在细节繁杂的高亮实景空镜上，会产生灾难性的视觉噪声。财经科普类大频道的黄金铁律是**“压暗背景、微糊景深、高亮前景图表、单色高反差注记”**：

1. **底轨压暗 + 微高斯虚化（Controlled Scrim）**：将主轨空镜做 `eq=brightness=-0.26:saturation=0.55,gblur=sigma=8`，把背景平均亮度锁在 `30–50`（8-bit）区间，既保留空间叙事纵深，又让 `22_` 图表的细线条在手机端清晰锐利。
2. **RGB 域无损滤色（`format=gbrp`）**：对于 `.mp4` 滤色图表，必须在 `format=gbrp` 下做 `blend=all_mode=screen`，绝不走 YUV 混合；对于真透明 `.webm`（如 `info_14_*.webm`、`info_59_*.webm`），**必须在 `-i` 前加 `-c:v libvpx-vp9`**。
3. **听觉数据节奏锚定**：图表柱条升起或节点展开瞬点，配入极低电平的 `02_audio_音频素材/sfx_高频音效/sfx_40_电子界面确认双哔声_UIConfirmBeep.wav`（`sync_peak_sec = 0.04s`, `-12 dB`）或 `41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_73_数字遥测数据流蜂鸣簇_DigitalTelemetryBeepCluster.wav`（`sync_peak_sec = 0.494s`），大幅强化“数据正在实时计算”的硬核可信度。

---

## 三、实测财经瀑布利润桥 + 背景压暗虚化 + 数据结论注记 FFmpeg 管线

以下命令在 16:9 商业桌面/地图空镜上构建完整财经分析镜头：压暗虚化底图 + `info_38` 金融利润桥瀑布图 + `42_` 财经栏目条 + 双哔数据提示音：

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "08_broll_videos_动态自然空镜视频/broll_196_黄铜罗盘空白羊皮纸特写_16x9_6s.mp4" \
  -i "22_infographic_and_data_videos_数据图表与科普动效视频/info_38_金融利润桥瀑布图_WaterfallProfitBridge_16x9_4s.mp4" \
  -c:v libvpx-vp9 -i "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm" \
  -i "02_audio_音频素材/sfx_高频音效/sfx_40_电子界面确认双哔声_UIConfirmBeep.wav" \
  -i "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_bass.wav" \
  -filter_complex "\
    [0:v]fps=30,scale=1920:1080,trim=0:5.0,setpts=PTS-STARTPTS,\
      eq=brightness=-0.25:saturation=0.55,gblur=sigma=8,format=gbrp[scrim_bg];\
    [1:v]fps=30,scale=1920:1080,setpts=PTS-STARTPTS+0.5/TB,format=gbrp[chart];\
    [scrim_bg][chart]blend=all_mode=screen:eof_action=pass,format=rgba[with_chart];\
    [2:v]fps=30,scale=1920:1080,setpts=PTS-STARTPTS+0.4/TB,format=rgba[l3];\
    [with_chart][l3]overlay=0:0:eof_action=pass,\
      drawtext=fontfile='/System/Library/Fonts/Hiragino Sans GB.ttc':text='净利率核心归因瀑布桥（+4.8 pct）':\
      fontsize=44:fontcolor=0xFFFFFF:x=168:y=816:enable='between(t,1.0,3.8)',\
      format=yuv420p[vout];\
    [3:a]adelay=500|500,volume=-11dB[beep];\
    [4:a]atrim=0:5.0,afade=t=in:st=0:d=0.3,afade=t=out:st=4.2:d=0.8,volume=-6dB[bass];\
    [bass][beep]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart /tmp/infographic_waterfall_demo.mp4
```

### 配套 NLE 骨架与标注贴片
- **多轨财经科普时间线 XML**：`16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_08_16x9横屏信息图数据科普骨架_16x9InfographicExplainer.xml` 与 `nle_18_横屏财经数据科普多层HUD时间线_FinancialDataMultiLayerHUD.xml`。
- **步骤拆解动态贴片**：串联多个数据结论时配合 `24_callout_and_kinetic_cards_动态信息卡与标注贴片/card_01_数字步骤徽章01弹窗_StepBadge01_9x16_3s.mp4`、`card_17_鎏金双段信息标注锚点_CalloutPinGold_9x16_4s.webm`。

---

## 四、数据可视化叙事 QA 核查清单（Infographic QA Gate）

1. **三秒一眼法则（3-Second Comprehension Rule）**：每张数据卡片只承载 **1 个主结论数字** 与 **<= 3 条对比维度**；若复杂图表停留短于 `3.5s`，观众尚未读完坐标轴就被切走，反而压低中段留存。
2. **禁止图表与平台角标撞车**：竖屏 `9:16` 使用 `info_59_*.webm`（实测 `transparent_viewport_bbox = [0, 0, 1080, 1004]`）时，下方标题与注释必须留在 `y ∈ [1020, 1450]` 安全带内，避开底部平台文案栏。
3. **图表时长扩展技巧**：若旁白解读某张 4.0s 图表需 7.0s，可在图表完成动画定格后的最后 0.5s 使用 `tpad=stop_mode=clone:stop_duration=3.0` 冻结数据定格态，严禁让图表反复从零重播分散注意力。
