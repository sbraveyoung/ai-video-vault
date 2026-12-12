# Pub Guide 27 — 快手弱网多码率阶梯保真与暗部防块效应规范
## Kuaishou Low-Bandwidth Bitrate-Ladder Preservation & Anti-Blocking SOP

> 对应机读档：`pub_profile_12_kuaishou_9x16.json`。
> 核心场景：快手覆盖极其广泛的中低端机型与蜂窝弱网环境，服务端 ABR（自适应码率）会将原片拆成 `1080p / 720p / 540p / 480p` 多级码率阶梯。本手册确保成片在被服务端压低到 **1.2–2.2 Mbps 弱网档**时依然主体清晰、字幕可读、暗部不崩成马赛克。

---

## 1. 弱网 ABR 阶梯压缩下的画质杀手 / What Breaks First Under Low-Bitrate ABR

当服务端把 1080p 原片压到 720p@1.5 Mbps 或 540p@900 kbps 时，以下画面特征会瞬间“吃光码率预算”并拖垮整帧清晰度：

| 画面雷区 | 在 1.5 Mbps 弱网档的崩坏表现 | 源端预防策略 |
| --- | --- | --- |
| 全屏高频细密颗粒/雪花雨点 | 编码器耗尽比特去追逐随机噪点，主体变糊 | `04_` 粒子叠层透明度 ≤ 0.35，禁用全屏胶片噪点 |
| 大面积极暗灰黑渐变（Luma 16–36） | 暗部出现大片绿色/紫色 16×16 宏块闪烁 | 暗部黑位适度抬升至 Luma 22–28，减少纯黑死角 |
| 极细无描边小字（< 52 px） | 720p/540p 下笔画断裂发虚，根本看不清 | 字号 ≥ 68 px、粗黑体、**4–5 px 实黑描边** |
| 连续 < 0.4s 闪白硬切 | 迫使服务端频繁插入大体积 I 帧，码率瞬间枯竭 | 高能快剪保持 ≥ 0.6s/镜，转场闪白时长 ≤ 0.25s |
| 过度鲜艳的纯红/纯品红界面 | YUV 4:2:0 色度半采样在低码率下严重渗色锯齿 | 红字/红框适度降低纯度并加白色内描边隔离 |

## 2. 弱网友好型编码与预处理参数表 / Low-Bandwidth-Resilient Encoding Spec

上传端依然要交**干净的高质量源**（不是自己提前压成糊片），但要通过预处理降低无意义高频熵，让平台二压轻松出锐利画面：

| 项目 Item | 推荐交付参数（对齐 `pub_profile_12`） | 弱网保真原理 |
| --- | --- | --- |
| 分辨率与帧率 | 1080×1920，**30 CFR**（非必要不硬上 60fps） | 30fps 比 60fps 在弱网低码率阶梯下单帧比特直接翻倍！ |
| 编码与码控 | libx264 High@4.1，CRF 18，`-maxrate 10000k -bufsize 20000k` | 干净无压缩底噪的源片可让快手二压少消耗 20–30% 码率 |
| 关键帧 GOP | `-g 60 -keyint_min 30 -bf 2 -flags +cgop`（2 秒闭合） | 完美对齐服务端 2 秒 HLS/FLV 切片边界 |
| 轻度时空降噪（仅高噪源） | `hqdn3d=1.2:1.0:2.5:2.0`（极轻度，不涂抹纹理） | 滤除不可见的暗部传感器/AI 生图微闪烁噪点 |
| 色彩范围 | 严格 BT.709 TV Range（`yuv420p`） | 杜绝中低端安卓硬解把 `yuvj420p` 解灰发白 |
| 音频响度 | **−14.0 LUFS ± 0.8**，LRA ≤ 7 LU，TP ≤ −1.5 dBTP | 保证百元机单扬声器外放响亮清晰不破音 |
| 音频码率 | AAC-LC 192 kbps，48 kHz Stereo（单声道兼容无相位抵消） | 检查 Mono 下混无声学抵消（中置人声响度损失 ≤ 1 dB） |

## 3. 本地模拟弱网 1.5 Mbps 压力测试命令 / Local 1.5 Mbps ABR Stress Simulation

在正式交付前，用一条命令把成片模拟压成 **720p@1500 kbps 弱网观看档**，在手机上肉眼复核字幕与主体是否扛得住：

```bash
# ① 生产版干净源输出（Profile 12 + QC）
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
$PY -B "$CAT/ai_multiplatform_transcoder.py" master_9x16.mp4 \
  --profile 12 --qc --out-dir ./ks_release

# ② 本地弱网 720p@1.5Mbps 模拟压力测试（仅检验，不上传此模拟片！）
/opt/homebrew/bin/ffmpeg -y -i ./ks_release/*_12_*.mp4 \
  -vf "scale=720:1280:flags=lanczos,format=yuv420p" \
  -c:v libx264 -preset medium -b:v 1500k -maxrate 1800k -bufsize 3000k \
  -g 60 -c:a aac -b:a 96k -movflags +faststart \
  /tmp/ks_weaknet_sim_720p1500k.mp4

# ③ 测算弱网模拟片与清晰源的 SSIM（健康线：>= 0.91）
/opt/homebrew/bin/ffmpeg -v error -i /tmp/ks_weaknet_sim_720p1500k.mp4 \
  -i ./ks_release/*_12_*.mp4 \
  -lavfi "[0:v]scale=1080:1920:flags=bicubic[a];[a][1:v]ssim" -f null -
```

> **判据**：若 720p@1.5Mbps 模拟片的 SSIM 低于 **0.90**，说明画面中存在过量细密噪点、剧烈频闪或细碎全屏粒子——回到工程压低颗粒/特效强度，比单纯提高上传码率有效十倍！

## 4. 快手端安全区与强视觉锚点规范 / Kuaishou Safe-Zone & Visual Anchors

- **实测安全框**（1080×1920）：`[60, 240, 820, 1220]`；底部文案/点赞/同款挂载区覆盖 `y = 1480..1920`，右侧互动列覆盖 `x = 890..1080`。
- **字幕强可读铁律**：字号 **68–74 px**、高对比白字或金黄字（`#FFE84A`）+ 5 px 纯黑实心描边 + 轻度投影，单行严格 ≤ 12 汉字，确保在 540p 低清流下依然一眼读清。
- **快手双列发现页封面**：快手同城/发现页同样存在双列封面卡片，封面大字需在居中 3:4 区域内醒目呈现（≥ 96 px），首帧直击强冲突。

## 5. 验收清单 / Pre-Publish Checklist

- [ ] 上传源通过 `ai_prepublish_qc_gate.py --profile 12 --deep`（30 CFR / BT.709 TV / faststart / −14 LUFS）
- [ ] 本地 720p@1.5Mbps 模拟片 SSIM ≥ 0.91，暗部无明显彩色马赛克块闪烁
- [ ] 字幕在 540p/720p 模拟片下清晰无断笔，未压入 `y > 1460` 或 `x > 880`
- [ ] 单声道（Mono）下混检查通过：手机单扬声器外放人声清晰不发空、不破音
- [ ] 模拟测试临时文件已删除，正式上传的是高质量 `profile 12` 源片而非低码模拟片

## 6. 常见坑 / Pitfalls

1. **把“抗弱网”误解成“自己把上传视频压到 1.5 Mbps”**：错误！低码率源片再经过平台二次压缩会“糊上加糊”（代际压缩雪崩）；正确做法是降低画面无意义高频噪点，然后上传干净的 8–10 Mbps CRF 18 源片。
2. **暗夜短剧盲目压黑营造电影感**：电影院全黑环境能看清 Luma 18 的层次，但大太阳下的千元手机屏叠加上快手低码率档，Luma 18 会变成一团发绿的糊块——暗场阴影整体提亮 5–8%。
3. **忽略单声道相位抵消**：部分立体声扩宽器（Stereo Widener）在单扬声器手机上会让 BGM 或人声发虚，导出前用 `-ac 1` 试听 5 秒即可排雷。
