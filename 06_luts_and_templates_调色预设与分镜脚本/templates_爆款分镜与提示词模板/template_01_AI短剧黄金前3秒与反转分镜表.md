# AI短剧黄金前 3 秒与反转分镜表（实战模板）

本模板可直接配合本素材包内的 **图片、音效、转场、动画特效、3D 道具与调色 LUT** 使用，适配 Seedance 2.0 / MiniMax H3 / Wan 2.5 / ComfyUI 图生视频（I2V / Ref2V）及剪映（CapCut）后期合成。

---

## 模板一：都市逆袭霸总短剧（9:16 竖屏 · 单集 30 秒高能开场）

| 镜号 | 时长 | 景别与运镜 | 绑定本包参考底图 | AI 图生视频（I2V）提示词模板 | 配音 / 字幕与情绪 | 叠加特效 / 转场 / 音效 |
|---|---|---|---|---|---|---|
| Shot 1 | 0–3.5s | 中近景缓慢推镜（Dolly In） | `scene_01_霸总顶层落地窗夜景_9x16.png` | `Slow cinematic dolly-in through luxury penthouse office at night, warm desk lamp flickering subtly, city lights sparkling outside tall glass window, shallow depth of field, 24fps ARRI Alexa` | 钩子台词（可直用 `vo_01_短剧开场黄金3秒钩子_男低音.mp3`） | 开场卡点 `sfx_01_重低音卡点冲击` + `anim_02_流光金色粒子`（滤色）+ `ui_05_短剧角标` |
| Shot 2 | 3.5–7.5s | 半身定妆特写微推（Rim Light） | `char_01_都市冷峻男主定妆半身_9x16.png` | `East Asian male lead in dark tailored suit slowly turning head toward camera with composed sharp eyes, subtle coat movement, cinematic rim lighting, night bokeh background, photorealistic` | 字幕条底板：`ui_04_科技感霓虹字幕底板` | 接缝叠 `trans_01_胶片漏光烧灼闪白`（滤色）+ `sfx_08_相机快门闪光` |
| Shot 3 | 7.5–12s | 压迫感低机位仰拍 | `scene_04_悬疑审讯室冷调聚光_9x16.png` | `Overhead cold spotlight swaying slightly above dark metal table, floating dust particles illuminated in sharp volumetric beam, suspenseful thriller atmosphere, slow camera orbit` | 反转铺垫：“可他们不知道，那份股权协议早就签了我的名字。” | 铺底 `bgm_01_短剧悬疑反转心跳` + `sfx_03_悬疑情绪拉升_3s` |
| Shot 4 | 12–16s | 俯拍微距特写 | `prop_01_古风传世玉佩微距道具_1x1.png` | `Macro slow push-in on translucent celadon jade dragon pendant resting on dark silk, subtle mysterious cyan inner light pulsing across carved reliefs, cinematic luxury lighting` | 关键信物曝光特写 | `sfx_04_反转震惊重音_DramaHit` + `ui_08_高能预警红黄警示边框` |
| Shot 5 | 16–22s | 赛博/雨夜快切蒙太奇 | `scene_03_赛博霓虹雨夜暗巷_9x16.png` | `Raindrops splashing in neon-lit puddles, cyan and magenta reflections rippling, camera gliding fast down wet dark alley, dramatic thriller montage` | 节奏提速、情绪拉满 | `trans_02_赛博故障RGB撕裂`（滤色）+ `sfx_07_数字故障电流` |
| Shot 6 | 22–26s | 定格黑场悬念尾帧 | 任意高潮定格帧 + 暗场 | `Sudden freeze frame with subtle camera shake, dramatic shadow vignette closing in` | 结尾钩子 + 引导点击下集 | 叠 `ui_06_短剧悬念印章_未完待续` + `sfx_01_重低音卡点冲击` + `vo_04_短视频结尾互动引导` |

- **推荐统一调色 LUT**：全片调整层加载 `lut_01_都市短剧青橙电影感_TealAndOrange.cube`（强度 60%–75%）；回忆/审讯段切换 `lut_03_悬疑冷调高反差_ThrillerColdNoir.cube`。

---

## 模板二：古风仙侠逆天改命短剧（9:16 竖屏 · 意境开场）

1. **空镜定调（0–4s）**：底图 `scene_02_古风仙侠竹林庭院月夜_9x16.png` + `lut_02_古风仙侠温润胶片` + `anim_02_流光金色粒子`（滤色，不透明度 70%）+ `bgm_03_抖音国风电音卡点`。
2. **水墨转场切法宝（4–8s）**：用 `trans_03_水墨晕染扩散遮罩_InkSpread_LumaMatte` 切入 `prop_01_古风传世玉佩微距道具` 或 `model_02_古风仙侠灵石法宝水晶.glb`（在 Blender/剪映 3D 旋转展示）。
3. **悬念拉升（8–12s）**：叠 `vo_02_悬疑短剧旁白引子_女声.mp3` + `sfx_10_心跳加速悬念_4s.wav` + 末尾 `ui_06_短剧悬念印章_未完待续.png`。
