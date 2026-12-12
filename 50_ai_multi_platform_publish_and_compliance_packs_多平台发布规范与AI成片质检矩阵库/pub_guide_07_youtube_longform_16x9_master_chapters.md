# Pub Guide 07 — YouTube 横屏长视频母版与章节时间戳规范
## YouTube Longform 16:9 Master & Chapter Timestamp Spec

> 机读档：`pub_profile_10_youtube_longform_16x9.json` · 缩略图安全区：`21_/safe_10_YouTube与通用16比9缩略图安全区` · 字幕安全框：`21_/safe_11_电视广电16比9动作与字幕安全框`。
> 以 YouTube Help Center / Studio 实时说明为准。

---

## 1. 上传母版参数 / Upload Master

| 项目 | 参数 |
| --- | --- |
| 分辨率 | 1920×1080（16:9） |
| 帧率 | 30 fps CFR（与素材原生帧率一致；24/25/50/60 同理，不做帧率转换） |
| 编码 | H.264 High@4.1 · `-preset slow -crf 18` |
| 码率 | ≈ 10 Mbps · `-maxrate 16000k -bufsize 32000k` |
| GOP | 闭合 GOP，`-g 60`（半帧率~1 倍帧率秒数均可，本库取 2 s） |
| B 帧 | `-bf 2` |
| 像素/色彩 | `yuv420p` · BT.709 · TV range |
| 音频 | AAC-LC 320 kbps · 48 kHz · Stereo |
| 响度 | −14 LUFS ±1 · TP ≤ −1.5 dBTP · LRA ≤ 11 |
| 封装 | MP4 + `+faststart`（moov 前置） |
| 时长 | 未验证账号 15 分钟；验证后最长 12 小时（≤ 256 GB） |

YouTube 官方推荐的 SDR 上传码率：1080p30 约 8 Mbps，1080p60 约 12 Mbps；本档 10 Mbps 目标 + 16 Mbps 封顶，为暗部和颗粒细节留足余量。YouTube 会把高码率源转出更好的 VP9/AV1 版本，**上传源质量越高，最终观看画质越好**。

## 2. 缩略图 / Thumbnail

| 项目 | 值 |
| --- | --- |
| 尺寸 | 1280×720（16:9），最小宽度 640 |
| 格式 | JPG / PNG / GIF（非动图），≤ 2 MB |
| 标题安全区 | `[131, 112, 1018, 509]`（`safe_10` 实测 `[196,168,1528,764]` 按 1920→1280 缩放） |
| 时长角标避让 | `[1100, 640, 180, 80]` 右下角 |

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
$PY -B $CAT/ai_cover_ab_pack_exporter.py master_16x9.mp4 --profile 10 \
  --title "The Liquidity Tide" --subtitle "3 Leading Indicators" \
  --out-dir ./thumbs_yt
```

工具会自动把 JPG 质量从 94 逐级降到满足 2 MB 限制，并在清单中记录 `file_kb`。

## 3. 章节时间戳 / Chapters

YouTube 自动识别简介中的时间戳为章节，规则：

1. 第一条必须是 `0:00`（本库写作 `00:00`，两者都可识别）；
2. 至少 **3** 条；
3. 每段至少 **10 秒**；
4. 时间戳按升序排列，每行“时间 + 空格 + 标题”。

`ai_chapter_metadata_packager.py` 会自动合并不足 10 秒的镜头段，并在 `youtube_valid` 字段中给出是否满足上述规则：

```bash
$PY -B $CAT/ai_chapter_metadata_packager.py \
  43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_pack_06_finance_explainer.json \
  --episode 1 --out-dir ./meta_yt
```

实测：`script_pack_06` 第 1 集（128 s）→ 10 条有效章节；`26_/recipes/recipe_01.edit.json`（14 s）→ `youtube_valid: false`，因为 14 秒无法切出 3 段 ≥10 s 的章节——这是正确行为，短片不应强行加章节。

### 中英双语章节格式

```
00:00 为什么经济数据还在探底 | Why data keeps bottoming out
00:19 第一层闸门是基础货币 | Gate one: the monetary base
00:30 印钱为何不立刻推高通胀 | Why printing ≠ instant inflation
```

海外频道建议英文在前；国内双语频道中文在前。单行建议 ≤ 60 字符，移动端章节条只显示前 ~30 字符。

## 4. 字幕 / Captions

- 优先上传 **SRT 软字幕**（Studio → Subtitles），可被搜索索引、自动翻译、用户可关；
- 硬烧字幕只用于片头钩子与关键数字强调；
- 字幕位于 `safe_11` 字幕安全框内（画面 90% 区域），底部控制条区 `[0, 920, 1920, 160]` 内不放硬字幕。
- 中英双语 SRT 分开上传为两条轨道，不要合并成一行双语（移动端会换行溢出）。

## 5. 长视频结构建议 / Structure

| 段落 | 建议时长 | 作用 |
| --- | --- | --- |
| Hook | 0–30 s | 抛问题 + 预告结论，不放频道片头 |
| Intro bumper | 3–5 s | `30_` 章节过场卡 / `45_` 声音标识 |
| Chapters | 每章 1.5–5 min | 每章开头用 `30_` 章节卡，便于章节跳转后有视觉锚点 |
| Recap + CTA | 30–60 s | 总结 + 下一期 |
| End screen | 最后 5–20 s | YouTube 片尾画面元素，需预留画面空位（`30_` 双窗片尾的 `endcard_slot_bboxes_px`） |

## 6. 合规 / Compliance

- 在 Studio 中如实勾选 **Altered or synthetic content** 披露：内容逼真到可能被误认为真实人物/事件时必须勾选。本库零真人，但写实 AI 空镜若描绘“真实地点的虚构事件”，同样建议披露。
- 音乐全部来自本地零版权素材库，避免 Content ID 认领导致的收益转移或区域屏蔽。
- 标题不夸大、不误导（misleading metadata 违反社区准则）。

## 7. 命令 / Commands

```bash
# 母版 → YouTube 长视频交付 + QC
$PY -B $CAT/ai_multiplatform_transcoder.py master_16x9.mp4 \
  --profile 10 --qc --out-dir ./out_yt
# 竖屏母版做横屏版（模糊填充）
$PY -B $CAT/ai_multiplatform_transcoder.py master_9x16.mp4 \
  --profile 10 --fit blur_pad --qc --out-dir ./out_yt
```

## 8. 验收清单 / Acceptance

- [ ] QC PASS（1920×1080、30fps、BT.709 TV、−14 LUFS、TP ≤ −1.5、faststart）。
- [ ] 缩略图 1280×720、≤ 2 MB、`all_pass = true`。
- [ ] 章节 `youtube_valid = true`，首条 00:00。
- [ ] SRT 软字幕已上传；合成内容披露已勾选。
- [ ] 片尾留出 End screen 元素空位。
