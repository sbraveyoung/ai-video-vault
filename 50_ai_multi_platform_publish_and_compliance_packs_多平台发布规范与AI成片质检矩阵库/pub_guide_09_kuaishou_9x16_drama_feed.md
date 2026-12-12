# Pub Guide 09 — 快手 9:16 短剧信息流规范
## Kuaishou 9:16 Drama Feed Spec

> 机读档：`pub_profile_12_kuaishou_9x16.json` · 安全区参考：`21_/safe_01_抖音9比16全屏UI安全区遮罩`、`21_/safe_20_竖屏三段式短剧封面黄金构图框`。
> 快手规则以快手创作者服务平台实时说明为准；本档为本库内部交付基线（2026-12 复核）。

---

## 1. 快手短剧的分发特征 / Distribution Traits

- **合集/连续剧集**为核心形态：用户追更行为强，合集页的封面一致性与集数识别直接影响追更率。
- **双列发现页 + 单列精选页并存**：封面既要在双列小卡片中可读，又要在全屏中不遮挡主体。
- **下沉市场与老铁文化**：节奏直给、冲突前置，开场 3 秒内必须出现核心矛盾。

## 2. 编码参数 / Encoding

| 项目 | 参数 |
| --- | --- |
| 分辨率 | 1080×1920，9:16 |
| 帧率 | 30 fps CFR |
| 编码 | H.264 High@4.1 · `-preset slow -crf 19` |
| 码率 | ≈ 6 Mbps · `-maxrate 10000k -bufsize 20000k` |
| GOP | 2 s 闭合 GOP（`-g 60 -keyint_min 30 -bf 2 -flags +cgop`） |
| 像素/色彩 | `yuv420p` · BT.709 · TV range |
| 音频 | AAC-LC 192 kbps · 48 kHz · Stereo |
| 响度 | −14 LUFS ±1 · TP ≤ −1.5 dBTP · LRA ≤ 11 |
| 时长基线 | 3–900 s |
| QC 码率上限 | ≤ 13 500 kbps |

## 3. 安全区 / Safe Zones（1080×1920）

| 区域 | `[x, y, w, h]` |
| --- | --- |
| 核心区 | `[60, 240, 830, 1240]` |
| 顶部栏 | `[0, 0, 1080, 210]` |
| 右侧操作列 | `[910, 760, 170, 760]` |
| 底部文案 | `[0, 1500, 1080, 420]` |
| 主页 3:4 宫格裁切 | `[0, 240, 1080, 1440]` |

## 4. 三段式短剧封面 / Triple-Band Drama Cover

参考 `21_/safe_20_竖屏三段式短剧封面黄金构图框`：

| 带 | y 区间（约） | 内容 |
| --- | --- | --- |
| 上带 | 240–700 | 剧名（统一字体、统一位置，全合集不变） |
| 中带 | 700–1250 | 悬念画面：关键道具特写（`27_` 线索插片）/ 场景空镜 |
| 下带 | 1250–1480 | 集数 + 一句钩子（“第 7 集｜钥匙不止三把”） |

规则：**剧名位置与字号全合集锁定**，只替换中带画面与下带集数，这样合集页一眼就能看出连续性。可用 `ai_cover_ab_pack_exporter.py --times` 为每集指定同类镜头的帧时间，`--title` 统一剧名、`--subtitle` 写集数钩子。

## 5. 剧集命名 / Episode Naming

| 字段 | 模板 | 示例 |
| --- | --- | --- |
| 标题 | `{剧名} 第{N}集｜{钩子}` | `未开启的病房铁柜 第1集｜407的灯没熄` |
| 文件 | `{series_id}_E{NN}_{platform}_{profile}.mp4` | `urbsus01_E01_kuaishou_12.mp4` |
| 合集名 | `{剧名}（全{M}集）` | `未开启的病房铁柜（全4集）` |

完整命名与归档约定见 `pub_guide_17`。

## 6. 节奏模板 / Pacing Template（单集 50–60 s）

| 时间 | 段落 | 工程素材 |
| --- | --- | --- |
| 0–3 s | 冲突抛出 | `35_` 钩子开场 + `33_` 爬升音效 |
| 3–20 s | 线索铺陈 | `08_`/`01_` 空镜 + `27_` 道具特写，2–4 s 一切 |
| 20–45 s | 反转升级 | `31_` 卡点网格、`03_` 转场峰值对齐 |
| 45–55 s | 悬念定格 | `02_/stingers` 集尾重击，`sync_peak_sec` 对齐 |
| 55–60 s | 下集预告 | 文字卡 + `45_` 声音标识 |

`43_/script_pack_01_urban_suspense.json` 的四集剧本即按此节奏编写（单集 50–58 s），可直接配合 `ai_chapter_metadata_packager.py` 批量导出标题与描述。

## 7. 命令 / Commands

```bash
PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
CAT=50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库
# 批量：4 集母版 → 快手档
for n in 01 02 03 04; do
  $PY -B $CAT/ai_multiplatform_transcoder.py "ep${n}_master.mp4" \
    --profile 12 --qc --out-dir ./out_ks
done
# 整个剧本包一次导出 4 集标题/描述
$PY -B $CAT/ai_chapter_metadata_packager.py \
  43_ai_short_drama_and_explainer_scripts_AI短剧与中视频标准分镜剧本库/script_pack_01_urban_suspense.json \
  --out-dir ./meta_ks
```

## 8. 合规要点 / Compliance

- 短剧备案：平台对微短剧有备案/审核要求，**商业化短剧上线前确认是否需要取得相应备案号**，以平台与主管部门最新规定为准。
- 不出现低俗、暴力血腥特写；悬疑题材用道具与光影暗示，不展示伤害过程。
- 标题不夸大（“震惊”“全网疯传”等），不冒用真实案件与真实人物。
- AI 生成内容按平台要求标识。

## 9. 验收清单 / Acceptance

- [ ] 每集 QC PASS。
- [ ] 合集封面剧名位置/字号一致，集数清晰。
- [ ] 主页 3:4 裁切预览中剧名与集数均完整。
- [ ] 标题模板统一，合集排序正确。

## 10. 批量质检汇总 / Batch QC Roll-up

整季上传前，把每集 QC 报告汇总成一张表，任何一集 FAIL 都不上架整季：

```bash
for f in ./out_ks/*.qc.json; do
  python3 -c "import json,sys;d=json.load(open(sys.argv[1]));\
print(d['verdict'],d['probe']['duration_sec'],\
d['loudness']['integrated_lufs'],d['loudness']['true_peak_dbtp'],sys.argv[1])" "$f"
done
```

| 常见 FAIL | 说明 | 处理 |
| --- | --- | --- |
| `true_peak` | 集尾重击音效峰值过高 | 重新转码（转码器自带 1 dB 余量） |
| `duration` | 单集超出 900 s 基线 | 拆集或改用长视频档 |
| `color_range` | 混入了 full range 的生视频片段 | 母版重渲或经转码器统一 |
| `sidecar_zero_people` | 成片侧车标记含人物 | 停止发布，回到定妆审批流程 |

