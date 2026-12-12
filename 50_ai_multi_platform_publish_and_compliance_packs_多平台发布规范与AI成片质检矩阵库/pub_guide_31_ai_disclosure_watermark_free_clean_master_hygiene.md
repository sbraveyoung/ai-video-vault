# Pub Guide 31 — AI 生成内容合规声明与无水印洁净母带卫生规范
## AI-Generated Content Disclosure & Watermark-Free Clean-Master Hygiene SOP

> 配套工具：`ai_chapter_metadata_packager.py` · `ai_prepublish_qc_gate.py` · `pub_guide_16`。
> 核心目标：满足国内外主要视频平台与法规对**合成/AI 生成内容透明披露**的刚性合规要求，同时确保成片画面达到**商业级无水印洁净母带（Clean Master Hygiene）**标准——绝不让第三方试用角标、平台二次搬运水印或来路不明的元数据破坏账号权重与商业交付资格。

---

## 1. 洁净母带卫生四项红线 / Four Clean-Master Hygiene Guardrails

| 红线项 | 允许状态（PASS） | 违规状态（REJECT） | 排查方法 |
| --- | --- | --- | --- |
| **1. 零第三方工具/平台水印** | 全画幅四季角落与边缘纯净无角标 | 残留生成平台角落 Logo、剪映默认 2s 黑尾标、抖音/TikTok 二次下载漂浮 ID | 抽取首帧、中帧、尾前 1s 与末帧做四角 15% 区域视觉巡检 |
| **2. 零隐性残余元数据污染** | 干净标准封装，仅留规范创作与合规声明 | 残留其它创作者 `artist/comment`、乱码编码器隐私路径或绝对本机用户名路径 | `ffprobe -show_entries format_tags` 逐项审计并清理 |
| **3. 零真人/零未授权声纹** | 本库资产 `contains_people: false` & `contains_vocals: false`；外部配音持合规授权 | 未经授权克隆名人声线、擅自用真实人物肖像或代码绘制简陋火柴人 | 校验全部 `.meta.json` 侧车 + 审核外部配音工单 |
| **4. 显式透明 AI 声明** | 按平台官方入口勾选 AI 生成标签，并在简介/元数据规范披露 | 刻意隐瞒逼真合成画面冒充新闻实拍、伪造突发事件现场或医疗/金融背书 | 使用各平台后台内生声明开关 + 简介标准声明模板 |

> **关键认知：无水印 ≠ 隐瞒 AI 身份！** 商业洁净母带禁止的是**“杂乱的第三方试用角标与搬运水印”**，但对于逼真 AI 生成画面，必须通过**平台官方内生 AI 声明开关、规范简介声明以及（可选）开放标准 C2PA 内容凭证**主动透明披露，这是长期保号与过审的护城河。

## 2. 主流平台 AI 内容披露操作对照表 / Platform AI Disclosure Matrix

| 平台 Platform | 官方声明入口 | 何时必须勾选 | 简介建议补充声明（中/英） |
| --- | --- | :--- | :--- |
| **抖音** | 发布页 → 更多设置 →「自主声明」→「内容由 AI 生成」 | 含 AI 生成画面/合成场景或虚拟演绎剧情 | `本片视觉画面由 AI 辅助生成，情节为原创虚构，不涉及真实人物与事件。` |
| **微信视频号** | 发表页 → 声明 →「AI 生成」 | 含 AI 生成场景、虚拟演绎或合成音效/视觉 | 同上（注意严禁冒充新闻纪实） |
| **小红书** | 发布页 → 高级选项 →「自主声明」→「AI 合成内容」 | 含 AI 生成空间/产品/场景图或视频 | 同上，且严禁虚构真实测评或功效对比 |
| **B 站** | 稿件编辑 → 自主声明 →「含 AI 生成内容」 | 含 AI 生图/生视频段落或 AI 合成配音 | 在简介注明使用之本地工作流与零版权本地配乐来源 |
| **YouTube** | Studio → Show More →「Altered or synthetic content」 | 逼真呈现未发生事件、真实感合成地点或声音 | `Visual scenes in this video were created with AI tools for illustrative storytelling.` |
| **TikTok** | Post settings → More options →「AI-generated content」 | 写实 AI 视觉/音频内容（平台亦会扫描 C2PA 自动打标） | 同上，保留合法创作工具信息，勿试图篡改/破坏合规凭证 |

## 3. 母带元数据清洗与规范写入命令 / Metadata Hygiene & Scrubbing

很多剪辑工具或模型导出文件会在 MP4/MOV 容器中写入本机绝对路径（暴露 `/Users/xxx/...`）、过期工程名或奇怪的 `com.apple.quicktime` 私有字段。交付前执行洁净元数据封装（无损 remux，耗时 < 1 秒）：

```bash
# ① 先审计现有容器全部 tag，排查隐私路径或脏标签
/opt/homebrew/bin/ffprobe -v error -show_entries format_tags:stream_tags \
  -of json delivered_raw.mp4

# ② 清洗所有脏元数据，仅写入干净、合规的发行级字段（-c copy 无损不重编）
/opt/homebrew/bin/ffmpeg -y -i delivered_raw.mp4 \
  -map 0:v:0 -map 0:a:0 -c copy -map_metadata -1 -map_chapters 0 \
  -metadata title="Midnight Neon Chronicle EP01" \
  -metadata comment="AI-assisted visual production; zero-copyright local audio stems; contains_people=false" \
  -metadata creation_time="$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  -movflags +faststart delivered_clean.mp4
```

## 4. 四角水印与片尾黑标自动化视觉巡检 / Corner Watermark & Tail-Card Audit

剪辑自动化批量出片时，最常见的低级失误是某些外部生成片段边缘带了半透明角标，或剪映模板末 2 秒带了默认黑底片尾。用单条 FFmpeg 命令抽出全片 5 个时间点的**四角 20% 放大拼图**快速人工扫雷：

```bash
# 抽取 0.5s / 25% / 50% / 75% / 末尾前0.5s 五帧生成巡检长条（1 秒排查角标与黑尾）
DUR=$(/opt/homebrew/bin/ffprobe -v error -show_entries format=duration -of csv=p=0 delivered_clean.mp4)
/opt/homebrew/bin/ffmpeg -y -i delivered_clean.mp4 \
  -vf "select='lt(prev_pts*TB,0.5)*gte(pts*TB,0.5)+lt(prev_pts*TB,${DUR}*0.25)*gte(pts*TB,${DUR}*0.25)+lt(prev_pts*TB,${DUR}*0.5)*gte(pts*TB,${DUR}*0.5)+lt(prev_pts*TB,${DUR}*0.75)*gte(pts*TB,${DUR}*0.75)+lt(prev_pts*TB,${DUR}-0.5)*gte(pts*TB,${DUR}-0.5)',scale=360:-2,tile=5x1" \
  -vsync vfr -frames:v 1 clean_master_5pt_strip.png
```

## 5. 资产溯源台账（Zero-Copyright Provenance Ledger）

每次使用 `ai_chapter_metadata_packager.py` 打包发布文案时，同步归档本集使用的全部本地零版权素材清单（`asset_provenance.json`），记录：
- 视觉素材相对路径（`01_` / `08_` / `09_` / `18_` 等）或本地 ComfyUI 生成记录；
- 音频资产相对路径（`02_` / `28_` / `36_` / `40_` / `45_`）及每条对应的 `contains_vocals: false`；
- 外部合法 TTS/配音授权凭证编号（如适用）。

一旦遭遇平台误判版权投诉，可在 3 分钟内直接提交完整的本地原创工程与分轨 WAV 申诉成功。

## 6. 发布前合规卫生清单 / Clean-Master Checklist

- [ ] 5 点巡检长条确认画面四角无任何生成工具角标、平台搬运水印或默认软件黑尾
- [ ] `ffprobe` 确认容器 tag 无本机绝对路径、旧工程脏注释或第三方版权字段
- [ ] 全部入库素材侧车确认 `contains_people: false`、`contains_vocals: false`
- [ ] 已按目标平台要求备好「AI 生成内容」官方声明勾选清单与简介免责句
- [ ] `asset_provenance.json` 已随 QC 报告一起入档备查

## 7. 常见坑 / Pitfalls

1. **用放大 108% 裁切法粗暴遮盖带水印的外部素材**：属于治标不治本且降低画质，还会触发版权风险——直接从无水印本地 ComfyUI/合规付费 API 原片或本库纯净资产重出。
2. **用 AI 生成画面配“突发实拍/现场直击”标题**：高危违规，极易触发封号；标题与文案始终坚守原创故事、科普演示或美学视觉定位。
3. **跨平台搬运时直接下载已发布成片再上传到另一平台**：不仅带入水印，还会叠加双倍平台二压画质崩溃——永远从本地无字母带经 `ai_multiplatform_transcoder.py` 分别独立导出各平台成品。
