# Pub Guide 17 — 批量剧集命名、元数据与归档约定
## Batch Episode Series Naming, Metadata & Archival Convention

> 目的：让 AI 剪辑 Agent 与人类协作者在任何时候都能**仅凭文件名**判断：哪部剧、第几集、哪个平台、哪个交付档、哪个版本、是否已过质检。

---

## 1. 标识符体系 / Identifiers

| 标识 | 格式 | 示例 | 说明 |
| --- | --- | --- | --- |
| `series_id` | 小写字母 6 位 + 2 位季号 | `urbsus01` | 都市悬疑第 1 季 |
| `episode` | `E` + 2 位 | `E03` | 超过 99 集用 3 位 |
| `platform` | 小写平台键 | `douyin` | 与 `pub_profile_*.json` 的 `platform` 字段一致 |
| `profile` | 2 位档案号 | `01` | `pub_profile_01_*` |
| `version` | `v` + 2 位 | `v02` | 内容改动 +1；纯转码不改版本 |
| `lang` | BCP-47 | `zh-Hans` / `en` | 字幕语言 |

## 2. 文件命名 / File Naming

```
{series_id}_{episode}_{stage}_{version}[_{platform}_{profile}][_{lang}].{ext}
```

| 阶段 stage | 示例 | 说明 |
| --- | --- | --- |
| `edit` | `urbsus01_E03_edit_v02.edit.json` | 时间线配方（`26_` schema） |
| `master` | `urbsus01_E03_master_v02.mov` | ProRes HQ 母版，−23 LUFS，无字 |
| `pub` | `urbsus01_E03_pub_v02_douyin_01.mp4` | 平台交付版 |
| `pub`+lang | `urbsus01_E03_pub_v02_tiktok_11_en.mp4` | 多语种字幕版 |
| `qc` | `urbsus01_E03_pub_v02_douyin_01.qc.json` | 闸门报告，与成片同名 |
| `cover` | `urbsus01_E03_cover_v02_douyin_01_A.jpg` | A/B 封面 |
| `meta` | `urbsus01_E03_meta_v02.publish_metadata.md` | 标题/描述/章节 |
| `audit` | `urbsus01_E03_audit_v02.json` | 三零审计记录（`pub_guide_16`） |

**禁止**：空格、全角符号、`final`/`最终版`/`真的最终版` 这类无信息后缀；中文剧名放进元数据，不放进文件名（跨平台文件系统与命令行更稳）。

## 3. 目录结构 / Directory Layout

```
deliveries/
└── urbsus01/                      # series
    ├── series_manifest.json       # 剧集级元数据
    ├── E01/
    │   ├── edit/    urbsus01_E01_edit_v01.edit.json
    │   ├── master/  urbsus01_E01_master_v01.mov
    │   ├── pub/     urbsus01_E01_pub_v01_douyin_01.mp4 (+ .qc.json)
    │   ├── covers/  urbsus01_E01_cover_v01_douyin_01_{A..D}.jpg + grid + manifest
    │   ├── meta/    chapters_*.txt / publish_metadata.md / tech_manifest.json
    │   └── audit/   urbsus01_E01_audit_v01.json
    └── E02/ ...
```

交付目录放在库外（`/tmp/` 仅限临时实验，或用户指定交付目录）；本库 `01_`–`50_` 编号目录**只读**，普通剪辑不写入。

## 4. 剧集级元数据 / Series Manifest

```json
{
  "series_id": "urbsus01",
  "title_zh": "未开启的病房铁柜",
  "title_en": "The Unopened Hospital Locker",
  "genre": "modern_urban_suspense",
  "source_script_pack": "43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_pack_01_urban_suspense.json",
  "episode_count": 4,
  "target_profiles": ["pub_profile_01", "pub_profile_03", "pub_profile_12"],
  "cover_template": "21_cover_and_thumbnail_templates_高点击率封面模板与安全区/cover_28_短剧高能爆款鎏金双层角标框_ShortDramaGold_9x16.png",
  "contains_people": false,
  "ai_generated": true,
  "episodes": [
    {"episode": "E01", "version": "v01", "duration_sec": 54.0,
     "qc": {"douyin_01": "PASS", "wechat_03": "PASS"},
     "published": {"douyin": "2026-12-12T20:00:00+08:00"}}
  ]
}
```

## 5. 平台标题模板 / Platform Title Templates

| 平台 | 模板 | 长度 |
| --- | --- | --- |
| 抖音/快手 | `{剧名} 第{N}集｜{钩子}` | 建议 ≤ 22 字 |
| 视频号 | `{剧名}·第{N}集 {钩子}` | ≤ 30 字 |
| 小红书 | `{钩子}｜{剧名}EP{N}` | ≤ 20 字（硬上限） |
| B 站 | `【AI短剧】{剧名} 第{N}集：{钩子}` | ≤ 80 字 |
| YouTube | `{Title EN} — Ep.{N}: {Hook EN} | AI Short Drama` | ≤ 100 字符 |

`ai_chapter_metadata_packager.py` 按各档 `title_spec` 自动截断并生成中英标题表；集数与钩子由剧本包 `title_zh/logline_zh` 填充。

## 6. 版本规则 / Versioning Rules

1. **内容改动**（换镜头、改字幕文本、改配乐）→ `version + 1`，母版重渲，全部平台版重出。
2. **纯技术修复**（响度、色彩标记、faststart）→ 版本不变，覆盖平台版并**保留旧 QC 报告**为 `*.qc.prev.json`。
3. 已发布版本**不覆盖**：平台上线的文件哈希写入 `series_manifest.json`，事后可追溯。

```bash
shasum -a 256 urbsus01_E01_pub_v01_douyin_01.mp4
```

## 7. 归档策略 / Archival Policy

| 层级 | 内容 | 保留 |
| --- | --- | --- |
| 热 | 平台版 MP4 + QC + 封面 + 元数据 | 发布后 90 天 |
| 温 | 母版 ProRes HQ（`pub_profile_16`）+ edit.json + 字幕侧车 | 长期 |
| 冷 | 中间渲染、试编切片、候选帧 | 发布后 7 天删除 |

配方 `edit.json` + 本库素材路径即可完整重建成片，因此**edit.json 是最重要的归档物**，体积小、必须长期保留。

## 8. 批处理示例 / Batch Example

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
S=urbsus01; V=v01
for E in E01 E02 E03 E04; do
  D=deliveries/$S/$E
  $PY -B $CAT/ai_multiplatform_transcoder.py "$D/master/${S}_${E}_master_${V}.mov" \
    --profile 01,03,12 --qc --out-dir "$D/pub"
done
```

转码器输出名为 `{master_stem}__{profile_short}.mp4`，可再用一行 `mv` 规范为本约定格式。

## 9. 验收清单 / Acceptance

- [ ] 所有文件名可被正则 `^[a-z]{6}\d{2}_E\d{2,3}_[a-z]+_v\d{2}` 匹配。
- [ ] 每个 `pub` 文件旁都有同名 `.qc.json` 且 `verdict = PASS`。
- [ ] `series_manifest.json` 记录已发布文件哈希。
- [ ] 母版与 edit.json 已进入温存储。
