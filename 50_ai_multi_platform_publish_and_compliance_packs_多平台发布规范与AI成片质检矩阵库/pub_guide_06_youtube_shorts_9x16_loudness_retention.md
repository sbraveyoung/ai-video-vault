# Pub Guide 06 — YouTube Shorts 9:16 响度与留存规范
## YouTube Shorts 9:16 Loudness & Retention Spec

> 机读档：`pub_profile_09_youtube_shorts_9x16.json` · 构图参考：`21_/safe_13_三分法竖屏构图参考线`。
> YouTube 规则以 YouTube Help Center 与 Studio 实时说明为准；本档安全区为本库保守值，并非官方像素规范。

---

## 1. Shorts 关键约束 / Key Constraints

| 项目 | 值 | 说明 |
| --- | --- | --- |
| 画幅 | 9:16（或 1:1） | 竖屏或方形才进入 Shorts 流 |
| 时长 | ≤ 180 秒 | 2024 年 10 月起上限由 60 秒放宽到 3 分钟 |
| 分辨率 | 1080×1920 | 本库统一交付 1080p |
| 帧率 | 30 fps CFR（原生 60 可用 60） | |
| 响度 | −14 LUFS 目标 | YouTube 播放端对响度较高的内容做衰减归一，−14 附近基本不被调整 |

## 2. 编码参数 / Encoding

| 项目 | 参数 |
| --- | --- |
| 编码 | H.264 High@4.1 · `-preset slow -crf 18` |
| 码率 | ≈ 8 Mbps · `-maxrate 12000k -bufsize 24000k` |
| GOP | 2 s 闭合：`-g 60 -keyint_min 30 -bf 2 -flags +cgop` |
| 像素/色彩 | `yuv420p` · BT.709 · TV range |
| 音频 | AAC-LC 192 kbps · 48 kHz · Stereo |
| 响度 | −14 LUFS ±1 · TP ≤ −1.5 dBTP · LRA ≤ 11 LU |
| 封装 | MP4 `+faststart` |

YouTube 官方推荐的 1080p30 SDR 上传码率约 8 Mbps、1080p60 约 12 Mbps，本档与之对齐。

## 3. 保守安全区 / Conservative Safe Area（1080×1920）

| 区域 | `[x, y, w, h]` |
| --- | --- |
| 核心安全区 | `[60, 252, 840, 1188]` |
| 顶部搜索/菜单 | `[0, 0, 1080, 200]` |
| 右侧操作列 | `[900, 700, 180, 860]` |
| 底部标题/频道/订阅 | `[0, 1480, 1080, 440]` |

Shorts 底部的标题+频道信息区比抖音更高，字幕基线建议 y ≤ 1180。

## 4. 留存设计 / Retention Design

Shorts 的分发核心信号是**观看完成率与复看率**（viewed vs. swiped away）。工程上可控的手段：

1. **0–1 秒即进入主题**：不做 Logo 片头、不做淡入。`--deep` 质检会对前 3 秒黑场/静音报 WARN。
2. **无缝循环结尾**：最后 0.5 秒画面与首帧衔接（同机位空镜或同一运镜方向），自动重播时观众感知不到断点，复看率显著提升。本库 `09_` 动态循环背景与 `18_` 同机位昼夜对照素材非常适合做首尾衔接。
3. **字幕常驻**：海外用户静音观看比例高，英文字幕硬烧（`12_` 预设），中英双语版本可分别发布。
4. **时长 25–45 秒**为叙事类 Shorts 的稳定区间；3 分钟上限适合教程类，但留存曲线需前 15 秒足够强。

### 无缝循环检查命令

```bash
# 导出首帧与末帧，人工或用 SSIM 比较衔接度
/opt/homebrew/bin/ffmpeg -i short.mp4 -frames:v 1 /tmp/first.png
/opt/homebrew/bin/ffmpeg -sseof -0.05 -i short.mp4 -frames:v 1 /tmp/last.png
/opt/homebrew/bin/ffmpeg -i /tmp/first.png -i /tmp/last.png \
  -lavfi ssim -f null - 2>&1 | grep SSIM
```

SSIM All ≥ 0.80 视为衔接良好。检查完删除 `/tmp/first.png /tmp/last.png`。

## 5. 响度实务 / Loudness Practice

- YouTube 的响度归一只**向下**衰减过响内容，不会抬升过轻内容；因此 −18 LUFS 的 Short 播放时会明显偏小声，输在第一秒。
- AAC 编码真峰值回弹：转码器默认 `--tp-margin 1.0`，按 −2.5 dBTP 限制，编码后实测通常落在 −2.0 dBTP 左右。
- 海外版若加入英文 TTS 旁白，旁白轨先归一到 −14 LUFS，再与 `28_` −20 LUFS 人声槽混音叠加（`pub_guide_11`）。

## 6. 命令 / Commands

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
$PY -B $CAT/ai_multiplatform_transcoder.py master_9x16.mp4 \
  --profile 09 --qc --out-dir ./out_shorts
# 长于 180 秒的母版：只截取高光段
$PY -B $CAT/ai_multiplatform_transcoder.py master_9x16.mp4 \
  --profile 09 --start 12 --duration 45 --qc --out-dir ./out_shorts
```

超过 180 秒的成片 QC 闸门 `duration` 检查直接 FAIL，防止误传为普通长视频。

## 7. 标题与描述 / Title & Description

- 标题 ≤ 100 字符，建议 ≤ 40 字符，关键词前置；`#Shorts` 标签可选（竖屏+时长已足以识别）。
- 描述第一行写一句价值主张，第二行写 AI 声明：`Visuals were AI-assisted and no real people appear.`
- 在 Studio 中如实勾选 “Altered or synthetic content” 披露（当内容可能被误认为真实事件或真人时必须勾选）。

## 8. 验收清单 / Acceptance

- [ ] QC PASS，时长 ≤ 180 s。
- [ ] 首尾帧 SSIM ≥ 0.80（循环型作品）。
- [ ] 英文字幕硬烧且不进入底部 440 px 区域。
- [ ] 合成内容披露已勾选；音乐全部来自本地零版权素材（避免 Content ID 认领）。

## 9. 故障排查 / Troubleshooting

| 现象 Symptom | 根因 Root cause | 处理 Fix |
| --- | --- | --- |
| 上传后进入普通视频而非 Shorts | 画幅非竖屏/方形，或时长 > 180 s | 用 09 档重转；闸门 `resolution`、`duration` 必须 PASS |
| 播放明显比同类小声 | 积分响度低于 −16 LUFS，平台不会上调 | 双遍 loudnorm 到 −14；检查 `integrated_loudness` |
| 高潮处破音 | 真峰值 > 0 dBTP，AAC 解码削波 | 保持 `--tp-margin 1.0`；看 `true_peak` |
| 画面发灰/黑位抬高 | 源为 full range 被当作 TV range 播放 | 转码器自动 `in_range=pc→tv`；闸门 `no_full_range_yuvj` |
| 拖动进度卡顿 | GOP 过长（> 4 s） | `-g 60`；闸门 `keyframe_interval` WARN 即需复查 |
| 首播缓冲 | moov 在文件尾 | `+faststart`；闸门 `faststart_moov_before_mdat` |

