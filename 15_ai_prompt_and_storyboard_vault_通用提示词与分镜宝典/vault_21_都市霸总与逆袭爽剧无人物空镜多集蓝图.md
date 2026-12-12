# Vault 21 — 都市霸总与逆袭爽剧无人物空镜多集生产蓝图
# Urban CEO & Wealth Reversal Multi-Episode Empty-Set Production Blueprint (9:16)

> **适用画幅与体量**：`9:16 (1080x1920 @ 30fps/60fps)`，单集 `45–60s`，支持 10–30 集连续日更。全流程采用**“建筑权力符号 + 静物阶层反差 + 极端明暗光比 + 四轨无声人声母带”**的纯无人空镜叙事架构，零人物出镜、零版权人脸风险，直接适配本库现有空镜、转场、LUT、完整配乐与字幕样式套件。

---

## 一、五集连载视觉母题与情绪阶梯（5-Episode Arc Matrix）

| 集数定位 | 剧情情绪张力 | 核心无人物空镜意象 | 推荐 LUT（`06_luts`） | 推荐配乐（`full_tracks`） | 集尾定音（`stingers`） |
|---|---|---|---|---|---|
| **EP01 低谷蓄势** | 压抑、冷峻、暴雨孤灯 | 暗夜暴雨城市俯瞰、地下车库冷荧光、湿润霓虹街角 | `lut_03_悬疑冷调高反差_ThrillerColdNoir.cube` | `track_01_都市悬疑剧情张力_UrbanDramaTension_112bpm_56s.wav` | `sting_01_集尾悬念深渊重击_CliffhangerSubBoom_4s.wav` |
| **EP02 资本潜伏** | 精密、冷静、暗流涌动 | 摩天幕墙晚霞倒影、暗青全息雷达、深灰水泥展台 | `lut_35_高级灰黑金商务_ExecutiveGreyBlackGold.cube` | `track_33_极简商务科技发布_CorporateInnovationMinimal_118bpm_54s.wav` | `sting_21_真相浮现铜管低吼_TruthBrassSwell_4s.wav` |
| **EP03 身份曝光** | 骤然提速、金芒破暗 | 顶层总裁落地窗夜景、黑金大理石微距、奢华星芒 | `lut_11_黑金奢华商业质感_BlackGoldLuxury.cube` | `track_03_爽剧反转高燃史诗_ReversalClimaxEpic_128bpm_60s.wav` | `sting_56_逆袭爽剧霸总登场重击_CEOEntranceBoom_4s.wav` |
| **EP04 豪门清场** | 高燃爽感、阶层碾压 | 豪门水晶灯宴会金箔、黑曜石流金展台、跨海大桥车轨 | `lut_50_黑金高奢珠宝高光_LuxuryBlackGoldJewelry.cube` | `track_10_高奢时尚商业秀场_LuxuryFashionCommercial_122bpm_54s.wav` | `sting_03_爽剧高燃终结铜管_EpicBrassFinaleHit_3.5s.wav` |
| **EP05 登顶收官** | 格局打开、云端俯瞰 | 日照金山云海流光、摩天楼黄昏转雨夜延时、水晶棱镜 | `lut_79_深邃黑曜石低调高奢影调_DeepObsidianLowKey.cube` | `track_36_终局之战混合重鼓史诗_GrandFinaleHybridDrums_132bpm_60s.wav` | `sting_58_终章大结局宿命铜管_SeasonFinaleHorn_5s.wav` |

---

## 二、标准单集 60 秒 8 镜无人物剪辑蓝图（EP03 身份逆袭范本）

可直接导入 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_07_三幕式60秒竖屏短剧完整骨架_3Act60sEpisodeSkeleton.xml` 替换镜头：

| 镜号 | 时间码 | 叙事功能 | 本库直用空镜 (`08_broll_videos`) | 镜头转场 (`03_transitions`) | 音效点位 (`sfx_高频音效`) |
|---|---|---|---|---|---|
| **S01** | `00:00–00:04` | 黄金 3 秒暴雨压迫钩子 | `broll_41_暗夜暴雨城市俯瞰雨丝_9x16_6s.mp4` | `trans_52_高能分形闪电劈落闪白_LightningBoltFlash_9x16_60fps.mp4` | `sfx_01_重低音卡点冲击_CinematicBoom.wav` + `sfx_89_霹雳惊雷炸裂轰响_ThunderclapCrack.wav` |
| **S02** | `00:04–00:11` | 寒酸旧境与暗光反差 | `broll_87_悬疑雾夜暗黑地下车库_9x16_6s.mp4` | `trans_49_竖屏CRT关机水平白线闪断_CRTPowerOffSnap_9x16_60fps.mp4` | `sfx_275_车门沉闷关闭落锁_CarDoorShutLock.wav` + `sfx_276_电梯到达清脆叮响_ElevatorArrivalDing.wav` |
| **S03** | `00:11–00:19` | 资本布局与时间推移 | `broll_135_同机位延时摩天楼黄昏转赛博雨夜_9x16_6s.mp4` | `trans_06_百叶窗律动切片遮罩_VenetianSlatsMatte_1080p60.mp4` | `sfx_260_机械键盘急促连打_MechKeyboardBurst.wav` + `sfx_267_一叠文件拍落桌面_DocumentFolderSlap.wav` |
| **S04** | `00:19–00:27` | 权力契约静物微距 | `broll_151_竖屏黑曜石奢华镜面展台流金扫光_9x16_6s.mp4` | `trans_90_奢华黑金菱形光门转场_BlackGoldDiamondGate_9x16_60fps.mp4` | `sfx_265_文件厚重盖章顿响_RubberStampThud.wav` + `sfx_295_保险箱密码盘旋转_SafeDialSpinClick.wav` |
| **S05** | `00:27–00:35` | 反转前 3 秒静默拉升 | `broll_39_摩天幕墙晚霞光晕倒影_9x16_6s.mp4` | `trans_43_极速径向甩镜旋转模糊_WhipZoomRadial_9x16_60fps.mp4` | `sfx_113_两段式悬疑情绪拉升_MultiStageRiser_3s.wav` + `sfx_116_反向低音吸气冲击_ReverseBassSuck.wav` |
| **S06** | `00:35–00:44` | 身份揭晓黑金高光爆发 | `broll_85_摩天顶层总裁落地窗夜景_9x16_6s.mp4` | `trans_45_竖屏鎏金粒子星尘横扫_GoldDustSweep_9x16_60fps.mp4` | `sfx_192_史诗铜管低频震颤冲击_EpicSubBraam.wav` + `sfx_256_水晶红酒杯清脆碰杯_WineglassCheersClink.wav` |
| **S07** | `00:44–00:53` | 豪门厅堂气场全开 | `broll_54_豪门水晶灯宴会金箔庆典_9x16_6s.mp4` | `trans_65_金色散景光斑幕帘横扫_GoldBokehCurtain_9x16_60fps.mp4` | `sfx_169_璀璨钻石闪烁碎音_DiamondTwinkle.wav` + `sfx_205_珠宝金饰微距璀璨高光_JewelryGlintChime.wav` |
| **S08** | `00:53–01:00` | 云端格局留白与下集钩子 | `broll_124_奢华商务黑金落地窗星芒_9x16_6s.mp4` | 硬切黑场 + 渐暗 `0.5s` | `sting_56_逆袭爽剧霸总登场重击_CEOEntranceBoom_4s.wav` |

---

## 三、视觉美学与光学控制规范（黑金权力语法）

1. **三段式色温反差法**：
   - **第一幕（压迫期 `0–18s`）**：整体色温压冷至 `5600K–6400K`，阴影微偏青蓝，亮部控制在 `IRE 72` 以下，环境底噪叠加 `amb_66_暴雨雷鸣高楼落地窗内闷响_10s.wav`（`-26 LUFS`）。
   - **第二幕（蓄势期 `18–35s`）**：黑灰基调为主，桌面金属与玻璃边缘引入 `3200K` 暖金边缘光，叠加 `fusion_17_高光柔滚电影柔焦_SoftGlowHighlightRollOff.setting` 让高光呈现胶片级油润过渡。
   - **第三幕（反转爆发 `35–60s`）**：切换至 `lut_50` 或 `lut_79`（强度 `65%–75%`），同时套用 `fusion_11_胶片红晕溢出光斑_HalationFilmBloom.setting` 放大水晶吊灯与落地窗霓虹星芒。
2. **节奏卡点与鼓组层叠**：
   - 反转高潮段（`35–53s`）在配乐主轨下额外并轨 `drum_40_时尚走秀低音弹跳_RunwayBounceKit_122bpm_8bar.wav` 或 `drum_02_暗黑808重击卡点_DarkTrap808Bounce_135bpm_8bar.wav`（压低至 `-18 LUFS` 仅保留低频瞬态），配合 `ae_11_auto_transition_marker_aligner.jsx` 将所有黑底光效转场精准居中对齐剪辑点。
3. **字幕与安全区规范**：
   - 优先使用 `preset_01_抖音高能爆款黄白粗体描边_9x16.ass` 或 `preset_09_极简磨砂白条_9x16.ass`，底边距锁定 `410–420px` 严防被抖音底部文案与右侧交互栏遮挡；转折金句使用 `ae_07_auto_subtitle_box_resize.jsx` 自动生成黑金半透明自适应底框。

---

## 四、AI 空镜扩展提示词配方（零人物绝对纯净版）

### 1. 顶层黑金会议室落地窗（适配 Flux / Nano Banana Pro / Veo 3.1）
```text
Vertical 9:16 architectural cinematography of an unoccupied penthouse executive boardroom at night,
polished black obsidian marble conference table reflecting panoramic rain-streaked city skyline bokeh,
brushed brass table lamp casting warm 3000K pool of light onto a closed leather portfolio and crystal
whiskey tumbler with melting ice, dramatic 6:1 chiaroscuro lighting, slow steady dolly push-in,
35mm anamorphic lens flare, ultra-crisp glass micro-reflections, strictly empty architecture.
```

### 2. 豪门宴会厅穹顶水晶吊灯推拉（适配 Seedance 2.0 / MiniMax H3）
```text
Vertical 9:16 smooth low-angle crane ascent inside a grand unoccupied neoclassical marble banquet hall,
towering cascading crystal chandelier sparkling with warm 3200K tungsten highlights, floating golden dust
motes drifting through diagonal light shafts across checkered black-and-white stone floor, shallow depth
of field, rich obsidian shadows, glossy specular roll-off, no occupants anywhere in frame.
```

### 3. 严格负面拦截串（Negative Prompt）
```text
human, person, people, face, silhouette, hand, shadow of person, crowd, executive, waiter, guard,
animal, pet, bird, cartoon, mascot, statue, mannequin, readable text, letters, numbers, brand logo,
watermark, subtitle overlay, distorted perspective, plastic CGI texture
```

---

## 五、FFmpeg 一键单集母带调色与四轨混音封装参考

```bash
/opt/homebrew/bin/ffmpeg \
  -i raw_ep03_picture_9x16.mp4 \
  -i "02_audio_音频素材/full_tracks_完整结构长配乐_60s/track_03_爽剧反转高燃史诗_ReversalClimaxEpic_128bpm_60s.wav" \
  -i "02_audio_音频素材/ambience_自然环境底噪/amb_66_暴雨雷鸣高楼落地窗内闷响_10s.wav" \
  -filter_complex "\
    [0:v]lut3d='06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_11_黑金奢华商业质感_BlackGoldLuxury.cube',ass='12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_09_极简磨砂白条_9x16.ass'[vout];\
    [2:a]aloop=loop=-1:size=480000,atrim=0:60,volume=-14dB[amb];\
    [1:a]volume=-3dB[bgm];\
    [bgm][amb]amix=inputs=2:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart ep03_master_9x16.mp4
```
