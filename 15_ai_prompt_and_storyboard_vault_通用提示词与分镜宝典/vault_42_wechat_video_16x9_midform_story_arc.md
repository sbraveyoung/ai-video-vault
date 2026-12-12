# Vault 42 — 微信视频号 & B站 16:9 深度中视频三幕叙事与视觉换景节奏手册
# WeChat Channels & Bilibili 16:9 Mid-Form Three-Act Narrative & Visual Refresh Pacing Playbook

> **定位与合规声明 / Scope & Compliance**：本手册面向横屏 `16:9`（`1920x1080`, `30fps/60fps`, `BT.709 TV`, `-14 LUFS`）的 3–8 分钟财经分析、硬核科技解读、历史人文深度中视频，系统拆解 **三幕叙事骨架、视觉防疲劳换景周期（Visual Refresh Cadence）、章节过场卡与双窗片尾导流**。引用资产全部实盘校验且零人物/零卡通/零人声（`contains_people: false`, `contains_vocals: false`）。

---

## 一、16:9 深度中视频三幕结构与视觉换景节奏模型

与 9:16 竖屏靠高频强刺激维持留存不同，微信视频号（偏熟人社交转发与完播时长加权）和 B站（偏一键三连、弹幕互动与平均播放进度）要求**逻辑纵深与可控的视觉呼吸感**。核心节奏指标为 **Visual Refresh Interval（视觉换景间隔）**：每隔 `6–10s` 必须发生一次景别、信息载体或空间维度变化，但严禁无意义高频闪白导致大脑认知过载。

| 叙事幕次 | 占比 & 时长 (以 4min 为例) | 叙事功能 | 推荐单镜时长 (ASL) | 视觉载体交替公式 | 听觉配乐与空间配置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **冷开场与核心抛问 (Cold Open)** | `0%–8%` (`0:00–0:20`) | 抛出反直觉结论或宏观数据冲突，建立“为什么现在必须看”的紧迫感 | `2.5s–4.0s` | 宏观延时空镜 (`08_`) → 核心结论数字图表 (`22_`) → 章节标题卡 (`30_`) | `35_` 横屏钩子 + `45_` 资讯听觉锤 (`-8 dB`) + 干净口播 (`-6 dB`) |
| **第一幕：背景建构与问题拆解** | `8%–35%` (`0:20–1:24`) | 界定概念边界、历史脉络与核心指标 | `4.5s–7.5s` | B-Roll 空镜 (`08_`) ↔ 多屏画中画对比 (`29_`) ↔ 栏目字幕条 (`42_`) | `40_` 四轨配乐仅开 `harmony_pad` + `bass`，避开人声主频 |
| **第二幕：多维证据链与中点翻转** | `35%–78%` (`1:24–3:07`) | 用 2–3 个独立论据逐层剥茧，在 `50%` 处给出关键转折（Midpoint Twist） | `3.5s–6.0s` | 桑基/瀑布/雷达数据视频 (`22_`) ↔ 实景昼夜对照 (`18_`) ↔ 蓝图底板 (`42_`) | 论点递进加入 `drums` 脉冲；中点反转切入 `44_` 实体遮罩转场 + `30_` 章节过场卡 |
| **第三幕：底层总结与片尾导流** | `78%–100%` (`3:07–4:00`) | 升华核心洞见，留出 `5.0s` 干净双窗推荐片尾承接下一支视频 | `4.0s–6.5s` | 缓推远景 (`08_` + `06_` LUT) → 金句卡片 (`46_`) → 双窗片尾 (`30_`) | 尾段展开完整四轨 `lead_melody` 推高情绪，最后 `4.0s` 落 `45_` 频道声音标识 |

---

## 二、微信视频号 vs B站 16:9 平台安全区与封面裁切矩阵

横屏中视频常出现“B站右侧进度条/时长角标遮挡图表图例”或“视频号信息流 4:3 自动裁切吃掉两侧文字”的事故。制作前必须按以下实测像素窗锁死版心：

| 平台场景 | 实盘安全区参考模板（`21_`） | 实测安全透明窗 `transparent_viewport_bbox` `[x, y, w, h]` | 关键避让规则 |
| :--- | :--- | :--- | :--- |
| **微信视频号 16:9 播放页** | `21_cover_and_thumbnail_templates_高点击率封面模板与安全区/safe_05_微信视频号16比9横屏安全区_WeChatChannels_16x9.png` | `[100, 176, 1600, 716]` | 右侧留白 `>= 220px` 避让互动浮标，底部 `y > 892` 禁放图表坐标轴 |
| **微信视频号 4:3 信息流裁切** | `21_cover_and_thumbnail_templates_高点击率封面模板与安全区/safe_06_微信视频号4比3横屏封面裁切参考_WeChat4x3Crop_16x9.png` | `[244, 88, 1432, 964]` | 封面主标题与核心数字严格锁在 `x ∈ [244, 1676]` 中央 4:3 区域 |
| **B站 16:9 推荐流封面** | `21_cover_and_thumbnail_templates_高点击率封面模板与安全区/safe_09_B站16比9封面时长角标避让安全区_Bilibili_16x9.png` | `[100, 188, 1720, 732]` | 右下角时长胶囊与左下角播放量角标区域严禁放置核心结论文字 |
| **B站/视频号通用双窗片尾** | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4` | Slot 1: `[132, 286, 768, 432]`, Slot 2: `[1020, 286, 768, 432]`, 标题: `[420, 74, 1080, 136]` | 双窗均为标准 `16:9`（`768x432`），完美匹配平台原生推荐卡片挂件 |

---

## 三、三类高频 16:9 中视频实盘资产组合蓝图

| 频道赛道 | 剧本蓝图 / NLE 骨架 | 章节过场 (`30_`) 与字幕条 (`42_`) | 核心视觉证据 (`22_` / `29_`) | 配乐与片尾听觉锤 (`40_` / `45_`) |
| :--- | :--- | :--- | :--- | :--- |
| **宏观财经拆解** | `43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_21_finance_explainer_liquidity_cycles_visualized.md` | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_22_横屏财经科普极简白金章节卡_FinanceMinimalCard_16x9_3.5s.mp4` + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm` | `22_infographic_and_data_videos_数据图表与科普动效视频/info_34_多流向桑基现金流图_SankeyCashFlow_16x9_4s.mp4` + `info_38_金融利润桥瀑布图_WaterfallProfitBridge_16x9_4s.mp4` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_05_financial_news_pulse.json` (`112 BPM`) + `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_36_数据看板疾速钟音汇总_DataDashboardRapidChimeSummaryCue.wav` |
| **硬核科技科普** | `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_15_横屏微信中视频三分钟章节科普_WeChat3MinChapterExplainer.xml` | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_18_横屏赛博故障全息过场面板_CyberGlitchPanel_16x9_3.5s.webm` + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_22_科学蓝图网格标注条_BlueprintGridRibbon_16x9.webm` | `22_infographic_and_data_videos_数据图表与科普动效视频/info_36_六维能力雷达蛛网图_Radar6AxisExpand_16x9_4s.mp4` + `29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板/rig_16_横屏右上角科技画中画框_HorizPIPTopRight_16x9_4s.mp4` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_10_tech_keynote_innovation.json` (`116 BPM`) + `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_01_晶透泛音微光和弦_GlassyHarmonicShimmerChord.wav` |
| **历史人文纪录** | `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_02_横屏16x9中视频章节纪录骨架_ChapterDocSkeleton.xml` | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_17_横屏古风宣纸朱印转章卡_InkSealChapterWipe_16x9_4.2s.mp4` + `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_14_黑色纪录片石板竖标_NoirDocSlateStrip_16x9.webm` | `38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_13_silk_road_desert_caravanserai_16x9_6s.mp4` + `29_multiscreen_and_pip_rigs_多屏分镜与画中画动态模板/rig_13_横屏左右双栏霓虹对比框_Horiz2ColNeonSplit_16x9_4s.mp4` | `40_ai_multitrack_score_stems_全编制四轨分轨配乐库/bundle_04_emotional_piano_strings.json` (`75 BPM`) + `45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_33_深度调查弱音钢琴脉冲_InvestigativeDocumentaryMutedPianoPulse.wav` |

---

## 四、横屏章节切换 + 透明栏目条 + 双窗片尾 FFmpeg 工程合成

以下管线将 **空镜主轨 + 桑基现金流数据叠层 (`screen_blend` in `gbrp`) + 透明 VP9 财经栏目条 (`-c:v libvpx-vp9`) + 双窗片尾推荐位** 合成一段标准 16:9 中视频段落：

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "08_broll_videos_动态自然空镜视频/broll_196_黄铜罗盘空白羊皮纸特写_16x9_6s.mp4" \
  -i "22_infographic_and_data_videos_数据图表与科普动效视频/info_34_多流向桑基现金流图_SankeyCashFlow_16x9_4s.mp4" \
  -c:v libvpx-vp9 -i "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm" \
  -i "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_19_横屏B站微信双推荐窗暗调片尾_DualEndcardDark_16x9_5s.mp4" \
  -i "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_05_financial_news_pulse_112bpm_Gm_harmony_pad.wav" \
  -i "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_36_数据看板疾速钟音汇总_DataDashboardRapidChimeSummaryCue.wav" \
  -filter_complex "\
    [0:v]fps=30,scale=1920:1080,trim=0:6.0,setpts=PTS-STARTPTS,format=gbrp[bg];\
    [1:v]fps=30,scale=1920:1080,setpts=PTS-STARTPTS+1.0/TB,format=gbrp[chart];\
    [bg][chart]blend=all_mode=screen:eof_action=pass,format=rgba[v_chart];\
    [2:v]fps=30,scale=1920:1080,setpts=PTS-STARTPTS+0.8/TB,format=rgba[l3];\
    [v_chart][l3]overlay=0:0:eof_action=pass,format=yuv420p[act_body];\
    [3:v]fps=30,scale=1920:1080,trim=0:5.0,setpts=PTS-STARTPTS,format=yuv420p[endcard];\
    [act_body][endcard]concat=n=2:v=1:a=0[vout];\
    [4:a]atrim=0:11.0,afade=t=in:st=0:d=0.6,afade=t=out:st=9.8:d=1.2,volume=-6dB[a_pad];\
    [5:a]adelay=6000|6000,volume=-8dB[a_logo];\
    [a_pad][a_logo]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart /tmp/midform_16x9_demo.mp4
```

---

## 五、中视频节奏防退失 QA 审计门（Retention Audit Gate）

1. **视觉静止红线**：单一镜头连续超过 `7.5s` 无信息更新时，必须注入 `22_` 数据动效、`42_` 栏目条（`primary_text_bbox_px = [152, 798, 860, 84]`）或轻微 Ken Burns 缓慢推镜（`zoompan` 速率 `<= 0.0006/帧`）。
2. **动态响度范围（LRA）控制**：相比抖音短剧（推荐 `LRA <= 9 LU`），深度中视频保留适度呼吸感，建议 `LRA = 10–12 LU`，集成响度仍严格校准至 `-14.0 LUFS` / `-1.5 dBTP`。
3. **双语与极简字幕规范**：优先采用 `12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_12_纪录片极简细体双语_16x9.json` 或 `preset_04_视频号极简知识黑底白字卡片_16x9.srt`，单行字数控制在 `<= 18` 个中文字符以防止视距扫读疲劳。
