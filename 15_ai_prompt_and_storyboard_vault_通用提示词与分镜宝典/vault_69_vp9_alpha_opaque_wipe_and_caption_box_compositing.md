# Vault 69 — VP9 真透明全遮挡转场与信息框单遍合成工程指南（`44_` + `46_`）
# True-Alpha VP9 WebM Opaque-Wipe & Caption-Box Single-Pass Compositing

> **适用域与合规红线 / Scope & Guardrails**：本手册专门攻克 AI 剪辑管线中**真透明 Alpha 通道（`yuva420p`）**的两大核心工业难题——`44_` **40 条真透明全遮挡物理转场（`alpha_trans_01..40.webm`）** 的无黑边隐形切镜，以及 `46_` **28 张静态信息框 PNG（`box_01..28`）+ 20 条动态弹入信息框 WebM（`box_alpha_01..20`）** 的精准安全区文字排布与单遍（Single-Pass）FFmpeg 渲染。零人物、零平台商标、零二次压缩画质劣化。

---

## 一、为什么必须用真透明 VP9 全遮挡转场替代普通滤色（Screen）转场

传统黑底转场（`screen_blend`）在纯白或高明度画面（如雪景、极简白棚、财经浅色卡片）上会完全“发虚失效”，且无法实现实心材质（雕花木门、丝绒幕布、拉丝钢闸、浓墨笔触）对底画的**100% 物理遮挡**。

`44_` 全系 40 条 `.webm` 均采用 `libvpx-vp9 -pix_fmt yuva420p -auto-alt-ref 0` 编码，在动画中点达到 **100% 全画幅实心不透明覆盖（`alpha == 255`）**，这使我们可以在该精确帧（`measured_tech.visual_cut_peak_sec`）执行 Shot A → Shot B 的硬切，从而让观众肉眼完全看不到切口，实现好莱坞级隐形物理擦除！

### 关键解码铁律（Critical VP9 Decoder Trap）
> **严重警告**：FFmpeg 的内置原生 `vp9` 解码器**默认丢弃 Alpha 平面**（直接输出不透明黑底 `yuv420p`）！凡解码 `44_`、`46_`、`35_`、`42_` 或任何透明 `.webm`，**必须在 `-i <file.webm>` 之前显式前置 `-c:v libvpx-vp9`**！

---

## 二、`44_` 全遮挡切镜时间公式与实测资产速查

设 Shot A 结束 / Shot B 开始的视觉硬切点为 $T_{\text{cut}}$，查询转场侧车的 `measured_tech.visual_cut_peak_sec`（记为 $P_{\text{cut}}$），则转场层的绝对叠加起点为：

$$T_{\text{trans\_in}} = \max\!\left(0,\; T_{\text{cut}} - P_{\text{cut}}\right)$$

| 题材风格 | `44_` 实盘路径（9:16 & 16:9 成对） | 实测 `visual_cut_peak_sec` | 总时长 | 推荐同步拟音（`41_`） |
| :--- | :--- | :---: | :---: | :--- |
| **古风宫廷 / 历史建筑** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm` | `0.6667 s` | `1.40 s` | `41_.../foley_44_沉重宫殿木门吱呀开_HeavyTimberPalaceDoorCreak.wav` |
| **商战金融 / 金库悬疑** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_03_拉丝钢金库机械快门_BrushedSteelVaultShutter_9x16.webm` | `0.6333 s` | `1.30 s` | `41_.../foley_79_银行金库液压锁解锁_BankVaultHydraulicDisengage.wav` |
| **歌剧民国 / 戏剧悬念** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_05_深红丝绒剧院幕布_CrimsonVelvetCurtains_9x16.webm` | `0.7333 s` | `1.50 s` | `41_.../foley_37_丝绸桌布拂动展开_SilkTableclothRustleSweep.wav` |
| **水墨仙侠 / 文化散文** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_07_水墨豪放斜扫笔触_SumiInkBrushCurtain_9x16.webm` | `0.6667 s` | `1.30 s` | `41_.../foley_43_武侠衣袂疾风拂过_SilkFabricMartialSwoosh.wav` |
| **高奢电商 / 财经头条** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_09_液态拉丝鎏金缎带_LiquidGoldRibbonSweep_9x16.webm` · `alpha_trans_32_新闻快讯红白极速斜切条_BreakingNewsSlashBars_16x9.webm` | `0.65 s` | `1.30 s` | `33_.../riser_07_真空呼啸抽吸反转_WhooshVacuumSuckback_2s.wav` |
| **赛博科技 / 纪录片** | `44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_16_赛博霓虹碳纤维六角蜂巢_CyberCarbonHexWipe_16x9.webm` · `alpha_trans_20_复古35mm黑底胶片片头条_Vintage35mmFilmLeader_16x9.webm` | `0.65 s` | `1.30 s` | `41_.../foley_63_复古35毫米胶片机启动_Vintage35mmFilmProjectorStart.wav` |

---

## 三、`46_` 非人物信息气泡与金句框安全区坐标（`text_safe_bbox_px`）规范

`46_` 中 48 项资产（28 静图 PNG + 20 动态 WebM）全部为**无任何品牌标志、无内置写死乱码文字**的纯净容器，并在每份 `.meta.json` 中提供了经过像素级扫描实测的 `measured_tech.text_safe_bbox_px = [x, y, w, h]`：

| 容器资产 (`46_`) | 画幅 | 实测 `text_safe_bbox_px` (`[x, y, w, h]`) | 推荐字号与行距 (`STHeiti` / `Hiragino`) | 典型适用场景 |
| :--- | :---: | :---: | :--- | :--- |
| `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_01_暗夜磨砂玻璃金句卡片_FrostedDarkGlassQuote_9x16.png` | `1080x1920` | `[136, 732, 808, 384]` | 标题 `48 px` / 正文 `36 px`（内缩 `32 px` padding） | 短剧片尾金句、知识科普核心论断 |
| `46_.../box_02_暗夜磨砂玻璃金句卡片_FrostedDarkGlassQuote_16x9.png` | `1920x1080` | `[386, 392, 1148, 304]` | 标题 `52 px` / 正文 `38 px` | 视频号/B 站中视频观点停顿卡 |
| `46_.../box_alpha_01_毛玻璃金句弹入卡片_GlassmorphicQuotePop_9x16.webm` | `1080x1920` | `[136, 732, 808, 384]` | 卡片弹入完成于 `0.40 s`，文字于 `0.42 s` 淡入 | 竖屏高留存动态观点弹窗 |
| `46_.../box_alpha_03_双气泡极简对话连弹框_UnbrandedDualChatPop_9x16.webm` | `1080x1920` | `[136, 715, 808, 452]` | 气泡 1 `0.35 s` 显字，气泡 2 `1.15 s` 显字 | 零品牌短信/通话对白叙事 |
| `46_.../box_alpha_07_卷宗物证框印章定格动效_CaseFileStampFrame_9x16.webm` | `1080x1920` | 读取对应 `.meta.json` | 配打字机音效 `41_.../foley_69` | 罪案时间线、档案证据摘录 |
| `46_.../box_alpha_13_财经核心指标滑入卡片_FinancialMetricSlideCard_9x16.webm` | `1080x1920` | 读取对应 `.meta.json` | 关键数值采用金色 `#F5C451` 强调 | 宏观数据、CPI/利率要点总结 |

---

## 四、单遍（Single-Pass）FFmpeg 合成管线：Shot A → VP9 物理转场 → Shot B + 动态信息框 + 文字

严禁先导出一遍带转场的中间 MP4、再导一遍带信息框的 MP4（二次有损重编码会令细节锐降 25%）。使用以下单遍复杂滤镜图，一次性完成两段主轨无缝硬切、`44_` 透明遮挡、与 `46_` 弹入信息框 + 安全区文字烧录：

```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export FFMPEG=/opt/homebrew/bin/ffmpeg
export FONT="/System/Library/Fonts/STHeiti Medium.ttc"

# Shot A (0-3.0s) -> Shot B (3.0-7.0s)
# alpha_trans_01 visual_cut_peak_sec = 0.6667s -> 起点 t = 3.0 - 0.6667 = 2.3333s
# box_alpha_01 在 t = 4.0s 弹入，文字精确落在 [136, 732, 808, 384] 安全窗内 (x=176, y=820)
$FFMPEG -y \
  -i "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_01_shanghai_rainy_tram_street_9x16_6s.mp4" \
  -i "$ROOT/38_era_period_drama_sets_年代剧与民国古风实景空镜/era_broll_04_1920s_gramophone_salon_9x16_6s.mp4" \
  -c:v libvpx-vp9 -i "$ROOT/44_ai_optical_transitions_alpha_webm_真透明Alpha转场与遮罩动效库/alpha_trans_01_中式雕花宫门对开_ChinesePalaceDoors_9x16.webm" \
  -c:v libvpx-vp9 -i "$ROOT/46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_alpha_01_毛玻璃金句弹入卡片_GlassmorphicQuotePop_9x16.webm" \
  -filter_complex "\
    [0:v]trim=0:3.0,setpts=PTS-STARTPTS,scale=1080:1920,fps=30,format=rgba[a];\
    [1:v]trim=0:4.0,setpts=PTS-STARTPTS,scale=1080:1920,fps=30,format=rgba[b];\
    [a][b]concat=n=2:v=1:a=0[main];\
    [2:v]format=rgba,setpts=PTS-STARTPTS+2.3333/TB[wipe];\
    [main][wipe]overlay=0:0:eof_action=pass:enable='between(t,2.3333,3.7333)'[wiped];\
    [3:v]format=rgba,setpts=PTS-STARTPTS+4.0/TB[box];\
    [wiped][box]overlay=0:0:eof_action=pass:enable='between(t,4.0,7.0)',\
    drawtext=fontfile='$FONT':text='雨夜电车停在第三站，真正的线索藏在留声机里':\
      fontcolor=0xFFFFFF:fontsize=38:x=176:y=860:\
      enable='between(t,4.45,6.85)',\
    format=yuv420p[vout]" \
  -map "[vout]" -t 7.0 -r 30 -c:v libx264 -profile:v high -crf 17 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/singlepass_alpha_wipe_and_box.mp4
```

---

## 五、Alpha 边缘洁净度质检标准（Premultiplied vs Straight Alpha QA）

1. **零黑晕边检验**：使用 `overlay=format=auto` 时，若输入与底层同转为 `format=rgba` 再合成，FFmpeg 会在直通 Alpha（Straight Alpha）线性空间执行精准混色，彻底杜绝半透明玻璃边框发灰发黑。
2. **`eof_action=pass` 必选**：当较短的转场或弹窗 WebM 播放完毕后，若遗漏 `eof_action=pass`，`overlay` 会默认冻结其最后一帧直至整片结束！因此所有短时 Alpha 层均必须强制附带 `eof_action=pass` 与 `enable='between(t,start,end)'`。
3. **动态卡片文字错峰 400 ms**：信息框由缩放/位移弹入过程中文字过早显现会造成视觉穿帮；始终在卡片到达静止稳态（通常 `+0.38–0.45 s`）后触发 `drawtext` 或 ASS 淡入。
