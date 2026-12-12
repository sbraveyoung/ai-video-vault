# Pub Guide 20 — 发布后数据分析与 AI 剪辑 Agent 迭代反馈闭环
## Post-Publish Analytics & Iteration Feedback Loop for AI Editing Agents

> 目标：把平台后台的真实数据**结构化回写**到本库可被 Agent 读取的格式，让下一批自动剪辑在选素材、定节奏、选封面时有据可依。
> 本手册不预设任何“爆款公式”：所有结论都必须来自本账号自己的数据。

---

## 1. 闭环结构 / Loop Structure

```
 发布 ──► 采集指标（D+1 / D+3 / D+7） ──► 归一化到 analytics_record.json
   ▲                                              │
   │                                              ▼
 下一批配方 ◄── 生成调整建议 ◄── 按“可控变量”分组对比
```

**可控变量**指 Agent 在制作中实际可以改变的东西：钩子类型、首个镜头素材类目、剪辑节奏（平均镜头时长）、配乐套件、封面版式、标题结构、时长、发布时段。不可控变量（平台算法调整、热点事件）只做标注，不做归因。

## 2. 指标字典 / Metrics Dictionary

| 指标 | 含义 | 主要回答的问题 |
| --- | --- | --- |
| 曝光 Impressions | 进入信息流/推荐的次数 | 平台是否愿意推 |
| 点击率 CTR | 点击/曝光（封面类平台：小红书、B 站、YouTube 长视频） | 封面+标题是否有效 |
| 3 秒留存 | 看过 3 秒的比例 | 钩子是否有效 |
| 平均观看时长 / 完播率 | 平均播放秒数 / 看完比例 | 节奏与内容是否撑住 |
| 留存曲线断崖点 | 观看人数骤降的时间点 | 哪个镜头/段落劝退 |
| 复看率 | 重复播放比例（Shorts 等） | 循环结尾是否成功 |
| 互动率 | (点赞+评论+分享+收藏)/播放 | 情绪与价值共鸣 |
| 涨粉/追更 | 关注、合集订阅 | 系列化是否成立 |

不同平台后台口径不同，**同一指标只在同一平台内横向比较**，不要跨平台直接比数值。

## 3. 数据记录格式 / Analytics Record

```json
{
  "schema_version": "1.0",
  "episode": "urbsus01_E01",
  "platform": "douyin",
  "profile": "pub_profile_01_douyin_9x16_1080p30",
  "published_at": "2026-12-12T20:00:00+08:00",
  "snapshot": "D+3",
  "metrics": {"impressions": 18234, "views": 12010, "retention_3s": 0.71,
              "avg_watch_sec": 31.2, "completion_rate": 0.38,
              "dropoff_points_sec": [4.5, 26.0], "engagement_rate": 0.064},
  "controllables": {
    "hook_type": "question_voiceover",
    "first_shot_category": "08_broll",
    "avg_shot_sec": 5.4,
    "sound_kit": "28_/kit_01_都市悬疑成套配乐包_UrbanSuspenseKit.json",
    "cover_layout": "template_frame_top",
    "cover_template": "21_/cover_28_短剧高能爆款鎏金双层角标框_ShortDramaGold_9x16.png",
    "title_pattern": "{剧名} 第{N}集｜{钩子}",
    "duration_sec": 54.0
  },
  "context_flags": ["holiday_eve"],
  "source_artifacts": {"qc": "urbsus01_E01_pub_v01_douyin_01.qc.json",
                       "cover_manifest": "urbsus01_E01_cover_v01_douyin_01__cover_ab_manifest.json",
                       "edit": "urbsus01_E01_edit_v01.edit.json"}
}
```

`controllables` 中的大部分字段可以从已有产物自动填充：`cover_layout/cover_template` 来自封面清单，`avg_shot_sec` 由 `ai_chapter_metadata_packager.py` 的 `tech_manifest.json`（`shots` 起止时间）计算，`sound_kit` 来自 edit.json 或剧本包。

## 4. 断崖点 → 镜头定位 / Drop-off to Shot Mapping

留存曲线的断崖时间点，用技术清单直接映射到镜头：

```bash
python3 - <<'EOF'
import json
m = json.load(open("meta/script_01__tech_manifest.json"))
for t in [4.5, 26.0]:
    s = next(x for x in m["shots"] if x["start"] <= t < x["end"])
    print(t, s["id"], s["label_zh"], s["start"], s["end"])
EOF
```

再结合配方查看该镜头的素材、转场与配乐状态（`stem_state_timeline`），形成可执行的改进项，例如“S06 的 6 秒静态特写过长，下一集同位置缩短到 3.5 秒并加 `32_` 慢推运镜”。

## 5. 对比方法 / Comparison Method

1. **最小样本**：每个可控变量的每个取值至少 5 条内容后再比较，否则视为噪声。
2. **控制时长**：完播率天然受时长影响，比较时按时长分桶（< 30 s / 30–60 s / 60–180 s / > 180 s）。
3. **中位数优先**：单条爆款会拉高均值，用中位数比较组间差异。
4. **一次只调一个变量**：与封面 A/B 相同（`pub_guide_14`），连续两批不同时改钩子类型和配乐套件。
5. **记录负结果**：无显著差异也写入结论，避免反复测试同一假设。

## 6. 回写给 Agent / Feeding Back to Agents

结论汇总为 `editorial_learnings.json`，供下一次检索与配方生成读取：

```json
{
  "account": "ai_drama_lab",
  "platform": "douyin",
  "updated_at": "2026-12-20",
  "learnings": [
    {"variable": "hook_type", "winner": "question_voiceover",
     "vs": "silent_visual", "metric": "retention_3s", "delta_median": 0.06,
     "n": [7, 6], "confidence": "medium", "action": "default hook for urban suspense"},
    {"variable": "cover_layout", "winner": null, "metric": "ctr",
     "note": "no significant difference across A/B/C (n=5 each)", "action": "keep A for series consistency"}
  ]
}
```

Agent 使用规则：

- `confidence: high` → 直接作为默认参数；
- `medium` → 作为默认，但保留 20% 内容测试替代方案；
- `low` / `null` → 不改变默认，继续收集。

## 7. 隐私与合规 / Privacy & Compliance

- 只记录聚合指标，不导出、不存储评论者或观众的个人信息；
- 不通过刷量、互刷、诱导互动影响数据；
- 平台后台数据导出遵守各平台服务条款；
- 分析结论不得转化为违反 `pub_guide_16` 红线的策略（例如“含真人画面点击更高”不构成使用真人的理由）。

## 8. 节奏与责任 / Cadence & Ownership

| 时间点 | 动作 | 责任 |
| --- | --- | --- |
| D+1 | 采集首日快照，检查是否有异常（限流、审核） | 发布 Agent |
| D+3 | 主快照，写入 `analytics_record.json` | 发布 Agent |
| D+7 | 长尾快照，更新记录 | 发布 Agent |
| 每 10 条内容 | 汇总对比，更新 `editorial_learnings.json` | 分析 Agent + 用户确认 |
| 每季 | 复盘默认参数，淘汰过时结论 | 用户 |

**用户确认是必须环节**：学习结论改变默认制作参数前，需要用户认可，避免 Agent 基于小样本自我强化。

## 9. 验收清单 / Acceptance

- [ ] 每条已发布内容至少有 D+3 记录，`controllables` 字段完整。
- [ ] 断崖点已映射到具体镜头并给出改进项。
- [ ] `editorial_learnings.json` 每条结论注明样本量与置信度。
- [ ] 无个人数据留存；无刷量行为。
