# Pub Guide 32 — 上传前自动化 CI 回归测试与异常回滚运维手册
## Automated Pre-Upload CI Regression & Rollback Runbook

> 配套工具：`ai_prepublish_qc_gate.py` · `ai_multiplatform_transcoder.py` · `16_.../tools/ai_meta_validator.py` · `26_.../ai_timeline_renderer.py`。
> 核心目标：当自动化剪辑管线升级了 FFmpeg 版本、调整了 `.edit.json` 配方、更换了 LUT/转场素材或修改了 `pub_profile_*.json` 参数时，在**批量发布到多平台之前**自动拦截画质跌落、响度回归与元数据损坏，并确保任一环节异常可在 60 秒内安全回滚至上一个已验证版本（Last Known Good, LKG）。

---

## 1. 四道自动化发布前 CI 闸门 / Four-Stage Pre-Upload CI Gate

每次批量构建或流水线变更必须按顺序通过以下四道机器闸门，任一环节 `FAIL` 立刻熔断，**禁止继续向发布队列推进**：

| 阶段 Stage | 执行命令 / 工具 | 核心拦截项 | 失败处理动作 |
| --- | --- | :--- | :--- |
| **Gate 1：配方与侧车静态校验** | `ai_meta_validator.py --strict` + `ai_timeline_renderer.py --dry-run` | 缺漏资产路径、损坏 JSON/SSML、误标 `contains_people: true`、尺寸不匹配 | 立即阻断渲染，无需浪费算力 |
| **Gate 2：单集/全批技术合规闸门** | `ai_prepublish_qc_gate.py --profile <P> --deep` | 分辨率/CFR/BT.709 TV/yuvj 污染、faststart、码率越限、LUFS/dBTP 超标、片头黑屏静音 | 标记失败集，阻断整批进入上传目录 |
| **Gate 3：Golden Baseline 回归比对** | FFmpeg `ssim` / `psnr` + `ebur128` 差值回归 | 相比上次基线（Golden Master）出现 SSIM 骤降 > 0.02、响度漂移 > 0.5 LU 或时长偏离 > 0.1s | 触发告警，暂停自动发布转人工抽审 |
| **Gate 4：不可变发布目录原子切换** | 写入 `release_v{N}` → 全绿后原子更新 `current` 软链 | 防止半写入残片、跨版本混杂文件被上传脚本误抓 | 失败时保持 `current` 指向 `release_v{N-1}` |

## 2. 不可变版本目录与原子回滚架构 / Immutable Release & Atomic Rollback

绝对禁止把新渲染的成片直接覆盖写进 `./publish_ready/`！始终采用**不可变版本号目录 + 原子符号链接（Atomic Symlink Swap）**：

```text
./releases/
├── release_20261211_v01/        # 上一已验证稳定版（LKG）
│   ├── deliverables/            # 各平台成片
│   ├── qc_reports/              # 100% PASS 的 .qc.json
│   ├── release_manifest.json    # Git commit / FFmpeg 版本 / Profile SHA-256
│   └── SHA256SUMS.txt
├── release_20261211_v02/        # 本次候选构建（未过 Gate 1–3 前绝不切换指针）
└── current -> release_20261211_v01
```

**为什么有效？** 一旦 `v02` 在任意平台抽检发现色偏、字幕偏移或二压异常，**不需要重新渲染**，只需 1 秒把 `current` 指回 `release_20261211_v01` 即可全量止血！

## 3. 一键 CI 回归校验与原子切换脚本 / Pre-Upload CI Gate Script

```bash
#!/usr/bin/env bash
set -euo pipefail
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
CANDIDATE="./releases/release_v02"
GOLDEN="./releases/current"
PROFILE="$CAT/pub_profile_01_douyin_9x16_1080p30.json"

# Gate 1 & 2: 逐片严格质检，任一 FAIL 则非零退出中止流水线
mkdir -p "$CANDIDATE/qc_reports"
for f in "$CANDIDATE"/deliverables/*.mp4; do
  b=$(basename "$f" .mp4)
  $PY -B "$CAT/ai_prepublish_qc_gate.py" "$f" \
    --profile "$PROFILE" --deep --out "$CANDIDATE/qc_reports/${b}.qc.json"
done

# Gate 3: 与 Golden Baseline 做响度 & 时长回归断言（存在基线时）
if [ -d "$GOLDEN/qc_reports" ]; then
  $PY -B - "$GOLDEN/qc_reports" "$CANDIDATE/qc_reports" <<'EOF'
import glob, json, sys
from pathlib import Path
gdir, cdir = Path(sys.argv[1]), Path(sys.argv[2])
for cf in sorted(cdir.glob("*.qc.json")):
    gf = gdir / cf.name
    if not gf.exists(): continue
    g, c = json.loads(gf.read_text()), json.loads(cf.read_text())
    dl = abs(c["loudness"]["integrated_lufs"] - g["loudness"]["integrated_lufs"])
    dd = abs(c["probe"]["duration_sec"] - g["probe"]["duration_sec"])
    if dl > 0.5 or dd > 0.1:
        raise SystemExit(f"REGRESSION in {cf.name}: dLUFS={dl:.2f}, dDur={dd:.3f}s")
print("[CI PASS] Zero loudness/duration regression vs Golden Baseline.")
EOF
fi

# Gate 4: 校验和封存 + 原子切换 current 软链
(cd "$CANDIDATE" && find deliverables -type f | sort | xargs shasum -a 256 > SHA256SUMS.txt)
ln -sfn "$(basename "$CANDIDATE")" ./releases/current
echo "[PROMOTED] current -> $(readlink ./releases/current)"
```

## 4. 异常分级与回滚操作手册 / Incident Severity & Rollback Runbook

| 异常级别 | 典型触发场景 | 止血与回滚动作（RTO） |
| --- | --- | :--- |
| **P0 阻断级（未上传）** | Gate 2 返回 `FAIL`（如 True Peak > −1.5 dBTP、BT.709 丢失、存在 `yuvj420p`） | 自动终止流水线，保留 `current` 指向 LKG，修复配置后重开新版本号 `v03` |
| **P1 已入草稿箱/待定时发布** | 真机 devgate 抽检发现某条硬烧字幕越界、封面裁切偏位或音画错拍 | 立即撤回定时排期，执行 `ln -sfn release_v01 ./releases/current` 退回稳定版，切勿在原目录就地热补 |
| **P2 已公开发布且出现硬伤** | 已上线平台发现严重错字、黑屏片段或音量异常（发布后 1 小时内） | 记录问题时间戳与日志 → 隐藏/设私密旧稿 → 按 `v03` 重走 Gate 1–4 并经真机复核后再重发（避免反复删重发超 2 次触发限流） |

### 60 秒紧急回滚命令 / 60-Second Rollback Command

```bash
# 1. 立刻切回上一已验证稳定版本（LKG）
ln -sfn release_20261211_v01 ./releases/current
# 2. 验证回滚版本校验和完整无篡改
(cd ./releases/current && shasum -a 256 -c SHA256SUMS.txt)
# 3. 隔离故障版本供事后复盘（禁止直接 rm -rf 销毁现场日志）
mv ./releases/release_20261211_v02 ./releases/_quarantine_v02_$(date +%H%M%S)
```

## 5. 发布环境指纹锁定 / Reproducible Build Fingerprint

每次运行将以下 4 项写入 `release_manifest.json`，便于事后秒级定位“昨天还好好的今天怎么变灰了”：
1. `ffmpeg -version | head -n 1` 与 `libx264` / `libx265` 编译版本；
2. 仓库 `git rev-parse HEAD` 与所用 `pub_profile_*.json` 的 SHA-256；
3. `ai_prepublish_qc_gate.py` 与 `ai_timeline_renderer.py` 的脚本哈希；
4. 触发构建的 `.edit.json` 配方快照与渲染时间戳。

## 6. 运维验收清单 / CI & Rollback Checklist

- [ ] 每次渲染均输出至独立不可变目录 `release_v{N}`，零就地覆盖
- [ ] Gate 1（`ai_meta_validator --strict` + `--dry-run`）与 Gate 2（`ai_prepublish_qc_gate --deep`）全量零失败
- [ ] Golden Master 回归比对未出现响度跳变（> 0.5 LU）或时长异常（> 0.1 s）
- [ ] 已演练过至少一次 `current` 软链回滚与 `shasum -a 256 -c` 完整性校验
- [ ] 失败构建已移入 `_quarantine_*` 保留完整日志与 QC 报告供根因复盘

## 7. 常见坑 / Pitfalls

1. **在脚本中忽略 `ai_prepublish_qc_gate.py` 的返回码 `2`**：QC 闸门明确以退出码 `2` 表示 `FAIL`、`1` 表示工具错误、`0` 表示 `PASS`；CI 脚本必须开启 `set -euo pipefail`，绝不加 `|| true` 掩盖失败继续上传！
2. **Homebrew 自动升级了 FFmpeg 却没跑回归测试**：FFmpeg 大版本更新有时会改变滤镜默认 `color_range` 或 `loudnorm` 行为；升级后必须先拿 Golden Master 跑通 Gate 3 再恢复批产。
3. **只回滚视频文件却忘了回滚对应的封面与元数据 JSON**：所有产物必须以整个 `release_v{N}` 目录为原子单元整体切换与回滚。
