# Pub Guide 14 — A/B 封面与缩略图安全区矩阵测试 SOP
## A/B Thumbnail & Cover Safe-Zone Matrix Testing SOP

> 工具：`ai_cover_ab_pack_exporter.py` · 模板：`21_cover_and_thumbnail_templates_高点击率封面模板与安全区/`（50 款封面框 + 20 款安全区参考）。
> 原则：先用**工程闸门**淘汰“技术不合格”的封面，再用**平台数据**在合格封面之间做 A/B。

---

## 1. 两层筛选 / Two-Layer Funnel

```
候选帧 (10) ──► 自动评分（清晰度/色彩/曝光）──► Top 4 帧
      │
      ▼
4 种版式 A/B/C/D ──► 安全区 + 次级裁切 + 对比度校验 ──► PASS 的变体
      │
      ▼
平台 A/B（封面实验或分时轮换）──► 点击率 / 完播率 ──► 胜出版本入库
```

第一层完全自动、可复现；第二层依赖真实流量，本手册只规定方法，不预设结论。

## 2. 帧评分算法 / Frame Scoring

工具在全片 8%–92% 区间均匀采样 `--candidates` 帧（默认 10），每帧缩到 360 px 计算：

| 指标 | 计算 | 权重 |
| --- | --- | --- |
| 清晰度 sharpness | `FIND_EDGES` 边缘图方差，归一 /900，封顶 1.5 | 0.45 |
| 色彩度 colorfulness | Hasler–Süsstrunk：√(σ_rg²+σ_yb²) + 0.3·√(μ_rg²+μ_yb²)，归一 /60 | 0.35 |
| 曝光 exposure | 1 − \|mean_luma − 118\| / 118 | 0.20 |

然后贪心挑选：分数从高到低，要求两帧时间间隔 ≥ `时长 / (变体数 × 2.5)`，避免 4 个变体都来自同一个镜头。

## 3. 四种版式 / Four Layouts

| 变体 | 版式 | 文字锚点 | 用途 |
| --- | --- | --- | --- |
| A | `template_frame_top`：叠 21_ 封面框 #1 + 半透明压暗带 | 安全区顶部 | 系列化栏目封面 |
| B | `template_frame_center`：叠 21_ 封面框 #2 | 安全区中部 | 悬念/冲击型 |
| C | `clean_gradient_lower`：无框，底部渐变压暗 | 安全区下部 | 画面本身足够强 |
| D | `mono_high_contrast`：去饱和 0.15 + 压暗 0.55，红色大字 | 居中 | 信息流中“跳出来” |

模板匹配规则：只使用与封面宽高比误差 < 2% 的 21_ 模板（读取模板侧车 `measured_tech.width/height`），**绝不拉伸**；并把模板侧车的 `transparent_viewport_bbox` 按比例缩放后与档案 `title_safe_bbox_px` 求交集，文字只排在交集里。

## 4. 自动校验项 / Automated Checks

| 检查 | 规则 | 判定 |
| --- | --- | --- |
| `inside_title_safe` | 文字外接框 ⊂ `cover_spec.title_safe_bbox_px` | 必须 True |
| `inside_template_viewport` | 文字框 ⊂ 模板透明视窗（有模板时） | 记录 |
| `inside_secondary_crops` | 文字框 ⊂ 每个次级裁切（抖音主页 3:4、视频号 6:7、视频号 4:3、小红书 1:1…） | 全部 True |
| `avoid_zones_clear` | 文字框不与 `*_avoid` 区（B 站时长角标、YouTube 时间戳）相交 | 不得 False |
| `title_contrast_ratio` | 标题色与文字框内背景均值的近似 WCAG 对比度 | ≥ 3.0（建议 ≥ 4.5） |
| `file_kb` | JPG 质量 94→60 逐级压缩至 `max_kb` | ≤ 上限 |

## 5. 安全区矩阵 / Safe-Zone Matrix

| Profile | 封面尺寸 | title_safe `[x,y,w,h]` | 次级裁切 / 避让 |
| --- | --- | --- | --- |
| 01 抖音 | 1080×1920 | `[60,252,820,1220]` | `profile_grid_3x4 [0,240,1080,1440]` |
| 03 视频号竖 | 1080×1920 | `[60,236,836,1264]` | `feed_card_6x7 [0,330,1080,1260]` |
| 04 视频号横 | 1920×1080 | `[100,176,1600,716]` | `feed_card_4x3 [240,0,1440,1080]` |
| 05/06 小红书 | 1080×1440 | `[60,188,964,1040]` | `square_1x1 [0,180,1080,1080]`（05） |
| 07 B 站 | 1920×1080 | `[100,188,1720,732]` | `duration_badge_avoid [1640,960,280,120]` |
| 10 YouTube | 1280×720 | `[131,112,1018,509]` | `timestamp_badge_avoid [1100,640,180,80]` |
| 15 电商 | 1080×1080 | `[72,72,936,816]` | 底部 180 px 价格带 |

## 6. 实测结果 / Measured Run（源 `26_/renders/ai_cut_01.mp4`）

| Profile | A | B | C | D | 网格图 |
| --- | --- | --- | --- | --- | --- |
| 01 抖音 | PASS 733 KB | PASS 666 KB | PASS 674 KB | PASS 511 KB | ✅ |
| 10 YouTube | PASS 296 KB | PASS 326 KB | PASS 324 KB | PASS 235 KB | ✅ |
| 05 小红书 | PASS | PASS | PASS | PASS | ✅ |
| 15 电商 | PASS | PASS | PASS | PASS | ✅（无 1:1 模板，A/B 自动降级为无框） |

抖音档实测对比度：A 6.24 · B 6.12 · C 8.06 · D 3.78（D 红字在压暗灰底上对比偏低，仍过 3.0 门槛；若作为主推版本建议改黄字）。

## 7. 平台 A/B 方法 / Live A/B Method

1. **单变量**：一次只改一个维度（帧 / 版式 / 标题措辞之一）。
2. **同期对照**：优先使用平台自带的封面实验功能（如 YouTube 缩略图测试）；没有该功能时，在**相同时段、相同星期**分别发布内容相近的两期，避免时段偏差。
3. **样本量**：每个变体至少积累 1000 次曝光再比较点击率；差异 < 0.5 个百分点视为无显著差别。
4. **双指标**：点击率高但完播率暴跌 = 标题党，判负。
5. **回写**：胜出版式的 `layout`、模板路径、帧时间写入 `pub_guide_20` 的分析回流表，指导下一批自动选择。

## 8. 命令 / Commands

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
$PY -B $CAT/ai_cover_ab_pack_exporter.py ep01.mp4 --profile 01 \
  --title "午夜十二点｜雨落霓虹城" --subtitle "都市悬疑 · 第1集" \
  --out-dir ./covers_ep01
# 指定帧时间（系列封面锁定同类镜头）
$PY -B $CAT/ai_cover_ab_pack_exporter.py ep02.mp4 --profile 01 \
  --times 3.2,7.5,10.1 --variants 3 --title "第2集｜钥匙" --out-dir ./covers_ep02
```

输出：`*__cover_A..D.jpg`、`*__safezone_grid.png`（绿=标题安全区，黄=次级裁切，红=避让区，青=实际文字框）、`*__cover_ab_manifest.json`。退出码：全部 PASS 为 0，任一 FAIL 为 2。

## 9. 红线 / Red Lines

- 封面只允许**真实画面帧 + 文字 + 几何装饰**；工具不绘制任何人物、面孔或卡通形象。
- 安全区参考线（`21_/safe_*`）只用于检查，**绝不**渲染进对外发布的封面。
- 标题不得承诺视频中不存在的内容。
