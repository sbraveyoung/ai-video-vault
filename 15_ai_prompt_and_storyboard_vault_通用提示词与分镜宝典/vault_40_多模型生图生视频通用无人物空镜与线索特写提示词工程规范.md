# Vault 40 — 多模型生图生视频（Nano Banana Pro / MiniMax H3 / Veo / LTX）通用无人物空镜与线索特写提示词工程规范
# Multi-Model Empty-Set & Clue-Insert Prompt Engineering Standard (Nano Banana Pro / MiniMax H3 / Veo / Seedance / LTX)

> **最高合规红线（Zero-Exception Policy）**：本库全部通用空镜与线索特写生产提示词严格遵守 **`contains_people: false` 与 `contains_vocals: false`**。严禁出现真人、人脸、手部、剪影、人群、卡通角色、萌宠动物、现实名人姓名、受版权保护角色、现实商业品牌商标/Logo 及可辨识文字水印；亦严禁任何使用代码绘制人物或卡通角色的指令。配套 160 条可直接调用的结构化提示词库位于同目录 `vault_json_09_160_multimodal_shot_and_negative_prompts.json`。

---

## 一、五大主流视觉/视频生成模型提示词架构对照表

| 目标模型 | 最佳职责定位 | 核心提示词语法结构 | 必带技术约束 |
|---|---|---|---|
| **Nano Banana Pro** | 高精度实景定妆空镜（`01_/set_*`）与微距道具首帧（`27_/insert_*`） | 场景建筑尺度 + 材质表面肌理 + 镜头焦段（24/50/100mm macro）+ 色温与光比（如 3200K 6:1）+ 显式“strictly empty non-human scene, zero text, zero brand logo” | 严格禁止在画面内渲染字幕、UI框或字母；优先 1K/2K 洁净输出再入 I2V |
| **MiniMax H3** | T2VA / I2VA / FL2VA 声画一体本土化短剧空镜（含本机 ComfyUI MPS 工作流） | 必须拆分为三段结构化字段：`integrated_multimodal_description`（画面+运镜+光影）、`overall_soundscape`（物理环境与器物声场，严格无声人声）、`non_diegetic_music`（纯器乐情绪铺底） | 帧数落在 `17k+5`（如 `73/90/107` 帧），宽高为 `32` 的倍数；严禁台词/哼唱 |
| **Veo 3.1** | 物理真实感极强的自然气象延时、液体/烟雾微距与复杂光影折射 | 电影摄影机运动动词前置 + 真实光学镜头属性（anamorphic/spherical, shutter clarity）+ 物理动力学细节（水波、蒸汽、雨滴、光斑）+ 纯环境音效描述 | 避免抽像修饰词堆砌，用可观测的物理变化驱动时间演化 |
| **Seedance 2.0** | 强叙事连续性的多镜切换与首尾帧平稳过渡空镜 | 支持单镜连续推拉或 `Shot 1 -> HARD CUT / MATCH CUT -> Shot 2` 多镜语法；明确标注锚点物体的材质与位置一致性 | 跨镜头必须锁定统一色温与主光方向，防止跳转出戏 |
| **LTX-2.5** | 开源本地/批量可复现的电影级单镜与多镜剧本式空镜 | 严格采用**英文现在时（Present Tense）**，覆盖六大要素：镜头类型与景别、主体与建筑环境、具体动作与物理演变、镜头运动轨迹、布光与色调氛围、纯环境听觉锚点 | 严禁未来时或抽象比喻；禁用任何对话引号以保持零人声纯空镜 |

---

## 二、通用八段式无人物空镜与微距线索正向提示词模板

```text
[1. 景别与光学焦段] Extreme macro 100mm prime lens / 24mm symmetrical wide architectural shot,
[2. 核心无人物主体与材质] open antique brass pocket watch with exposed stationary golden gears resting on deep obsidian velvet,
[3. 空间环境与背景层次] dark walnut desk surface fading softly into out-of-focus candlelit library shelving,
[4. 镜头物理运动轨迹] ultra-slow 2cm linear dolly push-in maintaining razor-thin focal plane,
[5. 色温与光比设计] 2900K dramatic side spotlight creating 8:1 high-contrast shadow roll-off and crisp specular rim highlights,
[6. 动态物理微细节] fine dust motes drifting lazily across the warm light cone,
[7. 胶片质感与色彩科学] subtle 35mm film grain texture, clean Rec.709 cinematic color depth,
[8. 合规洁净宣言] strictly empty non-human scene, unmarked blank dial, zero people, zero text, zero brand logos, zero watermark.
```

---

## 三、强拦截通用负面提示词（Universal Hardened Negative Prompt）

所有模型（凡支持 `negative_prompt` 或反向约束段落）必须强制注入以下拦截串，杜绝脏图与版权翻车：

```text
human, person, man, woman, child, face, eye, hand, finger, silhouette, shadow of person, crowd,
cartoon, anime character, mascot, animal, bird, cat, dog, insect, celebrity, copyrighted character,
brand logo, trademark, company name, readable text, letters, numbers, Chinese characters, English words,
subtitle burned in, timestamp, watermark, frame border, letterbox bars baked in, plastic CGI sheen,
oversaturated neon clipping, flickering artifacts, warped architecture, extra limbs
```

---

## 四、MiniMax H3 声画一体三字段 JSON 实战规范（摘自 `vault_json_09`）

在调用本地 ComfyUI MiniMax H3 节点或 `h3-prompt-writing` 管线时，直接从 `vault_json_09_160_multimodal_shot_and_negative_prompts.json` 抽取 `domain == "minimax_h3_multimodal_av_prompts"` 记录中的 `h3_structured_prompt` 对象：

```json
{
  "integrated_multimodal_description": "Empty rain-soaked ancient courtyard framed by vermilion lacquered pillars and glowing oiled-paper lanterns swaying gently beneath curved grey tile eaves as silver rain cascades into a carved stone water basin. Camera: Slow symmetrical dolly push across wet stone tiles. Lighting: 2600K warm lantern glow against 6400K deep rain twilight. Strictly empty environment with zero people, zero animals, zero text, and zero logos.",
  "overall_soundscape": "Rhythmic rain hitting ceramic roof tiles, splashing water basin, solitary faint bronze wind chime. Strictly non-vocal spatial acoustics.",
  "non_diegetic_music": "Delicate lonely guqin harmonic overtones with subtle wooden resonance, strictly instrumental."
}
```

---

## 五、新生成素材入库四步标准化验收流程（Ingestion & QA Gate）

每次通过 Nano Banana Pro / Veo / MiniMax H3 / Seedance / LTX 产出新空镜或线索特写后，按以下四步完成标准化入库：

1. **视觉与合规人工/自动初筛**：确认零人物/零手/零文字/零Logo/零黑边；视频统一转码封装为 **H.264 High `yuv420p` BT.709 TV Range `+faststart`**，音频 `48 kHz Stereo`。
2. **调色与声学配对**：参照 `vault_json_08_32set_audiovisual_continuity_matrix.json` 为新素材匹配 `06_` LUT、`32_` 运镜曲线、`34_` 颗粒与 `36_` 底噪。
3. **补齐 1:1 `.meta.json` 侧车**：精确回填 `file_size_bytes`、实测 `ffprobe` 参数、`compositing.mode`、`contains_people: false`、`contains_vocals: false` 及双语 `semantic` 语义标签。
4. **全库自动化验收入库**：
```bash
export ROOT=/Users/sbraveyoung/Downloads/AI/video
export PY=/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python
$PY -B "$ROOT/16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/tools/ai_meta_validator.py" --category 15 --strict
$PY -B "$ROOT/scripts/build_ai_catalog_index.py"
$PY -B "$ROOT/scripts/verify_assets.py"
```
