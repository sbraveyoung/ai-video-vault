#!/usr/bin/env python3
"""AI cover A/B pack exporter: 3-4 platform-sized cover variants + a safe-zone verification grid PNG.

Pipeline: sample candidate frames from any video (ffmpeg) -> score them (sharpness, colourfulness, mid-tone
exposure) -> build A/B/C/D layouts (21_ cover frame templates + clean gradient + high-contrast mono) at the
profile's cover_spec size -> auto-fit bilingual title text inside cover_spec.title_safe_bbox_px -> verify the
text bbox against the title-safe box, every secondary crop (profile grid 3:4, feed 6:7/4:3...) and the
21_ template's transparent viewport -> export JPG/PNG within max_kb, a verification grid PNG and a manifest JSON.
Text and geometric guides only: no people, faces or characters are drawn.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FONTS = ["/System/Library/Fonts/STHeiti Medium.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc",
         "/System/Library/Fonts/PingFang.ttc", "/Library/Fonts/Arial Unicode.ttf"]
LAYOUTS = [("A", "template_frame_top", 0), ("B", "template_frame_center", 1), ("C", "clean_gradient_lower", None),
           ("D", "mono_high_contrast", None)]


def _bin(name: str) -> str:
    brew = Path("/opt/homebrew/bin") / name
    return str(brew) if brew.exists() else (shutil.which(name) or name)


FFMPEG, FFPROBE = _bin("ffmpeg"), _bin("ffprobe")


def need_pil():
    try:
        from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat  # noqa: F401
        import numpy  # noqa: F401
    except ImportError as exc:
        raise SystemExit("Pillow + numpy required (use the ComfyUI venv python) or pass --dry-run") from exc


def resolve_profile(tok: str) -> Path:
    p = Path(tok).expanduser()
    if p.is_file():
        return p.resolve()
    hits = sorted(HERE.glob(f"pub_profile_{tok.zfill(2)}_*.json")) if tok.isdigit() else sorted(HERE.glob(f"pub_profile_*{tok}*.json"))
    if not hits:
        raise SystemExit(f"profile not found: {tok}")
    return hits[0]


def duration_of(video: Path) -> float:
    cp = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                        capture_output=True, text=True)
    try:
        return float(cp.stdout.strip())
    except ValueError as exc:
        raise SystemExit(f"cannot read duration of {video}") from exc


def template_candidates(prof: dict, explicit: list[str]) -> list[dict]:
    cs = prof["cover_spec"]
    want = cs["width"] / cs["height"]
    out = []
    for rel in explicit or cs.get("frame_template_assets", []):
        p = Path(rel) if Path(rel).is_absolute() else ROOT / rel
        meta_p = Path(f"{p}.meta.json")
        if not p.exists():
            continue
        meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
        mt = meta.get("measured_tech", {})
        w, h = mt.get("width"), mt.get("height")
        if w and h and abs(w / h - want) / want > 0.02:
            continue  # aspect mismatch: never stretch a frame template
        out.append({"path": str(p), "rel": str(p.relative_to(ROOT)) if ROOT in p.parents else str(p),
                    "src_size": [w, h], "viewport_bbox": mt.get("transparent_viewport_bbox")})
    return out


def extract(video: Path, t: float, dst: Path, w: int) -> bool:
    cp = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video),
                         "-frames:v", "1", "-vf", f"scale={w}:-2:flags=lanczos", str(dst)], capture_output=True)
    return cp.returncode == 0 and dst.exists()


def score_frame(path: Path) -> dict:
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(path).convert("RGB")
    im.thumbnail((360, 360))
    arr = np.asarray(im).astype("float32")
    luma = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
    edges = np.asarray(im.convert("L").filter(ImageFilter.FIND_EDGES)).astype("float32")
    rg, yb = arr[..., 0] - arr[..., 1], 0.5 * (arr[..., 0] + arr[..., 1]) - arr[..., 2]
    colorful = float(np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2))
    mean_l = float(luma.mean())
    exposure = 1.0 - abs(mean_l - 118.0) / 118.0
    sharp = float(edges.var())
    return {"mean_luma": round(mean_l, 1), "rms_contrast": round(float(luma.std()), 1), "colorfulness": round(colorful, 1),
            "sharpness": round(sharp, 1), "score": round(0.45 * min(sharp / 900, 1.5) + 0.35 * min(colorful / 60, 1.5)
                                                         + 0.2 * max(exposure, 0), 4)}


def fit_cover(img, size):
    from PIL import Image
    tw, th = size
    s = max(tw / img.width, th / img.height)
    r = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.Resampling.LANCZOS)
    l, t = (r.width - tw) // 2, (r.height - th) // 2
    return r.crop((l, t, l + tw, t + th)).convert("RGBA")


def font(size: int, explicit: str | None):
    from PIL import ImageFont
    for fp in ([explicit] if explicit else []) + FONTS:
        if fp and Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def wrap_title(title: str, draw, fnt, max_w: int) -> list[str]:
    if draw.textlength(title, font=fnt) <= max_w or len(title) < 6:
        return [title]
    cut = len(title) // 2
    for sep in ("｜", "|", "，", " ", "·", "："):
        if sep in title:
            idx = min((i for i, ch in enumerate(title) if ch == sep), key=lambda i: abs(i - cut))
            return [title[:idx].strip(), title[idx + 1:].strip()]
    return [title[:cut], title[cut:]]


def place_text(canvas, box, title, subtitle, anchor, fnt_path, accent):
    """Auto-fit title/subtitle in box=[x,y,w,h]; anchor in {'top','center','lower'}; returns union bbox."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(canvas)
    x, y, w, h = box
    size = int(min(w * 0.16, canvas.height * 0.075))
    while size > 18:
        f = font(size, fnt_path)
        lines = wrap_title(title, d, f, int(w * 0.92))
        widest = max(d.textlength(ln, font=f) for ln in lines)
        if widest <= w * 0.92 and len(lines) <= 2:
            break
        size -= 4
    sf = font(max(18, int(size * 0.42)), fnt_path)
    line_h, gap = int(size * 1.18), int(size * 0.35)
    block_h = line_h * len(lines) + (gap + int(size * 0.5) if subtitle else 0)
    top = {"top": y + int(h * 0.06), "center": y + (h - block_h) // 2, "lower": y + h - block_h - int(h * 0.06)}[anchor]
    boxes, cy = [], top
    stroke = max(3, size // 14)
    for ln in lines:
        lw = d.textlength(ln, font=f)
        lx = x + (w - lw) / 2
        d.text((lx, cy), ln, font=f, fill=accent, stroke_width=stroke, stroke_fill=(8, 10, 16))
        boxes.append(d.textbbox((lx, cy), ln, font=f, stroke_width=stroke))
        cy += line_h
    if subtitle:
        cy += gap
        sw = d.textlength(subtitle, font=sf)
        d.text((x + (w - sw) / 2, cy), subtitle, font=sf, fill=(245, 245, 245), stroke_width=2, stroke_fill=(8, 10, 16))
        boxes.append(d.textbbox((x + (w - sw) / 2, cy), subtitle, font=sf, stroke_width=2))
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]


def inside(xyxy, box_xywh) -> bool:
    x, y, w, h = box_xywh
    return xyxy[0] >= x and xyxy[1] >= y and xyxy[2] <= x + w and xyxy[3] <= y + h


def scaled_viewport(tpl: dict, size) -> list[int] | None:
    vb, src = tpl.get("viewport_bbox"), tpl.get("src_size")
    if not vb or not src or not src[0]:
        return None
    sx, sy = size[0] / src[0], size[1] / src[1]
    return [round(vb[0] * sx), round(vb[1] * sy), round(vb[2] * sx), round(vb[3] * sy)]


def intersect(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    return [x1, y1, max(0, x2 - x1), max(0, y2 - y1)]


def save_within(img, path: Path, fmt: str, max_kb: int) -> int:
    if fmt == "png":
        img.convert("RGB").save(path, "PNG", optimize=True)
        return path.stat().st_size // 1024
    q = 94
    while True:
        img.convert("RGB").save(path, "JPEG", quality=q, optimize=True, progressive=True, subsampling=0 if q >= 90 else 2)
        if path.stat().st_size <= max_kb * 1024 or q <= 60:
            return path.stat().st_size // 1024
        q -= 6


def text_contrast(canvas, bbox, accent) -> float:
    """Approximate WCAG contrast between title fill colour and the mean background under the text bbox."""
    from PIL import ImageStat

    def rel_l(rgb):
        c = [v / 255 for v in rgb]
        c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

    region = canvas.convert("RGB").crop(tuple(int(v) for v in bbox))
    bg = ImageStat.Stat(region).mean[:3]
    l1, l2 = sorted([rel_l(accent), rel_l(bg)], reverse=True)
    return round((l1 + 0.05) / (l2 + 0.05), 2)


def build_variant(frame_png: Path, layout: str, tpl: dict | None, prof: dict, args):
    from PIL import Image, ImageDraw, ImageEnhance
    cs = prof["cover_spec"]
    size = (cs["width"], cs["height"])
    base = fit_cover(Image.open(frame_png).convert("RGB"), size)
    safe = list(cs["title_safe_bbox_px"])
    accent = (255, 214, 64)
    anchor = "top"
    if layout == "mono_high_contrast":
        base = ImageEnhance.Brightness(ImageEnhance.Color(base).enhance(0.15)).enhance(0.55).convert("RGBA")
        accent, anchor = (255, 72, 72), "center"
    elif layout == "clean_gradient_lower":
        grad = Image.new("L", (1, 256))
        grad.putdata([int(max(0, (i - 96)) * 1.25) for i in range(256)])
        shade = Image.new("RGBA", size, (6, 8, 14, 0))
        shade.putalpha(grad.resize(size))
        base = Image.alpha_composite(base, shade)
        accent, anchor = (255, 255, 255), "lower"
    elif layout == "template_frame_center":
        anchor = "center"
    if tpl:
        frame = Image.open(tpl["path"]).convert("RGBA").resize(size, Image.Resampling.LANCZOS)
        base = Image.alpha_composite(base, frame)
        vp = scaled_viewport(tpl, size)
        if vp:
            safe = intersect(safe, vp)
    if layout.startswith("template"):
        band = Image.new("RGBA", size, (0, 0, 0, 0))
        ImageDraw.Draw(band).rectangle([safe[0], safe[1], safe[0] + safe[2], safe[1] + safe[3]], fill=(0, 0, 0, 70))
        base = Image.alpha_composite(base, band)
    bbox = place_text(base, safe, args.title, args.subtitle, anchor, args.font, accent)
    checks = {"inside_title_safe": inside(bbox, cs["title_safe_bbox_px"]),
              "inside_template_viewport": inside(bbox, safe) if tpl else None,
              "inside_secondary_crops": {c["label"]: inside(bbox, c["bbox"]) for c in cs.get("secondary_crops", [])
                                         if not c["label"].endswith("_avoid")}}
    crops_ok = list(checks["inside_secondary_crops"].values())
    avoid_ok = [not overlaps(bbox, c["bbox"]) for c in cs.get("secondary_crops", []) if c["label"].endswith("_avoid")]
    checks["avoid_zones_clear"] = all(avoid_ok) if avoid_ok else None
    contrast = text_contrast(base, bbox, accent)
    checks["title_contrast_ratio"] = contrast
    verdict = checks["inside_title_safe"] and all(crops_ok) and (checks["avoid_zones_clear"] is not False) and contrast >= 3.0
    return base, [int(v) for v in bbox], safe, checks, "PASS" if verdict else "FAIL"


def overlaps(xyxy, box_xywh) -> bool:
    x, y, w, h = box_xywh
    return not (xyxy[2] <= x or xyxy[0] >= x + w or xyxy[3] <= y or xyxy[1] >= y + h)


def grid_png(variants: list[dict], prof: dict, dst: Path, fnt_path):
    from PIL import Image, ImageDraw
    cs = prof["cover_spec"]
    W, H = cs["width"], cs["height"]
    tw = 480 if H >= W else 760
    th = round(H * tw / W)
    cols = 4 if H >= W else 2
    rows = (len(variants) + cols - 1) // cols
    pad, head = 24, 56
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + pad + head) + pad + 40), (14, 16, 22))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 10), f"{prof['profile_id']}  cover {W}x{H}  green=title-safe  yellow=secondary crops  red=avoid  cyan=text",
           font=font(20, fnt_path), fill=(220, 220, 220))
    s = tw / W
    for i, v in enumerate(variants):
        cx, cy = pad + (i % cols) * (tw + pad), 40 + pad + (i // cols) * (th + pad + head)
        im = v["image"].convert("RGB").resize((tw, th))
        dd = ImageDraw.Draw(im, "RGBA")
        sx, sy, sw, sh = cs["title_safe_bbox_px"]
        dd.rectangle([sx * s, sy * s, (sx + sw) * s, (sy + sh) * s], outline=(60, 230, 120, 255), width=3)
        for c in cs.get("secondary_crops", []):
            x, y, w, h = c["bbox"]
            col = (255, 60, 60, 90) if c["label"].endswith("_avoid") else None
            dd.rectangle([x * s, y * s, (x + w) * s, (y + h) * s], fill=col, outline=(255, 210, 0, 255), width=2)
        b = v["text_bbox"]
        dd.rectangle([b[0] * s, b[1] * s, b[2] * s, b[3] * s], outline=(0, 220, 255, 255), width=2)
        sheet.paste(im, (cx, cy))
        col = (90, 230, 130) if v["verdict"] == "PASS" else (255, 90, 90)
        d.text((cx, cy + th + 6), f"{v['variant']} {v['layout']}  {v['verdict']}  CR={v['checks']['title_contrast_ratio']}",
               font=font(18, fnt_path), fill=col)
        d.text((cx, cy + th + 30), f"t={v['frame_time_sec']}s score={v['frame_metrics']['score']}", font=font(16, fnt_path),
               fill=(170, 170, 170))
    sheet.save(dst, "PNG", optimize=True)


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Export 3-4 A/B cover variants + safe-zone verification grid for a pub profile.")
    ap.add_argument("video", help="Source video to pull cover frames from.")
    ap.add_argument("--profile", required=True, help="pub_profile JSON path, number (01) or slug fragment.")
    ap.add_argument("--title", default="真相藏在最后一道光里", help="Main cover title (CJK supported).")
    ap.add_argument("--subtitle", default="", help="Optional subtitle line.")
    ap.add_argument("--times", default=None, help="Comma list of frame times in seconds (default: auto-scored).")
    ap.add_argument("--templates", default=None, help="Comma list of 21_ cover frame PNGs (default: profile cover_spec).")
    ap.add_argument("--variants", type=int, choices=[3, 4], default=4, help="Number of variants.")
    ap.add_argument("--candidates", type=int, default=10, help="Auto mode: frames sampled for scoring.")
    ap.add_argument("--font", default=None, help="Explicit font file.")
    ap.add_argument("--out-dir", default="./cover_ab_out", help="Output directory.")
    ap.add_argument("--dry-run", action="store_true", help="Print the plan JSON without rendering.")
    return ap.parse_args()


def main() -> int:
    a = parse_args()
    video = Path(a.video).expanduser().resolve()
    if not video.is_file():
        print(f"ERROR: video not found: {video}", file=sys.stderr)
        return 1
    pp = resolve_profile(a.profile)
    prof = json.loads(pp.read_text(encoding="utf-8"))
    cs = prof["cover_spec"]
    dur = duration_of(video)
    tpls = template_candidates(prof, [t.strip() for t in a.templates.split(",")] if a.templates else [])
    if a.times:
        times = [min(max(0.0, float(t)), max(0.0, dur - 0.05)) for t in a.times.split(",")][: a.variants]
    else:
        n = max(a.variants, a.candidates)
        times = [round(dur * (0.08 + 0.84 * i / (n - 1)), 3) for i in range(n)]
    out_dir = Path(a.out_dir).expanduser().resolve()
    stem = f"{video.stem}__{prof['profile_id'].replace('pub_profile_', '')}"
    ext = cs.get("format", "jpg")
    plan = {"video": str(video), "duration_sec": round(dur, 3), "profile_id": prof["profile_id"],
            "cover_size": [cs["width"], cs["height"]], "title_safe_bbox_px": cs["title_safe_bbox_px"],
            "templates_aspect_matched": [t["rel"] for t in tpls], "candidate_times": times,
            "layouts": [l[:2] for l in LAYOUTS[: a.variants]],
            "outputs": [str(out_dir / f"{stem}__cover_{l[0]}.{ext}") for l in LAYOUTS[: a.variants]]
            + [str(out_dir / f"{stem}__safezone_grid.png"), str(out_dir / f"{stem}__cover_ab_manifest.json")]}
    if a.dry_run:
        print(json.dumps({"dry_run": True, **plan}, ensure_ascii=False, indent=2))
        return 0
    need_pil()
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cat50_cover_") as td:
        cands = []
        for i, t in enumerate(times):
            fp = Path(td) / f"cand_{i:02d}.png"
            if extract(video, t, fp, max(cs["width"], cs["height"])):
                cands.append({"t": t, "png": fp, "metrics": score_frame(fp)})
        if len(cands) < a.variants:
            print("ERROR: could not extract enough frames", file=sys.stderr)
            return 1
        if not a.times:  # greedy pick of top scores with minimum temporal spacing
            ranked, picked = sorted(cands, key=lambda c: -c["metrics"]["score"]), []
            for c in ranked:
                if all(abs(c["t"] - p["t"]) >= dur / (a.variants * 2.5) for p in picked):
                    picked.append(c)
                if len(picked) == a.variants:
                    break
            for c in ranked:
                if len(picked) < a.variants and c not in picked:
                    picked.append(c)
            cands = picked
        variants = []
        for (vid, layout, ti), c in zip(LAYOUTS[: a.variants], cands):
            tpl = tpls[ti % len(tpls)] if (ti is not None and tpls) else None
            img, bbox, safe, checks, verdict = build_variant(c["png"], layout, tpl, prof, a)
            dst = out_dir / f"{stem}__cover_{vid}.{ext}"
            kb = save_within(img, dst, ext, int(cs.get("max_kb", 2048)))
            variants.append({"variant": vid, "layout": layout, "frame_time_sec": c["t"], "frame_metrics": c["metrics"],
                             "template": tpl["rel"] if tpl else None, "text_safe_box_used": safe, "text_bbox": bbox,
                             "checks": checks, "verdict": verdict, "file": str(dst), "file_kb": kb, "image": img})
        grid = out_dir / f"{stem}__safezone_grid.png"
        grid_png(variants, prof, grid, a.font)
    manifest = {**plan, "grid_png": str(grid), "variants": [{k: v for k, v in x.items() if k != "image"} for x in variants],
                "all_pass": all(v["verdict"] == "PASS" for v in variants), "contains_people": False,
                "ab_test_note_zh": "同一时段轮换投放或用平台封面实验功能，单变量对比：每次只改版式或帧，不同时改标题。"}
    man = out_dir / f"{stem}__cover_ab_manifest.json"
    man.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(man), "grid_png": str(grid), "all_pass": manifest["all_pass"],
                      "variants": [(v["variant"], v["verdict"], v["file_kb"]) for v in variants]}, ensure_ascii=False))
    return 0 if manifest["all_pass"] else 2


if __name__ == "__main__":
    sys.exit(main())
