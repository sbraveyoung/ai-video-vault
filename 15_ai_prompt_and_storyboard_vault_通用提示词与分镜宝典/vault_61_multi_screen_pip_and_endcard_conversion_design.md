# Vault 61 — `29_` 多屏画中画槽位 (`slot_bboxes_px`) 与 `30_` 双窗片尾高转化导流设计
# Multi-Screen PiP Slot Engineering (`29_`) & Dual-Window Endcard Conversion Design (`30_`)

> **定位与合规声明 / Scope & Compliance**：本手册系统打通 **`29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板`**（36 项 60fps 滤色多屏框与真透明 WebM 画中画模板）和 **`30_endcards_and_chapter_bumpers_片头片尾与章节过场卡`**（32 项含章节过场与单/双推荐窗高转化片尾卡），全面讲解如何基于侧车精确坐标 `slot_bboxes_px` 与 `endcard_slot_bboxes_px` 实现 **零畸变等比填充、多视角同步叙事与片尾高点击率导流闭环**。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、`29_` 多屏/画中画实盘槽位几何坐标总表（实盘校验）

AI 剪辑多屏最常犯的错误是将 `16:9` 视频硬压扁塞进正方形或窄竖槽导致严重拉伸畸变。`29_` 每一项侧车都精确给出了每个槽位的 `x, y, w, h` 与目标画幅 `aspect`，入槽时**强制执行 `scale=w:h:force_original_aspect_ratio=increase,crop=w:h`**（满框居中裁切，绝对禁止变形拉伸！）：

| 实盘验证路径 (`29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板/...`) | 画幅 | 合成模式 | 实测 `slot_bboxes_px` 坐标清单 | 最佳叙事用途 |
| :--- | :---: | :---: | :--- | :--- |
| `rig_01_竖屏上下双拼霓虹流光框_Vert2PanelNeonSplit_9x16_4s.mp4` | `9:16` | `screen_blend` | Slot 1: `[60, 140, 960, 790]` (`96:79`)<br>Slot 2: `[60, 990, 960, 790]` (`96:79`) | 上下双线索并行、改造前后对比 |
| `rig_04_竖屏左右对比分屏框_VertSideBySideCompare_9x16_4s.mp4` | `9:16` | `screen_blend` | Slot 1: `[44, 240, 480, 1440]` (`1:3`)<br>Slot 2: `[556, 240, 480, 1440]` (`1:3`) | 竖向双场景同步推进、A/B 评测 |
| `rig_08_竖屏赛博HUD双窗对比框_VertCyberHUDCompare_9x16_4s.mp4` | `9:16` | `screen_blend` | Slot 1: `[72, 160, 936, 760]`<br>Slot 2: `[72, 1000, 936, 760]` | 科技参数拆解、案发现场双机位监控 |
| `rig_13_横屏左右双栏霓虹对比框_Horiz2ColNeonSplit_16x9_4s.mp4` | `16:9` | `screen_blend` | Slot 1: `[70, 96, 864, 888]` (`~1:1`)<br>Slot 2: `[986, 96, 864, 888]` (`~1:1`) | 宏观中外对照、今昔变迁双栏对照 |
| `rig_16_横屏右上角科技画中画框_HorizPIPTopRight_16x9_4s.mp4` | `16:9` | `screen_blend` | Slot 1: `[0, 0, 1920, 1080]` (`16:9`)<br>Slot 2: `[1340, 64, 512, 288]` (`16:9`) | 主屏讲宏观看板 + 右上角实时局部特写 |
| `rig_20_横屏双手机对比展示机身框_HorizDualPhoneBezel_16x9_4s.mp4` | `16:9` | `screen_blend` | Slot 1: `[380, 90, 460, 900]`<br>Slot 2: `[1080, 90, 460, 900]` | 横屏频道展示双竖屏短视频/界面对比 |

---

## 二、`30_` 高转化片尾推荐窗（Endcard）坐标与心理导流机制

单支视频播完若直接黑屏结束，用户跳出率超过 `92%`；而在最后 `4.0–5.0s` 接入动态预览画中画 + 视觉视线引导的片尾推荐卡，可将频道**跨集连看率（Binge-Watch Conversion）提升 `2.5×–4×`**。

| 片尾实盘路径 (`30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/...`) | 画幅 / 时长 | 实测 `endcard_slot_bboxes_px` | 实测标题安全框 `text_safe_bbox_px` | 峰值 `sync_peak_sec` |
| :--- | :---: | :--- | :--- | :---: |
| `bumper_09_抖音竖屏下集预告双框片尾_DouyinNextEpOutro_9x16_4s.mp4` | `9:16` / `4.0s` | Slot 1: `[108, 340, 864, 486]` (`16:9`) | `[120, 1260, 840, 220]` | `0.75s` |
| `bumper_10_抖音高能关注引导暗金片尾_DouyinGoldFollowOutro_9x16_4s.mp4` | `9:16` / `4.0s` | Slot 1: `[108, 340, 864, 486]` (`16:9`) | `[120, 1260, 840, 220]` | `1.19s` |
| `bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4` | `16:9` / `5.0s` | Slot 1: `[132, 286, 768, 432]` (`16:9`)<br>Slot 2: `[1020, 286, 768, 432]` (`16:9`) | `[420, 74, 1080, 136]` | `0.95s` |
| `bumper_20_横屏黑金双推荐窗高奢片尾_DualEndcardGold_16x9_4.5s.mp4` | `16:9` / `4.5s` | Slot 1: `[132, 286, 768, 432]` (`16:9`)<br>Slot 2: `[1020, 286, 768, 432]` (`16:9`) | `[420, 74, 1080, 136]` | `1.19s` |

### 双窗片尾高转化三大设计法则
1. **槽内必须是动态预览（Silent Loop Motion）**：往 `768x432` 双窗里塞静音的高光动态画面（下集反转最炸裂的 4 秒片段），绝不塞静态缩略图；动态画面吸引眼动注视的点击率是静态图的 `1.8×`。
2. **双窗差异化承接**：左窗（Slot 1）放**“强叙事续集（下集高能预告）”**，右窗（Slot 2）放**“底层方法论/同系列合集”**，覆盖两类不同决策动机的观众。
3. **听觉锤闭环**：片尾切入时配合 `45_` 听觉锤（`mnemonic_17` 或 `mnemonic_41`）锁定 `sync_peak_sec`，并用 `drawtext` 在 `text_safe_bbox_px` 渲染 8 字以内的强行动指令（如“点击左窗看终局反转”）。

---

## 三、实测程序化读取 `slot_bboxes_px` + FFmpeg 多屏与双窗片尾合成

### 3.1 竖屏上下双拼动态分屏（`rig_01` + 两段实盘空镜，RGB 滤色零抬黑）

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "08_broll_videos_动态自然空镜视频/broll_01_日照金山云海流光空镜_9x16_6s.mp4" \
  -i "08_broll_videos_动态自然空镜视频/broll_161_冷峻刑侦临床暗黑悬疑地下车库_9x16_6s.mp4" \
  -i "29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板/rig_01_竖屏上下双拼霓虹流光框_Vert2PanelNeonSplit_9x16_4s.mp4" \
  -filter_complex "\
    color=c=black:s=1080x1920:r=30:d=4.0,format=yuv420p[canvas];\
    [0:v]fps=30,trim=0:4.0,setpts=PTS-STARTPTS,scale=960:790:force_original_aspect_ratio=increase,crop=960:790[top_slot];\
    [1:v]fps=30,trim=0:4.0,setpts=PTS-STARTPTS,scale=960:790:force_original_aspect_ratio=increase,crop=960:790[bot_slot];\
    [canvas][top_slot]overlay=60:140[c1];\
    [c1][bot_slot]overlay=60:990,format=gbrp[dual_base];\
    [2:v]fps=30,scale=1080:1920,trim=0:4.0,setpts=PTS-STARTPTS,format=gbrp[rig_frame];\
    [dual_base][rig_frame]blend=all_mode=screen,format=yuv420p[vout]" \
  -map "[vout]" -an -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/multiscreen_rig01_demo.mp4
```

### 3.2 横屏 16:9 双窗推荐片尾一键合成（`bumper_19` 精确嵌入两段 768x432 预览）

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4" \
  -i "08_broll_videos_动态自然空镜视频/broll_127_深海水下通透上升气泡奇观_16x9_6s.mp4" \
  -i "08_broll_videos_动态自然空镜视频/broll_196_黄铜罗盘空白羊皮纸特写_16x9_6s.mp4" \
  -filter_complex "\
    [0:v]fps=30,scale=1920:1080,trim=0:5.0,setpts=PTS-STARTPTS,format=yuv420p[base];\
    [1:v]fps=30,trim=0:5.0,setpts=PTS-STARTPTS,scale=768:432:force_original_aspect_ratio=increase,crop=768:432[s1];\
    [2:v]fps=30,trim=0:5.0,setpts=PTS-STARTPTS,scale=768:432:force_original_aspect_ratio=increase,crop=768:432[s2];\
    [base][s1]overlay=132:286[p1];\
    [p1][s2]overlay=1020:286,\
      drawtext=fontfile='/System/Library/Fonts/STHeiti Medium.ttc':text='继续观看下一集深度解析':\
      fontsize=56:fontcolor=0xFFFFFF:x=(1920-text_w)/2:y=112[vout]" \
  -map "[vout]" -map 0:a -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart /tmp/dual_endcard_demo.mp4
```

> **AE / NLE 一键自动化**：After Effects 直接运行 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/ae_16_auto_build_multiscreen_comp_from_slot_bboxes.jsx`；Premiere/Resolve 导入 `nle_03_竖屏上下双栏对比分屏布局_VertSplitCompare.xml` 或 `nle_05_横屏四宫格多视角对比网格_QuadGridCompare.xml`。

---

## 四、多屏与片尾 QA 检查门（Layout QA Gate）

1. **像素奇偶数校准**：所有 `scale` 与 `crop` 宽高必须为偶数（`29_`、`30_` 全库坐标均已预对齐为偶数），严禁在 `yuv420p` 下产生奇数裁切报错。
2. **禁止片尾双窗音轨混放**：嵌入 `bumper_19`/`20` 槽位内的两段下集预告视频**必须彻底静音**（只取视频流），听觉专注由片尾卡主音轨或 `45_` 听觉锤掌控。
3. **双窗进场延迟匹配**：如果片尾背景框在 `0.0–0.6s` 有缩放展开入场动效，建议给槽位视频同步加 `fade=t=in:st=0.45:d=0.35`，避免视频窗早于边框凭空冒出。
