# Pub Guide 02 — 微信视频号 9:16 竖屏交付规范
## WeChat Video Channels 9:16 Vertical Delivery Spec

> 机读档：`pub_profile_03_wechat_channels_9x16.json` · 安全区参考：`21_/safe_03_微信视频号9比16全屏安全区`、`21_/safe_04_微信视频号6比7信息流居中裁切框`。
> 视频号规则以「视频号助手」后台实时说明为准；本档为本库内部交付基线（2026-12 复核）。

---

## 1. 视频号的分发特点 / Why Channels Is Different

视频号的流量一半以上来自**社交关系链**：朋友圈转发、群聊卡片、公众号文章内嵌、私信分享。这带来三条与抖音不同的工程约束：

1. **聊天卡片预览 = 首帧/封面**：转发到群里时，用户看到的是一张小卡片，主标题字高必须在 1080 宽画布上 ≥ 80 px 才能在卡片上辨认。
2. **信息流按 6:7 居中裁切**：竖屏视频在部分信息流卡片中以 6:7 呈现，即只露出 y = 330–1590 的 1080×1260 区域。
3. **中老年与职场用户占比高**：字幕要大、要稳，避免快闪花字；语速偏慢的旁白节奏转化更好。

## 2. 编码参数 / Encoding Parameters

| 项目 | 参数 |
| --- | --- |
| 分辨率 | 1080×1920，9:16，SAR 1:1 |
| 帧率 | 30 fps CFR |
| 编码 | H.264 High@4.1，libx264 `-preset slow -crf 19` |
| 码率 | 目标 ≈ 6 Mbps，`-maxrate 10000k -bufsize 20000k` |
| GOP | 2 秒：`-g 60 -keyint_min 30 -bf 2 -flags +cgop` |
| 像素/色彩 | `yuv420p`，BT.709，TV range（四项色彩标记全写） |
| 音频 | AAC-LC 192 kbps / 48 kHz / Stereo |
| 响度 | −14 LUFS ±1 LU，真峰值 ≤ −1.5 dBTP，LRA ≤ 11 LU |
| 时长 | 本库基线 3–3600 秒（长视频请改用 16:9 档 `pub_guide_03`） |
| 封装 | MP4，`+faststart`（moov 前置，群聊点开秒播） |
| QC 码率上限 | ≤ 13 500 kbps 平均视频码率 |

## 3. 安全区 / Safe Zones（1080×1920）

| 区域 | `[x, y, w, h]` | 用途 |
| --- | --- | --- |
| 无遮挡核心区 | `[60, 236, 836, 1264]` | `safe_03` 实测透明视窗 |
| 顶部栏 | `[0, 0, 1080, 200]` | 返回、搜索、关注入口 |
| 右侧互动 | `[920, 900, 160, 600]` | 点赞、转发、评论 |
| 底部描述 | `[0, 1520, 1080, 400]` | 账号名、描述、话题、地点 |
| 6:7 信息流卡片 | `[0, 330, 1080, 1260]` | 封面关键信息必须完整落入 |

**关键交集**：核心区 ∩ 6:7 卡片 = `x 60–896, y 330–1500`。主标题、集数角标、悬念道具都放进这个矩形。`ai_cover_ab_pack_exporter.py --profile 03` 会把 `feed_card_6x7` 作为 secondary crop 自动校验，文字越界即判 FAIL。

## 4. 字幕与排版 / Subtitles & Layout

- 硬烧 ASS：字号 64 px，2 行以内，每行 ≤ 14 字，基线 y ≈ 1180。
- 推荐 `12_` 中的稳重黑体白字黑描边预设，**避免**高频闪烁/抖动花字（视频号用户对“抖音味”快闪包装接受度较低）。
- 描述区可写 1000 字以内长文案，适合放“剧情梗概 + 集数导航”，`ai_chapter_metadata_packager.py` 生成的 `timeline_wechat.txt` 可直接粘贴为描述时间轴：

```
【00:00】退院记录写着昨夜十一点清空
【00:21】直到清洁车底掉出这把没有编号的…
【00:43】也就是说，昨晚根本没有病人办退院
```

## 5. 首帧与封面 / First Frame & Cover

1. 视频号允许单独设置封面；若不设置，默认取首帧——因此**首帧不得为黑场或纯色转场**。
2. 封面尺寸按 1080×1920 制作，并确保 6:7 裁切后仍完整；3:4 宫格（个人主页）同样需要检查。
3. 每集封面保持统一系列模板（例如 `21_/cover_28_短剧高能爆款鎏金双层角标框`），合集页识别度更高。

## 6. 命令 / Commands

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
$PY -B $CAT/ai_multiplatform_transcoder.py master_9x16.mp4 \
  --profile 03 --qc --out-dir ./out_wechat
$PY -B $CAT/ai_cover_ab_pack_exporter.py master_9x16.mp4 \
  --profile 03 --title "第3集｜铁柜里的信" --out-dir ./covers_wechat
```

如果母版是 16:9 横屏，需要竖屏版视频号：

```bash
$PY -B $CAT/ai_multiplatform_transcoder.py master_16x9.mp4 \
  --profile 03 --fit blur_pad --qc --out-dir ./out_wechat
```

`blur_pad` 会把横屏画面居中放置，上下用同源画面的模糊压暗版填充（亮度 −0.05、饱和 0.85），比纯黑边在信息流中更完整，详见 `pub_guide_13`。

## 7. 合规要点 / Compliance

- 视频号对“诱导分享、虚假宣传、医疗功效”审核严格：标题与描述中**不出现**“转发到 N 个群”“100% 有效”等表述。
- AI 生成内容在发布页勾选相应声明，并在描述末尾附 `DISCLOSE_ZH` 声明句。
- 引用的配乐必须来自本库 `02_`/`28_`/`40_`/`45_`，不使用外部热门歌曲。
- 不出现任何真人肖像；如画面含合成角色，必须是生图/生视频模型产出且已过定妆审批。

## 8. 验收清单 / Acceptance

- [ ] QC 闸门 PASS（重点：`color_range=tv`、`faststart`、`true_peak ≤ −1.5`）。
- [ ] 6:7 裁切预览中标题完整。
- [ ] 首帧非黑场（`--deep` 无 `head_not_black` WARN）。
- [ ] 描述时间轴、话题（≤ 3 个）与 AI 声明已填。
- [ ] 手机实机经 devgate 预览确认右侧按钮不压字幕（`pub_guide_18`）。

## 9. 常见问题 / FAQ

**Q：为什么视频号竖屏的码率比抖音低？** 社交分享链路上弱网场景更多，6 Mbps 目标码率在平台转码后画质差异肉眼难辨，但上传和首播更快。若素材以暗部雨夜为主、出现色带，可把 CRF 降到 18。

**Q：可以直接用抖音版文件吗？** 编码层面可以（两档同为 1080p30 H.264），但安全区不同：视频号底部描述区更高、6:7 裁切更狠，建议用 `ai_cover_ab_pack_exporter.py --profile 03` 单独校验封面与字幕位置。
