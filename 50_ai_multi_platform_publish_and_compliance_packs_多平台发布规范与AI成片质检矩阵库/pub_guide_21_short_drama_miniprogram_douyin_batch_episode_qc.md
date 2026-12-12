# Pub Guide 21 — 短剧小程序与抖音多集批量质检及连续性规范
## Short-Drama Mini-Program & Douyin Multi-Episode Batch QC & Continuity SOP

> 对应机读档：`pub_profile_01_douyin_9x16_1080p30.json` / `pub_profile_19_douyin_9x16_1080p60_high_motion_sport_fx.json`。
> 配套工具：`ai_prepublish_qc_gate.py` · `ai_multiplatform_transcoder.py` · `ai_chapter_metadata_packager.py`。
> 适用范围：30–100 集竖屏短剧（抖音星图/小程序/快应用连播）整季交付前的自动化批检、跨集一致性校准与首帧秒播优化。

---

## 1. 为什么单集 PASS 不等于整季可上线 / Why Per-Episode PASS Is Not Enough

短剧小程序与抖音合集的核心体验是**“无缝连播”**——观众从第 1 集滑到第 15 集，任何单集的音量跳变、色温漂移、字幕基线上下跳动或首帧黑场卡顿，都会直接打断付费转化与追更留存。整季批检必须在单集 `ai_prepublish_qc_gate.py` 通过的基础上，再叠一层**跨集回归矩阵（Cross-Episode Continuity Gate）**。

## 2. 整季跨集一致性红线 / Season-Wide Continuity Thresholds

| 检查维度 Dimension | 单集要求 Per-Episode | 整季跨集离散上限 Season Variance | 违例后果 |
| --- | --- | --- | --- |
| 积分响度 Integrated Loudness | −14.0 ± 1.0 LUFS | 任意相邻两集差值 ≤ 0.6 LU | 滑集瞬间刺耳或音量骤降 |
| 真峰值 True Peak | ≤ −1.5 dBTP | 整季零集超 −1.3 dBTP | 手机外放破音、小程序限幅压扁 |
| 色彩空间与范围 | BT.709 TV (`yuv420p`) | 100% 一致，零 `yuvj420p` 混入 | 连播切集时画面突然发灰或死黑 |
| 帧率与 GOP | 30 CFR，GOP = 60 帧（2s 闭合） | 严禁 24/25/30/VFR 混编 | 小程序分段缓冲音画漂移 |
| 片尾悬念钩子时长 | 末 1.5–3.0 s 悬念定格 + 刺音 | 全季统一片尾留白 ≤ 0.4 s | 连播切集拖沓，流失付费点 |
| 首帧起播时间（moov 前置） | `moov` < `mdat`，首 0.5s 无黑场 | 100% 首帧即画面（0 帧黑屏） | 弱网首帧白屏/黑屏跳出 |
| 单集体积上限（小程序分包） | 60s 成片 55–85 MB（CRF 18） | ≤ 100 MB/集（极速起播线） | 小程序 CDN 预加载超时 |
| 字幕基线坐标 `y` | 1180 px ± 0 px（1080×1920） | 全季漂移 ≤ 4 px | 连播时眼睛频繁上下重定位 |

## 3. 小程序 vs 抖音端差异参数对照 / Mini-Program vs Douyin Spec Delta

| 项目 Item | 抖音主站合集（Profile 01） | 微信/抖音短剧小程序分发 |
| --- | --- | --- |
| 推荐码率 | 目标 8 Mbps / 封顶 12 Mbps | 目标 5.5–6.5 Mbps / 封顶 9 Mbps（省 CDN 流量且秒播） |
| 关键帧间隔 GOP | 2.0 s（`-g 60`） | 1.0–2.0 s（`-g 30` 或 `60`，首帧 I 帧 ≤ 120 KB） |
| 底部 UI 避让 | `y <= 1500`（文案+音乐条） | `y <= 1440`（小程序选集悬浮条+解锁付费按钮更高） |
| 右侧互动避让 | `x <= 900` | `x <= 880`（收藏/选集图标列更宽） |
| 片头片尾时长 | 禁长片头，前 3 秒直接进戏 | 同样 0 秒进戏，第 1–10 集免费钩子禁放黑屏演职表 |
| 文件命名规范 | `{series}_E{001..100}_dy_1080p30.mp4` | `{series}_E{001..100}_mp_1080p30.mp4` + SHA-256 清单 |

> **关键落地提示**：若同一母版同时供抖音主站与小程序，**字幕基线统一锁定在 `y = 1160 px`、安全框收紧至 `[60, 260, 820, 1180]`**，可一套硬烧字幕通吃两端，避免双份渲染成本。

## 4. 整季自动化批检脚本 / Automated Season Batch-QC Pipeline

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
PROF=$CAT/pub_profile_01_douyin_9x16_1080p30.json
mkdir -p ./qc_season_reports

# ① 逐集运行严格深检（含前 3 秒黑场/静音探测 + EBU R128 + faststart）
for ep in ./season_masters/*_E*.mp4; do
  base=$(basename "$ep" .mp4)
  $PY -B "$CAT/ai_prepublish_qc_gate.py" "$ep" \
    --profile "$PROF" --deep --out "./qc_season_reports/${base}.qc.json" || true
done

# ② 跨集一致性汇总审计（相邻响度跳变、时长异常、未通过集清单）
$PY -B - <<'EOF'
import glob, json
reports = [json.load(open(p)) for p in sorted(glob.glob("./qc_season_reports/*.qc.json"))]
fails, jumps = [], []
prev_lufs, prev_name = None, None
for r in reports:
    name = r["input"].split("/")[-1]
    lufs = (r.get("loudness") or {}).get("integrated_lufs")
    if r["verdict"] != "PASS":
        fails.append((name, r["failed_checks"]))
    if prev_lufs is not None and lufs is not None and abs(lufs - prev_lufs) > 0.6:
        jumps.append((prev_name, name, round(lufs - prev_lufs, 2)))
    prev_lufs, prev_name = lufs, name
print(f"Total={len(reports)} FAIL={len(fails)} LoudnessJumps(>0.6LU)={len(jumps)}")
for x in fails: print("  FAIL:", x)
for j in jumps: print("  JUMP:", j)
EOF
```

## 5. 小程序专属极速起播优化 / Mini-Program Fast-Start Tuning

小程序端用户点击卡片后若超过 1.2 秒未出首帧，放弃率会飙升。交付前需核查：
1. **moov 原子前置**：`-movflags +faststart` 且关闭无用时间码轨道（`-dn -map_metadata -1` 仅留必要合规声明），缩小头部索引体积。
2. **首帧高清晰度保护**：禁止在第 0 帧使用极高熵粒子爆炸或全屏噪点，避免首 I 帧膨胀到 400 KB 以上拖慢弱网首包下载。
3. **付费卡点集（如 E10 / E15）专项抽检**：逐帧检查最后 2 秒的悬念定格、字幕完整性与音频防爆音，确保解锁弹窗弹出瞬间画面干净无半句吞字。

## 6. 多集零真人与零版权合规抽审 / Batch Compliance Audit

- 每集配套 `<episode>.mp4.meta.json`，确保 `contains_people: false` 与 `contains_vocals: false`（外部合法配音须独立保留授权台账）。
- 整季音乐仅调用本库 `02_` / `28_` / `40_` / `45_` 资产，且每集在 `ai_chapter_metadata_packager.py` 导出清单中记录所用音频相对路径，便于小程序审核一键出具素材溯源表。
- 严禁在片尾出现外站导流二维码、微信号或第三方水印角标。

## 7. 整季上线前验收清单 / Season Pre-Launch Checklist

- [ ] 全季 100% 剧集 `ai_prepublish_qc_gate.py --deep` 报告 `verdict = PASS`
- [ ] 相邻剧集响度差值全部 ≤ 0.6 LU，整季均值稳定在 −14.0 ± 0.4 LUFS
- [ ] 字幕基线、字号、字体在全季抽检帧（E01 / E10 / E30 / 末集）对齐偏差 ≤ 4 px
- [ ] 付费卡点前 3 集在真机（通过 `pub_guide_18` devgate 预览）完成连播顺滑度验收
- [ ] 整季 SHA-256 校验文件与分集 QC 报告已按 `pub_guide_17` 规范归档

## 8. 常见批产坑 / Batch Pitfalls

1. **混入不同天渲染的 LUT 版本**：第 1–20 集用了旧 LUT 强度 `0.8`，第 21 集改了 `0.6`，连播立刻穿帮——整季必须锁定同一份 `.edit.json` 调色预设与版本号。
2. **漏关 AAC 尾音静音填充**：部分剪辑器导出单集末尾多出 0.8 秒黑屏静音，连播时出现明显顿挫；批量用 `ffprobe` 校验末尾 0.5 秒亮度与 RMS。
3. **仅按单集体积压缩而忽略 CRF 下限**：小程序若强行用低 CBR 压到 2 Mbps，暗夜雨景会糊成马赛克；宁可用 CRF 19 + `maxrate 9000k` 并减少无意义颗粒噪点。
