#!/usr/bin/env python3
"""Assemble 8 universal non-human/non-vocal 1080p dynamic nature B-roll clips, and rebuild full V1+V2 manifest.json, README.md & overview.png."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
sys.path.insert(0, str(ROOT / "scripts"))

from build_showcase_demos import ffprobe_info, fmt_size
from v2_nature_prompts_catalog import CATALOG

IMG_SCENES = ROOT / "01_images_图片素材" / "scenes_AI场景底图"
IMG_CHARS = ROOT / "01_images_图片素材" / "characters_props_角色与道具参考"
IMG_NATURE = ROOT / "01_images_图片素材" / "nature_scenery_自然风光与通用空镜"
IMG_UI = ROOT / "01_images_图片素材" / "overlays_UI贴纸与字幕条_透明PNG"
BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"
AMB_DIR = ROOT / "02_audio_音频素材" / "ambience_自然环境底噪"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"
VO_DIR = ROOT / "02_audio_音频素材" / "vo_配音钩子模板"
TRANS_DIR = ROOT / "03_transitions_视频转场"
ANIM_DIR = ROOT / "04_animations_动画特效"
MODEL_DIR = ROOT / "05_3d_models_3D模型"
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"
TPL_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "templates_爆款分镜与提示词模板"
DEMO_DIR = ROOT / "07_showcase_demo_成片样片"
BROLL_DIR = ROOT / "08_broll_videos_动态自然空镜视频"

FONT_HEITI = "/System/Library/Fonts/STHeiti Medium.ttc"
FONT_HIRAGINO = "/System/Library/Fonts/Hiragino Sans GB.ttc"


def render_broll_clip(
    out_name: str,
    img_path: Path,
    lut_path: Path,
    vfx_path: Path,
    amb_path: Path,
    size: tuple[int, int],
    vfx_opacity: float = 0.65,
    zoom_step: float = 0.0009,
    dur: float = 6.0,
) -> None:
    """Render a 6s 30fps dynamic nature B-roll video (Ken Burns motion + 3D LUT + weather VFX Screen blend + stereo ambience)."""
    w, h = size
    scale_w, scale_h = int(w * 1.16), int(h * 1.16)
    frames = int(dur * 30)
    lut_esc = str(lut_path).replace("\\", "\\\\").replace(":", "\\:")
    out_path = BROLL_DIR / out_name

    fc = (
        f"[0:v]scale={scale_w}:{scale_h},zoompan=z='min(zoom+{zoom_step},1.14)':"
        f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps=30,"
        f"format=rgb24,lut3d='{lut_esc}',format=gbrp[base];"
        f"[1:v]fps=30,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
        f"trim=duration={dur},setpts=PTS-STARTPTS,format=gbrp[fx];"
        f"[base][fx]blend=all_mode=screen:all_opacity={vfx_opacity},"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={dur - 0.55}:d=0.55,format=yuv420p[vout];"
        f"[2:a]atrim=0:{dur},afade=t=in:st=0:d=0.5,afade=t=out:st={dur - 0.7}:d=0.7,volume=0.92[aout]"
    )

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-loop",
            "1",
            "-t",
            str(dur),
            "-i",
            str(img_path),
            "-stream_loop",
            "-1",
            "-i",
            str(vfx_path),
            "-stream_loop",
            "-1",
            "-i",
            str(amb_path),
            "-filter_complex",
            fc,
            "-map",
            "[vout]",
            "-map",
            "[aout]",
            "-t",
            str(dur),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-profile:v",
            "high",
            "-crf",
            "18",
            "-movflags",
            "+faststart",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            str(out_path),
        ],
        check=True,
    )
    print(f"[OK] {out_path.name} ({out_path.stat().st_size // 1024} KB)")


def build_all_broll_videos() -> None:
    BROLL_DIR.mkdir(parents=True, exist_ok=True)
    # Pick best available images (Wave 1 is always guaranteed; Wave 2 upgrades snow/rain/storm if present)
    snow_img = IMG_NATURE / "nat_14_古风朱红宫墙飞雪空镜_9x16.png"
    if not snow_img.exists():
        snow_img = IMG_NATURE / "nat_06_极光雪原银河夜空_9x16.png"

    rain_img = IMG_NATURE / "nat_13_雨夜车窗霓虹散景微距_9x16.png"
    if not rain_img.exists():
        rain_img = IMG_SCENES / "scene_03_赛博霓虹雨夜暗巷_9x16.png"

    storm_img = IMG_NATURE / "nat_11_雷暴乌云闪电旷野天际_9x16.png"
    if not storm_img.exists():
        storm_img = IMG_NATURE / "nat_03_蔚蓝海岸悬崖白浪俯拍_9x16.png"

    specs = [
        (
            "broll_01_日照金山云海流光空镜_9x16_6s.mp4",
            IMG_NATURE / "nat_01_日照金山云海翻涌_9x16.png",
            LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            ANIM_DIR / "anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4",
            AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            (1080, 1920),
            0.52,
        ),
        (
            "broll_02_迷雾森林丁达尔晨光鸟鸣_9x16_6s.mp4",
            IMG_NATURE / "nat_02_迷雾森林丁达尔晨光_9x16.png",
            LUT_DIR / "lut_06_森系雨林苍翠胶片_MoodyEmeraldForest.cube",
            ANIM_DIR / "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4",
            AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav",
            (1080, 1920),
            0.55,
        ),
        (
            "broll_03_雪境漫天飞雪景深寒风_9x16_6s.mp4",
            snow_img,
            LUT_DIR / "lut_10_雪山冰川清冷极境_NordicGlacierClean.cube",
            ANIM_DIR / "anim_08_唯美漫天飘雪景深雪花_SnowfallBokeh_9x16_5s.mp4",
            AMB_DIR / "amb_06_高山峡谷凛冽寒风_10s.wav",
            (1080, 1920),
            0.78,
        ),
        (
            "broll_04_樱花古道花瓣纷飞春光_9x16_6s.mp4",
            IMG_NATURE / "nat_10_樱花纷飞古道春光空镜_9x16.png",
            LUT_DIR / "lut_09_复古柯达2383暖调胶片_Kodak2383WarmFilm.cube",
            ANIM_DIR / "anim_09_古风粉色樱花花瓣飘落_FallingPetals_9x16_5s.mp4",
            AMB_DIR / "amb_01_山林清脆鸟鸣与微风树叶_10s.wav",
            (1080, 1920),
            0.85,
        ),
        (
            "broll_05_雨夜霓虹细雨淅沥空镜_9x16_6s.mp4",
            rain_img,
            LUT_DIR / "lut_07_赛博夜景霓虹增强_CyberNeonNight.cube",
            ANIM_DIR / "anim_07_真实斜风细雨雨丝叠加层_RainStreaks_9x16_5s.mp4",
            AMB_DIR / "amb_02_温柔细雨淅沥环境音_10s.wav",
            (1080, 1920),
            0.78,
        ),
        (
            "broll_06_雷暴闪电惊雷氛围空镜_9x16_6s.mp4",
            storm_img,
            LUT_DIR / "lut_03_悬疑冷调高反差_ThrillerColdNoir.cube",
            ANIM_DIR / "anim_16_雷电交加分形闪电劈落_LightningBolts_9x16_3s.mp4",
            AMB_DIR / "amb_05_雷雨交加远处闷雷_10s.wav",
            (1080, 1920),
            0.90,
        ),
        (
            "broll_07_江南烟雨石桥流水空镜_16x9_6s.mp4",
            IMG_NATURE / "nat_07_江南烟雨石桥水巷空镜_16x9.png",
            LUT_DIR / "lut_02_古风仙侠温润胶片_GuofengWarmJade.cube",
            ANIM_DIR / "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4",
            AMB_DIR / "amb_02_温柔细雨淅沥环境音_10s.wav",
            (1920, 1080),
            0.55,
        ),
        (
            "broll_08_秋日红叶山谷溪流晨雾_16x9_6s.mp4",
            IMG_NATURE / "nat_08_秋日层林尽染红叶山谷_16x9.png",
            LUT_DIR / "lut_05_自然风光落日流金_GoldenHourSunset.cube",
            ANIM_DIR / "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4",
            AMB_DIR / "amb_07_山涧溪流潺潺流水_10s.wav",
            (1920, 1080),
            0.48,
        ),
    ]
    for args in specs:
        render_broll_clip(*args)
    print("[OK] Rendered 8 dynamic universal nature B-roll clips (08_broll_videos_动态自然空镜视频/).")


def build_full_manifest() -> dict:
    def add_item(path: Path, title: str, tags: list[str], usage: str, kind: str, extra: dict | None = None) -> dict:
        rel = path.relative_to(ROOT).as_posix()
        item: dict = {
            "title": title,
            "filename": path.name,
            "path": rel,
            "size_bytes": path.stat().st_size,
            "size_human": fmt_size(path.stat().st_size),
            "tags": tags,
            "usage": usage,
            "kind": kind,
        }
        if kind in ("image", "overlay"):
            with Image.open(path) as im:
                item["width"], item["height"] = im.size
                item["mode"] = im.mode
        elif kind in ("video", "audio"):
            info = ffprobe_info(path)
            item["duration"] = round(float(info["format"].get("duration", 0.0)), 2)
            for st in info.get("streams", []):
                if st.get("codec_type") == "video":
                    item["width"] = st.get("width")
                    item["height"] = st.get("height")
                    item["pix_fmt"] = st.get("pix_fmt")
        if extra:
            item.update(extra)
        return item

    categories: list[dict] = []

    # 1. Dynamic Nature B-Roll Videos (Universal, zero people/vocals)
    broll_meta = {
        "broll_01_日照金山云海流光空镜_9x16_6s.mp4": ("空镜 01：日照金山云海流光（9:16 · 6s）", ["9:16 竖屏", "无人物无人声", "含寒风环境音"], "推镜 + 落日流金LUT + 金色粒子 + 高山寒风底噪，开场定调直用"),
        "broll_02_迷雾森林丁达尔晨光鸟鸣_9x16_6s.mp4": ("空镜 02：迷雾森林丁达尔晨光（9:16 · 6s）", ["9:16 竖屏", "无人物无人声", "含鸟鸣微风"], "推镜 + 苍翠胶片LUT + 体积光束 + 山林鸟鸣底噪"),
        "broll_03_雪境漫天飞雪景深寒风_9x16_6s.mp4": ("空镜 03：雪境漫天飞雪寒风（9:16 · 6s）", ["9:16 竖屏", "无人物无人声", "飘雪粒子"], "推镜 + 冰川极境LUT + 景深飘雪叠加 + 寒风底噪"),
        "broll_04_樱花古道花瓣纷飞春光_9x16_6s.mp4": ("空镜 04：樱花古道花瓣纷飞（9:16 · 6s）", ["9:16 竖屏", "无人物无人声", "春日唯美"], "推镜 + 柯达暖调LUT + 樱花飘落叠加 + 林间鸟鸣"),
        "broll_05_雨夜霓虹细雨淅沥空镜_9x16_6s.mp4": ("空镜 05：雨夜霓虹细雨淅沥（9:16 · 6s）", ["9:16 竖屏", "无人物无人声", "雨丝+雨声"], "推镜 + 赛博霓虹LUT + 斜风细雨叠加 + 温柔细雨声"),
        "broll_06_雷暴闪电惊雷氛围空镜_9x16_6s.mp4": ("空镜 06：雷暴闪电惊雷氛围（9:16 · 6s）", ["9:16 竖屏", "无人物无人声", "闪电+闷雷"], "推镜 + 冷调悬疑LUT + 分形闪电特效 + 雷雨闷雷底噪"),
        "broll_07_江南烟雨石桥流水空镜_16x9_6s.mp4": ("空镜 07：江南烟雨石桥流云（16:9 · 6s）", ["16:9 横屏", "视频号通用", "云雾+细雨"], "推镜 + 古风温润LUT + 流动白雾叠加 + 细雨环境音"),
        "broll_08_秋日红叶山谷溪流晨雾_16x9_6s.mp4": ("空镜 08：秋日红叶山谷溪流（16:9 · 6s）", ["16:9 横屏", "视频号通用", "光束+溪水"], "推镜 + 落日流金LUT + 丁达尔光束 + 潺潺溪流声"),
    }
    brolls = []
    for p in sorted(BROLL_DIR.glob("*.mp4")):
        title, tags, usage = broll_meta.get(p.name, (p.stem, ["动态空镜"], "即插即用动态自然空镜"))
        brolls.append(add_item(p, title, tags, usage, "video", {"aspect": "9/16" if "9x16" in p.name else "16/9"}))
    categories.append({"id": "brolls", "name": "动态自然空镜视频（无人物无人声）", "badge": f"{len(brolls)} 支", "items": brolls})

    # 2. Nature & Universal Empty Scenery AI Images (Pro Subagent Waves)
    by_fname = {row[1]: row for row in CATALOG}
    nat_items = []
    for p in sorted(IMG_NATURE.glob("*.png")):
        if p.name in by_fname:
            _, _, _, _, title, tags, usage, _ = by_fname[p.name]
            nat_items.append(add_item(p, title, tags, usage, "image"))
        else:
            nat_items.append(add_item(p, p.stem, ["自然风光", "通用空镜"], "无人物无文字通用高清底图", "image"))
    categories.append({"id": "nature", "name": "AI自然风光与通用空镜图（无人物）", "badge": f"{len(nat_items)} 张", "items": nat_items})

    # 3. Video Transitions (16 total)
    trans_meta = {
        "trans_01_胶片漏光烧灼闪白_LightLeakBurn_1080p60.mp4": ("转场 01：胶片漏光烧灼闪白（含音效）", ["1080p60", "混合模式: 滤色"], "跨在两段镜头接缝处，剪映混合模式选「滤色」"),
        "trans_02_赛博故障RGB撕裂_CyberGlitch_1080p60.mp4": ("转场 02：赛博故障 RGB 撕裂（含电流音）", ["1080p60", "混合模式: 滤色"], "科幻/悬疑/反转硬切神器，混合模式选「滤色/变亮」"),
        "trans_03_水墨晕染扩散遮罩_InkSpread_LumaMatte_1080p60.mp4": ("转场 03：水墨晕染扩散遮罩（Luma Matte）", ["1080p60", "亮度遮罩"], "纯黑渐变纯白水墨晕染，PR/AE 用轨道亮度遮罩切换古风镜头"),
        "trans_04_斜向极速光刃擦除_DiagonalWhipSlash_1080p60.mp4": ("转场 04：斜向极速光刃擦除（含挥动音）", ["1080p60", "混合模式: 滤色"], "快节奏卡点切镜，混合模式选「滤色」"),
        "trans_05_中心圆形虹膜开合_IrisZoomMatte_1080p60.mp4": ("转场 05：中心圆形虹膜开合（Luma Matte）", ["1080p60", "亮度遮罩"], "平滑贝塞尔圆形光圈开合遮罩，适合章节与主体聚焦"),
        "trans_06_百叶窗律动切片遮罩_VenetianSlatsMatte_1080p60.mp4": ("转场 06：百叶窗律动切片遮罩（Luma Matte）", ["1080p60", "亮度遮罩"], "8道斜切百叶窗节拍展开遮罩，适合商业/时尚快切"),
        "trans_07_云雾缭绕穿云遮罩_CloudMistWipe_LumaMatte_1080p60.mp4": ("转场 07：云雾缭绕穿云遮罩（Luma Matte）", ["1080p60", "风景航拍", "亮度遮罩"], "航拍与自然风景镜头穿云无缝切换遮罩"),
        "trans_08_极速水平甩镜模糊光流_WhipPanBlur_1080p60.mp4": ("转场 08：极速水平甩镜光流（含滑过音）", ["1080p60", "混合模式: 滤色"], "快节奏旅行/Vlog/踩点横移甩镜光流，混合模式选「滤色」"),
        "trans_09_中心冲击波扩散光环_ShockwaveRipple_1080p60.mp4": ("转场 09：中心冲击波能量光环（含重低音）", ["1080p60", "混合模式: 滤色"], "高燃卡点能量波纹扩散转场，混合模式选「滤色」"),
        "trans_10_菱形矩阵交错开合遮罩_DiamondGridMatte_1080p60.mp4": ("转场 10：菱形矩阵交错开合（Luma Matte）", ["1080p60", "几何遮罩"], "时尚商业、科技评测几何菱形逐格展开遮罩"),
        "trans_11_双向电影快门上下合拢_CinemaShutterMatte_1080p60.mp4": ("转场 11：双向电影快门开合（含快门音）", ["1080p60", "亮度遮罩"], "上下电影快门开合遮罩，自带清脆快门音效"),
        "trans_12_梦幻彩虹棱镜眩光扫掠_PrismFlareSweep_1080p60.mp4": ("转场 12：梦幻彩虹棱镜眩光（含风铃音）", ["1080p60", "混合模式: 滤色"], "唯美风光、情感治愈光学彩虹炫光扫屏，选「滤色」"),
        "trans_13_火焰灰烬燃烧推进转场_FireBurnEdge_1080p60.mp4": ("转场 13：火焰灰烬燃烧推进（含挥动音）", ["1080p60", "混合模式: 滤色"], "高燃剧情、战争/史诗切镜炙热火线，选「滤色」"),
        "trans_14_漩涡螺旋吸入遮罩_SpiralVortexMatte_1080p60.mp4": ("转场 14：漩涡螺旋吸入遮罩（Luma Matte）", ["1080p60", "亮度遮罩"], "时空穿越、回忆切入对数螺旋亮度遮罩"),
        "trans_15_老电视关机白线闪烁_CRTShutdownFlash_1080p60.mp4": ("转场 15：老电视关机白线闪断（含电流音）", ["1080p60", "混合模式: 滤色"], "复古/悬疑/故障切段 CRT 熄屏特效，选「滤色」"),
        "trans_16_液态水波纹荡漾扩散遮罩_LiquidRippleMatte_1080p60.mp4": ("转场 16：液态水波纹荡漾遮罩（Luma Matte）", ["1080p60", "亮度遮罩"], "同心水波有机荡漾遮罩，适合江南/海景/回忆转场"),
    }
    trans_items = []
    for p in sorted(TRANS_DIR.glob("*.mp4")):
        title, tags, usage = trans_meta.get(p.name, (p.stem, ["1080p60"], "通用视频转场"))
        trans_items.append(add_item(p, title, tags, usage, "video"))
    categories.append({"id": "transitions", "name": "60fps 通用视频转场", "badge": f"{len(trans_items)} 款", "items": trans_items})

    # 4. Animations & Weather VFX Overlays (16 total)
    anim_meta = {
        "anim_01_电影级321倒计时开场_Countdown3s_1080p60.mp4": ("动画 01：电影级 3-2-1 雷达倒计时（含音效）", ["16:9 1080p60", "通用片头"], "高能预告片头或章节切换倒计时", None),
        "anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4": ("动画 02：9:16 流光金色粒子上升氛围", ["9:16 1080p60", "混合模式: 滤色"], "叠在风光/古风/情感竖屏画面上，设「滤色」", None),
        "anim_03_赛博数字雨霓虹光斑_CyberMatrixHud_9x16_5s.mp4": ("动画 03：9:16 赛博数字雨与科技瞄准框", ["9:16 1080p60", "混合模式: 滤色"], "叠在 AI/科技竖屏画面上，设「滤色」", None),
        "anim_04_老电影胶片颗粒划痕框_VintageFilmOverlay_16x9_5s.mp4": ("动画 04：16:9 老电影银盐颗粒划痕画框", ["16:9 1080p60", "混合模式: 滤色"], "回忆杀、历史/人文中视频一键胶片质感", None),
        "anim_05_点赞关注三连动态贴纸_绿幕抠图_16x9_3s.mp4": ("动画 05：点赞收藏关注动态贴纸（绿幕+WebM）", ["16:9 1080p60", "绿幕色度抠图", "附透明WebM"], "剪映色度抠图去绿；支持 Alpha 软件可直用 WebM", "04_animations_动画特效/anim_05_点赞关注三连动态贴纸_透明通道_16x9_3s.webm"),
        "anim_06_音频律动频谱波形条_黑底滤色_16x9_5s.mp4": ("动画 06：音频律动镜像频谱波形条", ["16:9 1080p60", "混合模式: 滤色"], "播客切片、音乐电台与金句卡氛围组件", None),
        "anim_07_真实斜风细雨雨丝叠加层_RainStreaks_9x16_5s.mp4": ("动画 07：9:16 真实斜风细雨雨丝叠加层", ["9:16 1080p60", "天气特效", "混合模式: 滤色"], "叠在任意静态或动态室外画面上设「滤色」，立刻下雨", None),
        "anim_08_唯美漫天飘雪景深雪花_SnowfallBokeh_9x16_5s.mp4": ("动画 08：9:16 唯美漫天飘雪景深雪花", ["9:16 1080p60", "天气特效", "混合模式: 滤色"], "前景大雪片虚化 + 中景飘雪，设「滤色」", None),
        "anim_09_古风粉色樱花花瓣飘落_FallingPetals_9x16_5s.mp4": ("动画 09：9:16 粉色樱花花瓣飘落（含透明WebM）", ["9:16 1080p60", "天气特效", "附透明WebM"], "春日、古风唯美花瓣飘落；MP4 设滤色，WebM 自带透明底", "04_animations_动画特效/anim_09_古风粉色樱花花瓣飘落_透明通道_9x16_5s.webm"),
        "anim_10_电影感丁达尔金色体积光束_GodRaysSunbeams_16x9_5s.mp4": ("动画 10：16:9 丁达尔金色体积光束", ["16:9 1080p60", "光效氛围", "混合模式: 滤色"], "森林、室内窗户、航拍云海叠加「滤色」增强层次感", None),
        "anim_11_地面缭绕流动白雾云烟_RollingFogMist_16x9_5s.mp4": ("动画 11：16:9 地面缭绕流动白雾云烟", ["16:9 1080p60", "天气特效", "混合模式: 滤色"], "山谷、湖面、古风庭院底部叠加流动仙气云雾", None),
        "anim_12_战场篝火火星余烬飞舞_FireSparksEmbers_9x16_5s.mp4": ("动画 12：9:16 战场篝火火星余烬飞舞", ["9:16 1080p60", "火焰特效", "混合模式: 滤色"], "高燃场面、火山/壁炉/动作片叠加「滤色」", None),
        "anim_13_宽银幕蓝金变形镜头光晕_AnamorphicLensFlare_16x9_5s.mp4": ("动画 13：16:9 宽银幕蓝金变形镜头光晕", ["16:9 1080p60", "电影光学", "混合模式: 滤色"], "科幻大片与高级商业片横向拉丝光晕，设「滤色」", None),
        "anim_14_漫画热血四周白色冲击速度线_AnimeSpeedLines_9x16_4s.mp4": ("动画 14：9:16 漫画四周白色冲击速度线", ["9:16 1080p60", "情绪爆发", "混合模式: 滤色"], "震惊、冲刺、反转瞬间叠在画面上方拉满冲击力", None),
        "anim_15_章节阅读发光进度条_绿幕抠图_16x9_5s.mp4": ("动画 15：16:9 发光章节进度条（绿幕+透明WebM）", ["16:9 1080p60", "绿幕色度抠图", "附透明WebM"], "视频号中视频底部阅读进度指示条，提升完播率", "04_animations_动画特效/anim_15_章节阅读发光进度条_透明通道_16x9_5s.webm"),
        "anim_16_雷电交加分形闪电劈落_LightningBolts_9x16_3s.mp4": ("动画 16：9:16 分形闪电劈落（含雷击音）", ["9:16 1080p60", "天气特效", "混合模式: 滤色"], "雷雨夜戏、仙侠渡劫、剧情爆发叠加「滤色」", None),
    }
    anim_items = []
    for p in sorted(ANIM_DIR.glob("*.mp4")):
        title, tags, usage, webm = anim_meta.get(p.name, (p.stem, ["1080p60"], "通用动画特效", None))
        extra = {"aspect": "9/16" if "9x16" in p.name else "16/9"}
        if webm and (ROOT / webm).exists():
            extra["alpha_webm"] = webm
        anim_items.append(add_item(p, title, tags, usage, "video", extra))
    categories.append({"id": "animations", "name": "60fps 天气光效与动画特效", "badge": f"{len(anim_items)} 款", "items": anim_items})

    # 5. Universal Non-Vocal Audio (10 BGM + 8 Nature Ambience + 22 SFX)
    audio_items = []
    bgm_desc = {
        "bgm_01": ("BGM 01：短剧悬疑反转心跳（120 BPM · 纯音乐）", ["纯音乐BGM", "悬疑反转"]),
        "bgm_02": ("BGM 02：视频号温暖叙事电钢弦乐（90 BPM · 纯音乐）", ["纯音乐BGM", "温暖叙事"]),
        "bgm_03": ("BGM 03：抖音国风电音卡点（128 BPM · 纯音乐）", ["纯音乐BGM", "国风卡点"]),
        "bgm_04": ("BGM 04：科技商业快节奏律动（124 BPM · 纯音乐）", ["纯音乐BGM", "科技商业"]),
        "bgm_05": ("BGM 05：空灵自然治愈钢琴环境曲（76 BPM · 纯音乐）", ["纯音乐BGM", "自然治愈"]),
        "bgm_06": ("BGM 06：宏大史诗航拍弦乐战鼓（110 BPM · 纯音乐）", ["纯音乐BGM", "史诗航拍"]),
        "bgm_07": ("BGM 07：轻松慵懒咖啡馆 Lo-Fi 律动（84 BPM · 纯音乐）", ["纯音乐BGM", "Vlog/生活"]),
        "bgm_08": ("BGM 08：赛博暗夜合成器电音驱动（132 BPM · 纯音乐）", ["纯音乐BGM", "赛博夜景"]),
        "bgm_09": ("BGM 09：古风悠远竹箫空山意境（72 BPM · 纯音乐）", ["纯音乐BGM", "古风山水"]),
        "bgm_10": ("BGM 10：轻快生活综艺拨弦律动（118 BPM · 纯音乐）", ["纯音乐BGM", "轻快生活"]),
    }
    for p in sorted(BGM_DIR.glob("*.mp3")):
        prefix = p.name[:6]
        title, tags = bgm_desc.get(prefix, (p.stem, ["纯音乐BGM"]))
        wav_rel = p.with_suffix(".wav").relative_to(ROOT).as_posix()
        audio_items.append(add_item(p, title, tags, "100% 原创无版权无人声纯音乐，附 48kHz 无损 .wav", "audio", {"wav_path": wav_rel}))

    for p in sorted(AMB_DIR.glob("*.wav")):
        clean_title = "自然环境底噪：" + p.stem.split("_", 2)[2].replace("_10s", "") + "（10s 立体声）"
        audio_items.append(add_item(p, clean_title, ["自然环境音", "48kHz WAV", "无人物底噪"], "铺在 AI 自然空镜或室外镜头底层，瞬间提升沉浸真实感", "audio"))

    for p in sorted(SFX_DIR.glob("*.wav")):
        parts = p.stem.split("_")
        cn = parts[2] if len(parts) >= 3 else p.stem
        audio_items.append(add_item(p, f"剪辑音效 {parts[1]}：{cn}", ["通用音效SFX", "48kHz WAV", "无人声"], "剪映/PR 高频卡点、转场与拟音直接拖入使用", "audio"))

    categories.append({"id": "audio", "name": "纯音乐 BGM / 自然环境底噪 / 音效（零人声）", "badge": f"{len(audio_items)} 条", "items": audio_items})

    # 6. Transparent PNG Overlays (18 total, prioritizing text-free universal overlays first)
    overlay_items = []
    for p in sorted(IMG_UI.glob("*.png"), reverse=True):
        parts = p.stem.split("_")
        num = parts[1] if len(parts) > 1 else ""
        cn = parts[2] if len(parts) > 2 else p.stem
        is_blank = int(num) >= 9 if num.isdigit() else False
        tags = ["透明PNG", "无字通用万能版"] if is_blank else ["透明PNG", "短剧/视频号包装"]
        usage = "原生 RGBA 透明通道，无固定文案，拖入剪映叠加任意文字或画面" if is_blank else "原生 RGBA 透明通道，直接拖入画中画上层轨道"
        overlay_items.append(add_item(p, f"透明贴纸/遮罩 {num}：{cn}", tags, usage, "overlay"))
    categories.append({"id": "overlays", "name": "透明 PNG 遮罩 / 框线 / 空白字幕底板", "badge": f"{len(overlay_items)} 张", "items": overlay_items})

    # 7. 3D Models (10 total)
    model_items = []
    for glb in sorted(MODEL_DIR.glob("*.glb")):
        stem = glb.stem
        parts = stem.split("_")
        num = parts[1] if len(parts) > 1 else ""
        cn = parts[2] if len(parts) > 2 else stem
        model_items.append(
            add_item(
                glb,
                f"3D 模型 {num}：{cn}",
                ["glTF 2.0 (.glb)", "OBJ/MTL", "无人物通用道具"],
                "兼容 Blender / C4D / Three.js / AE，支持点击 360° 实时拖拽查看",
                "model3d",
                {
                    "obj_path": f"05_3d_models_3D模型/{stem}.obj",
                    "mtl_path": f"05_3d_models_3D模型/{stem}.mtl",
                    "preview_png": f"05_3d_models_3D模型/{stem}_preview.png",
                },
            )
        )
    categories.append({"id": "models3d", "name": "通用 3D 模型（可 360° 交互旋转）", "badge": f"{len(model_items)} 套", "items": model_items})

    # 8. LUTs (10) & Templates (2)
    lut_doc_items = []
    for p in sorted(LUT_DIR.glob("*.cube")):
        parts = p.stem.split("_")
        num = parts[1] if len(parts) > 1 else ""
        cn = parts[2] if len(parts) > 2 else p.stem
        lut_doc_items.append(add_item(p, f"电影调色 LUT {num}：{cn}", ["33×33×33 .cube", "剪映/PR/达芬奇"], "剪映「调节 -> LUT -> 导入」，推荐强度 50%–75%", "lut"))
    for p in sorted(TPL_DIR.glob("*.md")):
        lut_doc_items.append(add_item(p, f"实战模板：{p.stem}", ["Markdown", "分镜与剪辑SOP"], "点击在线查看或复制提示词与剪辑参数表", "doc"))
    categories.append({"id": "luts_docs", "name": "电影感调色 LUT（10款）与脚本手册", "badge": f"{len(lut_doc_items)} 份", "items": lut_doc_items})

    # 9. V1 Archive (V1 Scenes, Demos & VO kept separately so V2 stays strictly non-human/non-vocal)
    v1_items = []
    for p in sorted(DEMO_DIR.glob("*.mp4")):
        v1_items.append(add_item(p, f"V1 样片：{p.stem}", ["V1 演示样片"], "首轮全流程合成演示成片", "video", {"aspect": "9/16" if "9x16" in p.name else "16/9"}))
    for p in sorted(IMG_SCENES.glob("*.png")) + sorted(IMG_CHARS.glob("*.png")):
        v1_items.append(add_item(p, f"V1 底图：{p.stem}", ["V1 首轮生成"], "首轮场景/角色/道具参考图", "image"))
    for p in sorted(VO_DIR.glob("*.mp3")):
        v1_items.append(add_item(p, f"V1 配音示例：{p.stem}", ["V1 人声示例"], "首轮中文配音钩子参考", "audio"))
    categories.append({"id": "v1_archive", "name": "V1 首轮场景 / 样片归档", "badge": f"{len(v1_items)} 项", "items": v1_items})

    manifest = {
        "title": "AI短剧 · 抖音短视频 · 微信视频号 通用全品类创作素材库（V2 扩充版）",
        "generated_at": "2026-12-10",
        "root": str(ROOT),
        "summary": {
            "total_categories": len(categories),
            "demos": len(brolls) + len(list(DEMO_DIR.glob("*.mp4"))),
            "ai_images": len(nat_items) + len(list(IMG_SCENES.glob("*.png"))) + len(list(IMG_CHARS.glob("*.png"))),
            "nature_images": len(nat_items),
            "ui_overlays": len(overlay_items),
            "audio_items": len(audio_items),
            "transitions": len(trans_items),
            "animations": len(anim_items),
            "models_3d": len(model_items),
            "luts": len(list(LUT_DIR.glob("*.cube"))),
            "templates": len(list(TPL_DIR.glob("*.md"))),
            "broll_videos": len(brolls),
        },
        "categories": categories,
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Rebuilt manifest.json ({len(nat_items)} nature AI images, {len(brolls)} B-rolls, {len(audio_items)} non-vocal audio, {len(trans_items)} transitions, {len(anim_items)} anims, {len(model_items)} 3D models).")
    return manifest


def build_v2_overview_snapshot() -> None:
    """Create a 1920x1080 V2 universal nature & 3D contact sheet in workspace + devgate /_builds/."""
    out_paths = [
        ROOT / "preview_hub" / "overview.png",
        Path("/Users/sbraveyoung/.local-preview/builds/ai-video-assets/overview.png"),
    ]
    w, h = 1920, 1080
    canvas = Image.new("RGB", (w, h), (10, 13, 21))
    d = ImageDraw.Draw(canvas)
    f_title = ImageFont.truetype(FONT_HEITI, 42)
    f_sub = ImageFont.truetype(FONT_HIRAGINO, 23)
    f_cap = ImageFont.truetype(FONT_HIRAGINO, 19)

    nat_imgs = sorted(IMG_NATURE.glob("*.png"))
    d.text((50, 30), "通用无人物/无人声 AI 视频创作资产库（V2 扩充总览）", font=f_title, fill=(246, 248, 255))
    d.text(
        (50, 86),
        f"{len(nat_imgs)} 张 AI 自然风光/通用空镜 + 8 支动态自然空镜视频 + 16 款 60fps 转场 + 16 款天气/光效动画 + 40 条无版权纯音频 + 10 套 3D 模型 + 10 款 LUT",
        font=f_sub,
        fill=(136, 214, 248),
    )

    # Select 12 representative non-human tiles (8 nature + 4 new 3D models)
    step = max(1, len(nat_imgs) // 8)
    chosen_nat = nat_imgs[::step][:8]
    tiles = [(p, "自然空镜 · " + p.stem.split("_")[2][:9]) for p in chosen_nat]
    for stem, lbl in [
        ("model_06_悬浮仙山云岛微缩底座_FloatingIslandPlinth", "3D · 悬浮仙山云岛"),
        ("model_07_时光流逝复古沙漏道具_VintageHourglass", "3D · 复古沙漏"),
        ("model_09_科幻时空传送星门环_SciFiPortalGate", "3D · 科幻传送星门"),
        ("model_10_低多边形松林雪山微缩景观_LowPolyAlpinePeak", "3D · 雪山松林微缩"),
    ]:
        p = MODEL_DIR / f"{stem}_preview.png"
        if p.exists():
            tiles.append((p, lbl))

    cols, rows = 4, 3
    pad_x, pad_y = 50, 140
    gap_x, gap_y = 22, 22
    tw = (w - pad_x * 2 - gap_x * (cols - 1)) // cols
    th = (h - pad_y - 38 - gap_y * (rows - 1)) // rows

    for idx, (img_p, label) in enumerate(tiles[:12]):
        r, c = divmod(idx, cols)
        x0 = pad_x + c * (tw + gap_x)
        y0 = pad_y + r * (th + gap_y)
        im = ImageOps.fit(Image.open(img_p).convert("RGB"), (tw, th - 32), Image.Resampling.LANCZOS)
        canvas.paste(im, (x0, y0))
        d.rectangle((x0, y0 + th - 32, x0 + tw, y0 + th), fill=(18, 24, 38))
        d.rectangle((x0, y0, x0 + tw, y0 + th), outline=(56, 78, 114), width=2)
        d.text((x0 + 10, y0 + th - 27), label, font=f_cap, fill=(224, 236, 252))

    for out_p in out_paths:
        out_p.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(out_p, format="PNG", optimize=True)
        print(f"[OK] Updated overview snapshot -> {out_p}")


def update_readme(manifest: dict) -> None:
    s = manifest["summary"]
    readme = f"""# AI短剧 · 抖音短视频 · 微信视频号 通用全品类创作素材库（V2 扩充版）

本素材库定位为 **高复用、零版权隐患、避开固定人像与人声束缚** 的视频后期与 AI 空镜百宝箱，全面兼容 **剪映（CapCut） / Premiere Pro / Final Cut Pro / DaVinci Resolve / Blender / Three.js / Seedance / MiniMax H3 / ComfyUI**。

## 全量资产统计

| 分类目录 | 数量 | 核心亮点 |
|---|---|---|
| `01_images_图片素材/nature_scenery_自然风光与通用空镜/` | **{s['nature_images']} 张** | 纯自然奇观、四季风光、天气氛围、无人建筑空镜与微距纹理（精确 1080×1920 与 1920×1080 PNG，严格无人物无水印） |
| `01_images_图片素材/overlays_UI贴纸与字幕条_透明PNG/` | **{s['ui_overlays']} 张** | 含 10 张全新无固定文案万能透明贴纸/分屏遮罩/暗角/防撞字幕底板/弹幕气泡套版（真 RGBA 透明通道） |
| `02_audio_音频素材/bgm_背景音乐/` | **10 首**（WAV+MP3） | 覆盖悬疑、温暖叙事、国风、科技、自然治愈钢琴、史诗航拍战鼓、Lo-Fi 咖啡馆、赛博电音、空山竹箫、轻快生活（100% 无人声纯音乐） |
| `02_audio_音频素材/ambience_自然环境底噪/` | **8 条**（10s WAV） | 山林鸟鸣、温柔细雨、海岸浪花、篝火噼啪、雷雨闷雷、高山寒风、山涧溪流、夏夜虫鸣（专为无声 AI 空镜补足沉浸底噪） |
| `02_audio_音频素材/sfx_高频音效/` | **22 款**（48kHz WAV） | 冲击低音、甩镜挥动、情绪拉升、刀剑出鞘、空谷水滴、玻璃碎裂、胶片放映机、时钟滴答、仙侠风铃、科幻 HUD、重锤定音、倒带急停等 |
| `03_transitions_视频转场/` | **{s['transitions']} 款**（1080p60） | 穿云遮罩、水墨晕染、水平甩镜、能量冲击波、彩虹棱镜、火焰燃烧、菱形矩阵、电影快门、漩涡螺旋、水波纹、漏光闪白、赛博 RGB 故障等 |
| `04_animations_动画特效/` | **{s['animations']} 款**（60fps + 透明 WebM） | 斜风细雨、漫天飘雪、樱花花瓣飘落、丁达尔体积光束、地面流动白雾、火星余烬、变形镜头光晕、漫画冲击速度线、发光进度条、分形闪电等 |
| `05_3d_models_3D模型/` | **{s['models_3d']} 套**（`.glb`+`.obj`+预览图） | 悬浮仙山云岛、复古沙漏、鎏金宝箱、科幻星门、雪山松林微缩景观、黄金奖牌盾、仙侠灵石水晶、赛博能量核心、极简展台、复古场记板 |
| `06_luts_and_templates_调色预设与分镜脚本/` | **{s['luts']} 款 `.cube` + 2 份手册** | 覆盖青橙电影、古风胶片、悬疑冷调、通透人像、落日流金、苍翠雨林、赛博霓虹、清澈蓝天、柯达 2383 暖调胶片、雪山冰川清冷极境 |
| `08_broll_videos_动态自然空镜视频/` | **{s['broll_videos']} 支**（1080p 6s） | AI 自然底图 + 运镜 + 专属 LUT + 天气光效叠加 + 立体声自然环境底噪，无人物无人声，拖入时间线即可直接当空镜 B-Roll |
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    print("[OK] Updated README.md")


def main() -> None:
    # Delegated to the non-destructive 17-category manifest/gallery builder (never overwrites 08_ B-rolls).
    from build_final_manifest_and_gallery import main as build_final_main
    build_final_main()


if __name__ == "__main__":
    main()
