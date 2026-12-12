# Pub Guide 22 — 微信视频号 HDR 转 SDR BT.709 色偏与过曝治理指南
## WeChat Video Channels HDR-to-SDR BT.709 Color-Shift & Tone-Mapping SOP

> 对应机读档：`pub_profile_18_wechat_channels_4k30_hdr_safe_sdr_master.json` / `pub_profile_03_wechat_channels_9x16.json` / `pub_profile_04_wechat_channels_16x9.json`。
> 核心目标：根治 iPhone Dolby Vision / HLG、相机 PQ HDR10 或 10-bit Log 素材直传视频号后出现的**“高光惨白过曝、暗部发灰发绿、肤色/金色变荧光橘”**等典型色偏事故。

---

## 1. 为什么视频号极易出现 HDR 色偏 / Root Cause of WeChat Color Shift

微信生态横跨 iOS、Android 各代屏幕与内置 WebView 播放器：
1. **部分旧机型与朋友圈转发卡片**不支持 BT.2020 HLG / PQ 解码，直接把 BT.2020 色域当作 BT.709 渲染，导致整体发灰欠饱和，或把 1000 nit 高光强行截断成死白斑块。
2. **视频号服务端二次转码**若检测到未规范标注 `color_primaries / color_trc / colorspace` 的 10-bit 文件，容易回退到默认矩阵造成亮度和绿色通道漂移。
3. **结论**：除明确获平台 HDR 认证测试通道外，所有商业交付与 AI 合成片一律在本地通过**线性光色调映射（Linear-Light Tone Mapping）**安全降维至 **8-bit `yuv420p` BT.709 TV Range** 后再上传。

## 2. 常见源片色彩特征与诊断表 / Source Color Diagnosis

上传前先用 `ffprobe` 核验源片四项元数据：

```bash
/opt/homebrew/bin/ffprobe -v error -select_streams v:0 \
  -show_entries stream=pix_fmt,color_range,color_space,color_transfer,color_primaries \
  -of default=noprint_wrappers=1 input.mov
```

| 源片类型 | 典型 `pix_fmt` | `color_transfer` | `color_primaries` | 正确处理策略 |
| --- | --- | --- | --- | --- |
| iPhone HDR (HLG / DV 8.4) | `yuv420p10le` | `arib-std-b67` | `bt2020` | 线性光转 BT.709 + `tonemap=mobius` 或 `hable` |
| HDR10 / 电影机 PQ | `yuv420p10le` | `smpte2084` | `bt2020` | 线性光转 BT.709 + `tonemap=hable:desat=0` |
| 相机 Log（S-Log3 / C-Log） | `yuv422p10le` | `unknown` | `unknown` | 先套 `06_` 对应还原 `.cube` LUT，禁直接 `tonemap` |
| 手机录屏 / AI Full Range | `yuvj420p` | `bt709` | `bt709` | 仅需 `scale=in_range=pc:out_range=tv`，勿做色调映射 |
| 标准 SDR 母版 | `yuv420p` | `bt709` | `bt709` | 补齐四项 `setparams` 标签直出 |

## 3. 生产级 FFmpeg HDR → SDR 安全链路 / Production Tone-Mapping Chains

### 3.1 HLG（iPhone / 消费级相机）→ BT.709 SDR（推荐 `mobius`）

`mobius` 在中低亮度区间保持近乎 1:1 线性还原，仅在高光肩部平滑滚降，最适合城市夜景、建筑与静物：

```bash
/opt/homebrew/bin/ffmpeg -y -i iphone_hlg_4k.mov \
  -vf "zscale=t=linear:npl=100,format=gbrpf32le,\
zscale=p=bt709,tonemap=tonemap=mobius:desat=0.2:peak=1.0,\
zscale=t=bt709:m=bt709:r=tv,format=yuv420p,\
setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" \
  -c:v libx264 -profile:v high -level:v 5.1 -preset slow -crf 17 \
  -maxrate 42000k -bufsize 84000k -g 60 -keyint_min 30 -bf 2 -flags +cgop \
  -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart \
  wechat_4k30_sdr_safe.mp4
```

### 3.2 PQ HDR10（1000 nit 渲染/CG 母版）→ BT.709 SDR（推荐 `hable`）

`hable`（Filmic 胶片肩部曲线）擅长压住高反差霓虹、爆炸火光与逆光天空不糊成白块：

```bash
/opt/homebrew/bin/ffmpeg -y -i hdr10_pq_master.mov \
  -vf "zscale=t=linear:npl=100,format=gbrpf32le,\
zscale=p=bt709,tonemap=tonemap=hable:desat=0:peak=10.0,\
zscale=t=bt709:m=bt709:r=tv,format=yuv420p,\
setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" \
  -c:v libx264 -profile:v high -level:v 5.1 -preset slow -crf 17 \
  -maxrate 42000k -bufsize 84000k -g 60 -keyint_min 30 -bf 2 -flags +cgop \
  -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart \
  wechat_4k30_pq_to_sdr.mp4
```

> **参数解析**：`npl=100` 定义 SDR 100 nit 参考白电平；`format=gbrpf32le` 强制 32-bit 浮点线性空间运算，避免 8-bit 整数截断产生天空色带；`desat=0` 或 `0.2` 保留霓虹与夕阳彩度，高于 `0.5` 会让红色灯箱变粉白。

## 4. 转换后客观色彩与波形校验 / Objective Verification

转换完成后，绝不能仅凭电脑屏幕肉眼判断（macOS P3 广色域屏幕容易掩盖 BT.709 过饱和），必须同时做两项检查：

1. **视频号 4K30 SDR 档严格闸门**：
```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
$PY -B "$CAT/ai_prepublish_qc_gate.py" wechat_4k30_sdr_safe.mp4 \
  --profile "$CAT/pub_profile_18_wechat_channels_4k30_hdr_safe_sdr_master.json" --deep
```
2. **亮度直方图与高光截断检查（signalstats）**：
```bash
/opt/homebrew/bin/ffmpeg -v error -t 5 -i wechat_4k30_sdr_safe.mp4 \
  -vf "signalstats,metadata=print:key=lavfi.signalstats.YMIN:file=-" -f null - | head -n 12
```
健康 TV Range 的 Y 通道应落在 `16..235` 内（允许极少量过冲），且无大面积 `YMAX = 235` 平顶死白。

## 5. 视频号 4K30 与 1080p 双通道交付建议 / WeChat Delivery Matrix

| 内容类型 | 推荐 Profile | 关键原因 |
| --- | --- | --- |
| 16:9 建筑/风光/高奢微距精片 | `pub_profile_18`（4K30 SDR） | 触发视频号高清档码率池，暗部过渡明显优于 1080p 二压 |
| 9:16 日更短剧/竖屏口播 | `pub_profile_03`（1080p30） | 导出快、6:7 信息流封面安全区对齐更稳 |
| 16:9 深度科普中视频 | `pub_profile_04`（1080p30 高码） | 12 Mbps 上限兼顾文字锐利度与上传速度 |

## 6. 验收清单 / Pre-Upload Checklist

- [ ] `ffprobe` 确认 `pix_fmt=yuv420p`、`color_range=tv`，且 `primaries/trc/space` 三项全为 `bt709`
- [ ] 无 `side_data_list` 残留旧 Dolby Vision RPU 或 Mastering Display HDR 元数据（转码重编已自动剥离）
- [ ] 在微信「文件传输助手」或 devgate 手机端实机播放，确认亮暗对比与本地预览一致
- [ ] 封面 JPG 同样导出自已 Tone-Map 后的 SDR 帧并嵌入 sRGB ICC，避免封面与正片首帧色差跳变

## 7. 常见坑 / Pitfalls

1. **只打 `-color_trc bt709` 标签不做色调映射**：这是把 HLG 数据强行当 BT.709 解释，画面会瞬间发灰发绿——必须走 `zscale` + `tonemap` 真正转换像素值。
2. **保留原片 HDR 封面截图**：正片转了 SDR，但封面直接用 macOS 截的 HDR 屏，导致微信信息流点开视频第一帧亮度猛跳。
3. **macOS QuickTime 与浏览器 Gamma 差异**：QuickTime 对 `1-1-1`（BT.709）有 1.96 vs 2.2 Gamma 补偿习惯，一律以手机微信实机观感与波形示波器为准，不要为了迁就 QuickTime 盲目拉暗画面。
