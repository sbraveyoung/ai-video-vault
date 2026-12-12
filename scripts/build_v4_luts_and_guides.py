#!/usr/bin/env python3
"""Generate V4 cinema 3D LUTs (lut_16..lut_20) and 4 universal Chinese creator handbooks (template_03..template_06)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from build_overlays_and_luts import s_curve, write_cube_lut

LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"
TPL_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "templates_爆款分镜与提示词模板"


# ==================== 5 NEW 33x33x33 .CUBE 3D LUTS (lut_16..lut_20) ====================


def lut_fuji_pro_400h(rgb: np.ndarray) -> np.ndarray:
    """日系富士清新胶片 Fuji Pro 400H: airy pastel mids, mint-cyan greens/shadows, creamy highlights."""
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    # Gentle filmic lift + airy midtone openness
    r = np.power(np.clip(s_curve(r, 0.14), 1e-6, 1.0), 0.94)
    g = np.power(np.clip(s_curve(g, 0.13), 1e-6, 1.0), 0.925)
    b = np.power(np.clip(s_curve(b, 0.14), 1e-6, 1.0), 0.935)

    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.55 - luma) / 0.55, 0.0, 1.0) ** 1.25
    hi = np.clip((luma - 0.52) / 0.48, 0.0, 1.0) ** 1.15
    # Subtle foliage/green pastel cyan-mint signature
    green_dom = np.clip(g - np.maximum(r, b) * 0.85, 0.0, 1.0)

    r2 = 0.024 + 0.948 * r - 0.024 * sh + 0.032 * hi - 0.025 * green_dom
    g2 = 0.029 + 0.946 * g + 0.022 * sh + 0.016 * hi + 0.012 * green_dom
    b2 = 0.031 + 0.940 * b + 0.034 * sh - 0.014 * hi + 0.040 * green_dom

    res = np.stack([r2, g2, b2], axis=-1)
    lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
    return lum2 + (res - lum2) * 0.93


def lut_dunhuang_ochre(rgb: np.ndarray) -> np.ndarray:
    """大漠敦煌暖金赭石: rich Silk Road sandstone ochre, bronze shadows, luminous amber highlights."""
    r, g, b = s_curve(rgb[:, 0], 0.28), s_curve(rgb[:, 1], 0.25), s_curve(rgb[:, 2], 0.24)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.48 - luma) / 0.48, 0.0, 1.0) ** 1.3
    mid = np.clip(1.0 - np.abs(luma - 0.52) * 2.0, 0.0, 1.0)
    hi = np.clip((luma - 0.48) / 0.52, 0.0, 1.0) ** 1.1
    # Preserve mineral turquoise-blue skies while pushing earth/sand toward warm ochre-gold
    blue_dom = np.clip(b - np.maximum(r, g) * 0.92, 0.0, 1.0)

    r2 = 0.016 + 0.965 * r + 0.020 * sh + 0.078 * mid + 0.072 * hi - 0.035 * blue_dom
    g2 = 0.012 + 0.955 * g - 0.006 * sh + 0.028 * mid + 0.026 * hi + 0.018 * blue_dom
    b2 = 0.010 + 0.915 * b - 0.022 * sh - 0.068 * mid - 0.076 * hi + 0.048 * blue_dom

    res = np.stack([r2, g2, b2], axis=-1)
    lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
    return lum2 + (res - lum2) * 1.14


def lut_deep_ocean_blue(rgb: np.ndarray) -> np.ndarray:
    """深海静谧冷蓝: deep abyssal sapphire shadows, tranquil cyan-blue mids, crisp ice highlights."""
    r, g, b = s_curve(rgb[:, 0], 0.26), s_curve(rgb[:, 1], 0.24), s_curve(rgb[:, 2], 0.22)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.58 - luma) / 0.58, 0.0, 1.0) ** 1.25
    mid = np.clip(1.0 - np.abs(luma - 0.48) * 2.0, 0.0, 1.0)
    hi = np.clip((luma - 0.55) / 0.45, 0.0, 1.0) ** 1.2

    r2 = 0.008 + 0.895 * r - 0.062 * sh - 0.042 * mid + 0.006 * hi
    g2 = 0.018 + 0.945 * g + 0.012 * sh + 0.024 * mid + 0.022 * hi
    b2 = 0.034 + 0.960 * b + 0.095 * sh + 0.065 * mid + 0.032 * hi

    res = np.stack([r2, g2, b2], axis=-1)
    lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
    return lum2 + (res - lum2) * 1.06


def lut_monochrome_noir(rgb: np.ndarray) -> np.ndarray:
    """黑白高反差纪实 Monochrome Noir: dramatic red-filter sky separation + crisp darkroom silver contrast."""
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    # Classic editorial monochrome channel mix (orange/red-filter feel for dramatic skies & architecture)
    mono = 0.36 * r + 0.54 * g + 0.10 * b
    # Strong sculpted documentary S-curve + slight silver-print matte floor & highlight roll-off
    mono = s_curve(mono, 0.46)
    mono = s_curve(mono, 0.14)
    mono = 0.014 + 0.974 * np.power(np.clip(mono, 1e-6, 1.0), 1.03)
    return np.stack([mono, mono, mono], axis=-1)


def lut_spring_blossom_soft(rgb: np.ndarray) -> np.ndarray:
    """春日樱粉柔光: romantic soft-contrast halation, pastel blush highlights, delicate lavender shadows."""
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    # Soft gentle curve with lifted matte blacks & bright translucent midtones
    r = np.power(np.clip(s_curve(r, 0.11), 1e-6, 1.0), 0.93)
    g = np.power(np.clip(s_curve(g, 0.11), 1e-6, 1.0), 0.95)
    b = np.power(np.clip(s_curve(b, 0.11), 1e-6, 1.0), 0.94)

    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = np.clip((0.50 - luma) / 0.50, 0.0, 1.0) ** 1.3
    mid = np.clip(1.0 - np.abs(luma - 0.56) * 2.0, 0.0, 1.0)
    hi = np.clip((luma - 0.50) / 0.50, 0.0, 1.0) ** 1.1

    # Soft pastel sakura pink bloom in mids/highlights + airy cool-lavender whisper in deep shadows
    r2 = 0.032 + 0.945 * r + 0.010 * sh + 0.048 * mid + 0.042 * hi
    g2 = 0.028 + 0.938 * g - 0.008 * sh - 0.004 * mid + 0.012 * hi
    b2 = 0.038 + 0.942 * b + 0.036 * sh + 0.022 * mid + 0.026 * hi

    res = np.stack([r2, g2, b2], axis=-1)
    lum2 = (0.2126 * res[:, 0] + 0.7152 * res[:, 1] + 0.0722 * res[:, 2])[:, None]
    return lum2 + (res - lum2) * 0.96


V4_LUTS = [
    ("lut_16_日系富士清新胶片_FujiPro400H.cube", "Fuji Pro 400H Fresh Film", lut_fuji_pro_400h),
    ("lut_17_大漠敦煌暖金赭石_DunhuangOchre.cube", "Dunhuang Ochre Warm Gold", lut_dunhuang_ochre),
    ("lut_18_深海静谧冷蓝_DeepOceanBlue.cube", "Deep Ocean Tranquil Blue", lut_deep_ocean_blue),
    ("lut_19_黑白高反差纪实_MonochromeNoir.cube", "Monochrome High Contrast Noir", lut_monochrome_noir),
    ("lut_20_春日樱粉柔光_SpringBlossomSoft.cube", "Spring Blossom Soft Pastel", lut_spring_blossom_soft),
]


def build_v4_luts() -> list[Path]:
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for filename, title, fn in V4_LUTS:
        dst = LUT_DIR / filename
        write_cube_lut(dst, title, fn)
        paths.append(dst)
        print(f"[OK] Wrote 33x33x33 LUT: {dst.name} ({dst.stat().st_size // 1024} KB)")
    return paths


def verify_luts_ffmpeg(paths: list[Path]) -> None:
    for lut in paths:
        lines = lut.read_text(encoding="utf-8").splitlines()
        assert len(lines) == 4 + 33 ** 3, f"{lut.name}: expected {4 + 33**3} lines, got {len(lines)}"
        lut_esc = str(lut).replace("\\", "\\\\").replace(":", "\\:")
        res = subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                "testsrc=size=160x90:duration=0.1",
                "-vf",
                f"lut3d='{lut_esc}'",
                "-frames:v",
                "1",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"FFmpeg lut3d verification failed for {lut.name}: {res.stderr.strip()}")
        print(f"[VERIFIED] ffmpeg lut3d OK: {lut.name}")


# ==================== 4 UNIVERSAL CHINESE CREATOR HANDBOOKS (template_03..template_06) ====================


TEMPLATE_03 = """# 通用自然空镜 AI 生图与图生视频（I2V）运镜提示词库

本手册专为 **100% 无人物、无文字、可跨题材无限复用** 的自然风光、空建筑空间与抽象微距质感素材编写，覆盖本素材包 `01_images_图片素材/nature_scenery_自然风光与通用空镜/`（`nat_01`–`nat_64`）及对应动态空镜（`broll_01`–`broll_32`），可直接用于 **Seedance 2.0 / MiniMax H3 / Wan 2.5 / LTX-2 / ComfyUI / Midjourney / Nano Banana Pro**。

---

## 一、高复用「无人空镜」AI 生图万能公式

一套可长期跨项目复用的通用底图，核心原则是 **干净构图、明确光影主方向、充足留白区、零人物零文字干扰**。

```text
[画幅与机位景别] + [核心环境主体与材质细节] + [光线时刻与大气媒介] + [色彩基调与胶片质感] + [无人物/无文字红线约束]
```

### 1. 五大核心模块词库（中英双语对照）

| 模块 | 中文方向 | 推荐英文提示词片段（可直接拼接） |
|---|---|---|
| **机位与画幅** | 竖屏史诗广角 / 横屏纪录片 / 航拍俯视 / 极致微距 | `vertical 9:16 composition` / `horizontal 16:9 widescreen cinema still` / `high-angle aerial drone view` / `ultra-sharp macro photography, shallow depth of field` |
| **自然大气媒介** | 丁达尔光束 / 翻涌云海 / 晨雾微雨 / 焦散波纹 | `volumetric Tyndall sunbeams` / `rolling sea of white clouds` / `drifting silver valley mist` / `luminous water caustic light networks` |
| **建筑与抽象材质** | 极简白墙光影 / 液态流金丝绸 / 黑金大理石 / 青绿宣纸水墨 | `minimalist white plaster gallery wall with geometric skylight shadows` / `flowing liquid champagne-gold obsidian silk folds` / `Nero Portoro obsidian marble with shimmering gold veins` / `Song Dynasty malachite blue-green ink wash on cream Xuan paper` |
| **影调与镜头质感** | 中画幅电影感 / 蓝调时刻 / 黄金日落 / IMAX 纪录片 | `shot on medium format cinema camera, natural film grain` / `quiet blue-hour dawn` / `warm low-angle golden hour backlighting` / `National Geographic IMAX documentary clarity` |
| **零污染硬约束** | **必加底线词**（防 AI 自行加人加字） | `strictly no people, no humans, no faces, no animals, no cars, no brand logos, no text, no calligraphy, no watermark` |

---

## 二、图生视频（I2V / Ref2VA）运镜与自然物理动态提示词库

将本包 `nat_01`–`nat_64` 静帧作为首帧输入视频模型时，**严禁在 5 秒镜头里叠加过多镜头动作**，建议遵循「**1 个主运镜 + 2 个细腻环境微动态**」原则：

| 镜头类型 | 英文 I2V 运镜核心词 | 适用底图示例（本包现成） | 避坑提醒 |
|---|---|---|---|
| **缓慢推进（Dolly In）** | `Slow smooth cinematic dolly-in, locked horizon, steady gimbal motion` | `nat_02` 迷雾森林、`nat_15` 翡翠竹海、`nat_33` 未来走廊 | 速度写 `very slow / gentle`，避免畸变拉伸 |
| **航拍滑行（Aerial Glide）** | `Gentle forward aerial drone glide high above the terrain, steady horizon` | `nat_01` 日照金山、`nat_03` 海岸悬崖、`nat_24` 云端日出、`nat_42` 高山茶园、`nat_53` 盘山公路 | 避免写 `fast FPV`，稳态推进更显高级 |
| **固定机位延时感（Static Time-lapse）** | `Locked-off static tripod shot, clouds/mist/water flowing gracefully in real time` | `nat_06` 极光雪原、`nat_09` 镜面盐湖、`nat_19` 跨海大桥光轨、`nat_41` 挪威峡湾 | 固定镜头最稳定，后期剪映叠加 3%–5% 缓慢缩放即可出大片感 |
| **微距呼吸推焦（Macro Rack Focus）** | `Subtle micro push-in with dreamy shallow depth of field, delicate light shimmer` | `nat_13` 雨夜车窗散景、`nat_36` 液态流金丝绸、`nat_39` 翠叶露珠、`nat_45` 枫叶雨滴 | 控制幅度极小，重点让光斑/水珠反光流动 |
| **大气粒子与水流动态** | `Soft volumetric sunbeams shimmering, swirling ground mist drifting slowly, ripples gliding across water` | `nat_04` 深山飞瀑、`nat_07` 江南烟雨、`nat_21` 桂林喀斯特、`nat_47` 荧光溶洞 | 把动态写在「雾、浪、叶、云、光」上，山体建筑保持稳固 |

---

## 三、12 组一键出片「底图 + I2V 提示词 + 特效 + LUT + 环境音」黄金组合表

以下组合均 **严格对应本素材包内现有文件**，在剪映/PR 中直接叠加即可 10 秒成片：

| 场景主题 | 绑定本包底图 | I2V 运镜提示词（直接复制） | 叠层 VFX（滤色） | 推荐调色 LUT | 绑定环境底噪 |
|---|---|---|---|---|---|
| **1. 史诗励志日出** | `nat_01_日照金山云海翻涌_9x16.png` | `Slow aerial push-in toward glowing golden alpine peaks, sea of white clouds rolling gently below, warm sunrise light rays shifting` | `anim_02_流光金色粒子` + `anim_10_丁达尔体积光束` | `lut_05_自然风光落日流金` | `amb_06_高山峡谷凛冽寒风` |
| **2. 治愈森林清晨** | `nat_02_迷雾森林丁达尔晨光_9x16.png` | `Gentle slow dolly forward along mossy pine forest, golden sunbeams swaying softly, translucent forest mist drifting across ferns` | `anim_10_丁达尔体积光束` + `anim_30_微尘浮游阳光粒子` | `lut_06_森系雨林苍翠胶片` | `amb_01_山林清脆鸟鸣与微风树叶` |
| **3. 江南烟雨国风** | `nat_07_江南烟雨石桥水巷空镜_16x9.png` | `Static poetic cinema shot, fine rain ripples spreading continuously across calm jade canal, willow branches swaying lightly in misty breeze` | `anim_07_真实斜风细雨` + `anim_11_地面缭绕流动白雾` | `lut_12_江南水墨青灰低饱和` | `amb_02_温柔细雨淅沥环境音` |
| **4. 古风红墙飞雪** | `nat_14_古风朱红宫墙飞雪空镜_9x16.png` | `Slow steady tilt down across vermilion palace wall and snow-dusted roof eaves, delicate white snowflakes drifting diagonally in cold air` | `anim_08_唯美漫天飘雪景深雪花` | `lut_02_古风仙侠温润胶片` | `amb_11_暴风雪凛冽呼啸风声` |
| **5. 丝路大漠孤烟** | `nat_05_大漠孤烟金色沙丘落日_9x16.png` | `Slow cinematic side tracking shot along golden desert dune crest at sunset, fine sand grains drifting gently off sharp wind ripples` | `anim_12_火星余烬飞舞`（降不透明度 35%） | `lut_17_大漠敦煌暖金赭石` | `amb_13_荒漠戈壁风沙吹拂` |
| **6. 深海蓝洞秘境** | `nat_12_海底珊瑚阳光折射空镜_16x9.png` | `Weightless slow underwater camera drift gliding over colorful coral reef, shimmering golden caustic sun rays dancing through deep blue water` | `anim_19_水下阳光焦散波纹光影` | `lut_18_深海静谧冷蓝` | `amb_12_深海水下低频暗流` |
| **7. 日系清新春日** | `nat_10_樱花纷飞古道春光空镜_9x16.png` | `Gentle dreamy push-in down cherry blossom canopy path, pale pink petals drifting lazily through warm afternoon sunlight` | `anim_09_古风粉色樱花花瓣飘落` | `lut_20_春日樱粉柔光` / `lut_16_日系富士清新胶片` | `amb_14_清晨草甸微风虫鸣` |
| **8. 都市雨夜情绪** | `nat_13_雨夜车窗霓虹散景微距_9x16.png` | `Locked macro close-up on wet glass window at night, fresh raindrops rolling slowly down the pane while warm amber and cyan city bokeh glows softly` | `anim_38_柔和雨滴镜头水珠反光` | `lut_07_赛博夜景霓虹增强` | `amb_02_温柔细雨淅沥环境音` |
| **9. 黑金奢华片头** | `nat_36_微距液态流金丝绸质感背景_9x16.png` | `Ultra-smooth macro slow motion, liquid champagne-gold and obsidian satin fabric undulating gracefully with gliding metallic specular highlights` | `anim_25_电影宽幅金色边框流光` | `lut_11_黑金奢华商业质感` | `amb_19_高空云端气流呼啸`（低电平铺底） |
| **10. 宇宙科普星云** | `nat_40_深邃星空紫蓝星云抽象背景_9x16.png` | `Slow hypnotic deep-space forward drift through luminous violet and teal nebula clouds, distant stars twinkling subtly in crisp cosmos` | `anim_22_梦幻紫蓝星尘上升微粒` | `lut_14_赛博紫青高饱和夜景` | `amb_12_深海水下低频暗流` |
| **11. 纪实冷峻黑滩** | `nat_43_冰岛黑沙滩白浪玄武岩_9x16.png` | `Steady moody wide shot on volcanic black sand beach, lacy white ocean surf rolling slowly in and receding across glossy wet sand under drifting mist` | `anim_11_地面缭绕流动白雾` | `lut_19_黑白高反差纪实` | `amb_03_海岸浪花拍岸循环` |
| **12. 极简知识留白** | `nat_35_极简光影美术馆白墙展厅_16x9.png` | `Imperceptibly slow lateral slide across minimalist concrete gallery wall, crisp diagonal skylight sunbeam shifting gradually across smooth surface` | `anim_30_微尘浮游阳光粒子` | `lut_15_高调清新奶油治愈风` | `amb_18_静谧茶室沸水咕嘟声` |

---

## 四、AI 空镜生图与图生视频高频排错速查

1. **画面意外出现路人、飞鸟或杂乱文字**：检查提示词中是否写了 `bustling`、`street signs`、`temple plaque`、`calligraphy`、`village life` 等隐含人类活动的词；一律替换为 `completely empty`、`uninhabited wilderness`、`blank scrolls`、`no signage`。
2. **图生视频主体形变或地平线歪斜**：把运镜词简化为 `steady locked horizon, subtle 5% slow push-in`，避免同时要求 `orbit + zoom + tilt`。
3. **无 AI 视频额度时的零成本平替方案**：直接把本包 1080p 高清 `nat_*.png` 拖入剪映/PR，关键帧做 **100% → 108% 缓速推进** + 叠加本包 `anim_02`–`anim_40`（滤色）+ `lut_01`–`lut_20` + `amb_01`–`amb_20`，即可得到与 `08_broll_videos_动态自然空镜视频/` 同等级的 60fps 电影动态空镜。
"""

TEMPLATE_04 = """# 无版权纯音乐、自然环境音与高频音效 情绪配乐速查表

本手册涵盖本素材包 `02_audio_音频素材/` 全套 **100% 原创合成、无人物声、无人声对白、可安全商用与无缝循环** 的音频资产（`bgm_01`–`bgm_22`、`amb_01`–`amb_20`、`sfx_01`–`sfx_50`），帮助你 30 秒完成一条高质感短视频或中视频的声音设计。

---

## 一、纯器乐 BGM 情绪与 BPM 分类速查矩阵（`bgm_01`–`bgm_22`）

所有 BGM 均同时提供 **48kHz 无损立体声 WAV（适合后期混音）** 与 **192kbps MP3（适合移动端快速导入）**，尾部已做平滑衔接，可直接首尾复制循环铺满长视频。

| 情绪 / 题材分类 | 推荐曲目（本包文件名） | BPM | 最佳适配画面与内容方向 |
|---|---|---|---|
| **悬疑 · 反转 · 紧张** | `bgm_01_短剧悬疑反转心跳_120bpm_16s` | 120 | 短剧前 3 秒冲突、商战揭秘、真相倒计时 |
| | `bgm_13_古典弦乐悬疑紧张四重奏_104bpm_16s` | 104 | 历史权谋、案件复盘、深度调查纪录片 |
| | `bgm_22_悬疑侦探低音拨弦节拍_118bpm_16s` | 118 | 逻辑推理、细节拆解、财经暗线分析 |
| **治愈 · 温暖 · 叙事** | `bgm_02_视频号温暖叙事电钢弦乐_90bpm_16s` | 90 | 视频号深度口播、人物故事、温和观点输出 |
| | `bgm_05_空灵自然治愈钢琴环境曲_76bpm_18s` | 76 | 雪山森林空镜、情感电台、风景延时摄影 |
| | `bgm_16_温暖木吉他旅拍分解和弦_96bpm_16s` | 96 | 麦浪田园、川西自驾、治愈生活 Vlog |
| **国风 · 禅意 · 东方美学** | `bgm_03_抖音国风电音卡点_128bpm_15s` | 128 | 仙侠高燃剪辑、国潮转场、古建快切卡点 |
| | `bgm_09_古风悠远竹箫空山意境_72bpm_18s` | 72 | 江南烟雨、桂林山水、诗词书画空镜 |
| | `bgm_14_江南丝竹琵琶轻快小调_108bpm_16s` | 108 | 非遗手作、茶道美食、古镇漫游 |
| | `bgm_19_东方禅意古琴流水冥想_64bpm_18s` | 64 | 侘寂茶室、高山茶园、国学静心冥想 |
| **科技 · 商业 · 赛博未来** | `bgm_04_科技商业快节奏律动_124bpm_16s` | 124 | AI 教程、数码评测、商业趋势干货 |
| | `bgm_08_赛博暗夜合成器电音驱动_132bpm_16s` | 132 | 赛博夜景、霓虹车轨、硬核科技开箱 |
| | `bgm_15_未来科技极简脉冲律动_122bpm_16s` | 122 | 未来实验室、数据可视化、SaaS/软件演示 |
| | `bgm_18_极简科技商务演示轻律动_116bpm_16s` | 116 | PPT 转视频、年度汇报、极简产品展台 |
| | `bgm_20_都市夜景迷幻霓虹合成器_112bpm_16s` | 112 | 雨夜都市独白、摩天大楼晚霞、先锋视觉 |
| **史诗 · 航拍 · 运动高燃** | `bgm_06_宏大史诗航拍弦乐战鼓_110bpm_16s` | 110 | 日照金山、红岩大峡谷、年度格局片头 |
| | `bgm_12_热血运动卡点电子鼓_136bpm_16s` | 136 | 极速转场蒙太奇、运动燃剪、高能混剪 |
| | `bgm_17_史诗雪山交响铜管铺底_92bpm_18s` | 92 | 冰川蓝洞、云端群山日出、宏大地理科普 |
| **冥想 · 轻松 · 生活综艺** | `bgm_07_轻松慵懒咖啡馆LoFi律动_84bpm_16s` | 84 | 居家客厅、读书学习陪伴、好物开箱 |
| | `bgm_10_轻快生活综艺拨弦律动_118bpm_16s` | 118 | 搞笑科普、干货快讲、日常好物种草 |
| | `bgm_11_深海冥想空灵合成器_68bpm_18s` | 68 | 深海珊瑚、星空银河、助眠宇宙科普 |
| | `bgm_21_热带海岛轻松马林巴打击乐_106bpm_16s` | 106 | 棕榈海滩、夏日清凉水波、度假旅拍 |

---

## 二、20 条无缝循环自然环境底噪（`amb_01`–`amb_20`）场景映射

环境底噪是让静态空镜和 AI 生成视频瞬间拥有「**真实现场呼吸感**」的灵魂层，建议独立占一条音轨持续铺底：

| 环境类别 | 文件名 | 黄金搭配画面 | 推荐叠入电平（配人声时 / 纯空镜时） |
|---|---|---|---|
| **森林与植物** | `amb_01_山林清脆鸟鸣与微风树叶_10s.wav` | 迷雾森林、樱花古道、阳光客厅 | `-30 dB` / `-18 dB` |
| | `amb_09_竹林沙沙微风吹叶_10s.wav` | 翡翠竹海石阶、禅意茶室 | `-30 dB` / `-18 dB` |
| | `amb_14_清晨草甸微风虫鸣_10s.wav` | 川西草甸、向日葵花海、麦浪田野 | `-32 dB` / `-20 dB` |
| | `amb_16_秋风吹过落叶沙沙_10s.wav` | 红叶山谷、白桦林、古寺银杏 | `-30 dB` / `-18 dB` |
| **水系与海洋** | `amb_03_海岸浪花拍岸循环_10s.wav` | 悬崖海浪、黑沙滩、热带海滩 | `-28 dB` / `-16 dB` |
| | `amb_07_山涧溪流潺潺流水_10s.wav` | 山谷溪流、江南水巷、苔藓溪石 | `-28 dB` / `-18 dB` |
| | `amb_12_深海水下低频暗流_10s.wav` | 海底珊瑚、深海光幕、宇宙星云 | `-26 dB` / `-16 dB` |
| | `amb_15_瀑布轰鸣水汽弥漫_10s.wav` | 深山飞瀑碧潭、峡湾瀑布 | `-30 dB` / `-18 dB` |
| **雨雪与气象** | `amb_02_温柔细雨淅沥环境音_10s.wav` | 江南烟雨、雨夜车窗、枫叶雨滴 | `-28 dB` / `-16 dB` |
| | `amb_05_雷雨交加远处闷雷_10s.wav` | 雷暴闪电旷野、暴雨都市高空 | `-26 dB` / `-15 dB` |
| | `amb_11_暴风雪凛冽呼啸风声_10s.wav` | 红墙飞雪、雾凇林海、暴雪特效 | `-30 dB` / `-18 dB` |
| | `amb_20_雨滴轻敲荷叶清脆声_10s.wav` | 荷塘月色、夏日湿地雨后 | `-28 dB` / `-17 dB` |
| **山岳与极境** | `amb_06_高山峡谷凛冽寒风_10s.wav` | 日照金山、极光雪原、高原盐湖 | `-30 dB` / `-18 dB` |
| | `amb_13_荒漠戈壁风沙吹拂_10s.wav` | 大漠沙丘、敦煌雅丹、红岩峡谷 | `-30 dB` / `-18 dB` |
| | `amb_17_极地冰川冰层低沉共鸣_10s.wav` | 冰川蓝洞、极光冰湖、冷峻悬疑 | `-28 dB` / `-18 dB` |
| | `amb_19_高空云端气流呼啸_10s.wav` | 云端日出、云海日落、航拍穿云 | `-32 dB` / `-20 dB` |
| **室内与秘境** | `amb_04_篝火壁炉柴火噼啪_10s.wav` | 雪夜木屋壁炉、火山余烬、助眠 | `-28 dB` / `-16 dB` |
| | `amb_08_夏夜虫鸣静谧田野_10s.wav` | 荷塘月色萤火、夏夜星空 | `-32 dB` / `-19 dB` |
| | `amb_10_空灵溶洞水滴回响_10s.wav` | 钟乳石荧光溶洞、古风秘境 | `-28 dB` / `-17 dB` |
| | `amb_18_静谧茶室沸水咕嘟声_10s.wav` | 侘寂茶室、读书分享、极简白墙 | `-32 dB` / `-20 dB` |

---

## 三、50 条高频特效音（`sfx_01`–`sfx_50`）按剪辑节点速查

| 剪辑节点 | 推荐 SFX（直接按编号找） | 典型触发时机 |
|---|---|---|
| **开场强冲击 / 定音** | `sfx_01` 重低音冲击、`sfx_04` 反转重音、`sfx_19` 重锤定音、`sfx_27` 战鼓重击、`sfx_35` 低音下潜冲击、`sfx_46` 铜锣渐强定音 | 黄金前 3 秒标题砸出、章节总标题、大片片头定格 |
| **镜头转场 / 甩镜切换** | `sfx_02` 快速挥动、`sfx_11` 柔顺空气滑过、`sfx_30` 水流涌过、`sfx_36` 极速左右掠过、`sfx_43` 弓箭破空、`sfx_50` 竖琴琶音 | 紧贴 `trans_01`–`trans_40` 转场中点帧前 2–3 帧对齐 |
| **悬疑蓄势 / 倒计时** | `sfx_03` 情绪拉升 3s、`sfx_10` 心跳加速 4s、`sfx_16` 钟表滴答 3s、`sfx_22` 声呐脉冲、`sfx_34` 低频暗涌 3s、`sfx_48` 心跳双响 | 反转揭晓前 2–3 秒、关键问题抛出前的留白期 |
| **弹窗 / 字幕 / UI 交互** | `sfx_05` 气泡弹窗、`sfx_06` 综艺叮咚、`sfx_09` 键盘打字、`sfx_18` 科幻界面展开、`sfx_26` 响指卡点、`sfx_40` 确认双哔、`sfx_41` 错误提示、`sfx_49` 数据流传输 | 弹幕气泡、数据图表、重点关键词逐字打出时 |
| **故障 / 复古 / 相机** | `sfx_07` 故障电流、`sfx_08` 相机快门、`sfx_15` 胶片放映机、`sfx_20` 磁带倒带急停、`sfx_31` 短促断讯、`sfx_32` 胶片快进咔哒 | 记忆闪回、定格拍照、VHS/RGB 撕裂转场 |
| **国风 / 仙侠 / 奇幻** | `sfx_12` 刀剑出鞘、`sfx_13` 空谷水滴、`sfx_17` 法术风铃、`sfx_23` 古寺铜钟、`sfx_24` 竹简翻页、`sfx_28` 金属风铃、`sfx_33` 水晶共鸣、`sfx_37` 禅意木鱼、`sfx_39` 星辰滑音、`sfx_47` 轻柔翻书 | 卷轴底板展开、法阵旋转、古风诗词切镜 |
| **动作 / 物理 / 奖励** | `sfx_14` 玻璃碎裂、`sfx_21` 金币散落、`sfx_25` 激光蓄能、`sfx_29` 雷霆炸裂、`sfx_38` 硬币旋转、`sfx_42` 石门开启、`sfx_44` 火焰爆燃、`sfx_45` 冰块碎裂 | 闪电特效帧、打碎旧观念、福利/结论弹出 |

---

## 四、工业级短视频 & 中视频混音电平规范（不炸耳、不盖人声）

1. **总输出响度目标**：抖音与微信视频号建议成品响度控制在 **`-14 LUFS`（峰值 True Peak ≤ `-1.0 dBTP`）**，平台二次压缩时不会出现明显忽大忽小。
2. **四层音轨标准音量层级**：
   - **L1 主人声 / 旁白**：峰值 `-6 dB ~ -3 dB`，平均约 `-12 dB`（最清晰的主角）。
   - **L2 高频 SFX 音效**：`-12 dB ~ -18 dB`（比人声低 4–6 dB，有爽感但不刺耳）。
   - **L3 纯音乐 BGM**：有人声时压到 **`-22 dB ~ -28 dB`**；纯空镜无旁白段落可抬升至 **`-14 dB ~ -18 dB`**。
   - **L4 自然环境底噪（Ambience）**：有人声时 **`-28 dB ~ -34 dB`**（似有若无的空气感）；纯治愈空镜 **`-16 dB ~ -20 dB`**。
3. **避让冲突的小技巧（EQ 挖坑）**：如果 BGM 与人声打架，在 PR/达芬奇/剪映音频均衡器中将 BGM 的 **`1 kHz – 3 kHz`（人声清晰度频段）衰减 `-3 dB ~ -5 dB`**，人声立刻透出而音乐情绪不丢。
"""

TEMPLATE_05 = """# 抖音与微信视频号 高点击封面排版与色彩规范手册

封面决定 **首屏点击率（CTR）** 与 **主页整体高级感**。本手册结合本素材包的空白 UI 边框/底板（`ui_01`–`ui_34`）、高留白底图（`nat_35`/`nat_36`/`nat_37`/`nat_49`/`nat_50`/`nat_56`/`nat_64`）和 20 套电影 `.cube` LUT，提供拿来即用的排版与配色标准。

---

## 一、双平台封面尺寸与安全区避让红线

| 平台场景 | 推荐画布分辨率 | 信息流/主页实际展示裁切 | 本包校准参考素材 | 核心避让铁律 |
|---|---|---|---|---|
| **抖音 9:16 竖屏封面** | `1080 × 1920` | 主页瀑布流会居中裁切为 **3:4（1080 × 1440）** | `ui_01_抖音竖屏安全区参考网格_1080x1920.png` | 主标题与核心视觉必须落在 **居中 3:4 区域内**；右侧留出 `150 px` 避开点赞头像列，底部留出 `380 px` 避开文案与进度条 |
| **微信视频号 16:9 横屏** | `1920 × 1080` | 朋友圈/聊天卡片常裁切为 **16:9 或 1:1 居中** | `ui_27_黄金螺旋构图参考线_1920x1080.png` | 核心标题尽量放画面 **中左或正中 1080×1080 安全区内**，四角不放关键小字 |
| **视频号 6:7 / 3:4 竖版封面** | `1080 × 1260` / `1080 × 1440` | 推荐流全幅呈现，视觉冲击力强 | `ui_14_竖屏底部字幕防撞暗场渐变遮罩_1080x1920.png` | 上下各留 `10%` 呼吸边，标题不超过 2 行，单行 ≤ 8 个大字 |

---

## 二、4 套经验证的高点击封面排版公式（直接套用本包 UI 透明层）

### 模板 A：大字报强对比型（知识干货 / AI 教程 / 商业财经）
- **底图选择**：低噪点暗色质感底图，如 `nat_36_微距液态流金丝绸`、`nat_37_微距黑金大理石`、`nat_50_暗青科技磨砂波浪`。
- **结构层**：底层底图 + 中层 `ui_14_竖屏底部字幕防撞暗场渐变遮罩`（或 `ui_21_上下双向柔和字幕暗场渐变`）+ `ui_18_通用双行大标题撞色斜切底板` + 左上角 `ui_25_空白章节序号几何徽章组`。
- **文案结构**：**副标题 6–10 字（悬念/身份）+ 主标题 4–7 字超大号粗体（核心收益或数字冲击）**。

### 模板 B：双画面对比 / PK 冲突型（评测 / 调色前后 / 避坑对比）
- **结构层**：直接叠加 `ui_10_通用双分屏上下对比遮罩框_1080x1920.png`（竖屏上下对比）或 `ui_33_斜切双画面PK对比遮罩框_1080x1920.png`（高能斜切对比）；横屏用 `ui_11_三分屏` 或 `ui_19_四分屏`。
- **视觉心法**：两格画面必须形成 **明暗/冷暖明显反差**（例如左冷灰未调色 vs 右暖金 `lut_05`/`lut_09` 电影感）。

### 模板 C：电影宽银幕留白故事感（文旅航拍 / 情感叙事 / 深度纪录片）
- **底图选择**：大景深自然风光空镜，如 `nat_01` 日照金山、`nat_09` 高原盐湖、`nat_41` 挪威峡湾、`nat_55` 红岩峡谷。
- **结构层**：叠 `ui_02_视频号电影感235遮幅黑边_1920x1080.png` + `ui_13_电影四周柔和暗角渐变层` + `ui_26_极简白细线电影留白画框`。
- **文案结构**：细宋体/明体小字居中或偏下，字距拉宽（+150~+300），克制即高级，切忌花哨贴纸。

### 模板 D：东方美学 / 奶油极简书签型（国学 / 茶道 / 生活美学 / 好物）
- **底图选择**：`nat_49_水墨青绿抽象流动渐变背景`、`nat_56_柔和奶油杏色石膏极简弧墙`、`nat_07` 江南烟雨、`nat_17` 侘寂茶室。
- **结构层**：竖屏叠 `ui_16_金色流光国风奢华边角框` + `ui_22_金色双线古典竖版书签底板_600x1200.png`（或 `ui_30_古风宣纸卷轴空白底板`）；复古胶片风可用 `ui_17_复古胶片拍立得白边相框遮罩`。

---

## 三、6 套爆款色彩体系与 `.cube` LUT 联动规范

封面与正片色调必须统一，避免「封面高级、点开偏灰」造成 3 秒流失：

| 风格体系 | 主背景色 HEX | 主标题文字色 HEX | 强调高亮色 HEX | 配套本包 `.cube` LUT |
|---|---|---|---|---|
| **1. 黑金商业奢华** | `#0C0E14` 曜石黑 | `#F8F4EA` 暖象牙白 | `#E8BE66` 鎏香槟金 | `lut_11_黑金奢华商业质感` |
| **2. 电影青橙冲突** | `#0E2431` 暗影青 | `#FFFFFF` 纯白 | `#FF9642` 电影暖橙 | `lut_01_都市短剧青橙电影感` |
| **3. 千里江山青绿国风** | `#EDE7D9` 宣纸米 | `#1E2B28` 墨松青 | `#C99D52` 泥金 / `#B83B3B` 朱砂 | `lut_02_古风仙侠温润胶片` / `lut_12_江南水墨青灰` |
| **4. 日系富士清新治愈** | `#E8F1EE` 空气青白 | `#223033` 静谧深灰 | `#5AA897` 薄荷绿 / `#F2A7B3` 樱粉 | `lut_16_日系富士清新胶片` / `lut_20_春日樱粉柔光` |
| **5. 敦煌丝路暖金史诗** | `#2B1B12` 焦糖赭石 | `#FFF6E5` 暖白 | `#E69B3A` 敦煌沙金 / `#2D7D8A` 孔雀蓝 | `lut_17_大漠敦煌暖金赭石` / `lut_05_自然风光落日流金` |
| **6. 赛博 AI 未来科技** | `#090F1E` 深空蓝黑 | `#EEF6FF` 冷白 | `#22E5FF` 霓虹青 / `#C15CFF` 脉冲紫 | `lut_07_赛博夜景霓虹增强` / `lut_14_赛博紫青高饱和夜景` |

---

## 四、发布前 10 秒可读性自检清单（4 步避坑）

1. **缩略图测试**：把封面缩小到手机屏幕上 **指甲盖大小（约 180 px 宽）**，主标题核心词仍需一眼辨认。
2. **字数瘦身**：信息流停留只有 `0.8 秒`，封面总字数控制在 **12 字以内**，切勿把整段文案塞进封面。
3. **底图防撞检查**：明亮天空/雪山/白墙上叠白字时，**必须先压一层 `ui_14` 或 `ui_21` 柔和暗场渐变**（不透明度 55%–80%），严禁裸白字直接压浅色背景。
4. **字体克制**：同一张封面最多使用 **2 种字体**（如：黑体粗体主标题 + 细黑体副标；或宋体主标题 + 英文无衬线装饰），字号大小差保持在 **1.8 倍以上**。
"""

TEMPLATE_06 = """# 剪映（CapCut）与 Premiere / DaVinci 混合模式、抠像与调色全流程速查

本手册把本素材包 9 大目录资产的后期合成参数一次性讲透，涵盖 **轨道标准分层、黑底滤色（Screen）、Luma Matte 亮度遮罩转场、绿幕与透明 WebM 抠像、3D LUT（`.cube`）正确挂法与无损导出规范**。

---

## 一、推荐标准时间线轨道层级（由下至上）

按此顺序排轨，永远不会出现「特效把字幕染色」「调色把 UI 图标变偏色」的常见翻车：

| 轨道层级 | 放置素材类型 | 对应本包目录 | 关键设置 |
|---|---|---|---|
| **V7（最顶层·参考）** | 安全区/构图辅助线 | `ui_01` 抖音安全区 / `ui_27` 黄金螺旋 | **仅排字时开启，导出前务必隐藏/关闭！** |
| **V6（UI 与字幕）** | 标题底板、遮幅黑边、三连条、角标 | `01_images/.../overlays_UI.../*.png` + `anim_05/15` | 放在调节层**上方**，保证品牌 UI 颜色纯净不被 LUT 改变 |
| **V5（全局调节层）** | `.cube` 电影感 3D LUT | `06_luts_.../*.cube`（`lut_01`–`lut_20`） | 统一底片与氛围层影调，强度建议 `45%–75%` |
| **V4（转场层）** | 60fps 镜头转场 | `03_transitions_视频转场/trans_01..40.mp4` | 跨在两段画面接缝正中（光效类设滤色；遮罩类设 Luma Matte） |
| **V3（大气 VFX 层）** | 粒子、光束、雨雪、白雾、焦散、边框 | `04_animations_动画特效/anim_02..40.mp4` | 混合模式设为 **滤色（Screen）**，按需降不透明度 `55%–85%` |
| **V2（叠加主视觉）** | 3D 渲染素材 / 分屏画面 / 产品抠图 | `05_3d_models_3D模型/` 渲染输出 | 配合 `ui_10/11/19/33` 分屏遮罩 |
| **V1（底片主轨）** | 无人空镜图 / 动态 B-roll / 动态循环背景 | `01_images/.../nature_scenery...`、`08_broll_videos...`、`09_motion_backgrounds...` | 静图给关键帧缓推 `100%→106%`；动态视频可直接无缝拼接 |

---

## 二、黑底光效 & 粒子动画：混合模式精准选择

本包绝大多数动画特效（`anim_02`–`anim_04`、`anim_06`–`anim_14`、`anim_16`–`anim_40`）和光效转场（`trans_01/02/04/08/09/12/13/15/17/20/22/24/25/27/31/32/35/36/38/40`）均为 **纯黑底（RGB 0,0,0）**：

- **滤色（Screen）—— 首选万能模式**：纯黑完全透明，亮部柔和融入原画面，**最不容易过曝死白**，适合丁达尔光束（`anim_10`）、流动白雾（`anim_11`）、雨雪（`anim_07/08/26`）、柔和散景（`anim_24`）。
- **线性减淡 / 相加（Linear Dodge / Add）—— 高能发光模式**：叠加亮度更强、光晕更通透，适合闪电（`anim_16`）、激光扫描（`trans_24`）、火星余烬（`anim_12/37`）、星尘（`anim_22`）；如画面偏亮，建议不透明度降到 `60%–75%`。
- **变亮（Lighten）—— 克制模式**：仅替换比底层更亮的像素，适合老电影划痕/VHS 噪波（`anim_04/21/32`）和轻微镜头水珠（`anim_38`）。

---

## 三、Luma Matte 黑白亮度遮罩转场（`*_LumaMatte_*.mp4`）跨软件操作指南

凡文件名含 `LumaMatte` 或 `Matte` 的转场（如 `trans_03` 水墨、`trans_05` 虹膜、`trans_07` 穿云、`trans_18` 像素溶解、`trans_19` 翻页、`trans_21` 流沙、`trans_23` 双门、`trans_26` 烟雾对冲等），原理为：**纯白区域显示镜头 B，纯黑区域保留镜头 A，灰色平滑过渡**。

### 1. Premiere Pro（PR）—— 最标准 3 步
1. **V1** 放前一段镜头 A，**V2** 放后一段镜头 B（与 A 重叠约 `1.0–1.2 秒`），**V3** 正对重叠区放入 `trans_XX_*Matte*.mp4`。
2. 在「效果」面板搜索 **轨道遮罩键（Track Matte Key）**，拖给 **V2（镜头 B）**。
3. 在效果控件中设置：遮罩 = **`视频 3`**，合成使用 = **`亮度遮罩（Matte Luma）`**（若出现前后相反，勾选「反向」即可），完成后关闭 V3 小眼睛图标。

### 2. After Effects（AE）
- 将 `trans_XX_*Matte*.mp4` 置于镜头 B 图层上方，在镜头 B 的 **Track Matte** 列选择该遮罩图层并设为 **Luma Matte**（亮白显露）。

### 3. DaVinci Resolve（达芬奇）
- 遮罩轨放 V3，选中 V3 将合成模式设为 **Alpha 遮罩（Luma / Matte）** 或在 Fusion 页面连入 Merge 节点的 Effect Mask 端口。

### 4. 剪映（CapCut 桌面版/手机版）快捷用法
- **方法 A（推荐）**：将镜头 B 与黑白遮罩放叠层，若剪映版本支持「智能/亮度遮罩」或「自定义蒙版」，直接选用；
- **方法 B（零门槛平替）**：把 `LumaMatte` 轨设为「**变暗 / 正片叠底**」做瞬间黑场抽离，或优先选用本包 **20 条免遮罩直出滤色转场**（`trans_01/02/04/08/09/12/13/15/17/20/22/24/25/27/31/32/35/36/38/40`），拖到接缝选「滤色」一步完成！

---

## 四、绿幕抠像与原生透明通道（WebM / RGBA PNG）参数

1. **RGBA 透明 PNG（`ui_01`–`ui_34`）**：自带标准 8-bit 完整 Alpha 通道，直接拖入画中画轨即可，**不要再开滤色或抠图**。
2. **原生透明 WebM（`anim_05/09/15_*_透明通道.webm`）**：采用 VP9 + Alpha 编码，OBS 直播、网页端、达芬奇与新版 PR 可直接免抠叠加。
3. **绿幕 MP4（`anim_05/15_*_绿幕抠图.mp4`）**：剪映/PR 用「色度抠图 / 超级键（Ultra Key）」：
   - 吸管吸取纯绿背景（`#00FF00` 附近）；
   - 强度 / 容差建议 **`28–38`**，阴影柔化 / 边缘羽化 **`8–12`**；
   - 勾选 **溢出抑制 / 去绿边（Spill Suppression）** 调至 `40–60`，彻底消除主体边缘绿晕。

---

## 五、3D LUT（`.cube`）专业调色 4 步法则

本包 20 套 `.cube`（`lut_01`–`lut_20`）均为标准 **33×33×33 Rec.709 影院精度**，全平台兼容：

1. **导入路径**：
   - **剪映**：`调节 → LUT → 导入本地 LUT` 选中 `.cube` 文件；
   - **Premiere Pro**：`Lumetri 颜色 → 创意（Creative）→ Look → 浏览`（放到「创意」槽便于单独拉强度滑块）；
   - **DaVinci Resolve**：项目设置 → 色彩管理 → 打开 LUT 文件夹粘贴后刷新，节点右键应用。
2. **先基础矫正，再挂 LUT**：在 LUT 之前的节点/层级先校正曝光（高光不过曝、暗部不死黑）和白平衡，再挂 `.cube`，画质通透度提升一倍。
3. **黄金强度区间**：默认不要直接拉满 100%！建议 **`50%–75%`**；黑白纪实 `lut_19_黑白高反差纪实` 除外，通常用 `85%–100%` 保持纯粹单色质感。
4. **避免重复叠加**：已经渲染好调色的成片 B-roll（`08_broll_videos_.../`）如需二次统一全片色调，LUT 强度控制在 `20%–35%` 即可。

---

## 六、全平台高清无损感导出参数标准

| 参数项 | 抖音 / 小红书竖屏 | 微信视频号横屏（16:9） | 关键说明 |
|---|---|---|---|
| **分辨率** | `1080 × 1920` | `1920 × 1080` | 严格 1080p，避免非标分辨率触发平台二次重采样 |
| **帧率** | `30 fps` 或 `60 fps` | `30 fps` 或 `60 fps` | 含高速转场/丝滑动画建议 `60 fps`；电影空镜叙事 `30 fps` 更具胶片韵味 |
| **视频编码** | `H.264 (High Profile)` | `H.264 (High Profile)` | 像素格式必须为 **`yuv420p`**（保证 iOS/安卓/微信/浏览器 100% 兼容不黑屏） |
| **码率控制** | `10–14 Mbps`（VBR） | `12–16 Mbps`（VBR） | FFmpeg 命令行可用 `-crf 18 -movflags +faststart` |
| **音频编码** | `AAC · 48 kHz · 192 kbps · 立体声` | `AAC · 48 kHz · 192 kbps · 立体声` | 目标综合响度 `-14 LUFS`，真峰值 `≤ -1.0 dBTP` |
"""


def build_v4_guides() -> list[Path]:
    TPL_DIR.mkdir(parents=True, exist_ok=True)
    guides = [
        ("template_03_通用自然空镜AI生图与图生视频运镜提示词库.md", TEMPLATE_03),
        ("template_04_无版权纯音乐与自然环境音情绪配乐速查表.md", TEMPLATE_04),
        ("template_05_抖音与视频号高点击封面排版与色彩规范.md", TEMPLATE_05),
        ("template_06_剪映与PR混合模式抠像调色全流程速查.md", TEMPLATE_06),
    ]
    paths: list[Path] = []
    for filename, body in guides:
        dst = TPL_DIR / filename
        dst.write_text(body.strip() + "\n", encoding="utf-8")
        paths.append(dst)
        print(f"[OK] Wrote handbook: {dst.name} ({dst.stat().st_size} bytes)")
    return paths


def main() -> None:
    lut_paths = build_v4_luts()
    verify_luts_ffmpeg(lut_paths)
    guide_paths = build_v4_guides()
    print(f"[DONE] Generated & verified {len(lut_paths)} V4 .cube LUTs and {len(guide_paths)} creator handbooks.")


if __name__ == "__main__":
    main()
