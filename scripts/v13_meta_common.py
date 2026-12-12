#!/usr/bin/env python3
"""Shared utilities for v13 per-asset AI-editing sidecar metadata (.meta.json)."""
import hashlib
import json
import math
import os
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image

ROOT = Path("/Users/sbraveyoung/Downloads/AI/video")
FFPROBE = "/opt/homebrew/bin/ffprobe"
FFMPEG = "/opt/homebrew/bin/ffmpeg"

_MANIFEST_CACHE: Optional[Dict[str, Dict[str, Any]]] = None


def load_manifest_index() -> Dict[str, Dict[str, Any]]:
    """Map relative_path -> manifest item metadata."""
    global _MANIFEST_CACHE
    if _MANIFEST_CACHE is not None:
        return _MANIFEST_CACHE
    idx: Dict[str, Dict[str, Any]] = {}
    mp = ROOT / "manifest.json"
    if mp.exists():
        data = json.loads(mp.read_text(encoding="utf-8"))
        for cat in data.get("categories", []):
            cat_id = cat.get("id", "")
            for it in cat.get("items", []):
                p = it.get("path", "")
                if p:
                    it_copy = dict(it)
                    it_copy["_cat_id"] = cat_id
                    idx[p] = it_copy
    _MANIFEST_CACHE = idx
    return idx


def make_asset_id(rel_path: str) -> str:
    """Create deterministic, unique, ASCII-safe asset_id from relative path."""
    parts = rel_path.split("/")
    cat_num = parts[0].split("_")[0] if parts else "00"
    fname = parts[-1]
    stem, ext = os.path.splitext(fname)
    ext_clean = ext.lstrip(".").lower()
    ascii_tokens = re.findall(r"[A-Za-z0-9]+", stem)
    slug = "_".join(ascii_tokens).lower()[:48]
    if not slug:
        slug = hashlib.md5(rel_path.encode("utf-8")).hexdigest()[:12]
    # Add short hash suffix only when non-ascii names might collide after stripping CJK
    h = hashlib.md5(rel_path.encode("utf-8")).hexdigest()[:4]
    return f"cat{cat_num}_{slug}_{ext_clean}_{h}"


def write_sidecar(asset_path: Path, payload: Dict[str, Any]) -> Path:
    """Write <exact_filename>.meta.json co-located beside asset_path."""
    out_path = asset_path.parent / f"{asset_path.name}.meta.json"
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    out_path.write_text(text, encoding="utf-8")
    return out_path


def aspect_ratio_str(w: int, h: int) -> str:
    if not w or not h:
        return "unknown"
    g = math.gcd(int(w), int(h))
    rw, rh = w // g, h // g
    r = w / float(h)
    for label, target in [("16:9", 16 / 9), ("9:16", 9 / 16), ("1:1", 1.0),
                          ("4:3", 4 / 3), ("3:4", 3 / 4), ("2.39:1", 2.39),
                          ("2.35:1", 2.35), ("21:9", 21 / 9)]:
        if abs(r - target) < 0.025:
            return label
    return f"{rw}:{rh}"


def dominant_hex_from_rgb_array(rgb: np.ndarray, alpha: Optional[np.ndarray] = None,
                                k: int = 4) -> Tuple[List[str], float]:
    """Fast quantized histogram dominant hex colors + Rec.709 mean_luma (0..1)."""
    if rgb.ndim == 3 and rgb.shape[2] >= 3:
        r_arr = rgb[:, :, :3]
    else:
        return ["#000000"], 0.0
    if alpha is not None:
        mask = alpha > 24
        if mask.sum() > 20:
            pix = r_arr[mask]
        else:
            pix = r_arr.reshape(-1, 3)
    else:
        pix = r_arr.reshape(-1, 3)
    if pix.shape[0] > 40000:
        step = max(1, pix.shape[0] // 40000)
        pix = pix[::step]
    pf = pix.astype(np.float32) / 255.0
    luma = float(np.mean(0.2126 * pf[:, 0] + 0.7152 * pf[:, 1] + 0.0722 * pf[:, 2]))
    # 5-bit quantization per channel (32 bins) for crisp distinct swatches
    q = (pix >> 4) << 4
    q = np.clip(q + 8, 0, 255)
    codes = (q[:, 0].astype(np.int32) << 16) | (q[:, 1].astype(np.int32) << 8) | q[:, 2].astype(np.int32)
    vals, counts = np.unique(codes, return_counts=True)
    order = np.argsort(-counts)
    hexes: List[str] = []
    chosen_rgb: List[Tuple[int, int, int]] = []
    for idx in order:
        c = int(vals[idx])
        cr, cg, cb = (c >> 16) & 255, (c >> 8) & 255, c & 255
        if all((abs(cr - pr) + abs(cg - pg) + abs(cb - pb)) > 48 for pr, pg, pb in chosen_rgb):
            chosen_rgb.append((cr, cg, cb))
            hexes.append(f"#{cr:02X}{cg:02X}{cb:02X}")
            if len(hexes) >= k:
                break
    if not hexes:
        hexes = ["#808080"]
    return hexes, round(luma, 4)


def max_inscribed_rect(mask_bool: np.ndarray, ds: int = 4) -> List[int]:
    """Largest axis-aligned rectangle [x, y, w, h] inside boolean True region."""
    h, w = mask_bool.shape
    sh, sw = max(1, h // ds), max(1, w // ds)
    m = mask_bool[: sh * ds, : sw * ds].reshape(sh, ds, sw, ds).all(axis=(1, 3))
    heights = np.zeros(sw, dtype=np.int32)
    best_area = 0
    best_rect = [0, 0, 0, 0]
    for y in range(sh):
        row = m[y]
        heights = np.where(row, heights + 1, 0)
        stack: List[Tuple[int, int]] = []
        for x in range(sw + 1):
            cur = int(heights[x]) if x < sw else 0
            start = x
            while stack and stack[-1][1] > cur:
                sx, sh_h = stack.pop()
                area = sh_h * (x - sx)
                if area > best_area:
                    best_area = area
                    best_rect = [sx * ds, (y - sh_h + 1) * ds, (x - sx) * ds, sh_h * ds]
                start = sx
            stack.append((start, cur))
    return best_rect


def measure_image(path: Path, compute_rgba_boxes: bool = False) -> Dict[str, Any]:
    """Programmatically measure PNG dimensions, dominant colors, luma, and RGBA bboxes."""
    st = path.stat()
    with Image.open(path) as im:
        w, h = im.size
        mode = im.mode
        has_alpha = mode in ("RGBA", "LA") or ("transparency" in im.info)
        arr = np.array(im.convert("RGBA") if has_alpha else im.convert("RGB"))
    if has_alpha:
        rgb, alpha = arr[:, :, :3], arr[:, :, 3]
        hexes, luma = dominant_hex_from_rgb_array(rgb, alpha=alpha, k=4)
    else:
        hexes, luma = dominant_hex_from_rgb_array(arr, alpha=None, k=4)
    info: Dict[str, Any] = {
        "file_size_bytes": st.st_size,
        "width": int(w),
        "height": int(h),
        "aspect_ratio": aspect_ratio_str(w, h),
        "color_mode": mode,
        "has_alpha": bool(has_alpha),
        "dominant_hex_colors": hexes,
        "mean_luma": luma,
    }
    if compute_rgba_boxes and has_alpha:
        alpha = arr[:, :, 3]
        trans_mask = alpha < 25
        opaque_mask = alpha >= 25
        info["transparent_ratio"] = round(float(trans_mask.mean()), 4)
        ys, xs = np.where(opaque_mask)
        if xs.size > 0:
            x0, x1 = int(xs.min()), int(xs.max())
            y0, y1 = int(ys.min()), int(ys.max())
            info["opaque_bbox"] = [x0, y0, x1 - x0 + 1, y1 - y0 + 1]
        else:
            info["opaque_bbox"] = [0, 0, 0, 0]
        vp = max_inscribed_rect(trans_mask, ds=4)
        if vp[2] == 0 or vp[3] == 0:
            vp = max_inscribed_rect(alpha < 128, ds=4)
        info["transparent_viewport_bbox"] = vp
    return info


# Keyword-driven semantic tagging table (Chinese + English cues)
_SEMANTIC_RULES = [
    (r"古风|仙侠|国风|宣纸|水墨|朱红|祥云|竹|古道|茶|禅|江南|回纹|玉|汉|唐|宋|silk|ink|guofeng|xianxia|bamboo|xuan",
     ["国风", "雅致", "东方美学"], ["古风场景", "传统文化", "东方叙事"], ["古风仙侠", "国潮短剧", "文化纪录片"]),
    (r"赛博|霓虹|科技|科幻|未来|全息|数据|极客|数字|cyber|neon|sci|tech|hud|digital|holo|matrix|glitch",
     ["科技感", "未来感", "高能"], ["都市夜景", "科技演播", "数据可视化"], ["科幻短剧", "数码评测", "商业科普"]),
    (r"悬疑|暗黑|惊悚|罪案|冷调|暗夜|暴雨|黑曜石|百叶窗|noir|thriller|crime|dark|storm|horror|suspense",
     ["悬疑", "压迫感", "冷峻"], ["暗夜场景", "推理现场", "情绪转折"], ["悬疑探案", "反转短剧", "影评解说"]),
    (r"电影|胶片|宽银幕|变形|35mm|16mm|super8|cinema|film|anamorphic|vintage|retro|复古|怀旧|老电影",
     ["电影感", "复古胶片", "叙事张力"], ["院线片头", "回忆闪回", "情绪空镜"], ["影视混剪", "微电影", "文艺Vlog"]),
    (r"香槟|鎏金|高奢|奢华|金箔|大理石|钻石|美妆|电商|展台|luxury|gold|champagne|marble|beauty|product",
     ["高奢", "精致", "商业质感"], ["产品展示", "品牌片头", "直播包装"], ["电商带货", "美妆种草", "品牌TVC"]),
    (r"日照|晴|晨光|樱花|向日葵|暖阳|温馨|治愈|森林|雪山|海|峡湾|自然|sakura|sun|warm|nature|forest|mountain",
     ["温暖", "治愈", "自然通透"], ["自然风光", "情绪空镜", "日常叙事"], ["旅拍Vlog", "治愈短片", "生活方式"]),
    (r"抖音|爆款|高能|综艺|弹跳|倒计时|小红书|视频号|封面|安全区|douyin|tiktok|viral|cover|safezone|callout",
     ["高点击率", "强节奏", "醒目"], ["短视频封面", "信息标注", "节奏转场"], ["抖音短视频", "微信视频号", "知识口播"]),
    (r"财经|柱状图|折线图|仪表|雷达|进度|科普|教学|新闻|演播|chart|bar|line|radar|news|podcast|studio|info",
     ["专业", "清晰", "信息密度高"], ["知识科普", "财经分析", "访谈演播"], ["财经解说", "知识中视频", "行业报告"]),
]


def infer_tags(text: str, extra_mood: Optional[List[str]] = None,
               extra_scene: Optional[List[str]] = None,
               extra_genre: Optional[List[str]] = None) -> Tuple[List[str], List[str], List[str]]:
    moods: List[str] = list(extra_mood or [])
    scenes: List[str] = list(extra_scene or [])
    genres: List[str] = list(extra_genre or [])
    low = text.lower()
    for pat, m, s, g in _SEMANTIC_RULES:
        if re.search(pat, low):
            moods.extend(m)
            scenes.extend(s)
            genres.extend(g)
    if not moods:
        moods = ["通用", "专业质感", "克制平衡"]
    if not scenes:
        scenes = ["通用剪辑轨道", "视觉包装", "跨题材素材"]
    if not genres:
        genres = ["AI短剧", "抖音短视频", "微信视频号"]
    return (list(dict.fromkeys(moods))[:6],
            list(dict.fromkeys(scenes))[:6],
            list(dict.fromkeys(genres))[:6])


def extract_zh_en_label(filename: str) -> Tuple[str, str]:
    """Extract readable Chinese title and English slug from structured asset filename."""
    stem = os.path.splitext(filename)[0]
    parts = stem.split("_")
    zh_parts = [p for p in parts if re.search(r"[\u4e00-\u9fff]", p)]
    en_parts = [p for p in parts if re.fullmatch(r"[A-Za-z][A-Za-z0-9\-]*", p) and p.lower() not in
                {"lut", "tex", "svg", "pair", "plate", "vset", "cal", "matte", "cover", "safe",
                 "info", "fg", "anim", "card", "preset", "template", "vault", "wf", "mac", "mps",
                 "ae", "fusion", "nle", "canvas", "webgl", "studio", "shader", "ffmpeg"}]
    zh = " ".join(zh_parts) if zh_parts else stem
    en = " ".join(re.sub(r"([a-z])([A-Z])", r"\1 \2", p) for p in en_parts) if en_parts else stem
    return zh, en


def probe_video_ffprobe(path: Path) -> Dict[str, Any]:
    """Run ffprobe on a video file and extract exact measured video/audio specs."""
    cmd = [FFPROBE, "-v", "quiet", "-print_format", "json",
           "-show_streams", "-show_format", str(path)]
    out = subprocess.check_output(cmd, text=True)
    data = json.loads(out)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    fps_str = v_stream.get("r_frame_rate") or v_stream.get("avg_frame_rate") or "30/1"
    try:
        num, den = fps_str.split("/")
        fps = round(float(num) / max(1.0, float(den)), 3)
    except Exception:
        fps = 30.0
    dur = float(data.get("format", {}).get("duration") or v_stream.get("duration") or 0.0)
    pix_fmt = v_stream.get("pix_fmt", "unknown")
    alpha_tag = (v_stream.get("tags") or {}).get("alpha_mode") == "1"
    has_alpha = ("a" in pix_fmt and pix_fmt != "gray") or alpha_tag or path.suffix.lower() == ".webm"
    if alpha_tag and pix_fmt == "yuv420p":
        pix_fmt = "yuva420p"
    w = int(v_stream.get("width") or 0)
    h = int(v_stream.get("height") or 0)
    return {
        "file_size_bytes": path.stat().st_size,
        "width": w,
        "height": h,
        "aspect_ratio": aspect_ratio_str(w, h),
        "fps": fps,
        "duration_sec": round(dur, 3),
        "video_codec": v_stream.get("codec_name", "unknown"),
        "pix_fmt": pix_fmt,
        "has_alpha": bool(has_alpha),
        "has_audio": a_stream is not None,
        "audio_codec": a_stream.get("codec_name") if a_stream else None,
        "audio_sample_rate": int(a_stream.get("sample_rate")) if (a_stream and a_stream.get("sample_rate")) else None,
    }


def measure_audio_sync_peak(path: Path) -> Tuple[Optional[float], Optional[float]]:
    """Decode mono 16kHz PCM via ffmpeg and locate exact peak amplitude timestamp (sec) & peak dBFS."""
    cmd = [FFMPEG, "-v", "error", "-i", str(path), "-vn",
           "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0 or not proc.stdout:
        return None, None
    samples = np.frombuffer(proc.stdout, dtype=np.float32)
    if samples.size == 0:
        return None, None
    # 20ms RMS sliding envelope to avoid single-sample codec ringing
    win = 320  # 20ms @ 16kHz
    n_frames = max(1, samples.size // win)
    trimmed = samples[: n_frames * win].reshape(n_frames, win)
    rms = np.sqrt(np.mean(trimmed * trimmed, axis=1) + 1e-12)
    peak_idx = int(np.argmax(rms))
    peak_sec = round((peak_idx + 0.5) * (win / 16000.0), 3)
    peak_amp = float(np.max(np.abs(samples)))
    peak_dbfs = round(20.0 * math.log10(max(peak_amp, 1e-6)), 2)
    return peak_sec, peak_dbfs


def extract_midframe_colors(path: Path, dur: float, is_alpha_webm: bool = False) -> Tuple[List[str], float]:
    """Extract mid-duration frame via ffmpeg pipe and compute dominant hex colors & luma."""
    t = max(0.05, dur * 0.5)
    cmd = [FFMPEG, "-v", "error"]
    if is_alpha_webm:
        cmd += ["-c:v", "libvpx-vp9"]
    cmd += ["-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
            "-vf", "scale=160:-2", "-f", "rawvideo", "-pix_fmt", "rgba" if is_alpha_webm else "rgb24", "-"]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0 or not proc.stdout:
        return ["#000000"], 0.0
    ch = 4 if is_alpha_webm else 3
    raw = np.frombuffer(proc.stdout, dtype=np.uint8)
    n_pix = raw.size // ch
    if n_pix == 0:
        return ["#000000"], 0.0
    arr = raw[: n_pix * ch].reshape(1, n_pix, ch)
    if is_alpha_webm:
        return dominant_hex_from_rgb_array(arr[:, :, :3], alpha=arr[:, :, 3], k=4)
    return dominant_hex_from_rgb_array(arr, alpha=None, k=4)
