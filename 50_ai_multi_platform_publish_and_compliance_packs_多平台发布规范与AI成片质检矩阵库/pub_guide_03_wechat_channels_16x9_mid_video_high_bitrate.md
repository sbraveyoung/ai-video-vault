# Pub Guide 03 — 微信视频号 16:9 中视频高码率交付规范
## WeChat Video Channels 16:9 Mid-Video High-Bitrate Spec

> 机读档：`pub_profile_04_wechat_channels_16x9.json` · 安全区：`21_/safe_05_微信视频号16比9横屏安全区`、`21_/safe_06_微信视频号4比3横屏封面裁切参考`。
> 适用 5–30 分钟知识、纪录、财经、建筑人文类横屏中视频。规则以视频号助手实时说明为准。

---

## 1. 场景判断 / When to Use 16:9

| 内容类型 | 推荐画幅 | 理由 |
| --- | --- | --- |
| 短剧单集 < 3 分钟 | 9:16（`pub_guide_02`） | 竖屏全屏沉浸 |
| 财经/科普讲解 5–20 分钟 | **16:9（本档）** | 图表、数据卡、分屏信息密度高 |
| 纪录片/建筑人文 | **16:9（本档）** | 宽景空镜与 2.39 遮幅质感 |
| 播客式访谈（无人物画面） | 16:9（`pub_profile_14`） | 低码率语音主导 |

横屏视频在竖屏信息流中会**以上下留黑的小窗**播放，用户点击后才横屏全屏。因此本档有两个刻意设计：字幕字号更大（≥ 48 px），封面需同时适配 16:9 与 4:3 卡片。

## 2. 编码参数 / Encoding Parameters

| 项目 | 参数 |
| --- | --- |
| 分辨率 | 1920×1080，16:9 |
| 帧率 | 30 fps CFR（24/25fps 素材保持原帧率时需同步改档） |
| 编码 | H.264 High@4.1，`-preset slow -crf 18` |
| 码率 | 目标 ≈ 8 Mbps，`-maxrate 12000k -bufsize 24000k`（高码率档） |
| GOP | `-g 60 -keyint_min 30 -bf 2 -flags +cgop`，2 秒便于拖动定位 |
| 像素/色彩 | `yuv420p` · BT.709 · TV range |
| 音频 | AAC-LC 192 kbps · 48 kHz · Stereo |
| 响度 | **−16 LUFS** ±1 LU · TP ≤ −1.5 dBTP · LRA ≤ 11 LU |
| 封装 | MP4 `+faststart` |
| QC 码率上限 | ≤ 16 200 kbps |

### 为什么中视频用 −16 LUFS？

长时间收听的语音主导内容，−16 LUFS 是播客/流媒体语音的通行目标（Apple Podcasts 等平台推荐值），比 −14 LUFS 多 2 dB 余量，旁白更松弛、动态更自然，也更不容易在 AAC 编码后真峰值超限。视频号没有公开的响度归一化规格，本库选择按内容类型区分：**竖屏短内容 −14，横屏长内容 −16**（详见 `pub_guide_11`）。

## 3. 安全区 / Safe Zones（1920×1080）

| 区域 | `[x, y, w, h]` | 说明 |
| --- | --- | --- |
| 无遮挡核心区 | `[100, 176, 1600, 716]` | `safe_05` 实测透明视窗 |
| 底部播放控制条 | `[0, 920, 1920, 160]` | 进度条、全屏按钮 |
| 4:3 封面卡片 | `[240, 0, 1440, 1080]` | 信息流卡片左右各裁 240 px |

**字幕位置**：横屏全屏时字幕基线 y ≈ 960 会被控制条遮挡的风险较高，建议基线放在 y = 880–900，字号 48–56 px，单行 ≤ 22 字。若上传 SRT 软字幕，由播放器负责避让。

## 4. 中视频结构模板 / Mid-Video Structure

| 段落 | 时长占比 | 内容 | 本库素材 |
| --- | --- | --- | --- |
| 冷开场 Cold open | 0–5% | 一句核心问题 + 强视觉 | `35_` 钩子、`08_` 航拍空镜 |
| 片头 Title | 5–7% | 栏目包装 3–5 秒 | `11_`/`42_` 片头与标题底板 |
| 章节 1–N | 80% | 每章 1.5–4 分钟，章节卡切分 | `30_` 章节过场卡、`22_` 数据图表 |
| 总结 Recap | 5% | 三点回顾 | `24_` 三连信息卡 |
| 片尾 Endcard | 3% | 下期预告 + 关注引导 | `30_` 双窗片尾、`45_` 声音标识 |

章节时间轴使用 `ai_chapter_metadata_packager.py` 导出的 `timeline_wechat.txt`（每段 ≥ 15 秒），粘贴到描述区。

## 5. 命令 / Commands

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
# 转码 + QC
$PY -B $CAT/ai_multiplatform_transcoder.py master_16x9.mp4 \
  --profile 04 --qc --out-dir ./out_wx169
# 章节/标题/描述
$PY -B $CAT/ai_chapter_metadata_packager.py \
  43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_pack_06_finance_explainer.json \
  --episode 1 --out-dir ./meta_wx169
# 16:9 + 4:3 双裁切封面
$PY -B $CAT/ai_cover_ab_pack_exporter.py master_16x9.mp4 \
  --profile 04 --title "流动性潮汐｜三个领先指标" --out-dir ./covers_wx169
```

## 6. 画质要点 / Image Quality Notes

1. **数据图表线条**：`22_` 图表的细线和小字在 8 Mbps 下仍清晰；若自制图表含 1 px 细线，建议线宽 ≥ 2 px，避免 4:2:0 色度下采样后彩色细线发虚。
2. **渐变背景**：`09_` 极光/水墨循环背景易出色带，转码前可叠加 `10_` 颗粒底纹（不透明度 0.2–0.35）做抖动，CRF 18 即可压住。
3. **2.39 遮幅**：纪录片质感可叠 `20_` 遮幅；注意遮幅黑边应为 TV range 黑（Y=16），转码器的 `pad` 已保证这一点。

## 7. 合规与审核 / Compliance

- 财经内容不得出现“稳赚”“保本收益”等承诺式表述；数据需标注来源与时间。
- 历史、地缘内容遵守平台社区规范，不使用未经授权的新闻影像——本库空镜全部为自有生成素材。
- 描述末尾附 AI 生成声明与零真人声明。

## 8. 验收清单 / Acceptance

- [ ] QC PASS：1920×1080、30fps、BT.709 TV、I = −16 ±1 LUFS、TP ≤ −1.5。
- [ ] 字幕基线不进入底部 160 px 控制条区。
- [ ] 封面 4:3 裁切预览完整，标题字高 ≥ 72 px。
- [ ] 描述时间轴首条为 `【00:00】`，每段 ≥ 15 秒。
- [ ] 归档：成片 + QC 报告 + 封面 A/B 清单 + 章节文件（命名见 `pub_guide_17`）。
