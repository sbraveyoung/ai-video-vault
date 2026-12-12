# Vault 47 — `45_` 片尾声音标识（Sonic Logo）与频道听觉锤响度衔接规范
# Sonic Logo & Channel Audio Identity Branding (`45_`): Mnemonic Families, Loudness Handover & Key Continuity

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库`**（全库 50 项 48kHz/16-bit Stereo 无损 PCM 声音标识，划分五大频道听觉家族）。所有文件均标定真峰值 `-1.5 dBTP`、零直流偏置及静音归零尾帧（`tail_last20ms_db = -120.0 dB`），自带调式（`musical_key`）与重音落点（`sync_peak_sec`），零人声/零商标侵权合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、五大频道听觉家族（Sonic Families）实盘对照矩阵

优秀的自媒体频道、AI 短剧厂牌与垂直栏目应当在 **片头定版（2–3.5s）** 或 **片尾双窗推荐卡（3.5–4.8s）** 长期固定 1–2 个听觉锤（Audio Mnemonic），在 3 次复看内建立无意识品牌记忆。

| 听觉家族 (`sonic_family`) | 实盘验证路径 (`45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/...`) | 时长 | 调式 (`musical_key`) | 重音峰值 (`sync_peak_sec`) | 实测 RMS | 推荐视觉搭配 (`30_` / `42_`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **科技 AI 频道开场** (`tech_ai_channel_openers`) | `mnemonic_01_晶透泛音微光和弦_GlassyHarmonicShimmerChord.wav` | `3.4s` | `D Major` | `0.550s` | `-14.03 dB` | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_08_AI矩阵脉冲片头定版卡_AIMatrixIdentCard_9x16_3.5s.mp4` |
| **科技 AI 频道开场** | `mnemonic_06_精密数字点击转暖垫_PrecisionDigitalClickToPadResolve.wav` | `3.2s` | `G Major` | `0.493s` | `-12.14 dB` | `42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/titleplate_09_体积棱镜折射光条底板_VolumetricPrismGlow_9x16_4s.mp4` |
| **科技 AI 频道开场** | `mnemonic_09_明亮界面火花三和弦_BrightUISparkTriad.wav` | `2.6s` | 明亮大调 | `0.305s` | — | 短视频快速转章、UI 弹窗定版 |
| **院线短剧悬疑落幕** (`cinema_drama_thriller_endcards`) | `mnemonic_11_暗黑电影铜管转钢琴落幕_DarkCinematicBraaamToPianoResolve.wav` | `4.6s` | `C Minor` | `0.513s` | `-13.15 dB` | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_24_横屏终章宿命宏大落幕底卡_SeasonFinaleOutro_16x9_5s.mp4` |
| **院线短剧悬疑落幕** | `mnemonic_16_紧张弦乐拨弦急转_TensionStringPizzicatoTurn.wav` | `3.6s` | `F Minor` | `1.559s` | `-14.63 dB` | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_03_猩红悬念定格脉冲边框_CrimsonCliffhangerPulse_9x16_4s.mp4` |
| **院线短剧悬疑落幕** | `mnemonic_17_戏剧金库重门闭合余震_DramaticVaultSlamResonantResolve.wav` | `4.2s` | 暗调戏剧 | `1.065s` | — | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_10_抖音高能关注引导暗金片尾_DouyinGoldFollowOutro_9x16_4s.mp4` |
| **国风文化印记** (`guofeng_cultural_signatures`) | `mnemonic_21_古筝五声清越扫弦_GuzhengPentatonicSweepingGlissando.wav` | `4.2s` | `D Pentatonic` | `0.589s` | `-16.87 dB` | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_06_仙侠玉光流云章节卡_XianxiaCloudChapter_9x16_3.8s.mp4` |
| **国风文化印记** | `mnemonic_25_水墨卷轴醒木与竖琴_InkScrollWarmWoodenClapperHarp.wav` | `3.8s` | 五声国风 | `0.150s` | — | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_05_古风朱印水墨转章卡_InkSealChapterWipe_9x16_4.5s.mp4` |
| **国风文化印记** | `mnemonic_26_宫廷大锣与丰润五度推升_ImperialPalaceGongLushFifthSwell.wav` | `4.8s` | `D Pentatonic` | `0.219s` | `-15.49 dB` | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_17_横屏古风宣纸朱印转章卡_InkSealChapterWipe_16x9_4.2s.mp4` |
| **财经新闻纪录过场** (`finance_news_doc_bumpers`) | `mnemonic_31_突发快讯铜管木琴四音钩_BreakingNewsCrispBrassMarimbaHook.wav` | `3.2s` | `C Major` | `0.652s` | `-14.82 dB` | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_22_横屏财经科普极简白金章节卡_FinanceMinimalCard_16x9_3.5s.mp4` |
| **财经新闻纪录过场** | `mnemonic_33_深度调查弱音钢琴脉冲_InvestigativeDocumentaryMutedPianoPulse.wav` | `3.8s` | 调查纪实 | `1.701s` | — | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_13_横屏暗夜磨砂玻璃章节卡_DarkGlassChapter_16x9_4s.mp4` |
| **高奢治愈生活** (`luxury_lifestyle_healing_signatures`) | `mnemonic_41_香槟钢片琴奢华星光绽放_ChampagneCelestaSparklingLuxuryBloom.wav` | `3.8s` | `Ab Major` | `0.876s` | `-15.11 dB` | `30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_20_横屏黑金双推荐窗高奢片尾_DualEndcardGold_16x9_4.5s.mp4` |

---

## 二、调式谐和衔接与响度交接（Harmonic & Loudness Handover）

直接把片尾声音标识生硬拼接在正片 BGM 后方，往往造成**调式冲突（如 C Minor 撞上 D Major 刺耳半音摩擦）**或**响度跳变（正片尾段淡出至 `-26 dB`，听觉锤突然以 `-8 dB` 炸响吓跑观众）**。必须严格执行三步交接工艺：

### 2.1 调式兼容查找表（Key Compatibility Matrix）
读取正片所用的 `40_` 四轨配乐侧车 `musical_key`，与 `45_` 听觉锤的 `musical_key` 按五度圈规则匹配：
- **同调 / 关系大小调无缝直连**：例如 `40_/bundle_10`（`D Major`）直接衔接 `mnemonic_01`（`D Major`）或 `mnemonic_21`（`D Pentatonic`）；`40_/bundle_08`（`Cm`）衔接 `mnemonic_11`（`C Minor`）。
- **跨调硬切解耦（`180ms` 静音断气法）**：若因剧情需要跨调衔接，正片配乐必须在听觉锤切入前 `1.2s` 开始指数淡出（`curve=exp`），并在听觉锤前留出 `150–200ms` 极微呼吸间隔，彻底清除前调听觉残留记忆。

### 2.2 视听锚点双峰值锁定（Dual-Peak Lock）
`30_` 章节卡/片尾卡侧车包含 `sync_peak_sec`（视觉 Logo/主边框展开定格峰值），`45_` 声音标识也包含 `sync_peak_sec`。两者精准同步公式：

$$\Delta t_{\text{audio\_offset}} = t_{\text{endcard\_start}} + t_{\text{bumper\_peak}} - t_{\text{mnemonic\_peak}}$$

例如：`bumper_20_横屏黑金双推荐窗高奢片尾_DualEndcardGold_16x9_4.5s.mp4` 的 `sync_peak_sec = 1.19s`，`mnemonic_41` 的 `sync_peak_sec = 0.876s`。若片尾卡从 `t = 55.000s` 开始，则听觉锤应于 `55.000 + 1.190 - 0.876 = 55.314s` 起播，视觉星光绽放帧与钢片琴最高泛音 0ms 锁定！

### 2.3 片尾响度交接目标值
- **正片最后 1.5s 音乐总线**：从 `-18 LUFS` 平滑淡出至 `-34 dB` 以下；
- **Sonic Logo 总线增益**：读取 `45_` 侧车 `recommended_gain_db = -8.0 dB` 作为起点，经母带汇总后使片尾 3.5s 短期响度（Short-Term Loudness）落在 **`-15.5` 至 `-13.5 LUFS`**，与正片集成响度 `-14.0 LUFS` 保持 `±1.5 LU` 以内的平滑过渡；
- **片尾余韵防截断**：所有 `45_` 文件均预留了 `-120.0 dB` 归零静音尾帧，因此片尾画面总时长**必须 `>=` 听觉锤播放结束时刻 + `0.20s`**，严禁在混响尾音未归零时强行切断视频轨。

---

## 三、实测片尾双窗 + 听觉锤双峰值对齐 FFmpeg 管线

以下命令演示正片空镜（配 `40_` 高奢分轨配乐淡出）无缝切入 `bumper_20` 高奢双窗片尾并精确对齐 `mnemonic_41`（偏移 `314ms`）：

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "08_broll_videos_动态自然空镜视频/broll_196_黄铜罗盘空白羊皮纸特写_16x9_6s.mp4" \
  -i "30_endcards_and_chapter_bumpers_片头片尾与章节过场卡/bumper_20_横屏黑金双推荐窗高奢片尾_DualEndcardGold_16x9_4.5s.mp4" \
  -i "40_ai_multitrack_score_stems_全编制四轨分轨配乐库/score_08_luxury_fashion_house_120bpm_Cm_harmony_pad.wav" \
  -i "45_ai_sound_logos_and_brand_mnemonics_片尾声音标识与频道听觉锤库/mnemonic_41_香槟钢片琴奢华星光绽放_ChampagneCelestaSparklingLuxuryBloom.wav" \
  -filter_complex "\
    [0:v]fps=30,scale=1920:1080,trim=0:5.0,setpts=PTS-STARTPTS,format=yuv420p[v_body];\
    [1:v]fps=30,scale=1920:1080,trim=0:4.5,setpts=PTS-STARTPTS,format=yuv420p[v_end];\
    [v_body][v_end]concat=n=2:v=1:a=0[vout];\
    [2:a]atrim=0:5.3,afade=t=out:st=3.8:d=1.5:curve=exp,volume=-5dB[a_bgm];\
    [3:a]adelay=5314|5314,volume=-6dB[a_sonic];\
    [a_bgm][a_sonic]amix=inputs=2:duration=longest:normalize=0,\
      atrim=0:9.5,loudnorm=I=-14:TP=-1.5:LRA=9[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart /tmp/sonic_logo_handover_demo.mp4
```

---

## 四、听觉标识品牌一致性 QA 检查（Sonic Branding QA Gate）

1. **禁止高频更换听觉锤**：同一系列剧或同一专栏 10 集内必须锁定同一个 `mnemonic_*.wav`，仅在“季度大结局”或“特别篇”切换同家族长尾版本（如 `mnemonic_11` 替代 `mnemonic_16`）。
2. **手机外放单声道兼容检查**：执行单声道折合验证（`pan=mono|c0=0.5*c0+0.5*c1`），确保听觉锤核心主和弦无相位抵消。
3. **尾部归零核验**：确认成片末尾 `200ms` 音频电平已平滑衰减至 `-60 dB` 以下，杜绝循环播放时首尾咔哒爆音。
