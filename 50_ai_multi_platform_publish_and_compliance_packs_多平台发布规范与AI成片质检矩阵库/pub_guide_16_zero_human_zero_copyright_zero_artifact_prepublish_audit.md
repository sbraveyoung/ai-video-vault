# Pub Guide 16 — 零真人 / 零版权风险 / 零生成瑕疵 发布前审计清单
## Zero-Human / Zero-Copyright / Zero-Artifact Pre-Publish Audit Checklist

> 依据：根目录 `AGENTS.md` §6 硬性红线（`video-character-guard`）、全库侧车 `contains_people` / `contains_vocals` 标记。
> 自动化部分：`ai_prepublish_qc_gate.py`（侧车标记检查、黑场/静音头部扫描）、`16_/tools/ai_meta_validator.py`。

---

## 1. 三个“零”的定义 / The Three Zeros

| 维度 | 定义 | 为什么 |
| --- | --- | --- |
| **零真人 Zero-Human** | 成片不出现任何可识别真人的面孔、身体、声音；不出现代码绘制的人物/卡通/动物角色 | 肖像权、深度合成监管、平台合成内容规则、本库红线 |
| **零版权风险 Zero-Copyright** | 所有画面、音乐、音效、字体均有明确的本地来源或授权 | Content ID 认领、下架、收益转移、侵权诉讼 |
| **零生成瑕疵 Zero-Artifact** | 无 AI 生成典型缺陷：文字乱码、结构扭曲、闪烁、时序跳变、编码损伤 | 观感、平台低质判定、品牌信任 |

## 2. A 段：零真人审计 / Zero-Human Audit

### A1 自动检查

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
# 成片侧车标记（若存在 <video>.meta.json）
$PY -B $CAT/ai_prepublish_qc_gate.py final.mp4 \
  --profile $CAT/pub_profile_01_douyin_9x16_1080p30.json --deep
# 素材清单中所有引用路径的侧车标记
$PY -B $CAT/ai_chapter_metadata_packager.py recipe.edit.json --dry-run
```

闸门 `sidecar_zero_people` 为 **FAIL 级**：侧车 `contains_people` 不为 `false` 即阻断发布；无侧车时报 `sidecar_present` WARN，必须走 A2 人工审计。

**检索默认过滤**：`26_/ai_asset_retriever.py` 默认 `--no-people --no-vocals`；全库仅 2 项含人、6 项含人声，任何引用这 8 项的成片都必须人工复核授权。

### A2 人工审计（逐项打勾）

- [ ] 逐镜头检查：无人脸、人手特写、人体剪影可被识别为特定个人。
- [ ] 反光面（车窗、玻璃幕墙、水面）中无人影倒映。
- [ ] 无代码绘制（PIL/SVG/Canvas/Three.js/Manim/Remotion）的人物、五官、火柴人、卡通/拟人动物。
- [ ] 若使用了模型生成的角色：已完成**三模态方案审批 + 定妆照确认闸门**（见用户全局规则），并留存审批记录。
- [ ] 旁白若为 AI TTS：不模仿任何真实人物的音色；描述区已声明“AI 合成语音”。
- [ ] 标题/描述不出现真实公众人物姓名作为噱头。

## 3. B 段：零版权审计 / Zero-Copyright Audit

| 资产类型 | 合规来源 | 禁止 |
| --- | --- | --- |
| 配乐 | `02_`、`28_`、`40_`、`45_` 本地生成 | 平台外热门歌曲、影视原声、未授权翻唱 |
| 音效 | `02_/sfx`、`33_`、`36_`、`41_` | 游戏/影视音效扒取 |
| 画面 | `01_`、`08_`、`09_`、`18_`、`19_`、`38_` 等本地生成；外部生图/生视频模型产出（遵守模型条款） | 影视截图、新闻影像、他人作品二创未授权 |
| 字体 | 系统字体（黑体/冬青黑体/宋体）或已授权商用字体 | 未授权商用字体（部分“免费下载”字体不含商用授权） |
| 品牌元素 | 无品牌通用道具 | 真实品牌 Logo、商标、包装（除非有授权） |
| 3D 模型 | `05_`、`13_` 本地资产 | 网络下载未注明许可的模型 |

**检查方法**：

```bash
# 列出成片配方引用的全部素材及存在性
$PY -B $CAT/ai_chapter_metadata_packager.py recipe.edit.json --out-dir /tmp/audit
python3 -c "import json;m=json.load(open('/tmp/audit/<id>__tech_manifest.json'));\
print(m['asset_audit'])"
```

`asset_audit.missing` 必须为空，且所有路径前缀都应位于本库编号目录内；出现库外路径即需补充授权证明。审计完成后删除 `/tmp/audit`。

## 4. C 段：零生成瑕疵 / Zero-Artifact Audit

### C1 自动可测

| 瑕疵 | 检测 | 门槛 |
| --- | --- | --- |
| 开头黑场 | 闸门 `--deep` `head_not_black` | 前 3 s 无 ≥ 0.5 s 黑场 |
| 开头静音 | `head_not_silent` | 前 3 s 无 ≥ 1 s 静音 |
| 冻帧 | `ffmpeg -vf freezedetect=n=0.003:d=1.5` | 无意外冻帧 |
| 破音 | `true_peak` | ≤ 档案上限 |
| 码率饥饿/块效应 | `video_bitrate_floor` WARN | ≥ 目标 25% |
| 色彩范围错误 | `color_range`、`no_full_range_yuvj` | TV、非 yuvj |

```bash
/opt/homebrew/bin/ffmpeg -i final.mp4 -vf freezedetect=n=0.003:d=1.5 \
  -map 0:v -f null - 2>&1 | grep -E "freeze_(start|duration)"
```

### C2 人工逐帧抽检（AI 生成特有）

- [ ] **文字乱码**：生图/生视频中的招牌、书页、屏幕文字是否为伪文字——有则遮挡、虚化或替换为 `46_` 信息框。
- [ ] **结构扭曲**：建筑透视、栏杆、窗格、车辆轮子在运动中是否融化/变形。
- [ ] **时序闪烁**：纹理在帧间“沸腾”（boiling），尤其是树叶、水面、远景建筑。
- [ ] **物理违和**：雨滴方向、烟雾运动、倒影与实体不一致。
- [ ] **接缝**：首尾帧插值（FL2V）过渡处有无鬼影叠化。
- [ ] **水印残留**：生成模型或素材平台水印。
- [ ] **编码损伤**：暗部色带、运动块效应（以 100% 放大检查最暗与最快的镜头）。

## 5. D 段：信息合规 / Claims & Disclosure

- [ ] 无虚假品牌/功效宣称：不出现“临床证明”“销量第一”“央视推荐”等无法证实的表述。
- [ ] AI 生成标识已在平台开启；描述区附声明（`ai_chapter_metadata_packager.py` 自动生成中英双语声明）。
- [ ] 财经/医疗/法律内容附免责声明，不构成专业建议。
- [ ] 悬疑/犯罪题材不还原真实案件细节、不出现真实受害者信息。

## 6. 审计记录模板 / Audit Record

```json
{
  "episode": "urbsus01_E01",
  "auditor": "agent:platform-publish-packs",
  "qc_report": "urbsus01_E01_douyin_01.qc.json",
  "zero_human": {"auto": "PASS", "manual": "PASS", "notes": ""},
  "zero_copyright": {"asset_audit_missing": 0, "external_assets": []},
  "zero_artifact": {"freeze": 0, "garbled_text_shots": [], "fixed": true},
  "disclosure": {"platform_ai_label": true, "description_line": true},
  "verdict": "APPROVED"
}
```

与成片、QC 报告一并归档（命名规范见 `pub_guide_17`）。

## 7. 一票否决项 / Hard Stops

出现以下任一情况，**禁止发布**，回到制作环节：

1. 任何真人面孔或可识别真人声音（未取得书面授权）；
2. 代码绘制的人物/卡通角色；
3. 未授权的商业音乐；
4. 未审批的模型生成角色；
5. QC 闸门 `verdict = FAIL`。
