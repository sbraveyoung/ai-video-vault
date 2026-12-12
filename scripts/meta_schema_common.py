#!/usr/bin/env python3
"""Shared schema, visual/audio measurement, and bilingual semantic utilities for v13 sidecar metadata."""

from __future__ import annotations

import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
FFMPEG = "/opt/homebrew/bin/ffmpeg"
FFPROBE = "/opt/homebrew/bin/ffprobe"

REQUIRED_KEYS = (
    "schema_version", "asset_id", "file_name", "relative_path",
    "category", "subcategory", "asset_type",
    "summary_zh", "summary_en", "ai_director_notes_zh",
    "when_to_use_zh", "avoid_when_zh", "narrative_role",
    "mood_tags", "scene_tags", "genre_fit",
    "contains_people", "contains_vocals",
    "compositing", "measured_tech",
)

# (zh_keyword, en_term, mood_tag, scene_tag)
SEMANTIC_LEXICON: list[tuple[str, str, str | None, str | None]] = [
    ("日照金山", "golden sunrise snow peaks", "壮丽史诗", "雪山日出"),
    ("雪山", "snow-capped mountain", "辽阔纯净", "高原雪山"),
    ("云海", "sea of clouds", "宏大开阔", "云海航拍"),
    ("日出", "sunrise", "希望振奋", "晨光日出"),
    ("日落", "sunset", "温暖余晖", "日落晚霞"),
    ("落日", "setting sun", "苍茫抒情", "落日余晖"),
    ("晚霞", "evening glow", "浪漫温暖", "黄昏晚霞"),
    ("朝霞", "morning glow", "清新希望", "清晨朝霞"),
    ("迷雾", "misty fog", "神秘静谧", "晨雾迷境"),
    ("森林", "forest", "自然治愈", "森林秘境"),
    ("丁达尔", "Tyndall sunbeams", "神圣治愈", "光束林间"),
    ("海岸", "coastline", "自由辽阔", "海岸悬崖"),
    ("悬崖", "cliffside", "险峻开阔", "悬崖地貌"),
    ("海浪", "ocean waves", "澎湃舒缓", "海岸浪花"),
    ("白浪", "white surf", "动感清爽", "海岸浪花"),
    ("海滩", "beach", "惬意温暖", "海滩度假"),
    ("黑沙滩", "black sand beach", "冷峻苍凉", "冰岛海岸"),
    ("飞瀑", "waterfall", "清冽磅礴", "山水瀑布"),
    ("瀑布", "waterfall", "震撼清凉", "瀑布水潭"),
    ("大漠", "vast desert", "苍茫史诗", "沙漠戈壁"),
    ("沙丘", "sand dunes", "孤寂壮阔", "金色沙漠"),
    ("敦煌", "Dunhuang grottoes", "苍茫古韵", "丝路敦煌"),
    ("极光", "aurora borealis", "梦幻奇幻", "极地星空"),
    ("银河", "Milky Way", "浩瀚深邃", "星空银河"),
    ("星空", "starry night", "静谧深邃", "璀璨夜空"),
    ("星河", "starry cosmos", "史诗梦幻", "宇宙星河"),
    ("星云", "cosmic nebula", "奇幻科幻", "深空宇宙"),
    ("地球", "planet Earth", "宏大科幻", "太空视角"),
    ("太空", "outer space", "冷峻前沿", "太空科幻"),
    ("江南", "Jiangnan water town", "温婉诗意", "江南水乡"),
    ("烟雨", "misty rain", "忧郁诗意", "烟雨古巷"),
    ("古风", "Chinese antique style", "雅致古韵", "古风国韵"),
    ("国风", "Chinese traditional aesthetics", "国潮典雅", "东方美学"),
    ("仙侠", "xianxia fantasy", "飘逸空灵", "仙侠奇观"),
    ("宫墙", "crimson palace wall", "肃穆悲美", "古建宫墙"),
    ("皇宫", "imperial palace", "华贵威严", "古风宫殿"),
    ("古寺", "ancient temple", "禅意静谧", "古刹寺院"),
    ("古刹", "ancient monastery", "空灵禅定", "佛禅古寺"),
    ("古堡", "gothic castle", "阴郁哥特", "悬疑古堡"),
    ("竹林", "bamboo forest", "清幽侠气", "竹海庭院"),
    ("竹海", "bamboo grove", "清雅禅意", "翡翠竹林"),
    ("樱花", "cherry blossoms", "浪漫唯美", "春日花道"),
    ("秋日", "autumn foliage", "温暖怀旧", "秋日山谷"),
    ("红叶", "autumn maple leaves", "诗意浓郁", "枫叶山林"),
    ("枫叶", "red maple leaves", "禅意秋韵", "红枫庭院"),
    ("银杏", "golden ginkgo", "温暖治愈", "金秋银杏"),
    ("向日葵", "sunflower field", "明媚活力", "盛夏花海"),
    ("薰衣草", "lavender field", "浪漫梦幻", "紫色花田"),
    ("麦浪", "golden wheat field", "温暖怀旧", "田园麦浪"),
    ("梯田", "terraced fields", "壮丽人文", "山谷梯田"),
    ("茶园", "tea plantation", "清新自然", "高山茶园"),
    ("荷塘", "lotus pond", "静谧幽雅", "月夜荷塘"),
    ("盐湖", "mirror salt lake", "纯净梦幻", "高原盐湖"),
    ("冰川", "glacier", "冷冽奇观", "冰川极地"),
    ("冰湖", "glacial lake", "清冽静谧", "雪原冰湖"),
    ("雪夜", "snowy night", "静谧温暖", "冬夜雪景"),
    ("飞雪", "falling snow", "凛冽唯美", "冬日飘雪"),
    ("雾凇", "rime frost", "清冷纯净", "冬日林海"),
    ("雷暴", "thunderstorm", "压迫紧张", "极端雷暴"),
    ("暴雨", "heavy rainstorm", "压抑紧张", "暴雨夜幕"),
    ("雨夜", "rainy night", "孤寂悬疑", "雨夜都市"),
    ("细雨", "gentle drizzle", "舒缓治愈", "雨景氛围"),
    ("火山", "volcanic lava", "炽热震撼", "熔岩地貌"),
    ("熔岩", "molten lava", "危机爆发", "火山熔岩"),
    ("海底", "underwater ocean", "梦幻静谧", "深海珊瑚"),
    ("深海", "deep sea", "深邃神秘", "深海视界"),
    ("珊瑚", "coral reef", "清澈治愈", "海底生态"),
    ("溶洞", "karst cavern", "神秘奇幻", "地下溶洞"),
    ("喀斯特", "karst peaks", "水墨秀丽", "山水峰林"),
    ("峡谷", "canyon", "壮阔苍劲", "峡谷地貌"),
    ("峡湾", "fjord", "清冷辽阔", "北欧峡湾"),
    ("赛博", "cyberpunk neon", "赛博炫酷", "未来都市"),
    ("霓虹", "neon lights", "潮流迷幻", "霓虹夜景"),
    ("数据", "holographic data", "科技前沿", "数字空间"),
    ("全息", "holographic interface", "未来科技", "全息视觉"),
    ("科技", "high-tech", "专业理性", "科技视觉"),
    ("霸总", "luxury penthouse CEO", "尊贵高压", "都市豪门"),
    ("总裁", "executive penthouse", "冷峻强势", "摩天顶层"),
    ("豪门", "luxury mansion", "奢华气派", "豪门大厅"),
    ("摩天", "skyscraper skyline", "现代都市", "高空城景"),
    ("车流", "traffic light trails", "快节奏都市", "夜间交通"),
    ("跨海大桥", "cross-sea bridge", "宏大现代", "城市地标"),
    ("车库", "underground garage", "悬疑压迫", "暗夜车库"),
    ("审讯室", "interrogation room", "紧张悬疑", "刑侦审讯"),
    ("悬疑", "suspenseful thriller", "紧张悬疑", "悬疑剧情"),
    ("惊悚", "horror thriller", "惊悚压迫", "暗夜惊悚"),
    ("反转", "plot twist", "戏剧爆发", "高能反转"),
    ("爽剧", "fast-paced power drama", "高燃解气", "短剧爽点"),
    ("高燃", "high-energy climax", "热血高燃", "动作高潮"),
    ("悲情", "melancholic tragedy", "伤感催泪", "虐心情感"),
    ("治愈", "healing warm", "治愈舒缓", "慢生活情绪"),
    ("温馨", "warm cozy", "温馨柔和", "日常陪伴"),
    ("书房", "editorial study room", "知性沉稳", "知识口播"),
    ("茶室", "zen tea room", "侘寂禅意", "东方空间"),
    ("客厅", "sunlit living room", "通透松弛", "居家生活"),
    ("木屋", "wooden cabin", "温暖避世", "林间木屋"),
    ("壁炉", "warm fireplace", "惬意暖心", "壁炉室内"),
    ("酒吧", "vintage jazz bar", "微醺复古", "复古空间"),
    ("美术馆", "minimalist gallery", "高级极简", "艺术展厅"),
    ("展台", "minimalist product podium", "高端商业", "产品展示"),
    ("大理石", "marble texture", "轻奢高级", "质感底纹"),
    ("丝绸", "liquid silk texture", "柔奢流畅", "抽象流光"),
    ("水墨", "Chinese ink wash", "写意典雅", "水墨国风"),
    ("港风", "retro Hong Kong film", "复古胶片", "港风怀旧"),
    ("复古", "vintage retro", "怀旧质感", "复古视觉"),
    ("胶片", "analog film", "文艺颗粒", "胶片影像"),
    ("拍立得", "Polaroid frame", "文艺纪念", "相册拼贴"),
    ("微距", "macro close-up", "细腻精致", "微距特写"),
    ("双屏", "split-screen comparison", "强对比节奏", "双画面对照"),
    ("宽银幕", "2.35:1 anamorphic widescreen", "电影史诗", "宽银幕画幅"),
    ("延时", "timelapse", "时空流动", "昼夜延时"),
    ("演播厅", "virtual studio stage", "专业大气", "虚拟舞美"),
    ("俯拍", "top-down overhead", "精致规整", "俯拍视角"),
    ("调色", "color grading comparison", "专业影视", "调色对比"),
    ("安全区", "safe-zone guide grid", "工程规范", "构图参考"),
    ("遮幅", "cinema letterbox matte", "电影质感", "画幅包装"),
    ("字幕", "subtitle bar plate", "清晰规整", "字幕包装"),
    ("角标", "corner badge overlay", "强提示吸睛", "信息角标"),
    ("印章", "dramatic stamp badge", "悬念强钩子", "片尾收束"),
    ("三连", "like-follow-save CTA bar", "互动转化", "片尾引导"),
    ("预警", "high-alert warning frame", "紧迫高能", "高能提示"),
    ("气泡", "speech bubble overlay", "活泼轻量", "弹幕对话"),
    ("分屏", "multi-screen grid matte", "紧凑多视角", "分屏构图"),
    ("取景", "camera viewfinder HUD", "纪实科技", "镜头取景"),
    ("暗角", "soft vignette layer", "氛围聚焦", "光影修饰"),
    ("光晕", "optical lens flare", "唯美通透", "光学叠加"),
    ("炫光", "anamorphic flare", "炫酷电影", "光学镜头"),
    ("速度线", "manga speed lines", "爆发冲击", "漫画动感"),
    ("进度条", "timeline progress bar", "条理清晰", "章节导视"),
    ("倒计时", "countdown timer overlay", "紧迫倒数", "节奏提示"),
    ("箭头", "pointer arrow callout", "重点指引", "讲解标注"),
    ("圆环", "highlight ring callout", "视觉聚焦", "重点圈选"),
    ("边框", "decorative frame border", "精致包装", "画面边框"),
    ("男主", "male lead portrait", "冷峻气场", "角色定妆"),
    ("玉佩", "jade pendant prop", "古雅珍稀", "剧情道具"),
    ("陷阱", "trap hip-hop beat", "潮流炸裂", "卡点快剪"),
    ("战鼓", "war taiko drums", "气势恢宏", "战场史诗"),
    ("铜管", "epic brass horns", "庄严震撼", "史诗高潮"),
    ("钢琴", "expressive piano", "细腻抒情", "情感叙事"),
    ("大提琴", "deep cello", "深沉哀婉", "情绪铺垫"),
    ("古筝", "guzheng zither", "悠扬古典", "国风叙事"),
    ("笛", "bamboo flute", "空灵飘逸", "仙侠国风"),
    ("二胡", "erhu strings", "凄美苍凉", "武侠悲情"),
    ("心跳", "tense heartbeat pulse", "紧张屏息", "悬疑对峙"),
    ("鸟鸣", "forest birdsong", "清新治愈", "清晨山林"),
    ("篝火", "crackling campfire", "温暖舒缓", "露营夜话"),
    ("溪流", "babbling stream", "清澈放松", "山涧水声"),
    ("虫鸣", "summer crickets", "宁静乡野", "夏夜田野"),
    ("电流", "electric glitch zap", "锋利科技", "故障转场"),
    ("快门", "camera shutter click", "干脆定格", "定格切镜"),
    ("钟楼", "antique clock tower", "宿命悬疑", "时间隐喻"),
]


def load_manifest_index() -> dict[str, dict[str, Any]]:
    mp = ROOT / "manifest.json"
    if not mp.exists():
        return {}
    data = json.loads(mp.read_text(encoding="utf-8"))
    idx: dict[str, dict[str, Any]] = {}
    for cat in data.get("categories", []):
        for it in cat.get("items", []):
            p = it.get("path")
            if p:
                idx[p] = it
            wp = it.get("wav_path")
            if wp and wp not in idx:
                idx[wp] = it
    return idx


def aspect_ratio_str(w: int, h: int) -> str:
    if w <= 0 or h <= 0:
        return "unknown"
    r = w / h
    canonical = [
        (16 / 9, "16:9"), (9 / 16, "9:16"), (1.0, "1:1"),
        (4 / 3, "4:3"), (3 / 4, "3:4"), (21 / 9, "21:9"),
        (2.35, "2.35:1"), (2.0, "2:1"), (0.5, "1:2"),
    ]
    for target, label in canonical:
        if abs(r - target) / target <= 0.025:
            return label
    g = math.gcd(w, h)
    return f"{w // g}:{h // g}"


def analyze_rgb_stats(rgb: np.ndarray, alpha: np.ndarray | None = None) -> dict[str, Any]:
    """Compute dominant_hex_colors (top 4 deterministic K-means), mean_luma, color_temp_feel."""
    flat = rgb.reshape(-1, 3)
    if alpha is not None:
        a = alpha.reshape(-1)
        mask = a >= 32
        if int(mask.sum()) < 8:
            mask = a > 0
        if int(mask.sum()) > 0:
            flat = flat[mask]

    if flat.shape[0] == 0:
        return {"dominant_hex_colors": ["#000000"], "mean_luma": 0.0, "color_temp_feel": "neutral"}

    f = flat.astype(np.float32)
    luma = float(np.mean(0.2126 * f[:, 0] + 0.7152 * f[:, 1] + 0.0722 * f[:, 2]))
    mean_r, _, mean_b = float(np.mean(f[:, 0])), float(np.mean(f[:, 1])), float(np.mean(f[:, 2]))
    warmth = mean_r - mean_b
    temp = "warm" if warmth >= 12.0 else ("cool" if warmth <= -12.0 else "neutral")

    # Deterministic subsample up to 3600 pixels for fast K-means (k=4)
    step = max(1, f.shape[0] // 3600)
    pts = f[::step]
    order = np.argsort(0.2126 * pts[:, 0] + 0.7152 * pts[:, 1] + 0.0722 * pts[:, 2])
    pts_sorted = pts[order]
    k = min(4, len(pts_sorted))
    init_idx = np.linspace(0, len(pts_sorted) - 1, k + 2, dtype=int)[1:-1]
    centers = pts_sorted[init_idx].copy()

    labels = np.zeros(len(pts), dtype=np.int32)
    for _ in range(10):
        dists = np.sum((pts[:, None, :] - centers[None, :, :]) ** 2, axis=2)
        new_labels = np.argmin(dists, axis=1)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        for ci in range(k):
            m = labels == ci
            if np.any(m):
                centers[ci] = np.mean(pts[m], axis=0)

    counts = np.bincount(labels, minlength=k)
    ranked = np.argsort(-counts)
    hexes: list[str] = []
    for ci in ranked:
        if counts[ci] <= 0:
            continue
        r, g, b = [int(np.clip(round(v), 0, 255)) for v in centers[ci]]
        hx = f"#{r:02X}{g:02X}{b:02X}"
        if hx not in hexes:
            hexes.append(hx)
    if not hexes:
        hexes = ["#000000"]

    return {
        "dominant_hex_colors": hexes[:4],
        "mean_luma": round(luma, 1),
        "color_temp_feel": temp,
    }


def _largest_rect_in_mask(mask: np.ndarray) -> tuple[int, int, int, int]:
    """O(H*W) exact largest axis-aligned rectangle of True cells -> (x, y, w, h)."""
    h, w = mask.shape
    heights = np.zeros(w, dtype=np.int32)
    best_area = 0
    best = (0, 0, 0, 0)
    for y in range(h):
        row = mask[y]
        heights = np.where(row, heights + 1, 0)
        stack: list[tuple[int, int]] = []
        for x in range(w + 1):
            cur_h = int(heights[x]) if x < w else 0
            start = x
            while stack and stack[-1][1] > cur_h:
                sx, sh = stack.pop()
                area = sh * (x - sx)
                if area > best_area:
                    best_area = area
                    best = (sx, y - sh + 1, x - sx, sh)
                start = sx
            if cur_h > 0 and (not stack or stack[-1][1] < cur_h):
                stack.append((start, cur_h))
    return best


def analyze_rgba_layout(im: Image.Image) -> dict[str, Any]:
    """Compute exact transparent_ratio, opaque_bbox [x,y,w,h], and transparent_viewport_bbox [x,y,w,h]."""
    rgba = im if im.mode == "RGBA" else im.convert("RGBA")
    w, h = rgba.size
    alpha = np.asarray(rgba.getchannel("A"), dtype=np.uint8)
    trans_mask = alpha <= 16
    opaque_mask = ~trans_mask
    trans_ratio = round(float(np.mean(trans_mask)), 4)

    ys, xs = np.nonzero(opaque_mask)
    if len(xs) > 0:
        ox0, ox1 = int(xs.min()), int(xs.max())
        oy0, oy1 = int(ys.min()), int(ys.max())
        opaque_bbox = [ox0, oy0, ox1 - ox0 + 1, oy1 - oy0 + 1]
    else:
        opaque_bbox = [0, 0, 0, 0]

    # Downsample conservatively (block ALL pixels transparent) so scaled-up bbox is 100% clean
    scale = max(1, int(math.ceil(max(w, h) / 240.0)))
    gh, gw = h // scale, w // scale
    if gh > 0 and gw > 0:
        trimmed = trans_mask[: gh * scale, : gw * scale]
        coarse = trimmed.reshape(gh, scale, gw, scale).all(axis=(1, 3))
        rx, ry, rw, rh = _largest_rect_in_mask(coarse)
        if rw == 0 or rh == 0:
            # Fallback to relaxed alpha <= 64 if image has soft full-canvas vignette
            soft = (alpha <= 64)[: gh * scale, : gw * scale]
            coarse_s = soft.reshape(gh, scale, gw, scale).all(axis=(1, 3))
            rx, ry, rw, rh = _largest_rect_in_mask(coarse_s)
        viewport_bbox = [rx * scale, ry * scale, rw * scale, rh * scale]
    else:
        rx, ry, rw, rh = _largest_rect_in_mask(trans_mask)
        viewport_bbox = [rx, ry, rw, rh]

    return {
        "transparent_ratio": trans_ratio,
        "opaque_bbox": opaque_bbox,
        "transparent_viewport_bbox": viewport_bbox,
    }


def ffprobe_media(path: Path) -> dict[str, Any]:
    res = subprocess.run(
        [FFPROBE, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(res.stdout)
    fmt = info.get("format", {})
    streams = info.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    out: dict[str, Any] = {
        "file_size_bytes": path.stat().st_size,
        "duration_sec": round(float(fmt.get("duration", 0.0) or 0.0), 3),
        "has_audio": a_stream is not None,
    }
    if v_stream:
        w = int(v_stream.get("width", 0))
        h = int(v_stream.get("height", 0))
        fps_str = v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "0/1"
        num, den = (fps_str.split("/") + ["1"])[:2]
        fps = round(float(num) / float(den), 3) if float(den) else 0.0
        out.update({
            "width": w,
            "height": h,
            "aspect_ratio": aspect_ratio_str(w, h),
            "fps": fps,
            "video_codec": v_stream.get("codec_name", ""),
            "pix_fmt": v_stream.get("pix_fmt", ""),
        })
    if a_stream:
        out.update({
            "audio_codec": a_stream.get("codec_name", ""),
            "sample_rate": int(a_stream.get("sample_rate", 0) or 0),
            "channels": int(a_stream.get("channels", 0) or 0),
        })
    else:
        out["audio_codec"] = None
    return out


def extract_midframe_stats(path: Path, duration_sec: float) -> dict[str, Any]:
    ts = 2.5 if duration_sec >= 3.2 else max(0.1, round(duration_sec * 0.45, 2))
    w_small = 240
    # Ask ffprobe-free via raw image2 PNG pipe so PIL handles exact dimensions reliably
    res = subprocess.run(
        [
            FFMPEG, "-hide_banner", "-loglevel", "error",
            "-ss", f"{ts:.2f}", "-i", str(path),
            "-frames:v", "1", "-vf", f"scale='min({w_small},iw)':-2",
            "-f", "image2pipe", "-vcodec", "png", "pipe:1",
        ],
        capture_output=True, check=True,
    )
    from io import BytesIO
    with Image.open(BytesIO(res.stdout)) as im:
        rgb = np.asarray(im.convert("RGB"), dtype=np.uint8)
    return analyze_rgb_stats(rgb)


def extract_semantics(name: str, extra_text: str = "") -> dict[str, Any]:
    blob = f"{name} {extra_text}"
    en_terms: list[str] = []
    moods: list[str] = []
    scenes: list[str] = []
    for zh, en, mood, scene in SEMANTIC_LEXICON:
        if zh in blob:
            if en not in en_terms:
                en_terms.append(en)
            if mood and mood not in moods:
                moods.append(mood)
            if scene and scene not in scenes:
                scenes.append(scene)
    # Also harvest CamelCase English tokens embedded in filenames (e.g., UrbanDramaTension)
    stem = Path(name).stem
    for tok in re.findall(r"[A-Z][a-zA-Z0-9]{3,}", stem):
        spaced = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", tok).strip()
        if spaced.lower() not in " ".join(en_terms).lower():
            en_terms.append(spaced)
    return {
        "en_terms": en_terms[:6],
        "mood_tags": moods,
        "scene_tags": scenes,
    }


def make_slug(prefix: str, filename: str, include_ext: bool = False) -> str:
    stem = Path(filename).stem
    ext = Path(filename).suffix.lstrip(".").lower()
    m = re.match(r"^([a-zA-Z]+)_(\d+)", stem)
    if m:
        base = f"{prefix}_{m.group(1).lower()}_{m.group(2)}"
    else:
        clean = re.sub(r"[^a-zA-Z0-9]+", "_", stem).strip("_").lower()[:32]
        base = f"{prefix}_{clean or 'asset'}"
    return f"{base}_{ext}" if include_ext and ext else base


def color_desc_zh(stats: dict[str, Any]) -> str:
    temp_map = {"warm": "偏暖色调", "cool": "偏冷色调", "neutral": "中性自然色调"}
    luma = stats.get("mean_luma", 128.0)
    bright = "暗调低明度" if luma < 75 else ("高明度通透" if luma > 165 else "中等明度层次")
    hexes = "/".join(stats.get("dominant_hex_colors", [])[:3])
    return f"{temp_map.get(stats.get('color_temp_feel', 'neutral'), '中性色调')}、{bright}（平均亮度 {luma}，主色 {hexes}）"


def write_meta_json(asset_path: Path, payload: dict[str, Any]) -> Path:
    for k in REQUIRED_KEYS:
        if k not in payload:
            raise ValueError(f"Missing required key {k!r} for {asset_path}")
    out_path = Path(f"{asset_path}.meta.json")
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out_path
