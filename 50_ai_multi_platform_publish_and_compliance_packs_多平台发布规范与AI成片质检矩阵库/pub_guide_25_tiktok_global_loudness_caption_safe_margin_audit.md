# Pub Guide 25 — TikTok 全球多语种响度与字幕安全边界审计规范
## TikTok Global Loudness & Multilingual Caption Safe-Margin Audit SOP

> 对应机读档：`pub_profile_11_tiktok_9x16.json`。
> 适用场景：面向北美、欧洲、东南亚、日韩及中东市场的 TikTok 9:16 全球矩阵分发。重点解决**多语种字幕行宽膨胀越界、Shop/Anchor/Location 底部扩展层遮挡、以及跨区响度归一化回弹**三大出海高频退稿问题。

---

## 1. 全球多端 UI 遮挡动态膨胀地图 / Global UI Overlay Expansion Map（1080×1920）

TikTok 全球不同地区与带货/锚点状态下，底部与右侧 UI 遮挡区比常规演示图大得多：

| 区域 Zone | 标准信息流坐标 `[x, y, w, h]` | 带 Shop / Anchor / 翻译条最坏情况 | 审计红线 |
| --- | --- | --- | --- |
| 顶部导航（Following / For You / Search） | `[0, 0, 1080, 220]` | `[0, 0, 1080, 260]`（刘海屏 + 直播提醒） | 标题上限 `y >= 270` |
| 右侧互动柱（Avatar / Like / Comment / Save / Share） | `[900, 740, 180, 780]` | `[875, 680, 205, 840]`（多位数角标） | 主体/文字右缘 `x <= 860` |
| 底部文案 + 音频跑马灯 + Anchor/Shop | `[0, 1480, 1080, 440]` | `[0, 1340, 1080, 580]`（3 行简介 + 购物车/定位锚点） | **硬字幕底线 `y <= 1320`** |
| **全球零遮挡核心安全窗** | `[64, 270, 796, 1050]` | 全地区、全锚点、19.5:9 与 16:9 屏均无裁切 | 关键字幕与视觉信息 100% 落入此窗 |

> **实测教训**：很多团队按抖音 `y = 1180..1450` 排版直接搬运到 TikTok 全球版，一旦挂上商品锚点、CapCut 模板标或自动翻译按钮，最底部两行字幕立刻被挡死。出海矩阵一律采用 **`[64, 270, 796, 1050]` 严苛安全窗**。

## 2. 多语种字幕文本膨胀与断行约束 / Multilingual Text Expansion Matrix

同一句中文翻译为海外语种后，屏幕占用像素差异极大，必须按语种单独校核字号与最大字符数：

| 语种 Language | 相对中文视觉膨胀比 | 9:16 单行上限 | 推荐字号（1080×1920） | 断行与排版铁律 |
| --- | ---: | ---: | ---: | --- |
| 简体/繁体中文 `zh` | 1.0× | 12 汉字 | 62 px | 禁拆四字词组与数字单位 |
| 英语 `en` | 1.35× | 28 字符（4–5 词） | 56 px | 优先 1–2 行大字卡片，行距 1.25× |
| 西班牙语/法语/德语 `es/fr/de` | **1.65–1.85×** | 26 字符 | 50 px | 德语超长复合词须软连字符或提前改短译法，**禁出现 3 行以上** |
| 日语 `ja` | 1.15× | 13 字符 | 58 px | 避免孤立助词（は/が/を）落到下一行首 |
| 韩语 `ko` | 1.10× | 13 音节 | 58 px | 仅在空格处断行，严禁拆断韩文词块 |
| 阿拉伯语 `ar`（RTL） | 1.25× | 24 字符 | 56 px | 须用支持 HarfBuzz/libass RTL 塑形的字体，标点与数字方向实测验收 |

## 3. TikTok 全球音频响度与编码合规 / Global Loudness & Codec Guardrails

- **积分响度**：锁定 **−14.0 LUFS ± 0.8 LU**。TikTok 移动端播放引擎会对高于 −14 LUFS 的音频做硬降益，但对低于 −17 LUFS 的视频未必全量抬升，导致划到你的视频瞬间变轻。
- **真峰值余量**：强制限制 **≤ −1.5 dBTP**（双遍 `loudnorm` 目标设 `TP=-2.5` 补偿 AAC 编码回弹），消除 iPhone/Android 外放微扬声器在 2–5 kHz 齿音处的破音失真。
- **LRA 动态控制**：移动端短视频场景收紧至 **LRA ≤ 9 LU**，保证地铁/咖啡馆嘈杂环境下轻声独白依然清晰。
- **零商用音乐侵权**：TikTok Business 账号（企业号）严禁使用未获商用授权的热门流行曲，全部音轨应由本库 `02_` / `28_` / `40_` / `45_` 纯本地零版权资产生成，并在上传前做声纹自检。

## 4. 全球多语种安全区可视化叠框质检脚本 / Visual Safe-Margin Overlay Audit

在发往全球多语种矩阵前，用 FFmpeg 抽取第 1s、5s、中段与结尾帧，叠加红绿安全窗（绿色 = 全球绝对安全区 `[64,270,796,1050]`，红色半透明 = Shop/Anchor 扩展雷区）生成一张 2×2 审计拼图：

```bash
# 生成 2x2 TikTok 全球安全区可视化审计图（不改动原视频）
/opt/homebrew/bin/ffmpeg -y -i tiktok_es_master.mp4 \
  -vf "select='eq(n,15)+eq(n,150)+eq(n,450)+eq(n,750)',\
drawbox=x=64:y=270:w=796:h=1050:color=lime@0.85:t=4,\
drawbox=x=0:y=1340:w=1080:h=580:color=red@0.28:t=fill,\
drawbox=x=875:y=680:w=205:h=840:color=red@0.28:t=fill,\
scale=540:960,tile=2x2" -frames:v 1 tiktok_global_safezone_audit.png
```

再运行 `pub_profile_11` 标准技术闸门：

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
$PY -B "$CAT/ai_prepublish_qc_gate.py" tiktok_es_master.mp4 \
  --profile "$CAT/pub_profile_11_tiktok_9x16.json" --deep
```

## 5. 多地区元数据与 AI 披露合规 / Regional Metadata & Disclosure

1. **AI 生成内容标签**：欧盟 DSA 与 TikTok 全球政策要求对逼真 AI 生成视觉内容开启「AI-generated content」声明开关；不要在成片内残留任何未清除的生成工具角落水印。
2. **多语种同步发布防查重**：同一母版发往美区（EN）、西语区（ES）、日区（JA）账号时，不仅替换字幕与外部配音，还需重新渲染该语种专属封面标题与独立编码封装（不同 MD5 / 元数据），避免被误判搬运。

## 6. 验收清单 / Global Audit Checklist

- [ ] 2×2 安全区拼图确认所有语种（尤其德语/西语最长行）100% 落于绿色安全窗 `[64, 270, 796, 1050]` 内
- [ ] `ai_prepublish_qc_gate.py --profile 11 --deep` 返回 `PASS`（−14 LUFS / ≤ −1.5 dBTP / BT.709 TV / faststart）
- [ ] 右侧按钮列（`x > 860`）与底部 Shop/Anchor 雷区（`y > 1340`）无任何关键文字或价格信息
- [ ] RTL 语种（如阿拉伯语）字母连写正确、标点未镜像错位
- [ ] 全片零第三方平台水印，AI 披露开关与地区合规说明已备齐

## 7. 常见坑 / Pitfalls

1. **英文能塞下 2 行，西语/德语直接撑成 4 行挡脸/挡主体**：翻译稿交付阶段必须规定“译文字符数 ≤ 英文 1.15×”，靠意译精简而不是无底线缩小字号。
2. **误把 TikTok 原生 Auto-Captions 叠在已有硬烧字幕上**：若使用硬烧 ASS，上传时务必关闭平台自动字幕，防止双层文字重叠。
3. **跨国音频编码用 44.1 kHz**：始终统一 **48 kHz Stereo AAC 192 kbps**，消除移动端重采样微爆音。
