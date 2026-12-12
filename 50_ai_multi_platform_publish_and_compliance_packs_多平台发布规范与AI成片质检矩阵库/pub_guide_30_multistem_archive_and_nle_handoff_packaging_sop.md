# Pub Guide 30 — 多分轨母带归档与跨 NLE 工程移交打包 SOP
## Multi-Stem Archive & Cross-NLE Handoff Packaging SOP

> 对应机读档：`pub_profile_16_archive_prores_hq_master.json` / `pub_profile_23_bilibili_4k30_hevc_10bit_archive_master.json`。
> 配套工具：`16_.../tools/auto_jianying_draft_builder.py` · `50_/ai_chapter_metadata_packager.py` · `50_/ai_prepublish_qc_gate.py`。
> 核心目标：当项目需要**二次出海多语种配音、换平台重切画幅、客户复购修改字幕或移交剪映/Premiere/DaVinci/FCPX 人工精修**时，避免因为只存了硬烧字幕的 8-bit 成片而被迫全片重做。

---

## 1. 标准移交归档包目录规范 / Canonical Handoff Bundle Tree

每一部正式交付或结项的成片/剧集，必须按以下不可变目录树打包（命名全 ASCII 小写+下划线，零空格防跨系统乱码）：

```text
{project_slug}_{ep_id}_handoff_v{NN}/
├── 01_masters_texted/                  # 含字幕最终交付母版（ProRes 422 HQ 或 10-bit HEVC）
│   └── {slug}_{ep}_texted_16x9_prores422hq.mov
├── 02_masters_textless/                # 无字洁净母带（零字幕、零角标、零片尾二维码，出海/二改生命线！）
│   └── {slug}_{ep}_textless_16x9_prores422hq.mov
├── 03_audio_stems_48k24b/              # 同起点（00:00:00:00 零帧对齐）48kHz 24-bit Stereo WAV 分轨
│   ├── {slug}_{ep}_fullmix_48k24b.wav  # 完整混音（与母带音轨一致）
│   ├── {slug}_{ep}_me_mix_48k24b.wav   # M&E（音乐 + 音效 + 底噪，零对白，海外配音必备）
│   ├── {slug}_{ep}_dx_vo_48k24b.wav    # 纯外部对白/配音干声（如有）
│   ├── {slug}_{ep}_mx_score_48k24b.wav # 纯配乐轨（来自 28_/40_）
│   └── {slug}_{ep}_sfx_amb_48k24b.wav  # 纯音效与空间环境底噪（来自 02_/36_/45_）
├── 04_subtitles_and_scripts/           # 多语种软字幕与口播节奏源稿
│   ├── {slug}_{ep}_zh.srt / .ass
│   ├── {slug}_{ep}_en.srt
│   └── {slug}_{ep}_vo_prosody.json
├── 05_nle_projects_and_recipes/        # 跨软件可编辑工程与 AI 配方源
│   ├── {slug}_{ep}.edit.json           # 26_ 声明式渲染源配方
│   ├── jianying_draft/                 # 剪映草稿目录（由 auto_jianying_draft_builder.py 生成）
│   ├── {slug}_{ep}_fcpxml.fcpxml       # FCPX / DaVinci 通用交换 XML
│   └── {slug}_{ep}_premiere.xml        # Premiere Pro XML
├── 06_platform_deliverables/           # 已通过 QC 闸门的多平台成品与封面 A/B 包
├── 07_qc_and_compliance/               # QC JSON、素材溯源表、AI 披露声明与 SHA-256 校验
│   ├── qc_summary.json
│   ├── asset_provenance_manifest.json
│   └── SHA256SUMS.txt
└── README_HANDOFF.md                   # 一页纸移交说明（帧率、色域、字体、响度基准）
```

## 2. 分轨音频零帧对齐与相位和校验 / Stem Null-Test & Sync Verification

交出去的分轨最怕“导进剪辑软件后少 3 帧对不上”或“漏掉一个转场音效”。移交前必须跑通 **分轨反相求和验证（Stem Sum Null Check）**：
- `dx_vo + mx_score + sfx_amb` 同起点叠加后的响度与时长，应与 `fullmix` 完全一致（采样帧长差 = 0 帧，积分响度差 ≤ 0.2 LU）。
- **强制规范**：所有 WAV 分轨必须**从 `00:00:00.000` 完整对齐至成片总时长末帧**（哪怕某条音轨前 10 秒是静音也必须补足前导静音），严禁交出“零散剪碎的音效切片”让下游团队猜时间码！
- 统一采用 **48 kHz / 24-bit Signed PCM (`pcm_s24le`) / Stereo**，禁止在归档分轨中使用 MP3 或 AAC 有损压缩。

## 3. 无字母带（Textless Master）与色域保护 / Textless Master Rules

| 项目 | 强制要求 | 原因 |
| --- | --- | --- |
| 编码格式 | ProRes 422 HQ (`yuv422p10le`, `pub_profile_16`) 或 10-bit HEVC (`pub_profile_23`) | 承受后续 2–3 次二次调色与裁切不出现色带 |
| 画面纯净度 | 零硬烧字幕、零频道 Logo、零“点赞关注”贴片 | 供出海翻译、品牌换标与多年后重剪复用 |
| 色彩标签 | 完整 `BT.709 / TV Range`（四项标签齐全） | 防止 DaVinci / Premiere / FCPX 导入时自动套错 Rec.601 或 Full Range |
| 声画基准 | 内嵌 `fullmix` 48 kHz 24-bit PCM，−23.0 LUFS（广电归档基准） | 跨平台转码器再按需拉至 −14 / −16 LUFS |

## 4. 一键打包、分轨校验与 SHA-256 封箱脚本 / Packaging & Checksum Script

```bash
BUNDLE="./handoff_urbsus01_E01_v01"
mkdir -p "$BUNDLE"/{01_masters_texted,02_masters_textless,03_audio_stems_48k24b,04_subtitles_and_scripts,05_nle_projects_and_recipes,06_platform_deliverables,07_qc_and_compliance}

# ① 校验所有 WAV 分轨采样率=48000、位深=s24、时长一致（误差 <= 20ms）
/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python -B - <<'EOF'
import glob, json, subprocess
durs = {}
for w in sorted(glob.glob("./handoff_urbsus01_E01_v01/03_audio_stems_48k24b/*.wav")):
    cp = subprocess.run(["/opt/homebrew/bin/ffprobe","-v","error","-show_streams","-of","json",w],
                        capture_output=True, text=True, check=True)
    s = json.loads(cp.stdout)["streams"][0]
    assert int(s["sample_rate"]) == 48000, f"bad sr: {w}"
    assert s["codec_name"] == "pcm_s24le", f"bad codec: {w}"
    durs[w.split("/")[-1]] = round(float(s["duration"]), 3)
print("Stems verified:", durs)
if durs:
    spread = max(durs.values()) - min(durs.values())
    assert spread <= 0.02, f"Stem duration drift {spread}s > 0.02s!"
EOF

# ② 生成整包不可变 SHA-256 校验清单（供网盘/硬盘移交复核）
(cd "$BUNDLE" && find . -type f ! -name "SHA256SUMS.txt" | sort | xargs shasum -a 256 > 07_qc_and_compliance/SHA256SUMS.txt)
```

## 5. 跨 NLE 软件工程移交注意事项 / Cross-NLE Compatibility Notes

1. **剪映（CapCut）**：使用 `16_.../tools/auto_jianying_draft_builder.py` 生成草稿后，务必打包其引用的全部本地媒体或将路径改写为相对路径，并注明所需字体包。
2. **Premiere Pro / DaVinci Resolve / FCPX**：交换 XML/FCPXML 时，**所有复杂合成特效（如 `04_` Screen 叠层、VP9 Alpha WebM、第三方着色器）须预先烘焙为带 Alpha 的 ProRes 4444 中间件**（见 `pub_guide_12`），切忌指望不同 NLE 无损识别混合模式与插件参数。
3. **素材溯源单**：在 `07_qc_and_compliance/asset_provenance_manifest.json` 列出本集引用的全部本库相对路径（`01_`–`50_`）与 `contains_people: false` 核验结果，交接方无需逐个翻查版权。

## 6. 移交前验收清单 / Handoff Sign-Off Checklist

- [ ] 同时交付 Texted（有字）与 Textless（无字）两版 10-bit 洁净母带
- [ ] 5 条 48 kHz 24-bit WAV 分轨（Full / M&E / DX / MX / SFX）时长误差 ≤ 20 ms
- [ ] `05_nle_projects_and_recipes` 内包含原始 `.edit.json` 与对应 NLE 交换工程
- [ ] `SHA256SUMS.txt` 已生成，且在目标存储介质上执行 `shasum -a 256 -c` 100% `OK`
- [ ] `README_HANDOFF.md` 已写清帧率、色彩空间、字体名称、响度标准与联系人

## 7. 常见坑 / Pitfalls

1. **只归档 8-bit 抖音压制成品**：三个月后客户想加英文字幕重发 YouTube，硬烧中文字幕抠不掉只能全片重剪。
2. **M&E 轨里漏留了人声混响尾音**：混音时如果把人声发送到了和音乐共用的主混响总线，静音干声后 M&E 轨里仍能听见幽灵人声回声——**人声 IR 卷积混响必须走独立子总线**！
3. **归档目录使用中文加空格与特殊符号**：跨 macOS / Windows / NAS 同步或跑 CLI 批处理时极易断链，归档根目录一律 ASCII 下划线规范。
