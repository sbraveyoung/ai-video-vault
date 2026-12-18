# 《深夜霓虹·算力暗流》（Midnight Neon: Compute Undercurrent）

> **Rehearsal Package**: `examples/showcase_rehearsal_v1/` · **Format**: 12s Dual-Master (`9:16` Vertical + `16:9` Widescreen)
> **Compliance**: 100% Zero-Human (`contains_people=false`) · 100% Zero-Vocal (`contains_vocals=false`) · 100% Offline Local Assets · Zero Generative API Calls

---

## 1. 创意定位 / Creative Brief

- **中文片名**：深夜霓虹·算力暗流
- **English Title**: Midnight Neon: Compute Undercurrent
- **题材定位**：科技黑帮悬疑 × 数据科普混剪（Tech-Noir Urban Suspense & Explainer Hybrid）
- **实测目标**：验证 `26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/ai_director_autopilot.py` 在零外部生成模型、零人工干预条件下的全本地端到端出片能力（智能选片 → 安全区字幕 → LUT/转场/分轨混音 → 双遍 EBU R128 母带 → 3×3 视觉防遮挡质检 → 剪映/FCPXML/OTIO 工程移交 → 高点击率封面生成）。
- **双母带交付矩阵**：
  - **Flagship 1 (`douyin_9x16`)**：抖音 / 视频号 9:16 竖屏母带（`1080×1920 @ 30fps`），调用 `--room-pack room_01` 摩天顶层总裁办公室 A1→A4 同场景四机位连贯叙事 + `suspense` 悬疑声画配方。
  - **Flagship 2 (`wechat_16x9`)**：微信视频号 / B站 16:9 横屏母带（`1920×1080 @ 30fps`），通过混合语义检索 `--prompt "深夜霓虹都市数据中心算力暗流悬疑科技"` 自动匹配动态空镜与 `tech_explainer` 科技科普包装配方。

---

## 2. 四幕分镜与安全区字幕台词 / 4-Beat Storyboard & Safe-Zone Captions

> 下表中的 `[VO_SLOT]` 标记遵循本库 `43_` 标准分镜脚本契约，可直接作为 `--script` 参数喂给 `ai_director_autopilot.py` 自动切分安全区字幕轨（本演练为纯环境音/配乐/拟音无声优母带，不叠加人声轨）。

| 镜号 | 时间码 | 9:16 机位规划 (`room_01`) | 16:9 画面意图 (Semantic Retrieval) | 叙事功能 | 屏幕安全区字幕台词 (Caption Slot) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S01 | `00:00.0 – 00:03.0` | `A1` 全景定场（缓慢推镜 `zoom_in`） | 深夜霓虹都市 / 数据架构建立镜头 | 黄金三秒悬念定场 | [VO_SLOT] 凌晨两点，算力警报悄然拉响 |
| S02 | `00:03.0 – 00:06.0` | `A2` 过肩主焦（右移横摇 `pan_right`） | 科技建筑与城市光影推进 | 空间压迫与暗流铺垫 | [VO_SLOT] 摩天落地窗外，霓虹暗流涌动 |
| S03 | `00:06.0 – 00:09.0` | `A3` 反打门廊（缓慢拉镜 `zoom_out`） | 多维数据动效与冷调机房氛围 | 机位切换与线索聚焦 | [VO_SLOT] 四机位无缝切换，锁定核心异常 |
| S04 | `00:09.0 – 00:12.0` | `A4` 局部特写（左移横摇 `pan_left`） | 深夜都市高能收束与留白 | 高能定格与主题点题 | [VO_SLOT] 深夜霓虹·算力暗流，真相浮现 |

---

## 3. 声画与质检红线 / Technical & QC Guardrails

- **视觉编码**：H.264 High Profile · `yuv420p` · `BT.709` TV Range · `+faststart`（严禁 `yuvj420p`）。
- **广播级响度**：48 kHz Stereo AAC · 双遍 EBU R128 母带处理（目标 `-14.0 LUFS`，真峰值 `≤ -1.5 dBTP`）。
- **防遮挡质检**：字幕与信息图层严格避让抖音 9:16 / 微信视频号 16:9 平台 UI 危险区，并经 `50_/ai_prepublish_qc_gate.py --deep --visual-inspect` 验证 `fail == 0`。
- **人物与人声红线**：全链路所有检索资产强制 `contains_people=false` 且 `contains_vocals=false`，零代码绘制人物或卡通角色。
