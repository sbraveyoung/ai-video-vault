# Vault 31 — 轻松喜剧与综艺快剪节奏无人物空镜多集生产蓝图
# Comedy & Lighthearted Fast-Cut Rhythm Multi-Episode Empty-Set Blueprint (9:16)

> **适用画幅与体量**：`9:16 (1080x1920 @ 60fps)` 高完播轻喜剧、段子吐槽、冷知识趣味反转与生活方式快剪，单集 `30–50s`。凭借**“拨弦诙谐配乐 + 弹跳花字字幕 + 木鱼/气泡/倒带急停音效包袱 + 1.5s 高频卡点视觉反差”**，不依赖真人搞笑表情，仅靠节奏错位与空镜反差也能制造极强喜剧张力。

---

## 一、五集连载轻喜剧快剪风格矩阵（5-Episode Comedy Rhythm Arc）

| 集数定位 | 喜剧节奏模型 | 反差空镜与明快配色 (`08_broll_videos`) | 推荐 LUT（`06_luts`） | 推荐配乐（`full_tracks`） | 包袱定音（`stingers`） |
|---|---|---|---|---|---|
| **EP01 预期违背** | 铺垫优雅 -> 瞬间翻车急停 | 樱花古道七彩光泡 -> 暗夜暴雨街角 -> 奶油石膏墙 | `lut_15_高调清新奶油治愈风_CreamyBrightClean.cube` | `track_11_轻松喜剧拨弦诙谐_LightheartedComedyPizzicato_120bpm_50s.wav` | `sting_27_翻车滑稽下行音阶_FailSlideDownSting_2.5s.wav` |
| **EP02 节奏接梗** | 1.5s 极速四连切 + 气泡弹幕 | 盛夏向日葵、热带棕榈海滩、北欧水磨石、咖啡吧台 | `lut_27_日系夏日海风通透蓝_SummerSeaBlue.cube` | `track_37_盛夏日落热带律动_TropicalSummerSunsetGroove_108bpm_54s.wav` | `sting_28_俏皮马林巴眨眼梗_PlayfulMarimbaWink_2s.wav` |
| **EP03 强迫症解压** | 对称几何 + 木鱼精密卡点 | 俯拍亚麻台面、白玉大理石光斑、水晶棱镜彩虹 | `lut_16_日系富士清新胶片_FujiPro400H.cube` | `track_22_电商带货活力放克_EcommerceUpbeatFunk_120bpm_52s.wav` | `sting_29_呆萌木鱼双响接梗_QuirkyWoodblockGag_2.2s.wav` |
| **EP04 街头快嘴** | 高能说唱节拍 + 复古拼贴 | 赛博霓虹街角、盘山公路秋色、跨海大桥霓虹车轨 | `lut_51_法式复古暖黄电影_FrenchVintageWarmYellow.cube` | `track_29_街头快剪说唱伴奏_FastCutStreetHipHop_134bpm_54s.wav` | `sting_26_搞笑尴尬拨弦收尾_ComedyPizzPunchline_2.2s.wav` |
| **EP05 欢脱彩蛋** | 假收尾倒带 -> 彩蛋再起 | 樱花古道花瓣、薰衣草夕阳、金色麦浪、朝霞云海 | `lut_20_春日樱粉柔光_SpringBlossomSoft.cube` | `track_32_活力旅拍独立吉他_EnergeticTravelIndieGuitar_122bpm_54s.wav` | `sting_30_欢脱弹跳喜剧结尾_BouncyComedyOutro_2.8s.wav` |

---

## 二、标准 45 秒 10 镜综艺快剪节奏蓝图（EP01 预期违背范本）

前 `15s` 可直接套用 `16_comfyui_and_automation_workflows_本地工作流与剪辑自动化/nle_macros_and_scripts/nle_11_15秒极速黄金钩子快剪蒙太奇_Rapid15sHookMontage.xml`：

| 镜号 | 时间码 | 喜剧节拍功能 | 本库直用空镜 (`08_broll_videos`) | 灵动转场 (`03_transitions`) | 综艺接梗音效 (`sfx_高频音效`) |
|---|---|---|---|---|---|
| **S01** | `00:00–00:03` | 明快高甜开场立旗 | `broll_104_樱花古道七彩轻盈光泡_9x16_6s.mp4` | `trans_30_八角星芒展开遮罩_Starburst_LumaMatte_1080p60.mp4` | `sfx_06_综艺叮咚提示_BrightDing.wav` + `sfx_137_活力气泡三连弹跳_TripleBubblePop.wav` |
| **S02** | `00:03–00:07` | 惬意慢生活铺垫 | `broll_153_竖屏北欧水磨石俯拍台面暖阳移光_9x16_6s.mp4` | `trans_67_微风花瓣横扫转场_WindPetalWipe_9x16_60fps.mp4` | `sfx_209_陶瓷咖啡杯轻放托盘_CeramicCupSetDown.wav` + `sfx_208_气泡水开罐嘶嘶涌起_SodaCanFizzPop.wav` |
| **S03** | `00:07–00:11` | 急停刮碟第一次反转 | `broll_08_暗夜暴雨霓虹细雨淅沥_9x16_6s.mp4` | `trans_72_复古电视切台雪花闪断_TVChannelStaticSnap_16x9_60fps.mp4` | `sfx_102_黑胶唱片刮碟急停_VinylScratchStop.wav`（配乐同步静音 `0.5s`！） |
| **S04** | `00:11–00:15` | 木鱼吐槽灵魂发问 | `broll_57_奶油石膏极简弧墙柔光_9x16_6s.mp4` | `trans_18_像素马赛克溶解遮罩_PixelDissolve_LumaMatte_1080p60.mp4` | `sfx_70_清脆木鱼敲击_CrispMuyuTap.wav` + `sfx_235_弹幕气泡轻快弹性冒出_ElasticPopBounce.wav` |
| **S05** | `00:15–00:20` | 假装认真科普推演 | `broll_154_竖屏深灰岩板咖啡吧台暖边柔光_9x16_6s.mp4` | `trans_19_翻页卷曲阴影遮罩_PageCurl_LumaMatte_1080p60.mp4` | `sfx_176_木琴清亮双音节奏_WoodRimDoubleTick.wav` + `sfx_26_清脆手指响指卡点_FingerSnap.wav` |
| **S06** | `00:20–00:25` | 极速三连快切升调 | `broll_22_盛夏向日葵花海暖阳_9x16_6s.mp4` | `trans_43_极速径向甩镜旋转模糊_WhipZoomRadial_9x16_60fps.mp4` | `sfx_125_极速甩镜鞭响转场_WhipPanWhoosh.wav` |
| **S07** | `00:25–00:30` | 磁带倒带时间回溯 | `broll_53_热带棕榈海滩琥珀夕阳_9x16_6s.mp4` | `trans_25_胶片齿孔滑过闪白_FilmSprocketFlash_1080p60.mp4` | `sfx_101_磁带高速倒带尖啸_TapeRewindScreech.wav` + `sfx_20_磁带倒带急停变调_TapeRewindStop.wav` |
| **S08** | `00:30–00:35` | 高能反转真相戳穿 | `broll_114_双屏对比暖春樱花冬雪红墙_9x16_6s.mp4` | `trans_37_分屏四格阶梯展开_QuadSteps_LumaMatte_1080p60.mp4` | `sfx_298_玻璃瓶塞啵一声拔出_BottleCorkPopPull.wav` + `sfx_66_双音叮咚高亮_HighlightDingDong.wav` |
| **S09** | `00:35–00:40` | 欢脱回环金句吐槽 | `broll_58_清晨粉色朝霞云海微风_9x16_6s.mp4` | `trans_80_棱镜万花筒旋转闪切_PrismKaleidoFlash_9x16_60fps.mp4` | `sfx_54_气泡清脆弹出_CrispBubblePop.wav` |
| **S10** | `00:40–00:45` | 弹跳包袱收尾彩蛋 | `broll_25_紫色薰衣草夕阳微粒_9x16_6s.mp4` | 弹性缩放收屏 `0.25s` | `sting_30_欢脱弹跳喜剧结尾_BouncyComedyOutro_2.8s.wav` |

---

## 三、喜剧剪辑“呼吸断句法”与综艺花字工程

1. **喜剧的核心在于“静音断拍（Beat Drop Silence）”**：
   - 在 `track_11_轻松喜剧拨弦诙谐_LightheartedComedyPizzicato_120bpm_50s.wav` 欢快推进至包袱前 `12 帧` 时，用自动化包络瞬间切静 `0.4–0.6s`，插入 `sfx_102_黑胶唱片刮碟急停_VinylScratchStop.wav` 或 `sfx_70_清脆木鱼敲击_CrispMuyuTap.wav`，画面同步叠加 `fusion_12_径向极速推拉动感模糊_RadialSpeedZoomBlur.setting` 推近 `108%`，随后再切回 `drum_12_轻快带货拍手节奏_UpbeatClapGroove_120bpm_4bar.wav` 恢复律动——这是抖音高完播轻喜剧最稳定的笑点节拍公式。
2. **Q 弹综艺花字与安全区避让**：
   - 字幕全程套用 `preset_18_综艺弹跳圆角描边_9x16.ass`，利用其内置的 `fscx80/fscy120 -> fscx112/fscy90 -> 100/100` 挤压拉伸关键帧，让每一句纯文字吐槽都自带“活人弹跳”节奏感。
3. **色彩明快高键原则**：
   - 正常段使用 `lut_15` 或 `lut_20` 维持明快马卡龙奶油色调；“社死/翻车”瞬间切换至 `lut_19_黑白高反差纪实_MonochromeNoir.cube`（仅持续 `1.2s` 搭配 `sting_27` 下行音阶），利用极大色彩落差强化幽默反差。

---

## 四、AI 空镜扩展提示词配方（明快治愈轻喜剧版）

### 1. 马卡龙奶油弧墙桌面微物（适配 Flux / Veo 3.1）
```text
Vertical 9:16 bright whimsical studio still-life cinematography, pastel cream plaster curved alcove
bathed in crisp morning sunlight, a vibrant glossy yellow ceramic mug, colorful stacked geometric
acrylic blocks, and a retro mechanical flip-clock tilted playfully at 10 degrees on a speckled terrazzo
tabletop, cheerful high-key Fuji Pro 400H palette, clean bouncy framing, zero people or readable digits.
```

### 2. 晴空樱花风铃与气泡水杯（适配 Seedance 2.0 / MiniMax H3）
```text
Vertical 9:16 cheerful sunlit tabletop close-up beside an open sunlit wooden window overlooking drifting
cherry blossom petals, sparkling iced soda glass with rising effervescent bubbles and translucent lemon
slice beside a swaying glass wind chime catching bright prism sparkles, crisp 50mm f/2.0 bokeh, lively
clean pastel color grading, strictly unoccupied sunlit room.
```

### 3. 严格负面拦截串（Negative Prompt）
```text
human, person, face, hands, fingers, cartoon character, mascot, smiley face, animal, cat, dog,
bird, readable clock numbers, English letters, Chinese text, comic speech bubble text, watermark,
muddy dark shadows, messy background clutter
```

---

## 五、FFmpeg 9:16 综艺弹跳花字快剪母带命令

```bash
/opt/homebrew/bin/ffmpeg \
  -i raw_comedy_ep01_9x16.mp4 \
  -i "02_audio_音频素材/full_tracks_完整结构长配乐_60s/track_11_轻松喜剧拨弦诙谐_LightheartedComedyPizzicato_120bpm_50s.wav" \
  -i "02_audio_音频素材/ambience_自然环境底噪/amb_32_春日樱林溪水清鸣_10s.wav" \
  -filter_complex "\
    [0:v]lut3d='06_luts_and_templates_调色预设与分镜脚本/luts_电影感调色CUBE/lut_15_高调清新奶油治愈风_CreamyBrightClean.cube',ass='12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_18_综艺弹跳圆角描边_9x16.ass'[vout];\
    [2:a]aloop=loop=-1:size=480000,atrim=0:45,volume=-18dB[amb];\
    [1:a]atrim=0:45,volume=-2.5dB[bgm];\
    [bgm][amb]amix=inputs=2:duration=first,loudnorm=I=-14:TP=-1.5:LRA=7[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -crf 17 -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart comedy_ep01_master_9x16.mp4
```
