# Vault 58 — `23_` 前景虚化景深层与 `10_` 宣纸/亚麻/胶片底纹混合模式 (`multiply`/`overlay`/`screen`) 指南
# Foreground Bokeh Depth Layers (`23_`) & Tactile Paper/Linen/Film Texture Blending (`10_`) Playbook

> **定位与合规声明 / Scope & Compliance**：本手册联合 **`23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层`**（80 项透明 PNG / 60fps MP4 / VP9 WebM 前景竹叶、红枫、百叶窗斜影、望远镜 POV 与光学散景）与 **`10_textures_and_mattes_质感底纹与遮罩`**（70 项 35mm 胶片颗粒、宣纸织锦、蓝晒水彩、扫描线与水墨遮罩），攻克 AI 生成画面“前景平面化”与“数字平滑无触感”两大视觉短板。零人物/零人声合规（`contains_people: false`, `contains_vocals: false`）。

---

## 一、三大材质混合模式物理数学原理（别再混用 `overlay` / `multiply` / `screen`）

混合模式选错 1 个词，画面立刻脏灰或过曝。AI 剪辑代理在编写 FFmpeg `blend` 滤镜前，必须严格按像素亮度映射函数匹配：

| 混合模式 (`compositing.mode`) | 像素数学公式 ($A$=主画, $B$=贴层, 归一化 $[0,1]$) | 亮度影响特性 | 适用 `10_` / `23_` 资产特征 | 生产安全不透明度 (`all_opacity`) |
| :--- | :--- | :--- | :--- | :---: |
| **`multiply_blend`**（正片叠底） | $O = A \cdot B$ | 纯白 (`1.0`) 透明，暗纹与色素压印进画面（整体微暗） | **白/浅底纸纹、水彩洗色、暗角阴影**：如 `10_textures_and_mattes_质感底纹与遮罩/tex_56_复古靛蓝蓝晒水彩洗色_VintageIndigoCyanotype_16x9.png` | `0.18–0.35` |
| **`overlay_blend`**（叠加） | $A < 0.5 ? 2AB : 1 - 2(1-A)(1-B)$ | 中性灰 (`0.5` = `128`) 透明，提亮亮部、压暗暗部，增强微观质感反差 | **中灰胶片颗粒、织锦暗纹**：如 `10_textures_and_mattes_质感底纹与遮罩/tex_01_35mm细腻电影胶片颗粒叠层_35mmFilmGrain_16x9.png`、`10_textures_and_mattes_质感底纹与遮罩/tex_34_古风暗纹鎏金织锦绸缎底纹_AgedSilkBrocade_9x16.png` | `0.20–0.32` |
| **`screen_blend`**（滤色） | $O = 1 - (1-A)(1-B)$ | 纯黑 (`0.0`) 透明，仅叠入高光、光斑、摇曳发光叶影 | **黑底光学前景、动态散景、监控 HUD**：如 `23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_01_微风摇曳虚化竹枝前景_SwayingBambooBokeh_9x16_4s.mp4`、`23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_anim_08_竖屏手机监控录制框HUD_CCTVVertHUD_9x16_4s.mp4` | `0.45–0.85` |
| **`alpha_over`**（真透明直叠） | $O = \alpha B + (1-\alpha)A$ | 严格遵循 8-bit Alpha 通道，保留暗色实心叶影与边缘虚化 | **RGBA 虚化植物边框、望远镜 POV、百叶窗斜影**：如 `23_/fg_01`、`fg_14`、`fg_27`、`fg_40` | `0.70–1.00` |

---

## 二、`23_` 前景纵深层与视差运动标定矩阵（实盘校验）

电影摄影的“三维立体感”来自 **前景虚化遮挡（Foreground Framing） + 中景主视觉 + 远景空镜** 三层视差（Parallax）。给静帧前景层（`fg_*.png`）施加 **比背景慢 `1.4×–1.8×` 反向或同向加速位移**，只需纯 FFmpeg 即可制造真实大光圈电影滑轨（Dolly Track）视差！

| 实盘资产路径 (`23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/...`) | 合成模式 | 画幅 | 实测中心安全视窗 `transparent_viewport_bbox` | 推荐视差运动与叙事用途 |
| :--- | :---: | :---: | :---: | :--- |
| `fg_01_虚化竹叶四角前景遮挡_BokehBambooCorners_9x16.png` | `alpha_over` | `9:16` | `[0, 392, 1080, 1212]` | 仙侠/茶室/古风竖屏，轻幅正弦微摆模拟微风 |
| `fg_14_竖屏百叶窗午后斜影前景_VenetianSlatsVert_9x16.png` | `alpha_over` | `9:16` | `[560, 116, 148, 32]` | 黑色侦探、民国室内、心理审讯光影条纹 |
| `fg_27_双筒望远镜双圆遮罩POV_BinocularDualMatte_16x9.png` | `alpha_over` | `16:9` | `[408, 260, 1104, 272]` | 窥视/侦察第一人称视角，配 `32_` 手持呼吸曲线 |
| `fg_40_深秋绯红枫叶虚化边框_CrimsonAutumnMapleEdge_16x9.png` | `alpha_over` | `16:9` | `[472, 0, 1004, 1080]` | 历史人文、秋日回忆、风光旅拍纵深构图 |
| `fg_anim_01_微风摇曳虚化竹枝前景_SwayingBambooBokeh_9x16_4s.mp4` | `screen_blend` | `9:16` | 全画幅动态（`60fps`） | 无需手写位移即可获得真实 60fps 枝叶动态景深 |
| `fg_anim_08_竖屏手机监控录制框HUD_CCTVVertHUD_9x16_4s.mp4` | `screen_blend` | `9:16` | 全画幅动态（`60fps`） | 悬疑案发现场回放、监控视角转场 |

---

## 三、前景纵深 + 纸纹/颗粒双叠层黄金渲染次序

叠加多层视觉材质时，次序颠倒会导致致命穿帮（例如先加颗粒再加模糊前景，会让前景叶子异常锐利没有胶片颗粒）：

1. **底层**：主空镜/主画面（执行完一级调色或 `06_` LUT）；
2. **中层**：`23_` 前景虚化层（带 `1.5×` 视差滑移，确保前景位于主画前方形成空间深度）；
3. **顶层（全局统一层）**：`10_` 宣纸/织锦/35mm 胶片颗粒底纹（按 `overlay` 或 `multiply` 以 `0.22–0.30` 强度盖在**合并后的完整画面**上，把前景和背景焊接成同一块胶片或同一张宣纸！）；
4. **最顶层（UI 清晰层）**：`42_` 字幕条与 `12_` 花字字幕永远位于 `10_` 颗粒和 `23_` 前景**之上**，绝不被模糊竹叶或纸纹弄脏。

---

## 四、实测三层立体合成（空镜 + 视差前景竹叶 + 鎏金织锦底纹）FFmpeg 命令

以下命令将 `38_` 竹林峡谷空镜作为底轨，叠加带正弦微风摇曳视差的 `23_/fg_01` 前景竹叶，最后在 `format=gbrp` RGB 域用 `overlay` (`0.24`) 统一刷入 `10_/tex_34` 古风鎏金织锦质感：

```bash
/opt/homebrew/bin/ffmpeg -y \
  -loop 1 -t 5.0 -i "38_era_period_drama_sets_年代剧与民国古风实景空镜/era_13_bamboo_canyon_suspension_bridge_9x16.png" \
  -loop 1 -t 5.0 -i "23_foreground_bokeh_and_lens_overlays_前景虚化遮挡与镜头光学层/fg_01_虚化竹叶四角前景遮挡_BokehBambooCorners_9x16.png" \
  -loop 1 -t 5.0 -i "10_textures_and_mattes_质感底纹与遮罩/tex_34_古风暗纹鎏金织锦绸缎底纹_AgedSilkBrocade_9x16.png" \
  -filter_complex "\
    [0:v]scale=1240:2204,zoompan=z='1+0.0007*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=150:s=1080x1920:fps=30,format=rgba[bg];\
    [1:v]fps=30,scale=1160:2062,format=rgba[fg_big];\
    [bg][fg_big]overlay=x='-40+18*sin(2*PI*t/5.0)':y='-71+10*cos(2*PI*t/5.0)':shortest=1,format=gbrp[scene];\
    [2:v]fps=30,scale=1080:1920,format=gbrp[tex];\
    [scene][tex]blend=all_mode=overlay:all_opacity=0.24,format=yuv420p[vout]" \
  -map "[vout]" -an -c:v libx264 -profile:v high -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -movflags +faststart /tmp/bokeh_texture_parallax_demo.mp4
```

> **进阶遮罩组合**：搭配 `10_textures_and_mattes_质感底纹与遮罩/tex_12_水墨毛笔竖向飞白展开遮罩_InkBrushVertMatte_9x16.png` 或 `tex_45_圆形柔边暗角羽化亮度遮罩_CircularVignetteFeatherMatte_9x16.png`，可将水墨飞白揭幕与前景竹叶串成完整国风开场。

---

## 五、景深与底纹叠加 QA 审核门（Texture & Bokeh QA）

1. **禁止视差前景露出画幅黑边**：给 `fg_*.png` 加水平/垂直位移 `±18px` 时，务必像上例一样先超采样放大 `1.07×`（`1160x2062`）再居中偏置 `(-40, -71)`，保证任何时刻不露透明缺口。
2. **禁止 `multiply` 与 `overlay` 在 YUV 空间直接运算**：必须先转 `format=gbrp` 执行 `blend`，避免色度子采样引起的绿色/品红偏色。
3. **静止底纹防“贴在玻璃上”感**：对于超过 `4s` 的长镜头，每 2 帧对 `10_` 胶片颗粒做微小随机裁切抖动（或直接使用 `34_` 60fps 动态颗粒 MP4），让颗粒像真实银盐胶片般每帧呼吸流动。
