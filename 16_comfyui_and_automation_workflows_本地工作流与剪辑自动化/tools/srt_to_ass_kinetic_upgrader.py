#!/usr/bin/env python3
"""Upgrade plain .srt subtitles into styled, kinetic-animated .ass subtitles using the
presets inside `12_subtitle_styles_and_presets_字幕样式与剪辑预设/` (preset_01..preset_07).
Pure Python standard library — zero third-party dependencies.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_PRESETS_DIR = (
    Path(__file__).resolve().parents[2]
    / "12_subtitle_styles_and_presets_字幕样式与剪辑预设"
)


def discover_presets(presets_dir: Path) -> dict[str, dict]:
    found: dict[str, dict] = {}
    if not presets_dir.exists():
        return found
    for jp in sorted(presets_dir.glob("preset_*.json")):
        data = json.loads(jp.read_text(encoding="utf-8"))
        pid = data.get("preset_id")
        comp = data.get("companion_files", {})
        ass_name = comp.get("ass")
        if pid and ass_name and (presets_dir / ass_name).exists():
            data["_ass_path"] = str(presets_dir / ass_name)
            data["_json_path"] = str(jp)
            found[pid] = data
    return found


def parse_srt_timestamp(ts: str) -> float:
    m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)", ts.strip())
    if not m:
        raise ValueError(f"Invalid SRT timestamp: {ts}")
    hh, mm, ss, ms = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4).ljust(3, "0")[:3])
    return hh * 3600 + mm * 60 + ss + ms / 1000.0


def format_ass_timestamp(sec: float) -> str:
    sec = max(0.0, sec)
    cs_total = int(round(sec * 100))
    cs = cs_total % 100
    s_total = cs_total // 100
    s = s_total % 60
    m_total = s_total // 60
    m = m_total % 60
    h = m_total // 60
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def parse_srt(text: str) -> list[dict]:
    blocks = re.split(r"\r?\n\s*\r?\n", text.lstrip("\ufeff").strip())
    entries: list[dict] = []
    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        tc_idx = 1 if "-->" in lines[1] else (0 if "-->" in lines[0] else -1)
        if tc_idx < 0:
            continue
        start_s, end_s = [p.strip() for p in lines[tc_idx].split("-->", 1)]
        body = r"\N".join(lines[tc_idx + 1 :])
        entries.append({
            "index": len(entries) + 1,
            "start": parse_srt_timestamp(start_s),
            "end": parse_srt_timestamp(end_s),
            "text": body,
        })
    return entries


def extract_ass_header(ass_template: str) -> str:
    marker = "[Events]"
    idx = ass_template.find(marker)
    if idx < 0:
        raise ValueError("ASS template preset missing [Events] section")
    lines = ass_template[idx:].splitlines()
    fmt_line = next((ln for ln in lines if ln.startswith("Format:")), None)
    if not fmt_line:
        fmt_line = "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"
    return ass_template[:idx].rstrip() + "\n\n[Events]\n" + fmt_line + "\n"


def upgrade_srt_to_ass(
    entries: list[dict],
    preset: dict,
    highlight_mode: str,
    highlight_every: int,
    sub_fade: str,
) -> str:
    ass_src = Path(preset["_ass_path"]).read_text(encoding="utf-8")
    header = extract_ass_header(ass_src)
    main_override = preset.get("kinetic_ass_override", r"{\fad(90,90)}")
    has_sub_style = "Style: Sub," in header

    out_lines = [header]
    for i, item in enumerate(entries):
        raw = item["text"]
        is_main = False
        if highlight_mode == "all":
            is_main = True
        elif highlight_mode == "first":
            is_main = (i == 0)
        elif highlight_mode == "auto":
            is_main = (
                i == 0
                or any(ch in raw for ch in ("!", "！", "?", "？", "【", "】"))
                or (highlight_every > 0 and i % highlight_every == 0)
            )
        style = "Main" if (is_main or not has_sub_style) else "Sub"
        override = main_override if style == "Main" else sub_fade
        start_ass = format_ass_timestamp(item["start"])
        end_ass = format_ass_timestamp(item["end"])
        out_lines.append(f"Dialogue: 0,{start_ass},{end_ass},{style},,0,0,0,,{override}{raw}\n")
    return "".join(out_lines)


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Upgrade plain .srt subtitles into kinetic-animated .ass using 12_ presets.")
    p.add_argument("-i", "--input", help="Input .srt subtitle file.")
    p.add_argument("-o", "--output", help="Output styled .ass subtitle file.")
    p.add_argument("--preset", default="preset_01", help="Preset ID from 12_subtitle_styles_and_presets (default: preset_01).")
    p.add_argument("--presets-dir", default=str(DEFAULT_PRESETS_DIR), help="Directory containing preset_*.json & preset_*.ass.")
    p.add_argument("--highlight-mode", choices=("auto", "all", "first", "none"), default="auto", help="Which cues receive kinetic Main style.")
    p.add_argument("--highlight-every", type=int, default=4, help="In auto mode, emphasize every Nth cue (default: 4; 0 disables periodic).")
    p.add_argument("--sub-fade", default=r"{\fad(80,80)}", help="ASS override tag applied to Sub cues.")
    p.add_argument("--list-presets", action="store_true", help="List available 12_ presets and exit.")
    p.add_argument("--dry-run", action="store_true", help="Parse SRT and print summary without writing output file.")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    presets = discover_presets(Path(args.presets_dir))
    if args.list_presets:
        summary = {k: {"title": v.get("title"), "resolution": v.get("resolution"), "ass": v["_ass_path"]} for k, v in presets.items()}
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    if not args.input or not args.output:
        print("Error: --input and --output are required unless --list-presets is passed.", file=sys.stderr)
        return 2
    if args.preset not in presets:
        print(f"Unknown preset '{args.preset}'. Available: {', '.join(sorted(presets))}", file=sys.stderr)
        return 1
    in_path = Path(args.input)
    if not in_path.exists():
        print(f"Input SRT not found: {in_path}", file=sys.stderr)
        return 1
    entries = parse_srt(in_path.read_text(encoding="utf-8"))
    if not entries:
        print(f"No valid SRT subtitle cues parsed from {in_path}", file=sys.stderr)
        return 1
    ass_text = upgrade_srt_to_ass(entries, presets[args.preset], args.highlight_mode, args.highlight_every, args.sub_fade)
    if args.dry_run:
        print(json.dumps({
            "input": str(in_path),
            "output": args.output,
            "preset": args.preset,
            "cue_count": len(entries),
            "preview_first_dialogue": next((ln for ln in ass_text.splitlines() if ln.startswith("Dialogue:")), ""),
            "dry_run": True,
        }, ensure_ascii=False, indent=2))
        return 0
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(ass_text, encoding="utf-8")
    print(json.dumps({
        "preset": args.preset,
        "title": presets[args.preset].get("title"),
        "cues_upgraded": len(entries),
        "output_ass": str(out_path),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
