#!/usr/bin/env python3
"""AI chapter & metadata packager: 26_ *.edit.json or 43_ script_pack_*.json -> ready-to-paste publish metadata.

Outputs per episode: YouTube chapter block (validated against 00:00 / >=3 chapters / >=10 s rules), Bilibili chapter
list, WeChat Channels description timeline, bilingual per-platform title + description templates trimmed to each
profile's title_spec limits, AI-generated & zero-human disclosure lines, and a technical manifest JSON (canvas,
fps, duration, shot table, asset existence audit, loudness targets, recommended pub_profile_* targets).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CJK = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]+")
PROFILE_BY_ASPECT = {"9:16": ["01", "03", "06", "09", "11", "12"], "16:9": ["04", "07", "10", "14"],
                     "3:4": ["05"], "1:1": ["15"]}
PLATFORM_PROFILES = {"douyin": "01", "wechat_channels": "03", "xiaohongshu": "05", "bilibili": "07", "youtube": "10",
                     "tiktok": "11", "kuaishou": "12"}
DISCLOSE_ZH = "本视频画面由 AI 辅助生成与剪辑，不含真人出镜；旁白（如有）为 AI 合成语音；配乐与音效均来自本地零版权素材库。"
DISCLOSE_EN = ("Visuals were AI-assisted and no real people appear; narration (if any) is AI-synthesised speech. "
               "All music and SFX come from a royalty-free local library.")


def ts(sec: float) -> str:
    s = int(round(sec))
    h, m, s = s // 3600, (s % 3600) // 60, s % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def label_from_path(p: str | None) -> str:
    if not p:
        return ""
    runs = CJK.findall(Path(p).stem)
    return max(runs, key=len) if runs else Path(p).stem.split("_")[-1]


def clip(text: str, n: int) -> str:
    text = text.strip()
    return text if len(text) <= n else text[: max(1, n - 1)] + "…"


def vo_label(vo: str, n: int = 16) -> str:
    parts = [p for p in re.split(r"[，。！？,；;—]+", vo) if p.strip()]
    if not parts:
        return ""
    head = parts[0]
    if len(head) < 6 and len(parts) > 1:
        head = head + "，" + parts[1]
    return clip(head, n)


def segments_from_edit(d: dict) -> tuple[list[dict], dict]:
    segs, t = [], 0.0
    subs = (d.get("subtitles") or {}).get("lines", [])
    for i, s in enumerate(d.get("shots", [])):
        dur = float(s.get("duration", 0))
        start, end = t, t + dur
        hit = [ln["text"] for ln in subs if ln.get("start", 0) < end and ln.get("end", 0) > start]
        segs.append({"id": s.get("id", f"s{i + 1}"), "start": round(start, 3), "end": round(end, 3),
                     "label_zh": hit[0] if hit else label_from_path(s.get("path")), "label_en": f"Shot {i + 1}",
                     "assets": [s.get("path")] + ([s["transition_out"]["path"]] if s.get("transition_out", {}).get("path") else [])})
        xf = float((s.get("transition_out") or {}).get("micro_xfade", 0) or 0)
        t = end - xf
    info = {"source_kind": "timeline_edit_json", "id": d.get("recipe_id"), "title_zh": d.get("title_zh", ""),
            "title_en": d.get("title_en", ""), "desc_zh": d.get("description_zh", ""), "desc_en": d.get("description_en", ""),
            "canvas": d.get("canvas", {}), "genre": d.get("genre", ""), "audio_master": (d.get("audio") or {}).get("master", {}),
            "extra_assets": [o.get("path") for o in d.get("overlays", [])] + [((d.get("audio") or {}).get("bgm") or {}).get("path")]
            + [((d.get("global_lut") or {}).get("path"))] + [((d.get("subtitles") or {}).get("path"))]}
    return segs, info


def segments_from_episode(ep: dict, pack: dict) -> tuple[list[dict], dict]:
    segs, t = [], 0.0
    for i, s in enumerate(ep.get("shots", [])):
        start = float(s.get("start_sec", t))
        end = float(s.get("end_sec", start + float(s.get("duration_sec", 0))))
        vo = (s.get("vo_slot") or {}).get("script_line_zh") or ""
        segs.append({"id": s.get("shot_id", f"S{i + 1:02d}"), "start": start, "end": end,
                     "label_zh": vo_label(vo) if vo else label_from_path(s.get("visual_asset_path")),
                     "label_en": clip(s.get("framing_notes") or f"Shot {i + 1}", 48),
                     "assets": [s.get("visual_asset_path"), s.get("transition_path")] + list(s.get("overlay_paths") or [])})
        t = end
    w, h = (ep.get("resolution") or "x").split("x") if ep.get("resolution") else (None, None)
    info = {"source_kind": "script_pack_episode", "id": ep.get("episode_id"), "pack_id": pack.get("pack_id"),
            "title_zh": ep.get("title_zh", ""), "title_en": ep.get("title_en", ""), "desc_zh": ep.get("logline_zh", ""),
            "desc_en": ep.get("logline_en", ""), "genre": pack.get("genre_zh", ""),
            "canvas": pack.get("canvas") or {"width": int(w) if w else None, "height": int(h) if h else None,
                                              "fps": ep.get("fps"), "aspect_ratio": ep.get("aspect_ratio")},
            "audio_master": {"target_lufs": -14.0, "true_peak_db": -1.5},
            "extra_assets": [(ep.get("audio_architecture") or {}).get("score_bundle_path")]}
    return segs, info


def chapters(segs: list[dict], min_len: float) -> list[dict]:
    out: list[dict] = []
    for s in segs:
        if out and (out[-1]["end"] - out[-1]["start"]) < min_len:
            out[-1]["end"] = s["end"]
            continue
        out.append({"start": s["start"], "end": s["end"], "label_zh": s["label_zh"], "label_en": s["label_en"]})
    if len(out) > 1 and out[-1]["end"] - out[-1]["start"] < min_len:
        tail = out.pop()
        out[-1]["end"] = tail["end"]
    if out:
        out[0]["start"] = 0.0
    return out


def load_profile(num: str) -> dict:
    hits = sorted(HERE.glob(f"pub_profile_{num}_*.json"))
    return json.loads(hits[0].read_text(encoding="utf-8")) if hits else {}


def package(segs: list[dict], info: dict, out_dir: Path | None, dry: bool) -> dict:
    total = round(max((s["end"] for s in segs), default=0.0), 3)
    yt_p, bili_p = load_profile("10").get("chapter_spec", {}), load_profile("07").get("chapter_spec", {})
    yt = chapters(segs, float(yt_p.get("min_chapter_sec", 10)))
    yt_ok = len(yt) >= int(yt_p.get("min_chapters", 3)) and all(c["end"] - c["start"] >= 10 for c in yt)
    bili = chapters(segs, float(bili_p.get("min_chapter_sec", 10)))
    wx = chapters(segs, 15.0)
    yt_txt = "\n".join(f"{ts(c['start'])} {c['label_zh']} | {c['label_en']}" for c in yt)
    bili_txt = "\n".join(f"{ts(c['start'])} {c['label_zh']}" for c in bili)
    wx_txt = "\n".join(f"【{ts(c['start'])}】{c['label_zh']}" for c in wx)
    titles = {}
    for plat, num in PLATFORM_PROFILES.items():
        spec = load_profile(num).get("title_spec", {})
        rec = int(spec.get("recommended_chars_zh", 24))
        en_cap = int(spec.get("max_chars_en", 100))
        tags = int(spec.get("max_hashtags", 3))
        genre_tag = f"#{info['genre']}" if info.get("genre") and not str(info["genre"]).isascii() else "#AI短剧"
        hashtags = [genre_tag, "#AI生成", "#原创剧情"][:tags]
        titles[plat] = {"title_zh": clip(info["title_zh"], rec), "title_en": clip(info["title_en"], en_cap),
                        "hashtags": hashtags, "profile": f"pub_profile_{num}"}
    md = [f"# Publish Metadata — {info['title_zh']} / {info['title_en']}", "",
          f"- Source: `{info['source_kind']}` · id `{info.get('id')}` · duration {ts(total)} ({total}s)", "",
          "## 标题模板 / Titles", "", "| 平台 | 中文标题 | English | 话题 |", "| --- | --- | --- | --- |"]
    md += [f"| {p} | {t['title_zh']} | {t['title_en']} | {' '.join(t['hashtags'])} |" for p, t in titles.items()]
    md += ["", "## 简介模板 / Description", "", clip(info.get("desc_zh", ""), 300), "", clip(info.get("desc_en", ""), 400), "",
           DISCLOSE_ZH, DISCLOSE_EN, "", "## YouTube Chapters" + ("" if yt_ok else " (INVALID: needs 00:00 + >=3 chapters of >=10 s)"),
           "", "```", yt_txt, "```", "", "## B站章节", "", "```", bili_txt, "```", "", "## 视频号描述时间轴", "", "```", wx_txt, "```", ""]
    assets = sorted({a for s in segs for a in s["assets"] if a} | {a for a in info.get("extra_assets", []) if a})
    audit = [{"path": a, "exists": (ROOT / a).exists()} for a in assets]
    aspect = (info.get("canvas") or {}).get("aspect_ratio") or "9:16"
    manifest = {"tool": "ai_chapter_metadata_packager.py", "source_kind": info["source_kind"], "id": info.get("id"),
                "pack_id": info.get("pack_id"), "title_zh": info["title_zh"], "title_en": info["title_en"],
                "canvas": info.get("canvas"), "duration_sec": total, "shot_count": len(segs),
                "shots": [{k: s[k] for k in ("id", "start", "end", "label_zh", "label_en")} for s in segs],
                "chapters": {"youtube": yt, "youtube_valid": yt_ok, "bilibili": bili, "wechat_timeline": wx},
                "titles": titles, "audio_master_targets": info.get("audio_master"),
                "recommended_profiles": [p.name for n in PROFILE_BY_ASPECT.get(aspect, []) for p in sorted(HERE.glob(f"pub_profile_{n}_*.json"))],
                "asset_audit": {"total": len(audit), "missing": [x["path"] for x in audit if not x["exists"]]},
                "contains_people": False, "contains_vocals": False, "disclosure_zh": DISCLOSE_ZH, "disclosure_en": DISCLOSE_EN}
    files = {}
    if out_dir and not dry:
        out_dir.mkdir(parents=True, exist_ok=True)
        base = str(info.get("id") or "episode")
        for suffix, body in (("chapters_youtube.txt", yt_txt), ("chapters_bilibili.txt", bili_txt),
                             ("timeline_wechat.txt", wx_txt), ("publish_metadata.md", "\n".join(md)),
                             ("tech_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))):
            p = out_dir / f"{base}__{suffix}"
            p.write_text(body + "\n", encoding="utf-8")
            files[suffix] = str(p)
    return {"id": info.get("id"), "duration_sec": total, "youtube_valid": yt_ok, "chapters_youtube": len(yt),
            "chapters_bilibili": len(bili), "missing_assets": len(manifest["asset_audit"]["missing"]), "files": files,
            **({"preview_youtube": yt_txt, "preview_bilibili": bili_txt} if dry else {})}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Export chapters, bilingual titles/descriptions and a tech manifest from "
                                             "a 26_ .edit.json or 43_ script_pack_*.json.")
    ap.add_argument("source", help="Path to *.edit.json or script_pack_*.json.")
    ap.add_argument("--episode", default="all", help="Script packs: 1-based episode number or 'all' (default).")
    ap.add_argument("--out-dir", default="./publish_metadata", help="Output directory.")
    ap.add_argument("--dry-run", action="store_true", help="Print previews/summary JSON without writing files.")
    return ap.parse_args()


def main() -> int:
    a = parse_args()
    src = Path(a.source).expanduser().resolve()
    if not src.is_file():
        print(f"ERROR: source not found: {src}", file=sys.stderr)
        return 1
    try:
        d = json.loads(src.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
        return 1
    out_dir = Path(a.out_dir).expanduser().resolve()
    jobs = []
    if "episodes" in d:
        eps = d["episodes"]
        if a.episode != "all":
            idx = int(a.episode) - 1
            if not 0 <= idx < len(eps):
                print(f"ERROR: episode {a.episode} out of range 1..{len(eps)}", file=sys.stderr)
                return 1
            eps = [eps[idx]]
        jobs = [segments_from_episode(ep, d) for ep in eps]
    elif "shots" in d:
        jobs = [segments_from_edit(d)]
    else:
        print("ERROR: unsupported JSON (needs 'shots' or 'episodes')", file=sys.stderr)
        return 1
    results = [package(segs, info, out_dir, a.dry_run) for segs, info in jobs]
    print(json.dumps({"source": str(src), "dry_run": a.dry_run, "episodes": results}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
