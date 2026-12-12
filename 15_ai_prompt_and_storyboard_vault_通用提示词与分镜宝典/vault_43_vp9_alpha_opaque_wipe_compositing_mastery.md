# Vault 43 — `44_` 真透明 VP9 `yuva420p` 实体遮罩单通道转场精确对齐与防黑边工艺
# Mastering True-Alpha VP9 (`yuva420p`) Opaque Wipe Transitions (`44_`): Frame Alignment & Anti-Fringe Compositing

> **定位与合规声明 / Scope & Compliance**：本手册专攻 **`44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库`**（全库 40 项真透明实体遮罩转场，涵盖 9:16 竖屏与 16:9 横屏双版本）。相比 `03_` 黑底滤色光效（`screen_blend`）与 `39_` 灰度蒙版（`luma_matte`），`44_` 具备**原生实心遮挡材质（雕花宫门、金库钢门、丝绒幕布、水墨笔触、折纸羊皮纸）+ 真实 8-bit Alpha 通道**，可在任意高亮/白底画面上干净切镜而不发灰。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、三大转场合成机制技术对比（为什么需要 `44_` 真透明实体遮罩）

| 转场技术路线 | 素材类目 | 像素格式与编解码 | 适用底图亮度 | 典型缺陷风险 | 正确合成模式 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **黑底光学滤色** | `03_` / `31_` | H.264 `yuv420p` | 中暗调最佳；纯白底图几乎不可见 | YUV 空间直接滤色会抬高黑位发灰 | `format=gbrp` + `blend=all_mode=screen` |
| **灰度亮度蒙版** | `03_` / `39_` | H.264 灰度 `yuv420p` | 任意亮度 | 需要双输入 `alphamerge`，无自身实体材质 | `alphamerge` 赋给 Shot B 后 `overlay` |
| **真透明实体遮罩** | **`44_`** | **VP9 `yuva420p` WebM** | **全亮度通吃（含纯白底图）** | **若漏写 `-c:v libvpx-vp9` 解码器，FFmpeg 默认丢弃 Alpha 变纯黑遮挡！** | **`-c:v libvpx-vp9` 解码 + `overlay` 直叠** |

---

## 二、`44_` 实盘资产 `visual_cut_peak_sec` 精确切点索引表

实心遮罩转场的底层逻辑是：**在遮罩 100% 覆盖全画幅的精确单帧（`visual_cut_peak_sec`）瞬间，底轨从 Shot A 硬切至 Shot B**。切早 1 帧会看到 Shot B 提前漏出，切晚 1 帧会看到 Shot A 滞留穿帮。下表列出已核验的 `44_` 资产实测切点（全部 `30fps`）：

| 资产相对路径 (`44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/...`) | 画幅 | 总时长 | 实测 `visual_cut_peak_sec` | 对应切镜帧 (`@30fps`) | 适配题材 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm` | `9:16` | `1.4s` | `0.6667s` | 第 `20` 帧 | 古风权谋、宫廷换场 |
| `alpha_trans_02_中式雕花宫门对开_ChinesePalaceDoors_16x9.webm` | `16:9` | `1.4s` | `0.6667s` | 第 `20` 帧 | 历史纪录片、国风横屏 |
| `alpha_trans_04_拉丝钢金库机械快门_BrushedSteelVaultShutter_16x9.webm` | `16:9` | `1.3s` | `0.6333s` | 第 `19` 帧 | 财经揭秘、豪门金库、硬核科技 |
| `alpha_trans_06_深红丝绒剧院幕布_CrimsonVelvetCurtains_16x9.webm` | `16:9` | `1.5s` | `0.7333s` | 第 `22` 帧 | 悬疑剧场、艺术品鉴、颁奖落版 |
| `alpha_trans_07_水墨豪放斜扫笔触_SumiInkBrushCurtain_9x16.webm` | `9:16` | `1.3s` | `0.6667s` | 第 `20` 帧 | 武侠仙侠、国潮短剧 |
| `alpha_trans_08_水墨豪放斜扫笔触_SumiInkBrushCurtain_16x9.webm` | `16:9` | `1.3s` | `0.6667s` | 第 `20` 帧 | 文化专栏、山水纪录 |
| `alpha_trans_10_液态拉丝鎏金缎带_LiquidGoldRibbonSweep_16x9.webm` | `16:9` | `1.3s` | `0.6667s` | 第 `20` 帧 | 高奢商业、珠宝展台 |
| `alpha_trans_13_建筑木纹百叶窗开合_WoodenSlattedBlinds_9x16.webm` | `9:16` | `1.3s` | `0.6333s` | 第 `19` 帧 | 室内探店、建筑空间、民国宅院 |
| `alpha_trans_16_赛博霓虹碳纤维六角蜂巢_CyberCarbonHexWipe_16x9.webm` | `16:9` | `1.3s` | `0.6333s` | 第 `19` 帧 | 赛博科幻、芯片与 AI 发布 |
| `alpha_trans_19_复古35mm黑底胶片片头条_Vintage35mmFilmLeader_9x16.webm` | `9:16` | `1.3s` | `0.6333s` | 第 `19` 帧 | 年代剧、胶片回忆闪回 |
| `alpha_trans_22_折纸米白羊皮纸菱形闭合_OrigamiParchmentFold_16x9.webm` | `16:9` | `1.4s` | `0.6667s` | 第 `20` 帧 | 知识科普、手账书信叙事 |
| `alpha_trans_31_新闻快讯红白极速斜切条_BreakingNewsSlashBars_9x16.webm` | `9:16` | `1.2s` | `0.5667s` | 第 `17` 帧 | 突发快讯、热点财经评论 |

---

## 三、VP9 Alpha 防黑边与 Straight/Premultiplied 通道防坑工艺

### 3.1 致命陷阱一：忘记显式指定 `-c:v libvpx-vp9`
FFmpeg 默认内置 `vp9` 解码器在多版本编译下**默认忽略 WebM 的 `BlockAdditions` Alpha 平面**，导致 `yuva420p` 被错误降级为不透明 `yuv420p`，整段画面被黑底彻底盖死。
- **铁律**：凡读取 `.webm` 透明素材，**必须在对应的 `-i` 参数之前紧贴声明 `-c:v libvpx-vp9`**！

### 3.2 致命陷阱二：缩放与边缘色溢黑边（Dark Halos / Premultiplied Fringing）
当 `yuva420p` 透明边缘在未转换至 `rgba` 或使用不当插值核（如强振铃 Lanczos）做缩放时，半透明过渡像素会混入黑色底色形成“脏灰黑边”。
- **抗黑边标准链路**：
  1. 解码后立刻转至全精度 `format=rgba`；
  2. 如需缩放，先执行 `premultiply=inplace=1` → `scale=W:H:flags=bilinear` → `unpremultiply=inplace=1`；
  3. 叠加时显式开启 `overlay=0:0:format=auto:shortest=0:eof_action=pass`，并在 RGB 域合成后再转 `format=yuv420p` 输出。

### 3.3 动态读取 `visual_cut_peak_sec` 并生成精准 FFmpeg 偏移的 Python 脚本

```python
import json, subprocess
from pathlib import Path

root = Path("/Users/sbraveyoung/Downloads/AI/video")
trans = "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm"
meta = json.loads((root / f"{trans}.meta.json").read_text(encoding="utf-8"))

t_cut = 4.000  # Shot A 精确在 4.000s 切换至 Shot B
peak = float(meta["measured_tech"]["visual_cut_peak_sec"])  # 0.6667s
t_overlay_start = round(max(0.0, t_cut - peak), 4)          # 3.3333s
print(f"Cut at {t_cut}s | Peak={peak}s | Overlay start={t_overlay_start}s")
```

---

## 四、实测单通道 VP9 真透明实体转场 + 拟音同步 FFmpeg 命令

以下脚本演示在 `t = 4.000s` 用 `alpha_trans_01`（雕花宫门对开，`peak = 0.6667s`）无缝衔接两段 `9:16` 空镜，并在门扉闭合瞬点精确叠加 `41_` 拟音与 `02_` 冲击音效：

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4" \
  -i "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_05_snowy_northern_cabin_9x16_6s.mp4" \
  -c:v libvpx-vp9 -i "44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm" \
  -i "41_ai_drama_prop_foley_and_impacts_短剧道具拟音与动作音效库/foley_17_古董木箱吱呀开启_AntiqueChestCreakOpen.wav" \
  -filter_complex "\
    [0:v]fps=30,scale=1080:1920,trim=0:4.0,setpts=PTS-STARTPTS,format=rgba[shotA];\
    [1:v]fps=30,scale=1080:1920,trim=0:4.0,setpts=PTS-STARTPTS,format=rgba[shotB];\
    [shotA][shotB]concat=n=2:v=1:a=0[base_ab];\
    [2:v]fps=30,format=rgba,setpts=PTS-STARTPTS+3.3333/TB[wipe];\
    [base_ab][wipe]overlay=0:0:eof_action=pass,format=yuv420p[vout];\
    [0:a]atrim=0:4.0,asetpts=PTS-STARTPTS[a1];\
    [1:a]atrim=0:4.0,asetpts=PTS-STARTPTS[a2];\
    [a1][a2]acrossfade=d=0.15:c1=tri:c2=tri[ab_bed];\
    [3:a]adelay=3011|3011,volume=-8dB[a_foley];\
    [ab_bed][a_foley]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart /tmp/vp9_alpha_wipe_demo.mp4
```

*(注：`foley_17` 侧车实测 `sync_peak_sec = 0.989s`，故 `t_cut (4.000) - 0.989 = 3.011s = 3011ms`，确保音效高潮与门扉合拢帧 0ms 锁定。)*

---

## 五、防黑边与帧对齐验收检查（QA Gate）

1. **Alpha 通道存活验证**：执行 `ffprobe -v error -c:v libvpx-vp9 -select_streams v:0 -show_entries stream=pix_fmt -of csv=p=0 <file.webm>`，必须返回 `yuva420p`。
2. **三帧穿帮抽检**：用 FFmpeg 导出 `t_cut - 0.033s`、`t_cut`、`t_cut + 0.033s` 三帧静态图检查，峰值帧必须呈现 100% 实心遮挡且左右边缘无 1px 透底漏缝。
3. **帧率锁定一致性**：`44_` 全库为 `30.0 fps`，若工程母版为 `60fps`，切镜时间 `t_cut` 必须取偶数帧时刻，避免半帧相位偏移。
