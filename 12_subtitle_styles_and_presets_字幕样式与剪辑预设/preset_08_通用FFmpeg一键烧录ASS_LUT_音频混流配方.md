# 通用 FFmpeg 一键烧录 ASS 字幕 + 3D LUT + VFX + 音频混流配方手册

本手册配套 `12_subtitle_styles_and_presets_字幕样式与剪辑预设/` 全部 7 套跨题材动效字幕预设（`preset_01`–`preset_07` 的 `.ass` / `.srt` / `.json`）及 `preset_08_*.json`，支持 **剪映、Premiere Pro、DaVinci Resolve** 与 **FFmpeg 自动化批量出片**。

---

## 一、7 套字幕样式预设一键对照表

| 编号 | 样式预设 | 画幅 | 主体色 / 描边色 | 动效特征 | 最佳适用题材 |
|---|---|---|---|---|---|
| `preset_01` | 抖音高能爆款黄白粗体描边 | `9:16` | `#FFD826` / `#0E1012`（6px） | 弹性回弹 `90%→106%→100%` | 抖音干货、爆款钩子、高能口播 |
| `preset_02` | 古风仙侠衬线烫金柔光 | `9:16` | `#F8E29C` / `#362218`（3px） | 柔焦羽化淡入 `blur 1.8→0.3` | 古风短剧、仙侠意境、诗词国学 |
| `preset_03` | 赛博科幻青紫发光扫描 | `9:16` | `#EEF6FF` / 青→紫渐变发光 | 霓虹扫描色移 + 微光收敛 | AI 评测、赛博夜景、未来科技 |
| `preset_04` | 视频号极简知识黑底白字卡片 | `16:9` | `#FAFAFA` + 半透黑底托卡 | 克制平滑淡入淡出（150ms） | 视频号中视频、财经/教程拆解 |
| `preset_05` | 电影宽银幕中英双语暖白 | `16:9` | `#FAF4EA` + 英文 `#E2DCD4` | 影院缓淡入，精准落 2.35 黑边 | 纪录片、航拍大片、人文电影感 |
| `preset_06` | 治愈系奶油柔和微阴影 | `9:16` | `#FFF8EC` + 柔和微影 | 300ms 轻柔羽化呼吸 | 治愈风光、日系胶片、好物美学 |
| `preset_07` | 悬疑惊悚红黑冲击标题 | `9:16` | `#E83238` / `#0A0808`（7px） | 居中强冲击砸落 `122%→100%` | 悬疑反转、商战高潮、警示大字 |

---

## 二、FFmpeg 一键批量成片标准命令（直接改路径运行）

### 配方 1：动态空镜 + 3D LUT + ASS 动效字幕 + BGM/环境音双轨混音

```bash
ffmpeg -y   -i 08_broll_videos_动态自然空镜视频/broll_01_日照金山云海流光空镜_9x16_6s.mp4   -i 02_audio_音频素材/bgm_背景音乐/bgm_06_宏大史诗航拍弦乐战鼓_110bpm_16s.wav   -filter_complex "[0:v]lut3d='06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_31_青橙好莱坞重度电影_HollywoodHeavyTealOrange.cube',ass='12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_01_抖音高能爆款黄白粗体描边_9x16.ass',format=yuv420p[vout];[0:a]volume=0.55[amb];[1:a]atrim=0:6,afade=t=in:st=0:d=0.4,afade=t=out:st=5.2:d=0.8,volume=0.35[bgm];[amb][bgm]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[aout]"   -map "[vout]" -map "[aout]"   -c:v libx264 -profile:v high -crf 18 -pix_fmt yuv420p -movflags +faststart   -c:a aac -b:a 192k -ar 48000 -ac 2   output_final_9x16.mp4
```

### 配方 2：黑底滤色 VFX + 35mm 胶片颗粒叠层（Soft Light）

```bash
ffmpeg -y   -i input_16x9.mp4   -i 04_animations_动画特效/anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4   -i 10_textures_and_mattes_质感底纹与遮罩/tex_01_35mm细腻电影胶片颗粒叠层_35mmFilmGrain_16x9.png   -filter_complex "[0:v][1:v]blend=all_mode=screen:all_opacity=0.65[v1];[v1][2:v]blend=all_mode=softlight:all_opacity=0.25,format=yuv420p[vout]"   -map "[vout]" -map 0:a?   -c:v libx264 -profile:v high -crf 18 -pix_fmt yuv420p -movflags +faststart   output_graded_16x9.mp4
```

---

## 三、剪映 / Premiere / DaVinci 快速导入说明

1. **导入时间轴**：将 `preset_01..07_*.srt` 直接拖入剪映「文本 → 识别/导入字幕」或 PR「字幕面板」，再将 `[字幕占位文本]` 替换为实际台词即可保留全部节奏节点。
2. **精准复刻配色与字号**：打开同名 `preset_01..07_*.json` 复制十六进制主色（`primary_hex`）、描边色（`outline_hex`）、字距（`spacing`）与安全区底边距（`margin_v`）。
3. **FFmpeg 自动化产线**：直接把 `.ass` 内的 `[...占位文本]` 用 Python 脚本替换后通过 `-vf "ass=..."` 批处理，即可实现零人工干预的全自动电影级字幕压制。
