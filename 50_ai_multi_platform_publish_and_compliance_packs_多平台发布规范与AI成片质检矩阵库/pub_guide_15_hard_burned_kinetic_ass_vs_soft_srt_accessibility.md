# Pub Guide 15 — 硬烧动效 ASS 与软 SRT 字幕的无障碍策略
## Hard-Burned Kinetic ASS vs Soft SRT Subtitle Accessibility Strategy

> 关联：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/`（`.ass` 动效预设）· `16_/tools/srt_to_ass_kinetic_upgrader.py` · 各 `pub_profile_*.json` 的 `subtitle_policy`。

---

## 1. 两种字幕的本质区别 / Fundamental Difference

| 维度 | 硬烧 ASS（Burn-in） | 软字幕 SRT（Sidecar / 平台上传） |
| --- | --- | --- |
| 存在形式 | 像素的一部分 | 独立文本轨 |
| 视觉表现 | 任意字体、描边、动效、卡拉 OK、位移 | 由播放器渲染，样式受限 |
| 静音观看 | ✅ 永远可见 | 取决于用户/平台是否默认开启 |
| 可关闭 | ❌ | ✅ |
| 搜索索引 | ❌ | ✅（YouTube/B 站可索引字幕文本） |
| 多语种 | 每种语言一份视频 | 一份视频 + N 条字幕轨 |
| 屏幕阅读器/无障碍 | ❌ 无法读取 | ✅ 可被辅助技术读取 |
| 被 UI 遮挡风险 | 高（需自己避让） | 低（播放器负责） |
| 修改成本 | 重新渲染整片 | 改文本文件即可 |

## 2. 本库决策矩阵 / Decision Matrix

| 场景 | 主策略 | 辅策略 |
| --- | --- | --- |
| 竖屏信息流（抖音/快手/视频号竖/小红书/TikTok/Shorts） | **硬烧 ASS** 全片 | 无 |
| YouTube 长视频 | **SRT 软字幕**（每语种一轨） | 片头钩子 + 关键数字硬烧 |
| B 站长视频 | **SRT/CC 字幕上传** | 片头硬烧标题 |
| 视频号 16:9 中视频 | 硬烧（平台软字幕能力有限） | 描述区放时间轴 |
| 院线遮幅母版 | SRT 侧车，母版无字 | 放映版下黑边内烧录 |
| 归档母带 | **无字版 textless** + `.srt`/`.ass` 侧车 | — |

核心原则：**母版永远无字**，字幕作为独立层在平台版阶段处理。

## 3. 硬烧 ASS 规格 / Burn-in Spec

| 参数 | 竖屏 9:16 | 横屏 16:9 |
| --- | --- | --- |
| 字号 | 64 px（PlayResY=1920） | 48 px（PlayResY=1080） |
| 每行字数 | ≤ 14 汉字 / ≤ 32 拉丁字符 | ≤ 22 汉字 / ≤ 42 拉丁字符 |
| 行数 | ≤ 2 | ≤ 2 |
| 描边 | 4 px 黑描边 + 1–2 px 阴影 | 3 px |
| 基线 | y ≈ 1180（低于此值易被底部 UI 遮挡） | y ≈ 880–960 |
| 停留时长 | ≥ 1.0 s，阅读速度 ≤ 7 字/秒（中文） | ≤ 17 字符/秒（英文） |
| 字体 | 黑体 `STHeiti Medium.ttc` / 冬青黑体 | 同左；古风题材宋体 `Songti.ttc` |

**ASS 关键头部**（保证缩放一致）：

```
[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
```

`ScaledBorderAndShadow: yes` 让描边随分辨率缩放；`WrapStyle: 2` 禁止自动换行，由作者手工 `\N` 断行，避免一行剩一个字。

## 4. 动效字幕的无障碍边界 / Kinetic Limits

动效能提升信息流停留，但必须守住可读性与光敏安全：

1. **闪烁频率**：任何文字或画面亮度闪烁 **≤ 3 次/秒**（WCAG 2.3.1 三次闪烁阈值），`12_` 中故障闪烁类预设仅用于 ≤ 0.5 s 的强调。
2. **入场动画 ≤ 0.25 s**：逐字弹出、缩放入场的总时长不应吃掉阅读时间。
3. **对比度**：文字与背景对比度 ≥ 4.5:1；亮背景上用深色描边 + 半透明底板（`46_` 信息框）。
4. **不做纯颜色编码**：不要只用“红字=危险、绿字=安全”传达含义，色弱用户无法区分。
5. **关键信息不只放在动效里**：例如“第 7 集”既在动效卡片中出现，也写在标题/描述中。

## 5. SRT 规格 / SRT Spec

```
1
00:00:00,900 --> 00:00:04,100
午夜十二点 · 雨落霓虹城

2
00:00:05,800 --> 00:00:09,400
真相藏在最后一道光影背后
```

- UTF-8 无 BOM，CRLF 或 LF 均可；
- 时间码 `HH:MM:SS,mmm`（逗号分隔毫秒）；
- 每条 ≤ 2 行；相邻条目间隔 ≥ 2 帧（66 ms），防止播放器闪烁；
- 文件名带语言代码：`EP01.zh-Hans.srt`、`EP01.en.srt`。

`26_` 的 `.edit.json` 中 `subtitles.lines` 可直接转 SRT；`16_/tools/srt_to_ass_kinetic_upgrader.py` 可把 SRT 升级为动效 ASS（`--list-presets` 查看预设）。

## 6. 烧录命令 / Burn-in Command

```bash
/opt/homebrew/bin/ffmpeg -i platform_textless.mp4 \
  -vf "ass=EP01_douyin.ass:fontsdir=/System/Library/Fonts,\
setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" \
  -c:v libx264 -profile:v high -level:v 4.1 -preset slow -crf 18 \
  -maxrate 12000k -bufsize 24000k -g 60 -keyint_min 30 -bf 2 \
  -pix_fmt yuv420p -color_range tv -c:a copy -movflags +faststart \
  EP01_douyin_subbed.mp4
```

烧录后**必须重新跑 QC 闸门**（重编码可能改变码率与 GOP）。

## 7. 软字幕上传后的检查 / Post-Upload Checks

- YouTube：Studio → Subtitles 中预览，确认没有因时间码格式错误被整体偏移；
- B 站：CC 字幕预览，确认中文标点没有被替换为半角；
- 多语种：每种语言抽查 3 处长句，确认没有溢出两行。

## 8. 无障碍附加项 / Accessibility Extras

| 项目 | 说明 |
| --- | --- |
| 声音描述 | 无对白的关键音效可在 SRT 中以 `[雷声]`、`[钟声停止]` 标注，服务听障观众 |
| 简介文字稿 | 中长视频在简介/置顶评论提供要点文字稿 |
| 封面替代文字 | 平台支持时填写封面描述 |
| 语速 | 旁白 ≤ 4.5 字/秒，字幕与语音同步误差 ≤ 0.2 s |

## 9. 验收清单 / Acceptance

- [ ] 母版无字；平台版字幕按 `subtitle_policy` 生成。
- [ ] 硬字幕基线位于档案 `ui_safe_bbox_px` 内；闪烁 ≤ 3 次/秒。
- [ ] 软字幕 UTF-8、时间码合法、文件名含语言代码。
- [ ] 烧录后 QC 闸门重新 PASS。
