#!/usr/bin/env python3
"""Assemble 2 showcase demo videos combining all asset categories, plus generate manifest.json, README.md, and overview contact sheet."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
IMG_SCENES = ROOT / "01_images_图片素材" / "scenes_AI场景底图"
IMG_CHARS = ROOT / "01_images_图片素材" / "characters_props_角色与道具参考"
IMG_UI = ROOT / "01_images_图片素材" / "overlays_UI贴纸与字幕条_透明PNG"
BGM_DIR = ROOT / "02_audio_音频素材" / "bgm_背景音乐"
SFX_DIR = ROOT / "02_audio_音频素材" / "sfx_高频音效"
VO_DIR = ROOT / "02_audio_音频素材" / "vo_配音钩子模板"
TRANS_DIR = ROOT / "03_transitions_视频转场"
ANIM_DIR = ROOT / "04_animations_动画特效"
MODEL_DIR = ROOT / "05_3d_models_3D模型"
LUT_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "luts_电影感调色CUBE"
TPL_DIR = ROOT / "06_luts_and_templates_调色预设与分镜脚本" / "templates_爆款分镜与提示词模板"
DEMO_DIR = ROOT / "07_showcase_demo_成片样片"

FONT_HEITI = "/System/Library/Fonts/STHeiti Medium.ttc"
FONT_HIRAGINO = "/System/Library/Fonts/Hiragino Sans GB.ttc"


def ffprobe_info(path: Path) -> dict:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)


def build_demo_01_short_drama_9x16() -> None:
    """8-second 1080x1920 vertical short-drama teaser combining AI scenes, LUT, golden particles, light leak, UI badges, BGM, SFX & VO."""
    out = DEMO_DIR / "demo_01_短剧开场高能样片_9x16_8s.mp4"
    shot1_img = IMG_SCENES / "scene_01_霸总顶层落地窗夜景_9x16.png"
    shot2_img = IMG_CHARS / "char_01_都市冷峻男主定妆半身_9x16.png"
    particles = ANIM_DIR / "anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4"
    light_leak = TRANS_DIR / "trans_01_胶片漏光烧灼闪白_LightLeakBurn_1080p60.mp4"
    badge_ui = IMG_UI / "ui_05_短剧角标_热播短剧高能剧情_640x220.png"
    tbc_ui = IMG_UI / "ui_06_短剧悬念印章_未完待续_840x360.png"
    lut1 = LUT_DIR / "lut_01_都市短剧青橙电影感_TealAndOrange.cube"
    bgm1 = BGM_DIR / "bgm_01_短剧悬疑反转心跳_120bpm_16s.wav"
    sfx_boom = SFX_DIR / "sfx_01_重低音卡点冲击_CinematicBoom.wav"
    sfx_riser = SFX_DIR / "sfx_03_悬疑情绪拉升_TensionRiser_3s.wav"
    vo1 = VO_DIR / "vo_01_短剧开场黄金3秒钩子_男低音.mp3"

    # Escape path for ffmpeg lut3d filter
    lut_esc = str(lut1).replace("\\", "\\\\").replace(":", "\\:")

    filter_complex = (
        # Shot 1 (0..4.2s): Ken Burns push-in on CEO night penthouse + Teal&Orange LUT
        "[0:v]scale=1242:2208,zoompan=z='min(zoom+0.0011,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=126:s=1080x1920:fps=30,format=rgb24,"
        f"lut3d='{lut_esc}',format=yuv420p,setpts=PTS-STARTPTS[s1];"
        # Shot 2 (3.8..8.0s): Slow dramatic zoom on male lead portrait + Teal&Orange LUT
        "[1:v]scale=1242:2208,zoompan=z='min(zoom+0.0010,1.13)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=126:s=1080x1920:fps=30,format=rgb24,"
        f"lut3d='{lut_esc}',format=yuv420p,setpts=PTS-STARTPTS[s2];"
        # Crossfade shots cleanly around t=3.8s (duration 0.4s) -> total 8.0s
        "[s1][s2]xfade=transition=fade:duration=0.4:offset=3.8[base];"
        # Loop golden particles for 8s and blend via screen
        "[2:v]fps=30,stream_loop=-1,trim=duration=8.0,setpts=PTS-STARTPTS,format=gbrp[part];"
        "[base]format=gbrp[base_g];"
        "[base_g][part]blend=all_mode=screen:all_opacity=0.62,format=rgba[with_part];"
        # Rotate/scale light-leak transition to 1080x1920 and overlay via screen at t=3.4s..4.6s
        "[3:v]fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setpts=PTS-STARTPTS+3.4/TB,format=gbrp[ll];"
        "[with_part]format=gbrp[wp_g];"
        "[wp_g][ll]blend=all_mode=screen:all_opacity=0.92:eof_action=pass,format=rgba[with_ll];"
        # Overlay drama top-left badge (scaled slightly) from 0.2s..7.8s
        "[4:v]scale=440:-1,format=rgba[badge];"
        "[with_ll][badge]overlay=x=48:y=188:enable='between(t,0.2,7.8)'[v1];"
        # Overlay TBC dramatic stamp at bottom-center from 5.8s..8.0s
        "[5:v]scale=680:-1,format=rgba[tbc];"
        "[v1][tbc]overlay=x=(W-w)/2:y=1160:enable='between(t,5.8,8.0)',fade=t=in:st=0:d=0.35,fade=t=out:st=7.5:d=0.5,format=yuv420p[vout];"
        # Mix audio: suspense BGM (ducked) + opening boom + mid riser + voiceover hook
        "[6:a]atrim=0:8.0,afade=t=in:st=0:d=0.3,afade=t=out:st=7.0:d=1.0,volume=0.32[a_bgm];"
        "[7:a]volume=0.82[a_boom];"
        "[8:a]adelay=1400|1400,volume=0.45[a_riser];"
        "[9:a]adelay=350|350,volume=1.35[a_vo];"
        "[a_bgm][a_boom][a_riser][a_vo]amix=inputs=4:duration=first:normalize=0,alimiter=limit=0.92[aout]"
    )

    # Note: stream_loop is an input option, not a filter! So pass -stream_loop -1 before particles input.
    filter_complex = filter_complex.replace("stream_loop=-1,", "")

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
            "4.2",
            "-i",
            str(shot1_img),
            "-loop",
            "1",
            "-t",
            "4.2",
            "-i",
            str(shot2_img),
            "-stream_loop",
            "-1",
            "-i",
            str(particles),
            "-i",
            str(light_leak),
            "-i",
            str(badge_ui),
            "-i",
            str(tbc_ui),
            "-i",
            str(bgm1),
            "-i",
            str(sfx_boom),
            "-i",
            str(sfx_riser),
            "-i",
            str(vo1),
            "-filter_complex",
            filter_complex,
            "-map",
            "[vout]",
            "-map",
            "[aout]",
            "-t",
            "8.0",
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
            str(out),
        ],
        check=True,
    )
    print(f"[OK] {out.name} ({out.stat().st_size // 1024} KB)")


def build_demo_02_wechat_16x9() -> None:
    """6-second 1920x1080 WeChat Video Channels intro demo with editorial study scene, LUT, cinema bars, CTA bar, warm BGM & VO."""
    out = DEMO_DIR / "demo_02_视频号中视频片头样片_16x9_6s.mp4"
    scene5 = IMG_SCENES / "scene_05_质感书房知识博主背景_16x9.png"
    letterbox = IMG_UI / "ui_02_视频号电影感235遮幅黑边_1920x1080.png"
    cta_bar = IMG_UI / "ui_07_视频号中视频_点赞关注收藏三连条_1280x280.png"
    eq_anim = ANIM_DIR / "anim_06_音频律动频谱波形条_黑底滤色_16x9_5s.mp4"
    lut4 = LUT_DIR / "lut_04_视频号通透人像质感_CleanEditorialSkin.cube"
    bgm2 = BGM_DIR / "bgm_02_视频号温暖叙事电钢弦乐_90bpm_16s.wav"
    sfx_ding = SFX_DIR / "sfx_06_综艺叮咚提示_BrightDing.wav"
    vo3 = VO_DIR / "vo_03_视频号深度中视频开场_沉稳男声.mp3"

    lut_esc = str(lut4).replace("\\", "\\\\").replace(":", "\\:")

    filter_complex = (
        "[0:v]scale=2208:1242,zoompan=z='min(zoom+0.0008,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=180:s=1920x1080:fps=30,format=rgb24,"
        f"lut3d='{lut_esc}',format=gbrp[bg];"
        # Screen-blend subtle audio spectrum wave at bottom middle
        "[3:v]fps=30,trim=duration=6.0,setpts=PTS-STARTPTS,scale=1920:1080,format=gbrp[eq];"
        "[bg][eq]blend=all_mode=screen:all_opacity=0.45,format=rgba[with_eq];"
        # 2.35:1 cinema letterbox bars
        "[1:v]format=rgba[lb];"
        "[with_eq][lb]overlay=0:0[with_lb];"
        # CTA bar in last 2.4s
        "[2:v]scale=820:-1,format=rgba[cta];"
        "[with_lb][cta]overlay=x=(W-w)/2:y=750:enable='between(t,3.4,5.9)',fade=t=in:st=0:d=0.4,fade=t=out:st=5.5:d=0.5,format=yuv420p[vout];"
        # Audio mix
        "[4:a]atrim=0:6.0,afade=t=in:st=0:d=0.35,afade=t=out:st=5.1:d=0.9,volume=0.32[a_bgm];"
        "[5:a]adelay=3400|3400,volume=0.65[a_ding];"
        "[6:a]adelay=250|250,volume=1.35[a_vo];"
        "[a_bgm][a_ding][a_vo]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.92[aout]"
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
            "6.0",
            "-i",
            str(scene5),
            "-i",
            str(letterbox),
            "-i",
            str(cta_bar),
            "-stream_loop",
            "-1",
            "-i",
            str(eq_anim),
            "-i",
            str(bgm2),
            "-i",
            str(sfx_ding),
            "-i",
            str(vo3),
            "-filter_complex",
            filter_complex,
            "-map",
            "[vout]",
            "-map",
            "[aout]",
            "-t",
            "6.0",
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
            str(out),
        ],
        check=True,
    )
    print(f"[OK] {out.name} ({out.stat().st_size // 1024} KB)")


def fmt_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def build_manifest() -> dict:
    categories: list[dict] = []

    def add_item(
        path: Path,
        title: str,
        tags: list[str],
        usage: str,
        kind: str,
        extra: dict | None = None,
    ) -> dict:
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

    # 1. Showcase demos
    demos = [
        add_item(
            DEMO_DIR / "demo_01_短剧开场高能样片_9x16_8s.mp4",
            "AI短剧开场高能样片（9:16 竖屏 · 8秒）",
            ["9:16 竖屏", "成片合成示例", "含配音/音效/LUT/粒子"],
            "实测验证：由本包霸总场景 + 男主定妆 + 青橙LUT + 金色粒子 + 漏光转场 + 角标印章 + 悬疑BGM + 黄金3秒配音一键合成。",
            "video",
            {"aspect": "9/16"},
        ),
        add_item(
            DEMO_DIR / "demo_02_视频号中视频片头样片_16x9_6s.mp4",
            "微信视频号中视频片头样片（16:9 横屏 · 6秒）",
            ["16:9 横屏", "视频号质感", "2.35遮幅 + 频谱"],
            "实测验证：由本包书房背景 + 通透人像LUT + 2.35:1电影遮幅 + 频谱波 + 三连引导条 + 温暖电钢BGM + 男声旁白合成。",
            "video",
            {"aspect": "16/9"},
        ),
    ]
    categories.append({"id": "demos", "name": "成片合成样片", "badge": f"{len(demos)} 支", "items": demos})

    # 2. AI Scenes & Character/Prop Images
    ai_imgs = [
        add_item(IMG_SCENES / "scene_01_霸总顶层落地窗夜景_9x16.png", "霸总顶层落地窗夜景（9:16）", ["AI短剧", "都市逆袭", "图生视频底图"], "适合都市霸总/商战短剧开场空镜或 I2V 推镜底图", "image"),
        add_item(IMG_SCENES / "scene_02_古风仙侠竹林庭院月夜_9x16.png", "古风仙侠竹林庭院月夜（9:16）", ["AI短剧", "古风仙侠", "月夜意境"], "适合古装仙侠/玄幻剧空镜与水墨转场衔接", "image"),
        add_item(IMG_SCENES / "scene_03_赛博霓虹雨夜暗巷_9x16.png", "赛博霓虹雨夜暗巷（9:16）", ["科幻悬疑", "赛博朋克", "雨夜反光"], "适合科幻短剧、AI趋势解读、故障转场段落", "image"),
        add_item(IMG_SCENES / "scene_04_悬疑审讯室冷调聚光_9x16.png", "悬疑审讯室冷调聚光（9:16）", ["悬疑犯罪", "情绪反转", "高反差"], "适合案件解说、悬疑短剧摊牌高潮戏", "image"),
        add_item(IMG_SCENES / "scene_05_质感书房知识博主背景_16x9.png", "质感书房知识博主背景（16:9）", ["微信视频号", "口播绿幕底图", "中视频"], "适合知识科普/商业财经视频号虚拟背景与片头", "image"),
        add_item(IMG_SCENES / "scene_06_极简电商产品展台光影_16x9.png", "极简电商产品展台光影（16:9）", ["电商带货", "产品展示", "极简光影"], "适合把抠图商品或 3D 产品摆放在中心展台合成广告", "image"),
        add_item(IMG_CHARS / "char_01_都市冷峻男主定妆半身_9x16.png", "都市冷峻男主定妆参考（9:16）", ["角色锁脸", "Ref2V参考图", "真人质感"], "可直接喂给 Seedance 2.0 / MiniMax H3 / Wan 2.5 做角色一致性生视频", "image"),
        add_item(IMG_CHARS / "prop_01_古风传世玉佩微距道具_1x1.png", "古风传世玉佩微距道具（1:1）", ["关键道具", "古风短剧", "微距特写"], "适合短剧身份反转信物特写或图生视频光效聚焦", "image"),
    ]
    categories.append({"id": "images", "name": "AI场景 / 角色 / 道具图", "badge": f"{len(ai_imgs)} 张", "items": ai_imgs})

    # 3. Transparent PNG UI Overlays
    overlays = [
        add_item(IMG_UI / "ui_01_抖音竖屏安全区参考网格_1080x1920.png", "抖音/短剧 9:16 安全区参考网格", ["透明PNG", "排版对齐辅助"], "放剪映顶层轨检查字幕不遮挡，导出前隐藏该轨", "overlay"),
        add_item(IMG_UI / "ui_02_视频号电影感235遮幅黑边_1920x1080.png", "视频号 2.35:1 电影感遮幅黑边", ["透明PNG", "16:9电影感"], "直接拖到 16:9 画面上层，瞬间呈现电影宽银幕黑边", "overlay"),
        add_item(IMG_UI / "ui_03_毛玻璃人物名片字幕条_金黑_1920x1080.png", "黑金毛玻璃人物名片字幕条（空白可填字）", ["透明PNG", "人物/章节条"], "左下角铭牌底板，在剪映叠加文字即可标人物或章节", "overlay"),
        add_item(IMG_UI / "ui_04_科技感霓虹字幕底板_青紫_1080x320.png", "科技感青紫霓虹字幕底板", ["透明PNG", "竖屏金句卡"], "放金句标题文字下方，提升抖音/AI科普信息密度", "overlay"),
        add_item(IMG_UI / "ui_05_短剧角标_热播短剧高能剧情_640x220.png", "短剧角标：热播短剧 · 高能反转", ["透明PNG", "短剧包装"], "放左上角或右上角，立刻建立爆款短剧视觉认知", "overlay"),
        add_item(IMG_UI / "ui_06_短剧悬念印章_未完待续_840x360.png", "短剧悬念印章：未完待续", ["透明PNG", "结尾留存钩子"], "短剧卡点停帧时弹出，配重低音冲击提升追更率", "overlay"),
        add_item(IMG_UI / "ui_07_视频号中视频_点赞关注收藏三连条_1280x280.png", "视频号点赞收藏关注三连引导条", ["透明PNG", "互动转化"], "中视频片尾或干货小结处淡入，引导点赞收藏关注", "overlay"),
        add_item(IMG_UI / "ui_08_高能预警红黄警示边框_1080x1920.png", "9:16 高能预警警示边框", ["透明PNG", "情绪高潮"], "剧情重大反转前叠在 9:16 画面上拉满紧张氛围", "overlay"),
    ]
    categories.append({"id": "overlays", "name": "透明PNG贴纸 / 边框 / 字幕条", "badge": f"{len(overlays)} 张", "items": overlays})

    # 4. Audio: BGM, SFX, VO
    audios = [
        add_item(BGM_DIR / "bgm_01_短剧悬疑反转心跳_120bpm_16s.mp3", "BGM 01：短剧悬疑反转心跳（120 BPM · 16s）", ["原创BGM", "悬疑反转", "可循环"], "另附无损 .wav 版本；适合摊牌、悬疑铺垫与反转段落", "audio", {"wav_path": "02_audio_音频素材/bgm_背景音乐/bgm_01_短剧悬疑反转心跳_120bpm_16s.wav"}),
        add_item(BGM_DIR / "bgm_02_视频号温暖叙事电钢弦乐_90bpm_16s.mp3", "BGM 02：视频号温暖叙事电钢弦乐（90 BPM · 16s）", ["原创BGM", "视频号口播", "可循环"], "另附无损 .wav 版本；不抢人声，适合深度观点与人物故事", "audio", {"wav_path": "02_audio_音频素材/bgm_背景音乐/bgm_02_视频号温暖叙事电钢弦乐_90bpm_16s.wav"}),
        add_item(BGM_DIR / "bgm_03_抖音国风电音卡点_128bpm_15s.mp3", "BGM 03：抖音国风电音卡点（128 BPM · 15s）", ["原创BGM", "国风古装", "卡点节奏"], "另附无损 .wav 版本；古筝拨弦 + 808 鼓点，适合变装/仙侠卡点", "audio", {"wav_path": "02_audio_音频素材/bgm_背景音乐/bgm_03_抖音国风电音卡点_128bpm_15s.wav"}),
        add_item(BGM_DIR / "bgm_04_科技商业快节奏律动_124bpm_16s.mp3", "BGM 04：科技商业快节奏律动（124 BPM · 16s）", ["原创BGM", "AI科技/商业", "可循环"], "另附无损 .wav 版本；适合效率工具、产品测评、商业分析", "audio", {"wav_path": "02_audio_音频素材/bgm_背景音乐/bgm_04_科技商业快节奏律动_124bpm_16s.wav"}),
        add_item(SFX_DIR / "sfx_01_重低音卡点冲击_CinematicBoom.wav", "音效 01：重低音卡点冲击（Boom）", ["48kHz WAV", "开场/大字卡点"], "黄金3秒开场、未完待续定格、重磅标题砸出", "audio"),
        add_item(SFX_DIR / "sfx_02_快速挥动转场_FastWhoosh.wav", "音效 02：快速挥动转场（Whoosh）", ["48kHz WAV", "镜头切换"], "搭配滑屏、甩镜、斜向光刃擦除转场", "audio"),
        add_item(SFX_DIR / "sfx_03_悬疑情绪拉升_TensionRiser_3s.wav", "音效 03：悬疑情绪拉升（3秒 Riser）", ["48kHz WAV", "反转前蓄力"], "放高潮或反转切点前 3 秒，尾部骤停衔接重音", "audio"),
        add_item(SFX_DIR / "sfx_04_反转震惊重音_DramaHit.wav", "音效 04：反转震惊重音（Drama Hit）", ["48kHz WAV", "打脸/惊愕"], "短剧真相揭晓、角色惊愕特写一击入魂", "audio"),
        add_item(SFX_DIR / "sfx_05_清脆气泡弹窗_PopBubble.wav", "音效 05：清脆气泡弹窗（Pop）", ["48kHz WAV", "贴纸/字幕弹出"], "花字、图标、评论截图弹出时的清脆气泡声", "audio"),
        add_item(SFX_DIR / "sfx_06_综艺叮咚提示_BrightDing.wav", "音效 06：综艺叮咚提示（Ding）", ["48kHz WAV", "干货重点"], "知识类视频划重点、三连按钮亮起提示音", "audio"),
        add_item(SFX_DIR / "sfx_07_数字故障电流_GlitchZap.wav", "音效 07：数字故障电流（Glitch）", ["48kHz WAV", "赛博故障"], "搭配赛博 RGB 故障转场或监控断讯特效", "audio"),
        add_item(SFX_DIR / "sfx_08_相机快门闪光_CameraShutter.wav", "音效 08：相机快门闪光（Shutter）", ["48kHz WAV", "人物定格出场"], "人物定妆照定格介绍、关键证据拍照特写", "audio"),
        add_item(SFX_DIR / "sfx_09_键盘打字字幕音_TypewriterTick_2s.wav", "音效 09：键盘打字字幕音（2秒）", ["48kHz WAV", "时间地点打字"], "黑底白字时间地点交代（如“三年后 · 顶层会议室”）", "audio"),
        add_item(SFX_DIR / "sfx_10_心跳加速悬念_HeartbeatTension_4s.wav", "音效 10：心跳加速悬念（4秒）", ["48kHz WAV", "紧张压迫"], "由慢变快的拟真双搏心跳，强化悬疑紧迫感", "audio"),
        add_item(VO_DIR / "vo_01_短剧开场黄金3秒钩子_男低音.mp3", "配音钩子 01：都市逆袭短剧男低音", ["神经网络中文配音", "男声"], "台词：“三年前他们把我赶出家门，三年后，全城首富跪在门外求我回去。”", "audio"),
        add_item(VO_DIR / "vo_02_悬疑短剧旁白引子_女声.mp3", "配音钩子 02：悬疑短剧女声旁白", ["神经网络中文配音", "女声"], "台词：“千万别眨眼，接下来这三十秒，藏着整部剧最可怕的真相。”", "audio"),
        add_item(VO_DIR / "vo_03_视频号深度中视频开场_沉稳男声.mp3", "配音钩子 03：视频号中视频沉稳开场", ["神经网络中文配音", "新闻质感男声"], "台词：“真正拉开人与人差距的，往往不是努力程度，而是你看懂底层逻辑的速度。”", "audio"),
        add_item(VO_DIR / "vo_04_短视频结尾互动引导_活力女声.mp3", "配音钩子 04：结尾三连引导女声", ["神经网络中文配音", "活力女声"], "台词：“觉得有用记得点赞收藏，关注我，下期带你解锁更多干货！”", "audio"),
    ]
    categories.append({"id": "audio", "name": "音频（BGM / 音效 / 中文配音）", "badge": f"{len(audios)} 条", "items": audios})

    # 5. Video Transitions
    transitions = [
        add_item(TRANS_DIR / "trans_01_胶片漏光烧灼闪白_LightLeakBurn_1080p60.mp4", "转场 01：胶片漏光烧灼闪白（含音效）", ["1080p60", "混合模式: 滤色"], "跨在两段镜头接缝处，剪映混合模式选「滤色」", "video"),
        add_item(TRANS_DIR / "trans_02_赛博故障RGB撕裂_CyberGlitch_1080p60.mp4", "转场 02：赛博故障 RGB 撕裂（含电流音）", ["1080p60", "混合模式: 滤色"], "科幻/悬疑/反转硬切神器，混合模式选「滤色/变亮」", "video"),
        add_item(TRANS_DIR / "trans_03_水墨晕染扩散遮罩_InkSpread_LumaMatte_1080p60.mp4", "转场 03：水墨晕染扩散遮罩（Luma Matte）", ["1080p60", "亮度遮罩"], "纯黑渐变纯白水墨晕染，PR/AE 用轨道亮度遮罩切换古风镜头", "video"),
        add_item(TRANS_DIR / "trans_04_斜向极速光刃擦除_DiagonalWhipSlash_1080p60.mp4", "转场 04：斜向极速光刃擦除（含挥动音）", ["1080p60", "混合模式: 滤色"], "快节奏卡点切镜，混合模式选「滤色」", "video"),
        add_item(TRANS_DIR / "trans_05_中心圆形虹膜开合_IrisZoomMatte_1080p60.mp4", "转场 05：中心圆形虹膜开合（Luma Matte）", ["1080p60", "亮度遮罩"], "平滑贝塞尔圆形光圈开合遮罩，适合章节与人物聚焦", "video"),
        add_item(TRANS_DIR / "trans_06_百叶窗律动切片遮罩_VenetianSlatsMatte_1080p60.mp4", "转场 06：百叶窗律动切片遮罩（Luma Matte）", ["1080p60", "亮度遮罩"], "8道斜切百叶窗节拍展开遮罩，适合商业/时尚快切", "video"),
    ]
    categories.append({"id": "transitions", "name": "60fps 视频转场素材", "badge": f"{len(transitions)} 款", "items": transitions})

    # 6. Animations & VFX
    anims = [
        add_item(ANIM_DIR / "anim_01_电影级321倒计时开场_Countdown3s_1080p60.mp4", "动画 01：电影级 3-2-1 雷达倒计时（含音效）", ["16:9 1080p60", "开场片头"], "直接用作高能预告片头或章节切换倒计时", "video"),
        add_item(ANIM_DIR / "anim_02_流光金色粒子上升氛围_GoldenParticles_9x16_5s.mp4", "动画 02：9:16 流光金色粒子上升氛围", ["9:16 1080p60", "混合模式: 滤色"], "叠在古风/霸总/情感竖屏画面上，设「滤色」瞬间高级", "video", {"aspect": "9/16"}),
        add_item(ANIM_DIR / "anim_03_赛博数字雨霓虹光斑_CyberMatrixHud_9x16_5s.mp4", "动画 03：9:16 赛博数字雨与科技 HUD 瞄准框", ["9:16 1080p60", "混合模式: 滤色"], "叠在 AI/科技/科幻竖屏画面上，设「滤色」增强未来感", "video", {"aspect": "9/16"}),
        add_item(ANIM_DIR / "anim_04_老电影胶片颗粒划痕框_VintageFilmOverlay_16x9_5s.mp4", "动画 04：16:9 老电影银盐颗粒与划痕画框", ["16:9 1080p60", "混合模式: 滤色"], "短剧回忆杀、历史/人文视频号一键赋予胶片年代感", "video"),
        add_item(
            ANIM_DIR / "anim_05_点赞关注三连动态贴纸_绿幕抠图_16x9_3s.mp4",
            "动画 05：点赞收藏关注动态贴纸（绿幕 + Alpha WebM）",
            ["16:9 1080p60", "绿幕色度抠图", "附透明WebM"],
            "剪映用「色度抠图」吸取纯绿底色；网页/OBS 可直用同名 .webm 真透明版",
            "video",
            {"alpha_webm": "04_animations_动画特效/anim_05_点赞关注三连动态贴纸_透明通道_16x9_3s.webm"},
        ),
        add_item(ANIM_DIR / "anim_06_音频律动频谱波形条_黑底滤色_16x9_5s.mp4", "动画 06：音频律动镜像频谱波形条", ["16:9 1080p60", "混合模式: 滤色"], "口播旁白、播客切片与金句卡片最佳氛围组件", "video"),
    ]
    categories.append({"id": "animations", "name": "60fps 动画特效叠加层", "badge": f"{len(anims)} 款", "items": anims})

    # 7. 3D Models
    model_specs = [
        ("model_01_短视频黄金播放奖牌盾_PlayButtonTrophy", "3D 模型 01：短视频黄金播放奖牌盾", ["glTF 2.0 (.glb)", "OBJ/MTL", "PBR金属"], "适合频道片头、涨粉里程碑、电商荣誉展示"),
        ("model_02_古风仙侠灵石法宝水晶_XianxiaCrystalRelic", "3D 模型 02：古风仙侠灵石法宝水晶", ["glTF 2.0 (.glb)", "OBJ/MTL", "仙侠道具"], "适合古风仙侠短剧法宝升空、阵法旋转 3D 合成"),
        ("model_03_赛博全息能量核心魔方_CyberEnergyCore", "3D 模型 03：赛博全息能量核心魔方", ["glTF 2.0 (.glb)", "OBJ/MTL", "科幻AI"], "适合 AI 科普片头、算力核心可视化 3D 动效"),
        ("model_04_电商极简多阶产品展台_ProductPodiumStage", "3D 模型 04：电商极简多阶产品展台", ["glTF 2.0 (.glb)", "OBJ/MTL", "产品场景"], "拖入 Blender/C4D 放上任意商品即可快速出商业级展台大片"),
        ("model_05_短剧复古场记板道具_CinemaClapperboard", "3D 模型 05：短剧复古电影场记板", ["glTF 2.0 (.glb)", "OBJ/MTL", "影视道具"], "适合幕后花絮、剧集开场打板转场 3D 动效"),
    ]
    models = []
    for stem, title, tags, usage in model_specs:
        glb = MODEL_DIR / f"{stem}.glb"
        models.append(
            add_item(
                glb,
                title,
                tags,
                usage,
                "model3d",
                {
                    "obj_path": f"05_3d_models_3D模型/{stem}.obj",
                    "mtl_path": f"05_3d_models_3D模型/{stem}.mtl",
                    "preview_png": f"05_3d_models_3D模型/{stem}_preview.png",
                },
            )
        )
    categories.append({"id": "models3d", "name": "3D 模型（可360°交互旋转）", "badge": f"{len(models)} 套", "items": models})

    # 8. LUTs & Templates
    luts_tpls = [
        add_item(LUT_DIR / "lut_01_都市短剧青橙电影感_TealAndOrange.cube", "3D LUT 01：都市短剧青橙电影感", ["33×33×33 .cube", "剪映/PR/达芬奇"], "暗部高级青蓝 + 高光肤色暖金，短剧爆款质感", "lut"),
        add_item(LUT_DIR / "lut_02_古风仙侠温润胶片_GuofengWarmJade.cube", "3D LUT 02：古风仙侠温润胶片", ["33×33×33 .cube", "古风质感"], "柔和暗部胶片感 + 翠绿竹影与暖烛光色彩分离", "lut"),
        add_item(LUT_DIR / "lut_03_悬疑冷调高反差_ThrillerColdNoir.cube", "3D LUT 03：悬疑冷调高反差", ["33×33×33 .cube", "悬疑犯罪"], "低饱和硬朗反差 + 冷钢蓝阴影，适合审讯/悬疑/反转", "lut"),
        add_item(LUT_DIR / "lut_04_视频号通透人像质感_CleanEditorialSkin.cube", "3D LUT 04：视频号通透人像质感", ["33×33×33 .cube", "口播/中视频"], "干净通透白平衡 + 肤色自然提亮，适配知识博主口播", "lut"),
        add_item(TPL_DIR / "template_01_AI短剧黄金前3秒与反转分镜表.md", "分镜模板 01：AI短剧黄金3秒与反转分镜表", ["Markdown", "AI生视频Prompt"], "含都市逆袭 & 古风仙侠 6 镜分镜及 Seedance/H3 提示词", "doc"),
        add_item(TPL_DIR / "template_02_抖音短视频与微信视频号中视频脚本结构库.md", "脚本手册 02：抖音 & 视频号结构与剪映速查", ["Markdown", "剪辑SOP"], "抖音15-45s节奏公式、视频号四段式留存结构与混合模式表", "doc"),
    ]
    categories.append({"id": "luts_docs", "name": "电影感调色 LUT 与分镜脚本模板", "badge": f"{len(luts_tpls)} 份", "items": luts_tpls})

    manifest = {
        "title": "AI短剧 · 抖音短视频 · 微信视频号 全品类创作素材库",
        "generated_at": "2026-12-10",
        "root": str(ROOT),
        "summary": {
            "total_categories": len(categories),
            "demos": len(demos),
            "ai_images": len(ai_imgs),
            "ui_overlays": len(overlays),
            "audio_items": len(audios),
            "transitions": len(transitions),
            "animations": len(anims),
            "models_3d": len(models),
            "luts": 4,
            "templates": 2,
        },
        "categories": categories,
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("[OK] Wrote manifest.json")
    return manifest


def build_readme() -> None:
    readme = """# AI短剧 · 抖音短视频 · 微信视频号中视频 全品类创作素材库

本目录包含一套开箱即用、免版权、覆盖 **9:16 竖屏（AI短剧 / 抖音短视频）** 与 **16:9 横屏（微信视频号中视频）** 的多模态视频创作素材包，可直接拖入 **剪映（CapCut） / Premiere Pro / Final Cut Pro / DaVinci Resolve / Blender / Seedance / MiniMax H3 / ComfyUI** 使用。

## 目录一览

| 目录 | 内容数量 | 核心用途 |
|---|---|---|
| `01_images_图片素材/scenes_AI场景底图/` | 6 张 PNG | 霸总夜景、古风仙侠、赛博雨夜、悬疑审讯室（9:16）；质感书房、极简产品展台（16:9） |
| `01_images_图片素材/characters_props_角色与道具参考/` | 2 张 PNG | 都市冷峻男主定妆半身（Ref2V/I2V锁脸参考）+ 古风传世玉佩微距道具 |
| `01_images_图片素材/overlays_UI贴纸与字幕条_透明PNG/` | 8 张 RGBA 透明 PNG | 抖音安全区网格、2.35:1电影遮幅、黑金名片条、霓虹字幕底板、短剧角标、未完待续印章、三连条、高能预警框 |
| `02_audio_音频素材/bgm_背景音乐/` | 4 首（WAV+MP3） | 悬疑反转心跳、温暖电钢弦乐、国风电音卡点、科技商业律动 |
| `02_audio_音频素材/sfx_高频音效/` | 10 款 48kHz WAV | 重低音冲击、挥动Whoosh、3s情绪拉升、反转重音、气泡、叮咚、故障电流、快门、打字音、心跳加速 |
| `02_audio_音频素材/vo_配音钩子模板/` | 4 条中文 MP3 | 神经网络多角色中文配音：短剧男低音钩子、悬疑女声旁白、视频号沉稳开场、活力女声结尾引导 |
| `03_transitions_视频转场/` | 6 款 1080p60 MP4 | 漏光烧灼闪白、赛博RGB故障、水墨晕染遮罩、斜向极速光刃、圆形虹膜遮罩、百叶窗切片遮罩 |
| `04_animations_动画特效/` | 6 款 60fps MP4 (+1 透明 WebM) | 3-2-1雷达倒计时、9:16金色粒子、9:16赛博HUD、老电影颗粒划痕框、绿幕+透明三连动态贴纸、镜像音频频谱 |
| `05_3d_models_3D模型/` | 5 套（`.glb`+`.obj`+`.mtl`+预览图） | 黄金播放奖牌盾、古风仙侠灵石水晶、赛博全息能量核心、极简多阶产品展台、复古电影场记板 |
| `06_luts_and_templates_调色预设与分镜脚本/` | 4 款 `.cube` LUT + 2 份手册 | 青橙电影感、古风温润胶片、悬疑冷调高反差、视频号通透人像 + 分镜表与剪映操作 SOP |
| `07_showcase_demo_成片样片/` | 2 支合成样片 MP4 | 9:16 AI短剧高能开场样片（8s）+ 16:9 视频号中视频片头样片（6s） |
| `preview_hub/` | 本地交互预览页 | 支持视频/音频播放、透明PNG预览与 3D `.glb` 360° 交互拖拽旋转的本地 Web 总览中心 |

## 剪映（CapCut）30 秒上手指南

1. **黑底转场与光效粒子（`trans_01/02/04`、`anim_02/03/04/06`）**：拖至主视频上方画中画轨，点击右侧「混合模式」选择 **滤色（Screen）** 或 **变亮（Lighten）**，纯黑背景自动透明。
2. **绿幕三连动态贴纸（`anim_05_..._绿幕抠图.mp4`）**：拖至画中画轨，点击「抠像 -> 色度抠图」，取色吸管点击绿色背景即可无痕透明叠加。
3. **3D 调色预设（`06_luts_.../*.cube`）**：点击顶部「调节 -> LUT -> 导入本地 LUT」，推荐强度 `55%–75%`。
4. **黑白亮度遮罩（`trans_03/05/06_LumaMatte`）**：在 Premiere Pro 中给上层素材添加「轨道遮罩键 -> 亮度遮罩」即可实现水墨/虹膜/百叶窗高级转场。
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    print("[OK] Wrote README.md")


def build_overview_snapshot() -> None:
    """Create a sleek 1920x1080 visual contact sheet saved both in workspace and devgate /_builds/."""
    out_dirs = [
        ROOT / "preview_hub" / "overview.png",
        Path("/Users/sbraveyoung/.local-preview/builds/ai-video-assets/overview.png"),
    ]
    w, h = 1920, 1080
    canvas = Image.new("RGB", (w, h), (11, 14, 22))
    d = ImageDraw.Draw(canvas)

    f_title = ImageFont.truetype(FONT_HEITI, 44)
    f_sub = ImageFont.truetype(FONT_HIRAGINO, 24)
    f_cap = ImageFont.truetype(FONT_HIRAGINO, 20)

    d.text((54, 34), "AI短剧 · 抖音短视频 · 微信视频号 全品类创作素材总览", font=f_title, fill=(246, 248, 255))
    d.text((54, 92), "8 张 AI 场景/角色/道具 + 8 张透明 UI + 18 条音频 + 12 款 60fps 转场/特效 + 5 套 3D 模型 + 4 款 LUT + 2 支成片样片", font=f_sub, fill=(142, 208, 245))

    tiles = [
        (IMG_SCENES / "scene_01_霸总顶层落地窗夜景_9x16.png", "AI场景 · 霸总夜景"),
        (IMG_SCENES / "scene_02_古风仙侠竹林庭院月夜_9x16.png", "AI场景 · 古风竹林"),
        (IMG_SCENES / "scene_03_赛博霓虹雨夜暗巷_9x16.png", "AI场景 · 赛博雨夜"),
        (IMG_CHARS / "char_01_都市冷峻男主定妆半身_9x16.png", "角色锁脸 · 都市男主"),
        (IMG_SCENES / "scene_05_质感书房知识博主背景_16x9.png", "视频号 · 质感书房"),
        (IMG_SCENES / "scene_06_极简电商产品展台光影_16x9.png", "电商 · 极简展台"),
        (IMG_CHARS / "prop_01_古风传世玉佩微距道具_1x1.png", "道具 · 传世玉佩"),
        (MODEL_DIR / "model_01_短视频黄金播放奖牌盾_PlayButtonTrophy_preview.png", "3D · 黄金播放奖牌"),
        (MODEL_DIR / "model_02_古风仙侠灵石法宝水晶_XianxiaCrystalRelic_preview.png", "3D · 仙侠灵石法宝"),
        (MODEL_DIR / "model_03_赛博全息能量核心魔方_CyberEnergyCore_preview.png", "3D · 赛博能量核心"),
        (MODEL_DIR / "model_04_电商极简多阶产品展台_ProductPodiumStage_preview.png", "3D · 极简产品展台"),
        (MODEL_DIR / "model_05_短剧复古场记板道具_CinemaClapperboard_preview.png", "3D · 复古场记板"),
    ]

    cols, rows = 4, 3
    pad_x, pad_y = 54, 148
    gap_x, gap_y = 24, 24
    tw = (w - pad_x * 2 - gap_x * (cols - 1)) // cols
    th = (h - pad_y - 44 - gap_y * (rows - 1)) // rows

    for idx, (img_p, label) in enumerate(tiles):
        r, c = divmod(idx, cols)
        x0 = pad_x + c * (tw + gap_x)
        y0 = pad_y + r * (th + gap_y)
        im = ImageOps.fit(Image.open(img_p).convert("RGB"), (tw, th - 34), Image.Resampling.LANCZOS)
        canvas.paste(im, (x0, y0))
        d.rectangle((x0, y0 + th - 34, x0 + tw, y0 + th), fill=(20, 26, 40))
        d.rectangle((x0, y0, x0 + tw, y0 + th), outline=(58, 76, 112), width=2)
        d.text((x0 + 12, y0 + th - 29), label, font=f_cap, fill=(224, 234, 250))

    for out_p in out_dirs:
        out_p.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(out_p, format="PNG", optimize=True)
        print(f"[OK] Saved overview snapshot -> {out_p}")


def main() -> None:
    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    build_demo_01_short_drama_9x16()
    build_demo_02_wechat_16x9()
    build_manifest()
    build_readme()
    build_overview_snapshot()


if __name__ == "__main__":
    main()
