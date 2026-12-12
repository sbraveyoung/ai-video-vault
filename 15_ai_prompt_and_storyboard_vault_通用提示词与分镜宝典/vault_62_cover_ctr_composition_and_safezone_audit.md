# Vault 62 — `21_` 70 套高点击率封面构图原则与抖音/视频号/小红书/B站 UI 防遮挡审计
# High-CTR Cover Composition (`21_`) & Cross-Platform UI Safe-Zone Audit (Douyin / WeChat / Xiaohongshu / Bilibili)

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`21_cover_and_thumbnail_templates_高点击率封面模板与安全区`**（全库 70 项资产 = 20 套平台 UI 防遮挡与构图黄金安全区透明遮罩 `safe_01..20` + 50 套竖版 `9:16` / 横版 `16:9` / `3:4` 高点击率封面边框 `cover_01..50`）。完整拆解 **移动端信息流缩略图 0.4 秒视觉扫视法则、跨平台裁切交集区计算、文字面积占比红线与程序化封面批量合成校验**。零人物绘制合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、四大主流中文平台 UI 遮挡与裁切交集像素全表（实盘实测）

封面点击率（CTR）腰斩的头号工程失误并非配色难看，而是**“原图看似精美，上架后主标题被主页 3:4 裁切劈成两半，或核心数字被右下角时长胶囊彻底盖死”**。全库 `safe_01..20` 已将各平台真实 UI 遮挡区固化为 RGBA 安全窗：

| 平台与展现场景 | 实盘安全区遮罩 (`21_cover_and_thumbnail_templates_高点击率封面模板与安全区/...`) | 画幅规格 | 实测透明安全窗 `transparent_viewport_bbox` `[x, y, w, h]` | 高危遮挡陷阱 |
| :--- | :--- | :---: | :---: | :--- |
| **抖音 9:16 全屏播放页** | `safe_01_抖音9比16全屏UI安全区遮罩_Douyin_9x16.png` | `1080x1920` | `[60, 252, 820, 1220]` | 右侧 `x>880` 互动按钮列、底部 `y>1472` 文案与音乐旋转盘 |
| **抖音个人主页 3:4 封面窗** | `safe_02_抖音个人主页3比4封面居中裁切框_DouyinProfileCrop_9x16.png` | `1080x1920` | `[44, 480, 992, 1016]` | 顶部 `y<480` 与底部 `y>1496` 在主页九宫格中会被硬裁！ |
| **微信视频号 9:16 全屏** | `safe_03_微信视频号9比16全屏安全区_WeChatChannels_9x16.png` | `1080x1920` | `[60, 236, 836, 1264]` | 底部状态与评论胶囊遮挡 `y>1500` |
| **微信视频号 6:7 信息流裁切** | `safe_04_微信视频号6比7信息流居中裁切框_WeChatFeed6x7_9x16.png` | `1080x1920` | `[24, 396, 1032, 1188]` | 转发至朋友圈/聊天卡片的居中缩略裁切基准 |
| **微信视频号 16:9 & 4:3 裁切** | `safe_05_微信视频号16比9横屏安全区_WeChatChannels_16x9.png` / `safe_06_微信视频号4比3横屏封面裁切参考_WeChat4x3Crop_16x9.png` | `1920x1080` | `[100, 176, 1600, 716]` / `[244, 88, 1432, 964]` | 信息流横向按 `4:3` 居中裁切，左右各 `244px` 不可放文字！ |
| **小红书 3:4 黄金封面** | `safe_07_小红书3比4封面黄金安全区_Xiaohongshu_3x4.png` | `1080x1440` | `[60, 188, 964, 1040]` | 顶部圆角与底部双列标题衔接区 |
| **B站 16:9 封面时长避让** | `safe_09_B站16比9封面时长角标避让安全区_Bilibili_16x9.png` | `1920x1080` | `[100, 188, 1720, 732]` | 右下角时长胶囊 + 左下角播放/弹幕统计条 |
| **通用构图几何引导线** | `safe_12_三分法黄金井字构图参考线_RuleOfThirds_16x9.png`、`safe_14_斐波那契黄金螺旋构图线_GoldenSpiral_16x9.png`、`safe_20_竖屏三段式短剧封面黄金构图框_TripleBandDrama_9x16.png` | `16:9` / `9:16` | 三分交点与螺旋重心 | 主视觉主体锚定在三分交点或中央三段带 `[52, 520, 976, 940]` |

> **跨平台“一图通吃”安全交集公式**：若同一张 `9:16` 封面同时分发抖音（`safe_01 ∩ safe_02`）与微信视频号（`safe_03 ∩ safe_04`），核心标题与焦点道具必须严格锁死在四窗交集矩形 **`x ∈ [60, 880], y ∈ [480, 1472]`（宽 `820px`, 高 `992px`）** 之内！

---

## 二、高点击率（CTR）封面视觉工程四大黄金律

1. **0.4 秒缩略图信息压缩律**：信息流中每张封面在手机屏幕上实际仅宽 `4–5 cm`。文字总数严格控制为 **主标题 `4–8` 字（超大字号 `110–148px`）+ 副标签 `<= 10` 字（`48–64px`）**，总文字面积不超过画幅 `28%`。
2. **三色高反差互补系统**：严禁超过 3 种主色相。高转化经典配色对应库内实盘边框：
   - **古风权谋 / 历史秘闻**（暗墨 + 鎏金 + 朱砂红）：`21_cover_and_thumbnail_templates_高点击率封面模板与安全区/cover_01_古风鎏金印章竖版边框_AncientGoldSeal_9x16.png` / `cover_34_古风鎏金水墨御卷边框_AncientImperialScroll_16x9.png`
   - **悬疑罪案 / 揭秘警示**（冷黑 + 警示红 + 亮白）：`cover_04_悬疑罪案警示封条竖版框_CrimeRedTape_9x16.png` / `cover_32_悬疑红警胶片边框_SuspenseRedAlert_16x9.png`
   - **硬核科技 / 财经知识**（深靛蓝 + 霓虹青/高能黄）：`cover_06_赛博科技发布会霓虹顶栏_TechKeynoteCyber_16x9.png` / `cover_09_知识博主三行大字顶部横幅_KnowledgeTopBanner_9x16.png`
   - **高奢美学 / 治愈生活**（香槟金 / 奶油白 + 深炭灰）：`cover_12_高奢香槟金时尚杂志封面框_LuxuryMagazine_9x16.png` / `cover_45_治愈奶油圆角拍立得边框_CozyCreamPolaroid_9x16.png`
3. **文字背后必须有局部压暗或粗描边（Legibility Contrast >= 7:1）**：使用 `/System/Library/Fonts/STHeiti Medium.ttc`，配 `6–8px` 纯黑外描边或底部暗角渐变遮罩（`39_/depthmatte_09`），杜绝亮底白字“隐身”。
4. **视觉缺口制造好奇心（Curiosity Gap）**：画面展现反常线索道具（如 `27_story_clue_inserts_短剧关键线索道具特写/insert_01_antique_pocket_watch_velvet_9x16.png`）+ 文案抛出半截悬念而非直接剧透答案。

---

## 三、全自动封面生成与安全区双重审计 CLI 管线

库内已内置两套生产级封面自动化脚本与交互浏览器审计工作室：

```bash
# 1. 使用库内一键安全区封面合成器（先 --dry-run 验证坐标，再正式出图）
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B \
  "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/auto_cover_safezone_composer.py" \
  --platform douyin_9x16 --title "三分钟看懂核心周期" \
  --subtitle "宏观流动性全链拆解" --output /tmp/cover_douyin_9x16.png --dry-run

# 2. 批量多平台封面生成器查看可用参数
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B \
  "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_batch_cover_generator.py" --help
```

### 实测 FFmpeg 封面合成 + 安全区叠加审计图（产出正式封面与红线质检图）

```bash
# Step A: 生成无遮罩正式封面（背景空镜 + 21_ 封面边框 + 粗黑体高反差双行标题）
/opt/homebrew/bin/ffmpeg -y \
  -i "27_story_clue_inserts_短剧关键线索道具特写/insert_01_antique_pocket_watch_velvet_9x16.png" \
  -i "21_cover_and_thumbnail_templates_高点击率封面模板与安全区/cover_31_悬疑红警胶片边框_SuspenseRedAlert_9x16.png" \
  -filter_complex "\
    [0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=contrast=1.08:brightness=-0.06,format=rgba[bg];\
    [1:v]scale=1080:1920,format=rgba[frame];\
    [bg][frame]overlay=0:0,\
      drawtext=fontfile='/System/Library/Fonts/STHeiti Medium.ttc':text='停摆十二年的怀表':\
      fontsize=104:fontcolor=0xFFE135:borderw=7:bordercolor=0x000000:x=(1080-text_w)/2:y=560,\
      drawtext=fontfile='/System/Library/Fonts/STHeiti Medium.ttc':text='真相藏在第三层暗格':\
      fontsize=56:fontcolor=0xFFFFFF:borderw=4:bordercolor=0x000000:x=(1080-text_w)/2:y=700[cover]" \
  -map "[cover]" -frames:v 1 /tmp/cover_final_9x16.png

# Step B: 叠合抖音安全区遮罩导出可视化 QA 质检图（核查零遮挡后交付 Step A 产物）
/opt/homebrew/bin/ffmpeg -y \
  -i /tmp/cover_final_9x16.png \
  -i "21_cover_and_thumbnail_templates_高点击率封面模板与安全区/safe_01_抖音9比16全屏UI安全区遮罩_Douyin_9x16.png" \
  -filter_complex "[0:v][1:v]overlay=0:0" -frames:v 1 /tmp/cover_qa_audit_9x16.png
```

> **交互式可视化排版审计**：可直接打开 `17_html5_webgl_motion_templates_交互式动态视觉模板/studio_37_高点击率封面排版与平台安全区导出器_CoverSafeZoneStudio.html` 与 `studio_86_douyin_wechat_cover_safezone_tester.html` 在线切换抖音/视频号/B站/小红书四套遮罩实时验图。

---

## 四、封面发布前防遮挡 QA 门（Cover QA Gate）

1. **缩微 15% 眼动测试**：将成图缩小至 `160px` 宽（模拟手机双列瀑布流真实物理尺寸），必须在 `0.5s` 内完整读出主标题全部汉字。
2. **禁止把安全区测试线误带入正式封面**：`safe_01..20` 仅作审计质检叠加层，交付文件必须为未叠加 `safe_*` 的纯净成图。
3. **无锯齿 PNG/JPG 双交付**：主归档保存无损 RGB PNG，上传平台若限体积 `< 2 MB` 再用质量 `92` 导出 sRGB JPEG。
