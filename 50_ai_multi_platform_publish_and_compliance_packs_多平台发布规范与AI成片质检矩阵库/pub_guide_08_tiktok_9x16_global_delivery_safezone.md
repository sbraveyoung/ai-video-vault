# Pub Guide 08 — TikTok 9:16 全球交付与安全区规范
## TikTok 9:16 Global Delivery & Safe-Zone Spec

> 机读档：`pub_profile_11_tiktok_9x16.json` · 构图参考：`21_/safe_13_三分法竖屏构图参考线`。
> TikTok 规则以 TikTok Creator Portal / Ads Manager 实时说明为准；安全区为本库保守值。

---

## 1. 全球发布的工程挑战 / Global Delivery Challenges

TikTok 面向多语种、多地区用户，一条 AI 成片通常要产出**多个字幕语言版本**，并且同一母版会同时投放 TikTok、YouTube Shorts、Instagram Reels。工程目标：**一份无字母版（textless master）+ N 份语言字幕版**，所有版本共享同一套编码与响度规格，差异只在字幕层。

## 2. 编码参数 / Encoding

| 项目 | 参数 |
| --- | --- |
| 分辨率 | 1080×1920，9:16 |
| 帧率 | 30 fps CFR |
| 编码 | H.264 High@4.1 · `-preset slow -crf 19` |
| 码率 | ≈ 6 Mbps · `-maxrate 10000k -bufsize 20000k` |
| GOP | `-g 60 -keyint_min 30 -bf 2 -flags +cgop` |
| 像素/色彩 | `yuv420p` · BT.709 · TV range |
| 音频 | AAC-LC 192 kbps · 48 kHz · Stereo |
| 响度 | −14 LUFS ±1 · TP ≤ −1.5 dBTP · LRA ≤ 11 |
| 时长 | 本库基线 3–600 s（应用内 10 分钟；网页上传可更长） |
| 封装 | MP4 `+faststart` |

## 3. 保守安全区 / Conservative Safe Zone（1080×1920）

| 区域 | `[x, y, w, h]` | 说明 |
| --- | --- | --- |
| 核心安全区 | `[60, 160, 840, 1240]` | 文字、主体、品牌信息 |
| 顶部 Following/For You 标签 | `[0, 0, 1080, 150]` | |
| 右侧操作列 | `[900, 700, 180, 800]` | 头像、点赞、评论、收藏、分享、音乐唱片 |
| 底部用户名+文案+音乐 | `[0, 1420, 1080, 500]` | 文案展开后会继续上推 |

TikTok 底部文案区可展开，长文案时遮挡范围显著变大——**硬字幕基线 y ≤ 1200** 是更稳的选择，单行 ≤ 32 个拉丁字符或 ≤ 14 个汉字。

## 4. 多语种字幕工作流 / Multilingual Subtitles

```
textless_master.mp4  ──►  ai_multiplatform_transcoder --profile 11  ──►  tiktok_textless.mp4
        │
        ├── subs_en.ass ─► burn ─► tiktok_en.mp4 ─► QC
        ├── subs_es.ass ─► burn ─► tiktok_es.mp4 ─► QC
        └── subs_ja.ass ─► burn ─► tiktok_ja.mp4 ─► QC
```

字体选择：拉丁语系用无衬线粗体；日文/中文用 `Hiragino Sans GB.ttc` 或 `STHeiti Medium.ttc`；阿拉伯语等 RTL 语种需确认 libass 字形整形（shaping）正确，必要时改用平台内置字幕。

烧录示例（在转码后的 textless 版上叠加 ASS，保持全部编码参数不变）：

```bash
/opt/homebrew/bin/ffmpeg -i tiktok_textless.mp4 \
  -vf "ass=subs_en.ass,setparams=range=tv:color_primaries=bt709:\
color_trc=bt709:colorspace=bt709" \
  -c:v libx264 -profile:v high -level:v 4.1 -preset slow -crf 19 \
  -maxrate 10000k -bufsize 20000k -g 60 -keyint_min 30 -bf 2 \
  -pix_fmt yuv420p -color_range tv -c:a copy -movflags +faststart \
  tiktok_en.mp4
```

音频 `-c:a copy` 直接沿用 textless 版已双遍归一的音轨，避免二次响度处理。

## 5. 文案与标签 / Caption & Hashtags

- 文案上限约 2200 字符，但信息流只显示前 1–2 行，首行 ≤ 60 字符写价值点。
- 话题标签 3–5 个，混合大词与垂类词。
- 多语种版本**不要**机翻后直接发布：成语、双关、数字单位（万 vs. 10K）需本地化校对。

## 6. AI 内容披露 / AIGC Labeling

- TikTok 要求对逼真的 AI 生成内容进行标注：发布时开启 **AI-generated content** 标签；平台也可能通过 C2PA 元数据自动识别。
- 本库零真人素材，但**写实风格**的 AI 城市空镜、新闻感画面仍应标注，避免被判定为误导性内容。
- 不使用任何真实公众人物的姓名、形象或声音做标题党。

## 7. 命令 / Commands

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
# 同一母版一次产出 TikTok + Shorts + 抖音三档
$PY -B $CAT/ai_multiplatform_transcoder.py textless_master.mp4 \
  --profile 11,09,01 --qc --out-dir ./out_global
# 封面（TikTok 允许从视频选帧或上传图片）
$PY -B $CAT/ai_cover_ab_pack_exporter.py textless_master.mp4 \
  --profile 11 --title "The 3 AM Signal" --out-dir ./covers_tt
```

## 8. 地区与合规差异 / Regional Notes

| 主题 | 注意 |
| --- | --- |
| 音乐 | 商用账号只能使用商用曲库或自有版权音乐——本库 `02_`/`28_`/`40_` 本地生成配乐可直接使用 |
| 字幕语言 | 目标地区语言优先，英文为兜底 |
| 敏感题材 | 金融、医疗、政治内容各地区规则不同，发布前人工复核 |
| 隐私 | 画面不出现可识别车牌、门牌、真实个人信息 |

## 9. 验收清单 / Acceptance

- [ ] textless 版 + 每种语言版均 QC PASS。
- [ ] 字幕基线 y ≤ 1200，未进入右侧操作列。
- [ ] AI-generated content 标签已开启。
- [ ] 每个语言版文案经人工本地化校对。
