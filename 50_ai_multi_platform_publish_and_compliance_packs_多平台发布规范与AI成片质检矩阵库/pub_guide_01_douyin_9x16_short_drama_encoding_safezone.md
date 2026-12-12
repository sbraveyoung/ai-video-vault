# Pub Guide 01 — 抖音 9:16 短剧与爆款竖屏编码及安全区规范
## Douyin 9:16 Short-Drama & Viral Shorts Encoding & Safe-Zone Spec

> 对应机读档：`pub_profile_01_douyin_9x16_1080p30.json`（主力）/ `pub_profile_02_douyin_9x16_1080p60.json`（高运动）。
> 质检闸门：`ai_prepublish_qc_gate.py` · 转码：`ai_multiplatform_transcoder.py` · 封面：`ai_cover_ab_pack_exporter.py`。
> 平台规则会动态调整，本手册是本库内部交付基线（2026-12 复核），上传前请以抖音创作者服务中心实时说明为准。

---

## 1. 适用场景 / Scope

- AI 短剧（都市悬疑、古风权谋、年代剧）单集 30–180 秒竖屏成片。
- 知识口播配空镜、数据科普、好物清单等 15–90 秒信息流爆款。
- 全部画面来自本库 `08_`/`01_`/`18_`/`38_` 等**零人物**素材或生图/生视频模型，严禁代码绘制人物。

## 2. 编码参数总表 / Encoding Table

| 项目 Item | 1080p30 主力档 | 1080p60 高运动档 |
| --- | --- | --- |
| 分辨率 Resolution | 1080×1920（9:16，SAR 1:1） | 1080×1920 |
| 帧率 FPS | 30 CFR（`-fps_mode cfr`） | 60 CFR（仅原生 50/60fps 素材） |
| 编码器 Codec | H.264 High@4.1，libx264 `-preset slow` | H.264 High@4.2 |
| 像素格式 Pixel | `yuv420p`（严禁 `yuvj420p`） | `yuv420p` |
| 色彩 Color | BT.709 primaries/trc/matrix，TV(limited) range | 同左 |
| 码控 Rate control | CRF 18 + `-maxrate 12000k -bufsize 24000k` | CRF 18 + `-maxrate 18000k -bufsize 36000k` |
| 目标码率 Target | ≈ 8 Mbps | ≈ 12 Mbps |
| GOP | `-g 60 -keyint_min 30 -bf 2 -flags +cgop`（2 秒闭合 GOP） | `-g 120 -keyint_min 60` |
| 音频 Audio | AAC-LC 192 kbps，48 kHz，立体声 | 同左 |
| 响度 Loudness | −14 LUFS（±1 LU），真峰值 ≤ −1.5 dBTP，LRA ≤ 11 LU | 同左 |
| 封装 Container | MP4 + `-movflags +faststart` | 同左 |
| 质检码率上限 | 平均视频码率 ≤ 16 200 kbps | ≤ 24 300 kbps |

**为什么是 CRF+VBV 封顶而不是纯 CBR？** 平台会二次转码，上传端要的是“干净、无块效应的高质量源”。CRF 18 保证暗部雨夜、霓虹渐变不出色带；`maxrate/bufsize` 封顶防止转场闪白、粒子雨等高熵片段把峰值码率顶到上传失败或转码排队变慢。

## 3. 安全区像素 / Safe-Zone Pixels（1080×1920 画布）

| 区域 Zone | 坐标 `[x, y, w, h]` | 说明 |
| --- | --- | --- |
| 实测无遮挡核心区 | `[60, 252, 820, 1220]` | 来自 `21_/safe_01_抖音9比16全屏UI安全区遮罩` 的 `transparent_viewport_bbox` |
| 顶部状态栏+频道标签 | `[0, 0, 1080, 220]` | 禁放标题/关键道具 |
| 右侧互动按钮列 | `[900, 760, 180, 740]` | 头像、点赞、评论、收藏、分享 |
| 底部文案+音乐条 | `[0, 1500, 1080, 420]` | 账号名、文案、BGM 跑马灯 |
| 主页宫格 3:4 裁切 | `[0, 240, 1080, 1440]` | 个人主页按 3:4 居中裁切封面 |

**落地规则：**
1. 硬字幕基线 y ≈ 1180 px，字号 64 px，单行 ≤ 14 个汉字，最多 2 行，4 px 描边（`12_/preset_01` 系列）。
2. 关键线索特写（`27_` 道具插片）主体中心放在 y = 700–1200 区间，避开右侧按钮列。
3. 封面主标题必须**同时**位于核心区与 3:4 裁切框内，即 y ∈ [252, 1472] ∩ [240, 1680]。

## 4. 前 3 秒钩子与节奏 / Hook & Pacing

- 0.0–0.5 s：首帧就是信息（禁止黑场淡入，`ai_prepublish_qc_gate.py --deep` 会对前 3 秒 ≥0.5 s 黑场报 WARN）。
- 0.5–3.0 s：给出悬念台词或强视觉反差，可用 `35_` 黄金三秒钩子包。
- 每 2–4 秒一次视觉变化（切镜、推拉、贴片），对齐 `31_` 卡点网格。
- 集尾 1.5–3 秒留悬念定格 + `02_/stingers` 重击，峰值以侧车 `sync_peak_sec` 对齐。

## 5. 一键命令 / Commands

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
# ① 母版转抖音交付（双遍响度 + BT.709 TV 标记 + 自动 QC）
$PY -B $CAT/ai_multiplatform_transcoder.py master.mp4 \
  --profile 01 --qc --out-dir ./publish_out
# ② 单独质检任意成片
$PY -B $CAT/ai_prepublish_qc_gate.py ./publish_out/x.mp4 \
  --profile $CAT/pub_profile_01_douyin_9x16_1080p30.json --deep
# ③ 4 版 A/B 封面 + 安全区校验网格
$PY -B $CAT/ai_cover_ab_pack_exporter.py master.mp4 --profile 01 \
  --title "午夜十二点｜雨落霓虹城" --out-dir ./covers
```

手工等效 FFmpeg（单遍响度，仅用于预览）：

```bash
/opt/homebrew/bin/ffmpeg -i master.mp4 \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,\
setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:\
color_trc=bt709:colorspace=bt709" \
  -af "loudnorm=I=-14:TP=-2.5:LRA=11,aresample=48000" \
  -c:v libx264 -profile:v high -level:v 4.1 -preset slow -crf 18 \
  -maxrate 12000k -bufsize 24000k -g 60 -keyint_min 30 -bf 2 \
  -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart out.mp4
```

> 注意 `TP=-2.5`：AAC 有损编码会让真峰值回弹 0.3–0.8 dB，转码器默认 `--tp-margin 1.0`，即在 −1.5 dBTP 规格下按 −2.5 dBTP 限制。

## 6. 实测基准 / Measured Baseline

| 样片 | 结果 | 说明 |
| --- | --- | --- |
| `26_/renders/ai_cut_01.mp4` 原片 | **FAIL**（1 项） | I = −14.4 LUFS 合格，但真峰值 +0.1 dBTP 超限；未标 primaries/trc（WARN） |
| 经 `--profile 01 --qc` 转码后 | **PASS** | I = −14.4 LUFS，TP = −2.0 dBTP，BT.709 四项全标，moov 前置 |

结论：**任何渲染器产出的成片都必须再过一次转码器+闸门**，不能因为“渲染器声称 −14 LUFS”就直接上传。

## 7. 发布前检查 / Pre-Publish Checklist

- [ ] QC 闸门 `verdict = PASS`，报告 JSON 随成片归档（见 `pub_guide_17`）。
- [ ] 标题建议 ≤ 22 字（系统上限更长，但信息流只露出前两行），话题 ≤ 5 个。
- [ ] 打开平台「AI 生成内容」声明；简介附零真人声明（`ai_chapter_metadata_packager.py` 自动生成）。
- [ ] 音乐全部来自 `02_`/`28_`/`40_` 本地零版权素材，不使用平台外热门歌曲二次上传。
- [ ] 手机实机预览（`pub_guide_18` devgate 流程）确认字幕不压按钮列。

## 8. 常见坑 / Pitfalls

1. **全范围 yuvj420p**：手机录屏或部分 AI 生视频输出为 full range，直接上传会发灰或死黑——转码器自动 `in_range=pc → out_range=tv`。
2. **可变帧率**：生视频模型常输出 VFR，平台转码后音画漂移；一律 `fps=30` + `-fps_mode cfr`。
3. **60fps 硬插帧**：30fps 素材插帧到 60 只会增加码率和拖影，改用 01 档。
4. **字幕贴底**：y > 1500 的字幕会被文案区完全遮住，这是最常见的退稿原因。
