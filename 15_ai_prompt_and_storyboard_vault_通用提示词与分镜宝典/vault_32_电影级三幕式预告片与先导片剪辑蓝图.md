# Vault 32 — 电影级三幕式预告片与先导片剪辑生产蓝图
# Cinematic 3-Act Trailer & Teaser Empty-Set Production Blueprint (16:9 / 2.35:1 & 9:16)

> **适用画幅与体量**：支持 `16:9 / 2.35:1` 院线先导预告片与 `9:16` 短剧整季总宣发片，标准时长 `60s`。严格遵循好莱坞经典**“Act 1 世界观建立（0–18s）-> Act 2 危机提速与多线蒙太奇（18–40s）-> Act 3 极速闪切核爆高潮（40–54s）-> 静默悬念彩蛋落版（54–60s）”**四段声画数学曲线，零人物全史诗空镜即可燃爆全网期待。

---

## 一、五类题材先导预告片整包配方矩阵（5-Genre Teaser Matrix）

| 预告片题材 | 宽银幕核心视觉集群 (`08_broll_videos`) | 推荐 LUT（`06_luts`） | 预告片主力配乐 (`full_tracks`) | 预告鼓组 (`rhythm_drums`) | 黑场定音 (`stingers`) |
|---|---|---|---|---|---|
| **好莱坞灾难/史诗** | `broll_118` 雷暴怒海 + `broll_93` 火山熔岩 + `broll_156` 银留怒海 | `lut_31_青橙好莱坞重度电影_HollywoodHeavyTealOrange.cube` | `track_36_终局之战混合重鼓史诗_GrandFinaleHybridDrums_132bpm_60s.wav` | `drum_50_超高速预告片重击_Hyper160TrailerPulse_160bpm_8bar.wav` | `sting_57_三幕预告黑场双连炸_TrailerDoubleSlam_4.5s.wav` |
| **星际科幻巨制** | `broll_119` 极光银河星云 + `broll_88` 太空地球 + `broll_106` 全息地球 | `lut_56_深空星海高对比冷蓝_DeepSpaceHighContrastBlue.cube` | `track_14_星际宇宙科幻奇观_CosmicSciFiWonder_90bpm_60s.wav` | `drum_43_机甲重工铁砧战鼓_MechaAnvilIndustrial_134bpm_8bar.wav` | `sting_07_预告片黑场三连重击_TrailerTripleHit_4s.wav` |
| **古装权谋大剧** | `broll_120` 皇宫鎏金烛海 + `broll_117` 敦煌圣光 + `broll_77` 红墙飞雪 | `lut_46_柯达2383重度青橙胶片_Kodak2383HeavyTealOrange.cube` | `track_26_盛世登基宫廷史诗_EpicPalaceCoronation_94bpm_60s.wav` | `drum_27_预告片混合史诗重击_TrailerHybridHits_125bpm_8bar.wav` | `sting_58_终章大结局宿命铜管_SeasonFinaleHorn_5s.wav` |
| **都市悬疑大片** | `broll_161` 悬疑地下车库 + `broll_86` 午夜霓虹 + `broll_112` 黑白心电波 | `lut_71_银留漂白高反差胶片质感_BleachBypassHighContrast.cube` | `track_34_惊悚心跳低频压迫_DarkThrillerHeartbeatBass_90bpm_56s.wav` | `drum_30_燃向反转渐强军鼓_ClimaxBuildDrums_148bpm_8bar.wav` | `sting_02_黑屏反转金属拖尾_DarkTwistMetalTail_4.5s.wav` |
| **逆袭商战季宣** | `broll_85` 总裁落地窗 + `broll_54` 豪门宴会 + `broll_135` 摩天楼延时 | `lut_11_黑金奢华商业质感_BlackGoldLuxury.cube` | `track_03_爽剧反转高燃史诗_ReversalClimaxEpic_128bpm_60s.wav` | `drum_48_爆燃终局双踩冲击_FinaleHyperRockKit_154bpm_8bar.wav` | `sting_56_逆袭爽剧霸总登场重击_CEOEntranceBoom_4s.wav` |

---

## 二、标准 60 秒好莱坞三幕式预告片 10 镜剪辑蓝图

可直接套用 `nle_06_宽银幕235预告卡点节奏骨架_Scope235TrailerBeats.xml`（横屏 2.35:1）或 `nle_07_三幕式60秒竖屏短剧完整骨架_3Act60sEpisodeSkeleton.xml`（竖屏 9:16）：

| 幕次 | 镜号 | 时间码 | 单镜时长 | 本库直用史诗空镜 (`08_broll_videos`) | 转场与黑场节拍 (`03_transitions`) | 好莱坞预告音轨 (`sfx_高频音效`) |
|---|---|---|---|---|---|---|
| **Act 1** | **S01** | `00:00–00:06` | `6.0s` | `broll_119_宽银幕235极光银河星云宇宙_16x9_6s.mp4` | 慢黑淡入 `1.0s` | `sfx_151_电影预告超低频撞击_TrailerSubImpact.wav` + `sfx_16_倒计时钟表秒针滴答_ClockTicking_3s.wav` |
| **Act 1** | **S02** | `00:06–00:12` | `6.0s` | `broll_120_宽银幕235皇宫鎏金烛海史诗_16x9_6s.mp4` | `trans_11_双向电影快门上下合拢_CinemaShutterMatte_1080p60.mp4` | `sfx_111_深沉史诗预告铜管_TrailerBraamDeep.wav` |
| **Act 1** | **S03** | `00:12–00:18` | `6.0s` | `broll_117_宽银幕235仙侠敦煌圣光史诗_16x9_6s.mp4` | 黑场 `0.4s`（主标题卡 1） | `sfx_153_反向金属吸气铺垫_ReverseMetalSwell.wav` |
| **Act 2** | **S04** | `00:18–00:24` | `6.0s` | `broll_118_宽银幕235好莱坞雷暴怒海_16x9_6s.mp4` | `trans_42_碎裂玻璃RGB色散爆发_ShatteredGlassRGB_16x9_60fps.mp4` | `sfx_112_金属撕裂预告低音_TrailerBraamMetal.wav` + `sfx_89_霹雳惊雷炸裂轰响_ThunderclapCrack.wav` |
| **Act 2** | **S05** | `00:24–00:30` | `6.0s` | `broll_93_炽热火山熔岩金脉火星_16x9_6s.mp4` | `trans_93_烈焰星火爆炸清屏转场_FlameSparkBlast_16x9_60fps.mp4` | `sfx_152_宏大铜管混合冲击音_BrassHybridHit.wav` |
| **Act 2** | **S06** | `00:30–00:36` | `6.0s` | `broll_107_数据中枢故障扫描电弧_16x9_6s.mp4` | `trans_97_电脉冲能量冲击波转场_EMPEnergyWave_16x9_60fps.mp4` | `sfx_191_电影紧张弦乐极速拉升_CinemaTensionRiser.wav` |
| **Act 2** | **S07** | `00:36–00:40` | `4.0s` | `broll_156_银留漂白高反差雷暴怒海史诗_16x9_6s.mp4` | 黑场 `0.5s`（全屏金字主标） | `sfx_157_双段加速反向拉升_AccelReverseSwell.wav` + `sfx_80_交响定音鼓滚奏渐强_OrchestralDrumRoll.wav` |
| **Act 3** | **S08** | `00:40–00:47` | `1.1s x 6` | 高速闪切：`broll_12` / `broll_88` / `broll_23` / `broll_73` / `broll_106` / `broll_61` | `trans_61_径向冲击波畸变光环_RadialShockwave_9x16_60fps.mp4` | `drum_50_超高速预告片重击_Hyper160TrailerPulse_160bpm_8bar.wav` + `sfx_155_重低音地震碎裂冲击_SeismicCrackHit.wav` |
| **Act 3** | **S09** | `00:47–00:54` | `7.0s` | `broll_01_日照金山云海流光空镜_9x16_6s.mp4`（或 `broll_24` 16:9） | `trans_01_胶片漏光烧灼闪白_LightLeakBurn_1080p60.mp4` | `sfx_197_终章大鼓混合重击定音_FinaleHybridSlam.wav` |
| **Tag** | **S10** | `00:54–01:00` | `6.0s` | 纯黑片名定版 + `1.5s` 静默后尾帧反转空镜 | 瞬切黑场（硬停） | `sting_57_三幕预告黑场双连炸_TrailerDoubleSlam_4.5s.wav` |

---

## 三、好莱坞“剪辑加速度公式”与声画冲击工程

1. **镜头时长指数递减曲线（Acceleration Curve）**：
   - **Act 1（0–18s）**：单镜 `5–6s`，低频呼吸感，让观众建立空间尺度。
   - **Act 2（18–40s）**：单镜收紧至 `2.5–4s`，引入 `fusion_01_电影宽银幕235遮幅_CinemaLetterbox.setting` 锁定 2.35:1 银幕感，配合 `ae_09_camera_shake_expression_presetter.jsx` 模式 `3（冲击瞬震）` 在每个 Braam 铜管落点给 `6 帧` 镜头瞬震。
   - **Act 3（40–54s）**：进入 `0.6–1.2s` 极速蒙太奇，配合 `fusion_12_径向极速推拉动感模糊_RadialSpeedZoomBlur.setting` 与 `ae_11_auto_transition_marker_aligner.jsx` 将所有冲击波闪切锁死在 `160 BPM` 节拍线上。
   - **Button 落版（54–60s）**：在 `53.8s` 所有配乐与鼓组**瞬间一刀切静（Hard Cut to Silence）**，留白 `0.5s` 真空，再抛出最终黑金片名卡与 `sting_57` 双连重击，给观众肾上腺素骤停的震撼余韵。
2. **重低音次声管理**：
   - 预告片低频极易过载糊泥，使用 `nle_10_四轨母带总线混音模板_MultiTrack4BusAudio.xml` 将 Braam/Impact 类音效（`sfx_111`, `sfx_151`, `sfx_192`, `sfx_197`）独立置于 A4 总线，并在主配乐 A2 总线挂 `80Hz` 侧链动态避让，保证每一次次低音下潜干净利落、拳拳到肉。
3. **黑金预告片文字卡规范**：
   - 横屏统一采用 `preset_17_影评黑底金框章节卡_16x9.ass` 居中铺放三幕口号卡（如 `[第一幕悬念大字]` / `[核心反转口号]` / `[定档片名占位]`），每张黑底文字卡停留严格控制在 `1.4–1.8s` 并伴随 `sfx_151` 低音锤击。

---

## 四、AI 空镜扩展提示词配方（院线宽银幕预告片专版）

### 1. 巨型风暴云墙与破晓光裂（适配 Veo 3.1 / Flux）
```text
Anamorphic 2.39:1 widescreen blockbuster trailer cinematography, colossal dark cumulonimbus supercell
storm wall towering over an endless obsidian ocean at twilight, a single blinding blade of molten golden
sunlight piercing through a jagged break in the storm clouds illuminating turbulent whitecap swells,
horizontal blue anamorphic lens flare, IMAX 65mm depth and clarity, Kodak 2383 teal-and-orange film look,
strictly empty epic seascape with zero ships or people.
```

### 2. 悬浮黑曜石巨碑与沙尘雷暴（适配 Seedance 2.0 / MiniMax H3）
```text
Anamorphic 2.39:1 cinematic low-angle dolly push toward a towering monolithic matte-black obsidian arch
standing alone in a vast storm-swept desert plain, swirling copper dust clouds illuminated by distant
amber lightning flashes, subtle embers drifting across frame, crisp architectural scale, volumetric haze,
bleach-bypass high-contrast cinema color science, zero characters or readable runes.
```

### 3. 严格负面拦截串（Negative Prompt）
```text
human, person, hero, soldier, crowd, face, silhouette, shadow of person, animal, creature, monster,
spaceship text, movie title text, credits, English letters, Chinese characters, watermark, letterboxing
baked inside image, CGI plastic sheen, low-resolution motion blur
```

---

## 五、FFmpeg 2.35:1 宽银幕电影预告片母带封装命令

```bash
/opt/homebrew/bin/ffmpeg \
  -i raw_trailer_3act_16x9.mp4 \
  -i "02_audio_音频素材/full_tracks_完整结构长配乐_60s/track_36_终局之战混合重鼓史诗_GrandFinaleHybridDrums_132bpm_60s.wav" \
  -i "02_audio_音频素材/ambience_自然环境底噪/amb_34_暴风骤雨怒海远雷_10s.wav" \
  -filter_complex "\
    [0:v]lut3d='06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_31_青橙好莱坞重度电影_HollywoodHeavyTealOrange.cube',drawbox=x=0:y=0:w=iw:h=132:color=black@1:t=fill,drawbox=x=0:y=ih-132:w=iw:h=132:color=black@1:t=fill,ass='12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_17_影评黑底金框章节卡_16x9.ass'[vout];\
    [2:a]aloop=loop=-1:size=480000,atrim=0:60,volume=-16dB[amb];\
    [1:a]volume=-2dB[bgm];\
    [bgm][amb]amix=inputs=2:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -crf 16 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart trailer_3act_scope235_master.mp4
```
