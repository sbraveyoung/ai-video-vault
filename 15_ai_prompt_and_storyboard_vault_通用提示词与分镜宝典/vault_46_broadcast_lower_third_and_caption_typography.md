# Vault 46 — `42_` 栏目字幕条与安全区坐标 (`primary_text_bbox_px`) 程序化排版指南
# Programmatic Broadcast Lower-Third & Title Plate Typography (`42_`): `primary_text_bbox_px` Geometry & Contrast Engineering

> **定位与合规声明 / Scope & Compliance**：本手册面向 **`42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库`**（全库 44 项：24 项真透明 VP9 `yuva420p` 栏目字幕条 `l3rd_alpha_01..24` + 20 项黑底 60fps 标题光学底板 `titleplate_01..20`），并联动 `46_` 信息气泡框与 `12_` 字幕预设。所有坐标均直接来自 `.meta.json` 实测几何字段，实现零人工盲调、零越界截断的程序化文字烧录。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、`42_` 实测几何坐标体系与停留窗口规范（Exact Geometry Spec）

传统视频自动化最常见的灾难是“文字飞出底板边框”或“字幕条尚未展开完成，文字已硬弹出现”。`42_` 全库侧车已内置四组精密坐标与时间窗字段：
- `primary_text_bbox_px = [x, y, w, h]`：主标题绝对安全框（左、上、宽、高，单位 px）。
- `secondary_text_bbox_px = [x, y, w, h]`：副标题/出处标注安全框。
- `text_hold_window_sec = [t_in, t_out]`：底板完全展开并稳定停留的时间区间，文字淡入淡出必须严格锁在 `[t_in, t_out]` 内！
- `recommended_primary_text_hex` & `recommended_secondary_text_hex`：依据底板实测亮度（`mean_luma`）与不透明度（`primary_box_mean_alpha`）预校验的 WCAG AA/AAA 级高对比字色。

| 资产类型与画幅 | 代表实盘文件 (`42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/...`) | `primary_text_bbox_px` | `secondary_text_bbox_px` | `text_hold_window_sec` | 推荐主/副字色 (Hex) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **竖屏 9:16 透明栏目条** (`l3rd_alpha` 奇数) | `l3rd_alpha_01_极简白金双栏字幕条_EditorialWhiteGold_9x16.webm` | `[122, 1274, 772, 86]` | `[122, 1380, 728, 62]` | `[0.60, 3.40]` | `#181A1F` / `#F5EDE0` |
| **竖屏 9:16 磨砂玻璃条** | `l3rd_alpha_09_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_9x16.webm` | `[122, 1274, 772, 86]` | `[122, 1380, 728, 62]` | `[0.60, 3.40]` | `#FFFFFF` / `#D6E6FF` |
| **竖屏 9:16 纪录石板条** | `l3rd_alpha_13_黑色纪录片石板竖标_NoirDocSlateStrip_9x16.webm` | `[122, 1274, 772, 86]` | `[122, 1380, 728, 62]` | `[0.60, 3.40]` | `#F4F2EC` / `#B8BEC8` |
| **横屏 16:9 财经行情条** (`l3rd_alpha` 偶数) | `l3rd_alpha_12_财经深蓝鎏金行情板_FinanceNavyGoldPlate_16x9.webm` | `[152, 798, 860, 84]` | `[152, 902, 812, 58]` | `[0.60, 3.40]` | 依据侧车高对比白/金 |
| **横屏 16:9 蓝图网格条** | `l3rd_alpha_22_科学蓝图网格标注条_BlueprintGridRibbon_16x9.webm` | `[152, 798, 860, 84]` | `[152, 902, 812, 58]` | `[0.60, 3.40]` | `#EAF8FF` / `#7AD8FF` |
| **竖屏 9:16 光刃标题底板** (`titleplate` 奇数) | `titleplate_01_金辉横扫光刃底板_GoldenLightBlade_9x16_4s.mp4` | `[146, 738, 788, 148]` | `[196, 906, 688, 86]` | `[0.65, 3.35]` | 亮白 `#FFFFFF` + 柔阴影 |
| **竖屏 9:16 墨金卷轴底板** | `titleplate_05_墨金流光卷轴横幅底板_InkGoldShimmerBanner_9x16_4s.mp4` | `[146, 738, 788, 148]` | `[196, 906, 688, 86]` | `[0.65, 3.35]` | 宣纸白 `#F7F1E3` |

---

## 二、中文字体选型与自适应字号算法（Auto-Fit Typography Formula）

基于本机已验证三大系统字体与侧车矩形框 $[x, y, w, h]$，AI 程序必须动态计算字号 $S$ 以保证**绝不溢框且垂直精确居中**：

| 题材语境 | 本机实盘验证字体路径 | 主标题字号上限 | 副标题字号上限 | 视觉气质 |
| :--- | :--- | :---: | :---: | :--- |
| **爆款资讯 / 抖音强冲击** | `/System/Library/Fonts/STHeiti Medium.ttc` | `min(0.62*h, w/N_eff)` | `min(0.58*h, w/N_eff)` | 粗壮醒目、小屏高辨识 |
| **财经科普 / 科技蓝图** | `/System/Library/Fonts/Hiragino Sans GB.ttc` | `min(0.58*h, w/N_eff)` | `min(0.54*h, w/N_eff)` | 现代克制、数字对齐工整 |
| **古风历史 / 人文纪录** | `/System/Library/Fonts/Supplemental/Songti.ttc` | `min(0.60*h, w/N_eff)` | `min(0.54*h, w/N_eff)` | 典雅书卷、长尾衬线张力 |

其中有效字符宽度系数 $N_{\text{eff}} = \sum_{c} w(c)$：全角汉字/标点计 `1.05`，半角数字/大写英文字母计 `0.62`，小写英文/空格计 `0.50`。内边距左右各留 `16px`，即 `avail_w = w - 32`，确保无论输入 6 字还是 16 字标题都能自动缩放贴合 `primary_text_bbox_px`。

---

## 三、Python 自动水合侧车 + FFmpeg `drawtext` 精确烧录管线

以下 Python 片段读取任意 `42_` 资产的 `.meta.json`，自动计算字号、垂直居中偏移及与 `text_hold_window_sec` 精确同步的 `alpha` 淡入淡出表达式：

```python
import json
from pathlib import Path

root = Path("/Users/sbraveyoung/Downloads/AI/video")
asset = "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_09_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_9x16.webm"
mt = json.loads((root / f"{asset}.meta.json").read_text(encoding="utf-8"))["measured_tech"]

px, py, pw, ph = mt["primary_text_bbox_px"]       # [122, 1274, 772, 86]
sx, sy, sw, sh = mt["secondary_text_bbox_px"]     # [122, 1380, 728, 62]
t_in, t_out = mt["text_hold_window_sec"]          # [0.6, 3.4]
c1 = mt["recommended_primary_text_hex"]           # "#FFFFFF"
c2 = mt["recommended_secondary_text_hex"]         # "#D6E6FF"

def fit_font_size(text: str, box_w: int, box_h: int, ratio: float = 0.58) -> int:
    eff = sum(1.05 if ord(ch) > 127 else 0.60 for ch in text)
    return max(20, int(min(box_h * ratio, (box_w - 32) / max(eff, 1.0))))

title, sub = "第三章：全球流动性拐点", "数据口径：季度宏观资产负债表拆解"
fs1, fs2 = fit_font_size(title, pw, ph, 0.58), fit_font_size(sub, sw, sh, 0.54)
print(f"Primary({fs1}px @{px+16},{py+(ph-fs1)//2} {c1}) | Secondary({fs2}px @{sx+16},{sy+(sh-fs2)//2} {c2}) | Window=[{t_in},{t_out}]")
```

### 完整实测 FFmpeg 叠加命令（VP9 透明条 + 定时淡入文字）

```bash
/opt/homebrew/bin/ffmpeg -y \
  -i "08_broll_videos_动态自然空镜视频/broll_01_日照金山云海流光空镜_9x16_6s.mp4" \
  -c:v libvpx-vp9 -i "42_ai_broadcast_lower_thirds_and_title_plates_栏目字幕条与标题底板动效库/l3rd_alpha_09_磨砂玻璃胶囊双行卡_FrostedGlassPillCard_9x16.webm" \
  -filter_complex "\
    [0:v]fps=30,scale=1080:1920,trim=0:5.0,setpts=PTS-STARTPTS,format=rgba[bg];\
    [1:v]fps=30,format=rgba,setpts=PTS-STARTPTS+0.5/TB[l3];\
    [bg][l3]overlay=0:0:eof_action=pass,\
    drawtext=fontfile='/System/Library/Fonts/Hiragino Sans GB.ttc':text='第三章 宏观流动性拐点':\
      fontsize=48:fontcolor=0xFFFFFF:x=138:y=1293:\
      alpha='if(lt(t,1.10),0,if(lt(t,1.35),(t-1.10)/0.25,if(lt(t,3.65),1,if(lt(t,3.90),(3.90-t)/0.25,0))))',\
    drawtext=fontfile='/System/Library/Fonts/Hiragino Sans GB.ttc':text='季度资产负债表结构可视化拆解':\
      fontsize=32:fontcolor=0xD6E6FF:x=138:y=1395:\
      alpha='if(lt(t,1.18),0,if(lt(t,1.43),(t-1.18)/0.25,if(lt(t,3.65),1,if(lt(t,3.90),(3.90-t)/0.25,0))))',\
    format=yuv420p[vout]" \
  -map "[vout]" -an -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/lower_third_burnin_demo.mp4
```

*(注：字幕条于 `t=0.5s` 开始叠入，故停留窗 `[0.60, 3.40]` 平移为绝对时间 `[1.10, 3.90]`，副标题延后 `80ms` 形成错落高级感。)*

---

## 四、与 `46_` 信息气泡框及 NLE 批量脚本的协同

- **金句卡片与对话信息框**：当需展示观点摘录或非人物双栏对话文本时，选用 `46_ai_caption_boxes_and_speech_callouts_非人物信息气泡与图文信息框库/box_01_暗夜磨砂玻璃金句卡片_FrostedDarkGlassQuote_9x16.png`（`text_safe_bbox_px = [136, 732, 808, 384]`）或 `box_17_香槟金高奢编辑金句框_LuxuryGoldEditorialQuote_9x16.png`（`[138, 718, 804, 424]`）。
- **自定义底板与 AE 批处理**：浏览器自定义配色导出可用 `17_html5_webgl_motion_templates_交互式动态视觉模板/studio_92_broadcast_lower_third_alpha_designer.html`；After Effects 批量生成字幕条合成可用 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/ae_17_batch_generate_lower_third_title_comps_from_csv_json.jsx`。

---

## 五、排版质检红线（Typography QA Gate）

1. **禁止跳过 `-c:v libvpx-vp9`**：所有 `l3rd_alpha_*.webm` 为 VP9 `yuva420p`，漏声明解码器将变纯黑遮罩。
2. **`titleplate_*.mp4` 必须 RGB 滤色**：20 项 `titleplate` 为黑底 `screen_blend`（实测 `bg_p50_luma_255 = 0.0`），必须在 `format=gbrp` 下做 `blend=all_mode=screen`，再在其上渲染 `drawtext`。
3. **字色对比度校验**：主标题文字亮度与底板采样亮度对比度必须 `>= 4.5:1`，直接继承侧车 `recommended_primary_text_hex` 即可 100% 达标。
