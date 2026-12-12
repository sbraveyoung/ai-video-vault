# Pub Guide 29 — 9:16 与 16:9 跨端字幕可读性及 WCAG 2.1 对比度审计矩阵
## Cross-Aspect (9:16 & 16:9) Subtitle Readability & WCAG 2.1 Contrast Audit Matrix

> 配套资产：`12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_01..40*.ass` · `pub_profile_21_linkedin_x_16x9_silent_autoplay_subtitle_first.json` · `pub_profile_24_podcast_vertical_highlight_clip_9x16.json`。
> 核心目标：建立可量化的**字幕视觉对比度（WCAG 2.1）、阅读速度上限（CPS）、最小可读字号与多背景抗干扰底衬**审计体系，让成片在强光户外手机屏、静音信息流及大屏电视上都零障碍可读。

---

## 1. WCAG 2.1 视频字幕对比度硬指标 / WCAG 2.1 Contrast Thresholds

视频背景是动态变化的（雪景、白衬衫、夕阳高光与暗夜瞬间交替），单靠文字颜色永远无法保证对比度，必须按 **背景分离层（描边 / 阴影 / 半透明底盒）** 量化审计：

| 字幕等级 | WCAG 2.1 对比度要求 | 推荐视觉实现 | 适用渠道 |
| --- | ---: | :--- | :--- |
| **AA 常规合规（底线）** | ≥ 4.5 : 1（大字 ≥ 3.0 : 1） | 亮白字 `#F8F8F8` + ≥ 3.5 px 深黑描边 `#0B0B0B` + 2 px 投影 | 电影宽银幕、纪录片、B 站横屏 |
| **AAA 静音信息流强化（推荐）** | **≥ 7.0 : 1** | 亮白/明黄字 + **不透明度 75%–85% 深色圆角底盒（`BorderStyle=3`）** | LinkedIn/X 静音自播、小红书教程、播客切片 |
| **反白高亮关键词** | ≥ 7.0 : 1 | 亮黄 `#FFE84A` 配深炭黑 `#111111` 实底，或深蓝底 `#0F2447` 配纯白字 | 数据科普、商业复盘、短剧爆点词 |

> **色度子采样红线（4:2:0 Chroma Bleed）**：在 `yuv420p` 编码下，纯红 `#FF0000` 叠纯蓝 `#0000FF` 或纯黑上放细瘦红字会出现严重锯齿发糊；高亮强调色优先选用高亮度**暖金黄 `#FFE84A`、冰青 `#5CF2FF` 或高明度浅珊瑚 `#FF8C7A`**，并保证描边 ≥ 3 px。

## 2. 跨画幅字号、行宽与安全基线总表 / Cross-Aspect Typography Matrix

| 维度 Dimension | 9:16 竖屏（1080×1920） | 3:4 竖版（1080×1440） | 16:9 横屏（1920×1080） | 16:9 静音大字（LinkedIn/X） |
| --- | --- | --- | --- | --- |
| 中文推荐字号 | 62–70 px（最小 56 px） | 58–64 px（最小 52 px） | 48–56 px（最小 44 px） | **68–76 px**（强抓眼） |
| 英文副字幕字号 | 38–44 px（中文 68–75%） | 36–40 px | 32–38 px | 48–54 px |
| 单行最大汉字 | **≤ 12–14 字** | ≤ 13 字 | **≤ 18–22 字** | ≤ 14 字（像信息大卡片） |
| 单行最大英文字符 | ≤ 36 字符 | ≤ 34 字符 | ≤ 42–46 字符 | ≤ 32 字符 |
| 最大同时行数 | **≤ 2 行**（严禁 3 行遮画面） | ≤ 2 行 | ≤ 2 行（双语时中1+英1） | ≤ 2 行 |
| 安全底边基线 `y` | `1160–1220 px`（TikTok ≤ 1300） | `1100–1160 px` | `930–980 px`（遮幅内 `1010`） | `880–940 px`（避开底部控制条） |
| 推荐本库 ASS 预设 | `preset_01` / `preset_07` / `preset_09` | `preset_06` / `preset_35` | `preset_04` / `preset_12` / `preset_26` | `preset_04`（底盒放大版） |

## 3. 阅读速度（CPS）与停留时间硬约束 / Reading Speed (CPS) Limits

字幕不是逐字速记，若屏幕停留时间短于人眼扫视极限，观众会直接放弃观看：

| 指标 | 中文上限 / 推荐 | 英文上限 / 推荐 | 违规处理 |
| --- | ---: | ---: | :--- |
| 阅读速度 CPS | 推荐 5.5–7.5 字/秒，**硬上限 9.0 字/秒** | 推荐 15–17 字符/秒，**硬上限 20 字符/秒** | 删去“就是说/那么/其实”等口语填充词 |
| 单条最短停留 | **≥ 0.80 秒**（强快剪绝对底线 0.65s） | ≥ 0.85 秒 | 过短碎句与相邻语义合并 |
| 单条最长停留 | **≤ 5.50 秒** | ≤ 6.00 秒 | 长句按意群标点拆分为两条 |
| 镜头切换跨帧保护 | 字幕结束点距硬切点 **≥ 2 帧（67 ms）** 或严丝合缝同帧切 | 同左 | 消除跨镜头 1–2 帧字幕“闪影” |

## 4. 自动化 SRT/ASS 可读性与对比度预检脚本 / Automated Readability & Contrast Audit

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
# ① 批量审计 .srt 的 CPS、单行字数、最短/最长停留时长
$PY -B - <<'EOF'
import re, sys
from pathlib import Path

def parse_ts(s):
    h, m, rest = s.split(":")
    sec, ms = rest.replace(".", ",").split(",")
    return int(h)*3600 + int(m)*60 + int(sec) + int(ms)/1000.0

text = Path("episode.srt").read_text(encoding="utf-8")
blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
issues = []
for b in blocks:
    lines = b.splitlines()
    if len(lines) < 3: continue
    t0, t1 = [parse_ts(x.strip()) for x in lines[1].split("-->")]
    dur = max(0.01, t1 - t0)
    body = lines[2:]
    zh_chars = sum(len(re.findall(r"[\u4e00-\u9fff]", ln)) for ln in body)
    cps = zh_chars / dur
    if len(body) > 2: issues.append((lines[0], f"lines={len(body)}>2"))
    if dur < 0.8: issues.append((lines[0], f"dur={dur:.2f}s<0.8s"))
    if cps > 9.0: issues.append((lines[0], f"zh_cps={cps:.1f}>9.0"))
    for ln in body:
        if len(re.findall(r"[\u4e00-\u9fff]", ln)) > 14:
            issues.append((lines[0], f"line_zh>14: {ln}"))
print(f"Checked {len(blocks)} cues, issues={len(issues)}")
for it in issues[:20]: print("  WARN:", it)
EOF
```

### 对比度实测（WCAG 相对亮度公式）

- 纯白 `#FFFFFF`（L=1.0）配 80% 黑底盒叠加最亮白画面（等效底色 `#333333`，L≈0.033）→ 对比度 `(1.0+0.05)/(0.033+0.05) = 12.6 : 1`（远超 AAA 7:1 标准，**任何雪地或闪白背景都 100% 清晰**）。
- 无底盒纯白字配 2 px 细阴影叠在 Luma 220 白云背景 → 对比度跌至 `1.4 : 1`（严重 FAIL）。

## 5. 软字幕（SRT/VTT）与硬烧字幕（ASS）协同交付原则 / Soft vs Hard Matrix

1. **抖音 / TikTok / 小红书 / LinkedIn / 播客切片**：**硬烧高对比 ASS** 为主，确保静音信息流 0 秒抓眼，并严格避开平台 UI 雷区。
2. **YouTube Longform / B 站长片 / Apple TV OTT**：**无字洁净画面（Textless）+ 标准 UTF-8 SRT/WebVTT 软字幕**，方便多语种自动翻译、视障读屏器抓取与用户自由开关；仅片头 3 秒视觉标题卡片硬烧。

## 6. 验收清单 / Subtitle Audit Checklist

- [ ] 全片任意最亮高光帧（雪景/白底/转场闪白）字幕对比度均 ≥ 4.5:1（信息流 ≥ 7.0:1）
- [ ] 自动脚本确认 0 条超 2 行、0 条中文 CPS > 9.0、0 条停留 < 0.8s
- [ ] 未出现拆断成语、数字与单位分离（如 `100` 与 `%` 分在两行）等低级断行错误
- [ ] 手机小屏（devgate 实机）确认所有字迹清晰不压 UI 按钮或进度条

## 7. 常见坑 / Pitfalls

1. **在 4K 画面上误用 1080p PlayRes 的 ASS 未等比声明**：`libass` 虽会缩放，但若脚本漏写 `PlayResX/PlayResY`，字号与描边会瞬间缩小一半——务必检查 `.ass` 头部 `PlayResX/Y` 与输出画布一致。
2. **中英双语字幕共用同一字号与色阶**：两行视觉权重打架，观众一眼不知先看哪行；英文副字幕必须保持中文 70–75% 字号并略降亮度（如 `#D8DCE2`）。
3. **字体未随工程核验触发系统回退**：macOS 上始终绑定已验证系统字体（`STHeiti Medium` / `Hiragino Sans GB` / `Songti`），防止回退到细弱丑陋默认字体。
