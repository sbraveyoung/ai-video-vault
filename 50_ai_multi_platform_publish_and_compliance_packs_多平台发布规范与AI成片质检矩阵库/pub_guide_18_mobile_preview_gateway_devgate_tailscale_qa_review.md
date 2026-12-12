# Pub Guide 18 — 手机预览网关（devgate / Tailscale）质检评审工作流
## Mobile Preview Gateway (devgate / Tailscale) QA Review Workflow

> 本机常驻：`~/.local/bin/devgate`（Tailscale Serve + 本地 Caddy `127.0.0.1:18080` + Herdr 资产总控台 `127.0.0.1:18081`），由 macOS LaunchAgent 守护。
> 本库预览服务：`preview_hub/server.py`（`127.0.0.1:18920`，支持 HTTP 206 Range 与 `.glb`）。
> **安全红线**：仅 Tailnet 内网访问；严禁 `tailscale funnel`；严禁把任何服务改为监听 `0.0.0.0`。

---

## 1. 为什么必须手机实机评审 / Why Real-Device Review

桌面播放器上“完美”的成片，在手机信息流中常见四类问题，只有实机才能发现：

| 问题 | 桌面难以发现的原因 |
| --- | --- |
| 字幕被底部文案/右侧按钮遮挡 | 桌面无平台 UI 覆盖层 |
| 文字太小 | 桌面 27 英寸显示 vs 手机 6 英寸 |
| 暗部死黑/色带 | 手机 OLED 黑位与亮度自动调节 |
| 响度忽大忽小 | 手机外放频响与音量曲线 |

## 2. 产物投递 / Delivering Artifacts to the Phone

### 方式 A：构建产物目录（推荐，零端口）

```bash
mkdir -p ~/.local-preview/builds/cat50_qa/urbsus01_E01
cp ./publish_out/*.mp4 ./covers/*.jpg ./covers/*grid.png \
  ~/.local-preview/builds/cat50_qa/urbsus01_E01/
```

手机打开构建产物目录（链接见文末），进入 `cat50_qa/urbsus01_E01/` 直接播放或查看封面。

### 方式 B：本库预览服务（多文件浏览、Range 拖动）

```bash
lsof -nP -iTCP:18920 -sTCP:LISTEN || \
  /Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B \
  preview_hub/server.py &
~/.local/bin/devgate reg video-library-preview 18920
```

`devgate reg` 把服务登记到 `/_panel` 项目总控台，**不打断**手机当前正在看的根路径页面；需要直接占用根路径 `/` 时用 `devgate use 18920 video-library-preview`。

### 方式 C：Herdr 会话产物

Herdr Space/Session 中生成的视频、图片、文档会被后台守护自动聚合到总控台；新产物生成后执行 `~/.local/bin/devgate sync-herdr` 立即刷新。

## 3. 评审流程 / Review Procedure

```
转码 + QC PASS ──► 封面 A/B + 网格 ──► 投递 _builds ──► 手机评审 ──► 记录结论
                                                          │
                                         发现问题 ◄────────┘ 回到制作
```

每个平台版在手机上按下表逐项检查（建议同时打开对应平台 App 截一张信息流截图做参照）：

| # | 检查项 | 方法 | 通过标准 |
| --- | --- | --- | --- |
| 1 | 首帧 | 打开即暂停 | 非黑场、主体清晰 |
| 2 | 字幕位置 | 播放到字幕密集段 | 字幕全部高于底部 UI 区，不与右侧按钮重叠 |
| 3 | 字号 | 手臂伸直距离观看 | 无需眯眼即可读 |
| 4 | 暗部 | 最暗镜头、亮度 50% | 有层次，无明显色带 |
| 5 | 外放响度 | 音量 50%，与平台其他视频对比 | 不明显偏小/偏大，高潮不破音 |
| 6 | 封面网格 | 打开 `*__safezone_grid.png` | 青色文字框全部在绿框内 |
| 7 | 封面缩略 | 把封面缩到信息流卡片大小 | 标题可读 |
| 8 | 拖动 | 拖动进度条 3 次 | 1 秒内恢复播放（GOP 2 s + faststart） |

## 4. 安全区叠层预览 / Safe-Zone Overlay Preview

需要在手机上直接看“成片 + 平台 UI 遮罩”的效果时，生成一段叠加 `21_` 安全区参考图的**仅供评审**预览（绝不发布）：

```bash
/opt/homebrew/bin/ffmpeg -i pub_douyin_01.mp4 \
  -i "21_cover_and_thumbnail_templates_高点击率封面模板与安全区/safe_01_抖音9比16全屏UI安全区遮罩_Douyin_9x16.png" \
  -filter_complex "[0:v][1:v]overlay=0:0,format=yuv420p" \
  -c:v libx264 -crf 23 -preset veryfast -c:a copy -movflags +faststart \
  ~/.local-preview/builds/cat50_qa/urbsus01_E01/REVIEW_ONLY_safezone_overlay.mp4
```

文件名以 `REVIEW_ONLY_` 开头，归档脚本会排除此前缀，防止误传。

## 5. 评审记录 / Review Log

```json
{
  "episode": "urbsus01_E01",
  "profile": "pub_profile_01_douyin_9x16_1080p30",
  "device": "iPhone, brightness 50%, volume 50%",
  "checks": {"first_frame": "ok", "subtitle_position": "ok", "font_size": "ok",
             "shadows": "minor banding @00:31", "loudness": "ok",
             "cover_grid": "ok", "cover_thumb": "ok", "scrub": "ok"},
  "decision": "approve_with_note",
  "followup": "00:31 雨夜镜头叠 10_ 颗粒底纹 0.25 消除色带"
}
```

## 6. 多会话协作 / Multi-Session Etiquette

- 多个 Agent 并行时，一律用 `devgate reg <name> <port>` 登记，不抢占根路径 `/`；
- 端口冲突时顺延到下一个空闲端口再登记（启动前 `lsof -nP -iTCP:<port> -sTCP:LISTEN` 检查）；
- 辅助 API 服务用 `devgate add <service-name> <port>` 挂到 `/svc/<service-name>/`，用完 `devgate rm <service-name>`；
- 评审结束后清理 `~/.local-preview/builds/cat50_qa/` 下的 `REVIEW_ONLY_*` 文件。

## 7. 隐私与安全 / Privacy & Security

1. 网关只在 Tailnet 内可达，手机需登录同一 Tailscale 账号；
2. 未发布成片属于保密内容，**禁止**使用 `tailscale funnel` 或任何公网隧道分享给外部；
3. 服务只监听 `127.0.0.1`，由 Caddy 反代；不要为了“方便”改成 `0.0.0.0`；
4. `devgate` 与其 LaunchAgent 常驻运行，无特殊情况不要关闭或卸载。

## 8. 故障排查 / Troubleshooting

| 现象 | 处理 |
| --- | --- |
| 手机打不开链接 | 确认手机 Tailscale 已连接；`tailscale status` 查看设备在线 |
| 视频不能拖动 | 确认服务支持 Range（`preview_hub/server.py` 支持 206）；文件需 `+faststart` |
| Vite 项目被 Host 校验拦截 | 启动时加 `__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS=.ts.net` |
| 总控台没出现新产物 | 执行 `~/.local/bin/devgate sync-herdr` |

## 9. 手机直达入口 / Mobile Entry Points

- 项目与 Herdr 产物总控台：https://macbook-pro.tail8fc667.ts.net/_panel
- 主预览：https://macbook-pro.tail8fc667.ts.net/
- 构建产物目录：https://macbook-pro.tail8fc667.ts.net/_builds/
