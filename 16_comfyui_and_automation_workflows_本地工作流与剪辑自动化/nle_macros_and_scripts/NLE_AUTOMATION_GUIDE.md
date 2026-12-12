# 专业剪辑软件（DaVinci Resolve / After Effects / Premiere Pro / FCP）宏节点、脚本与 XML 模板速查手册

本目录（`nle_macros_and_scripts/`）为专业后期工作流提供 **22 个即插即用的工程级自动化资产**：10 套 DaVinci Resolve Fusion `.setting` 宏节点、6 个 After Effects ExtendScript `.jsx` 批处理脚本、6 套通用时间线布局 `.xml` 模板（严格零固定人物、零人声）。

---

## 一、DaVinci Resolve Fusion 宏节点（`fusion_01`..`fusion_10.setting`）

### 安装与导入路径
- **macOS**：将全部 `.setting` 文件复制到：
  ```
  ~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Templates/Edit/Effects/
  ```
- **Windows**：复制到 `%AppData%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Templates\Edit\Effects\`。
- **快速单次使用**：无需安装，直接在 DaVinci Resolve 的 **Fusion 页面** 将任意 `.setting` 文件拖入节点流程图即可立即生效。

### 10 款节点功能一览

| 文件 | 节点作用 | 可调核心参数 |
|---|---|---|
| `fusion_01_电影宽银幕235遮幅_CinemaLetterbox.setting` | 2.35:1 电影宽银幕遮幅 + 香槟金细边线 | `Bar Height`（默认 0.122）、细边线透明度 |
| `fusion_02_青橙好莱坞胶片调色节点_TealOrangeFilmGrade.setting` | 阴影青蓝 / 高光暖橙 S 曲线调色 | 对比度、饱和度、整体混合强度 |
| `fusion_03_赛博霓虹RGB色散故障_CyberRGBGlitch.setting` | 横向噪声撕裂 + RGB 通道分离色散 | 红/蓝通道偏移量、撕裂位移强度 |
| `fusion_04_柔光梦幻电影光晕_AnamorphicBloomGlow.setting` | 变形宽银幕非对称高光柔化光晕 | 高光阈值、光晕增益、X/Y 扩散半径 |
| `fusion_05_35mm胶片颗粒暗角质感_FilmGrainVignette.setting` | 真实 35mm 银盐颗粒 + 椭圆羽化暗角 | 颗粒强度、颗粒尺寸、暗角压暗度 |
| `fusion_06_极简毛玻璃双栏分屏_GlassSplitScreen.setting` | 双输入分屏对比 + 暖白细光分割线 | 分屏比例、分割线宽度 |
| `fusion_07_平滑推拉镜头动态缩放_SmoothKenBurnsZoom.setting` | 余弦缓动 Ken Burns 推拉镜头（含动态模糊） | 视觉焦点中心、动态模糊开关 |
| `fusion_08_高光炫光水平拉丝_AnamorphicStreakFlare.setting` | 高光孤立 + 水平方向模糊蓝金变形拉丝 | 高光阈值、拉丝长度、滤色叠加强度 |
| `fusion_09_水墨渐变羽化遮罩_InkFeatherReveal.setting` | FastNoise 置换有机水墨边缘显影遮罩 | 显影中心、水墨边缘噪点尺度、羽化柔度 |
| `fusion_10_复古VHS扫描线色差_RetroVHSScanline.setting` | 水平色度偏移 + CRT 扫描线 + 磁带噪点 | 扫描线浓度、色度偏移量、噪点强度 |

---

## 二、After Effects ExtendScript 脚本（`ae_01`..`ae_06.jsx`）

### 安装与运行方式
- **单次运行**：在 After Effects 顶部菜单选择 **`文件 (File) -> 脚本 (Scripts) -> 运行脚本文件 (Run Script File)...`**，选择对应的 `.jsx`。
- **常驻菜单（macOS）**：将 `.jsx` 复制到 `/Applications/Adobe After Effects <版本>/Scripts/`，重启 AE 后直接在 `文件 -> 脚本` 中一键调用。
- 全部脚本严格遵循 **ES3/ES5 ExtendScript 规范** 并内置 `app.beginUndoGroup()`，支持一键 `Cmd+Z` 完整撤销。

| 脚本 | 核心自动化能力 |
|---|---|
| `ae_01_batch_import_organize_folders.jsx` | 选择本素材库根目录，自动在 AE 项目面板建立 17 类有序素材箱并递归导入全部音视频与图片 |
| `ae_02_auto_kenburns_broll_builder.jsx` | 一键为时间轴中选中的多张静态空镜图片批量添加 Easy-Ease 平滑推拉/摇移运镜与动态模糊 |
| `ae_03_auto_9x16_16x9_reframe_blur.jsx` | 自动将当前合成复制转换为相反画幅（16:9 ↔ 9:16），底层生成高斯模糊暗调氛围背景，前景居中微投影 |
| `ae_04_beat_marker_flash_cuts.jsx` | 输入音乐 BPM（如 120/128）与切镜拍数，自动打满节拍标记并创建曝光闪白卡点调整图层 |
| `ae_05_batch_lower_third_glass_rig.jsx` | 一键生成带主题色/显隐滑块控制器的毛玻璃动态字幕条组件（通用占位文本，零固定人设） |
| `ae_06_render_queue_h264_preset.jsx` | 批量将选中的多个合成加入渲染队列，自动按画幅与时间戳生成防覆盖文件名并套用高质量预设 |

---

## 三、Premiere Pro / Final Cut Pro / DaVinci 通用 XML 时间线模板（`nle_01`..`nle_06.xml`）

本套 6 份模板采用通用 **XMEML v5** 标准：
- **Premiere Pro**：`文件 (File) -> 导入 (Import)...` 直接导入 `.xml`；若提示离线媒体，在弹窗中指向本素材库根目录即可自动重连全部 B-Roll、转场、BGM 与 SFX。
- **DaVinci Resolve**：`文件 -> 导入 -> 时间线 (Import Timeline)...` 选中 `.xml` 即可一键生成多轨时间线与剪辑标记（Markers）。
- **Final Cut Pro**：通过 **SendToX** 或任意 XMEML 转 FCPXML 桥接器导入即可完整保留轨道结构、缩放/裁切定位与卡点标记。

| XML 模板 | 画幅与时长 | 适用制作场景 |
|---|---|---|
| `nle_01_竖屏9x16快节奏五镜短剧模板_FastCut5Shot.xml` | 1080×1920 · 15s | 抖音黄金 3 秒五镜快切 + V2 滤色转场 + BGM 卡点标记 |
| `nle_02_横屏16x9中视频章节纪录骨架_ChapterDocSkeleton.xml` | 1920×1080 · 24s | 视频号/B站 4 章节中视频骨架 + V2 章节进度条 + 交响底轨 |
| `nle_03_竖屏上下双栏对比分屏布局_VertSplitCompare.xml` | 1080×1920 · 6s | 竖屏上下 50/50 对比分屏（已预设缩放/居中/裁切参数） |
| `nle_04_横屏三列展示画廊网格_Horiz3ColShowcase.xml` | 1920×1080 · 6s | 横屏三列竖屏素材并排画廊展示（左/中/右三轨同步） |
| `nle_05_横屏四宫格多视角对比网格_QuadGridCompare.xml` | 1920×1080 · 6s | 横屏 2×2 四宫格多视角/多调色同屏对比布局 |
| `nle_06_宽银幕235预告卡点节奏骨架_Scope235TrailerBeats.xml` | 1920×1080 · 16s | 2.35:1 电影预告四幕式结构 + A2 重低音/铜管卡点 SFX |
