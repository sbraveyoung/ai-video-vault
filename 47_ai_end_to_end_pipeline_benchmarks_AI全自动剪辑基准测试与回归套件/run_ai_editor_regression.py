#!/usr/bin/env python3
"""AI Editor End-to-End Regression Suite (category 47).

Checks, in one command, that the whole AI auto-edit toolchain of this vault is healthy:
  1. ai_asset_retriever.py   - index load + per-category search latency SLA (< 200 ms / query)
  2. ai_timeline_renderer.py - --dry-run graph build on sampled (--quick) or all (--full) recipe_*.edit.json
                               + 100% on-disk reference check of every "path" inside each recipe
  3. ai_meta_validator.py    - strict 1:1 sidecar parity / schema audit (26,47 in --quick, all in --full)
  4. FFmpeg capabilities     - gbrp `screen` blend, libvpx-vp9 alpha decode (yuva420p), afir IR convolution,
                               lut3d .cube grading, loudnorm/alimiter/libx264 availability
  5. Render proof inventory  - 26_/renders/ai_cut_*.mp4 count + sidecar parity

Usage:
  python -B run_ai_editor_regression.py --quick          # ~20 sampled recipes, cats 26,47 strict
  python -B run_ai_editor_regression.py --full --json    # all recipes, all categories, JSON report
Exit code 0 only if every check PASSes.
"""

from __future__ import annotations

import argparse
import inspect
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

sys.dont_write_bytecode = True


def _bin(name: str) -> str:
    brew = Path("/opt/homebrew/bin") / name
    return str(brew) if brew.exists() else (shutil.which(name) or name)


ROOT = Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or Path(__file__).resolve().parents[1]).resolve()
ENGINE = ROOT / "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库"
VALIDATOR = ROOT / "16_comfyui_and_automation_workflows_本地工作流与剪辑自动化" / "tools" / "ai_meta_validator.py"
FFMPEG = _bin("ffmpeg")
LATENCY_SLA_MS = 200.0
QUICK_QUERIES = [
    ("08", "9:16", "雨夜 霓虹"), ("28", None, "悬疑"), ("29", "9:16", None), ("30", "16:9", None),
    ("03", None, None), ("23", None, "樱花"), ("22", "16:9", "柱状"), ("26", None, "recipe"),
]


def _cats_on_disk() -> list[str]:
    return sorted(d.name[:2] for d in ROOT.iterdir() if d.is_dir() and re.match(r"^\d{2}_", d.name))


def check_retrieval(full: bool) -> dict:
    sys.path.insert(0, str(ENGINE))
    from ai_asset_retriever import AssetRetriever  # noqa: E402

    t0 = time.perf_counter()
    ret = AssetRetriever(repo_root=ROOT)
    load_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    queries = list(QUICK_QUERIES)
    if full:
        queries += [(c, None, None) for c in _cats_on_disk()]
    rows, worst = [], 0.0
    for cat, aspect, q in queries:
        t1 = time.perf_counter()
        res = ret.search(category=cat, aspect=aspect, query=q, top_k=5)
        wall = round((time.perf_counter() - t1) * 1000.0, 2)
        worst = max(worst, wall)
        rows.append({"category": cat, "aspect": aspect, "query": q, "ms": wall, "matches": res["total_matches"]})
    ok = worst < LATENCY_SLA_MS and ret.total_assets > 0
    return {"name": "retrieval_latency_sla", "ok": ok, "catalog_size": ret.total_assets, "index_load_ms": load_ms,
            "queries": len(rows), "worst_query_ms": worst, "sla_ms": LATENCY_SLA_MS, "rows": rows}


def _iter_paths(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "path" and isinstance(v, str):
                yield v
            else:
                yield from _iter_paths(v)
    elif isinstance(node, list):
        for v in node:
            yield from _iter_paths(v)


def _recipe_num(p: Path) -> int:
    m = re.search(r"recipe_(\d+)\.edit\.json$", p.name)
    return int(m.group(1)) if m else -1


def check_recipes(full: bool) -> dict:
    sys.path.insert(0, str(ENGINE))
    from ai_timeline_renderer import render_timeline  # noqa: E402

    recipes = sorted((ENGINE / "recipes").glob("recipe_*.edit.json"), key=_recipe_num)
    total = len(recipes)
    if not full:
        recipes = [p for p in recipes if _recipe_num(p) % 5 == 0 or _recipe_num(p) in (1, 77, 89, 97, 99)]
    rows, fails = [], 0
    for p in recipes:
        t0 = time.perf_counter()
        row = {"recipe": p.name}
        try:
            tl = json.loads(p.read_text(encoding="utf-8"))
            missing = [x for x in _iter_paths(tl) if not (ROOT / x).is_file()]
            if missing:
                raise FileNotFoundError(f"{len(missing)} broken ref(s): {missing[:2]}")
            res = render_timeline(tl, Path("/tmp/_ai_regression_dry.mp4"), repo_root=ROOT, dry_run=True)
            row.update(ok=True, duration_sec=res["duration_sec"], aspect=tl["canvas"].get("aspect_ratio"))
        except Exception as exc:  # noqa: BLE001
            fails += 1
            row.update(ok=False, error=str(exc)[:300])
        row["ms"] = round((time.perf_counter() - t0) * 1000.0, 1)
        rows.append(row)
    ok = fails == 0 and total >= 100
    return {"name": "recipe_dryrun", "ok": ok, "library_total": total, "tested": len(rows), "failed": fails,
            "mode": "all" if full else "sampled", "rows": rows}


def check_validator(full: bool) -> dict:
    cmd = [sys.executable, "-B", str(VALIDATOR), "--strict", "--json-report", "-"]
    if not full:
        cmd += ["--category", "26,47"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    try:
        rep = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"name": "meta_validator_strict", "ok": False, "error": (proc.stderr or proc.stdout)[:400]}
    errs, warns = rep.get("total_errors", -1), rep.get("total_warnings", -1)
    ok = errs == 0 and (warns == 0 or full)
    per = {r["category"][:2]: f"{r['meta_count']}/{r['asset_count']} e={r['error_count']} w={r['warning_count']}"
           for r in rep.get("results", [])}
    return {"name": "meta_validator_strict", "ok": ok, "scope": "all" if full else "26,47",
            "categories": rep.get("categories_checked"), "assets": rep.get("total_assets"),
            "metas": rep.get("total_metas"), "errors": errs, "warnings": warns, "per_category": per}


def _ff(args: list[str]) -> tuple[bool, str]:
    proc = subprocess.run([FFMPEG, "-hide_banner", "-nostats", *args], capture_output=True, text=True)
    return proc.returncode == 0, proc.stderr


def _esc(p: Path) -> str:
    s = str(p)
    for ch in (":", "'", "[", "]", ","):
        s = s.replace(ch, f"\\{ch}")
    return s


def _first(pattern: str) -> Path | None:
    hits = sorted(ROOT.glob(pattern))
    return hits[0] if hits else None


def check_ffmpeg() -> dict:
    caps = {}
    ok, _ = _ff(["-f", "lavfi", "-i", "color=c=0x303030:s=64x64:d=0.2", "-f", "lavfi", "-i",
                 "color=c=0x808080:s=64x64:d=0.2", "-filter_complex",
                 "[0:v]format=gbrp[a];[1:v]format=gbrp[b];[a][b]blend=all_mode=screen,format=yuv420p",
                 "-frames:v", "1", "-f", "null", "-"])
    caps["gbrp_screen_blend"] = ok
    webm = _first("44_*/alpha_trans_*_9x16.webm")
    if webm:
        ok, err = _ff(["-c:v", "libvpx-vp9", "-i", str(webm), "-frames:v", "1", "-vf", "showinfo", "-f", "null", "-"])
        caps["libvpx_vp9_alpha_yuva420p"] = ok and "yuva420p" in err
    else:
        caps["libvpx_vp9_alpha_yuva420p"] = False
    ir = _first("36_*/ir_*.wav")
    if ir:
        ok, _ = _ff(["-f", "lavfi", "-i", "sine=f=440:d=0.5:sample_rate=48000", "-i", str(ir), "-filter_complex",
                     "[0:a][1:a]afir", "-f", "null", "-"])
        caps["afir_ir_convolution"] = ok
    else:
        caps["afir_ir_convolution"] = False
    cube = _first("06_*/luts_*/lut_01_*.cube")
    if cube:
        ok, _ = _ff(["-f", "lavfi", "-i", "testsrc2=s=64x64:d=0.2", "-vf", f"format=gbrp,lut3d=file='{_esc(cube)}'",
                     "-frames:v", "1", "-f", "null", "-"])
        caps["lut3d_cube_grade"] = ok
    else:
        caps["lut3d_cube_grade"] = False
    flt = subprocess.run([FFMPEG, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    enc = subprocess.run([FFMPEG, "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    for name in ("loudnorm", "alimiter", "xfade", "zoompan", "alphamerge"):
        caps[f"filter_{name}"] = bool(re.search(rf"\s{name}\s", flt))
    caps["encoder_libx264"] = " libx264 " in enc
    return {"name": "ffmpeg_capabilities", "ok": all(caps.values()), "capabilities": caps,
            "probes": {"vp9_webm": webm.name if webm else None, "ir": ir.name if ir else None,
                       "lut": cube.name if cube else None}}


def check_renders() -> dict:
    mp4s = sorted((ENGINE / "renders").glob("ai_cut_*.mp4"))
    missing = [p.name for p in mp4s if not Path(f"{p}.meta.json").is_file()]
    ok = len(mp4s) >= 40 and not missing
    return {"name": "render_proof_inventory", "ok": ok, "rendered_episodes": len(mp4s), "missing_sidecars": missing}


def check_hybrid_semantic_search() -> dict:
    sys.path.insert(0, str(ENGINE))
    from ai_asset_retriever import AssetRetriever  # noqa: E402

    ret = AssetRetriever(repo_root=ROOT)
    cases = [
        ("gufeng_38", dict(category="38", query="古风酒楼", top_k=5)),
        ("thunder_02_41", dict(category="02,41", query="打雷", top_k=5)),
        ("exclude_loop_bed", dict(category="02,41", query="打雷", exclude_tags=["循环铺底"], top_k=10)),
        ("warm_luma_40_160", dict(color_temp="warm", luma_min=40.0, luma_max=160.0, top_k=5)),
        ("room_pack_01_4angles", dict(room_pack="room_01", top_k=8)),
        ("aspect_3x4_native", dict(aspect="3:4", top_k=10)),
    ]
    rows, worst, ok = [], 0.0, True
    for label, kw in cases:
        t0 = time.perf_counter()
        res = ret.search(**kw)
        ms = round((time.perf_counter() - t0) * 1000.0, 2)
        worst = max(worst, ms)
        items = res.get("results") or []
        hits = int(res.get("total_matches") or 0)
        case_ok = hits > 0 and ms < LATENCY_SLA_MS
        leaks = 0
        if label == "exclude_loop_bed":
            leaks = sum(1 for r in items if "循环铺底" in (r.get("avoid_tags") or []))
            case_ok = case_ok and leaks == 0
        elif label == "warm_luma_40_160":
            bad_opt = sum(
                1 for r in items
                if r.get("color_temp") != "warm"
                or r.get("mean_luma") is None
                or not (40.0 <= float(r["mean_luma"]) <= 160.0)
            )
            case_ok = case_ok and bad_opt == 0
        elif label == "room_pack_01_4angles":
            roles = [str(r.get("camera_angle_role") or "") for r in items]
            case_ok = (
                case_ok
                and hits == 4
                and len(items) == 4
                and all(role.startswith(p) for role, p in zip(roles, ("a1", "a2", "a3", "a4")))
            )
        elif label == "aspect_3x4_native":
            case_ok = case_ok and hits >= 40 and all(r.get("aspect_ratio") == "3:4" for r in items)
        ok = ok and case_ok
        rows.append({"case": label, "hits": hits, "returned": len(items), "ms": ms, "leaks": leaks, "ok": case_ok})
    return {"name": "hybrid_semantic_search", "ok": ok, "worst_ms": worst, "sla_ms": LATENCY_SLA_MS, "rows": rows}


def check_voice_to_timeline_compiler() -> dict:
    sys.path.insert(0, str(ENGINE))
    from ai_timeline_renderer import render_timeline  # noqa: E402

    compiler = ENGINE / "voice_to_timeline_compiler.py"
    prosody = _first("48_*/vo_prosody_*.json")
    if not compiler.is_file() or not prosody:
        return {"name": "voice_to_timeline_compiler", "ok": False, "error": "compiler or 48_ prosody json missing"}
    with tempfile.TemporaryDirectory(prefix="ai_reg_vo_") as td:
        out_edit = Path(td) / "tier_c.edit.json"
        out_ass = Path(td) / "tier_c.ass"
        proc = subprocess.run(
            [sys.executable, "-B", str(compiler), "--prosody-profile", str(prosody),
             "--out", str(out_edit), "--out-ass", str(out_ass), "--root", str(ROOT), "--compact"],
            capture_output=True, text=True,
        )
        if proc.returncode != 0 or not out_edit.is_file() or not out_ass.is_file():
            return {"name": "voice_to_timeline_compiler", "ok": False, "rc": proc.returncode, "error": (proc.stderr or proc.stdout)[:300]}
        tl = json.loads(out_edit.read_text(encoding="utf-8"))
        dry = render_timeline(tl, Path(td) / "tier_c_dry.mp4", repo_root=ROOT, dry_run=True)
        ok = dry.get("status") == "dry_run" and int(dry.get("shots_count") or 0) > 0
        return {"name": "voice_to_timeline_compiler", "ok": ok, "prosody": prosody.name,
                "shots": dry.get("shots_count"), "duration_sec": dry.get("duration_sec")}


def check_receipt_and_visual_qc() -> dict:
    sys.path.insert(0, str(ENGINE))
    from ai_timeline_renderer import render_timeline  # noqa: E402

    sig_params = set(inspect.signature(render_timeline).parameters.keys())
    sig_ok = {"emit_receipt", "receipt_path", "inspect_frames"}.issubset(sig_params)
    inspector = ROOT / "50_ai_multi_platform_publish_and_compliance_packs_多平台发布规范与AI成片质检矩阵库" / "ai_visual_frame_inspector.py"
    sample = _first("26_*/renders/ai_cut_01*.mp4")
    if not inspector.is_file() or not sample:
        return {"name": "receipt_and_visual_qc", "ok": False, "sig_ok": sig_ok, "error": "inspector or ai_cut_01*.mp4 missing"}
    with tempfile.TemporaryDirectory(prefix="ai_reg_vqc_") as td:
        sheet = Path(td) / "contact_sheet.png"
        rep_json = Path(td) / "visual_qc.json"
        proc = subprocess.run(
            [sys.executable, "-B", str(inspector), str(sample),
             "--contact-sheet-out", str(sheet), "--out", str(rep_json), "--quiet"],
            capture_output=True, text=True,
        )
        if proc.returncode != 0 or not rep_json.is_file() or not sheet.is_file() or sheet.stat().st_size < 1000:
            return {"name": "receipt_and_visual_qc", "ok": False, "sig_ok": sig_ok,
                    "rc": proc.returncode, "error": (proc.stderr or proc.stdout)[:300]}
        rep = json.loads(rep_json.read_text(encoding="utf-8"))
        frames = int(rep.get("frames_inspected") or len(rep.get("frames") or []))
        ok = sig_ok and frames > 0
        return {"name": "receipt_and_visual_qc", "ok": ok, "sig_ok": sig_ok, "sample": sample.name,
                "frames_inspected": frames, "sheet_bytes": sheet.stat().st_size, "verdict": rep.get("verdict")}


def check_nle_project_exporter() -> dict:
    exporter = ENGINE / "ai_nle_project_exporter.py"
    recipe = ENGINE / "recipes" / "recipe_01.edit.json"
    if not exporter.is_file() or not recipe.is_file():
        return {"name": "nle_project_exporter", "ok": False, "error": "exporter or recipe_01 missing"}
    with tempfile.TemporaryDirectory(prefix="ai_reg_nle_") as td:
        out_dir = Path(td) / "nle"
        proc = subprocess.run(
            [sys.executable, "-B", str(exporter), str(recipe), "--format", "all",
             "--out-dir", str(out_dir), "--root", str(ROOT)],
            capture_output=True, text=True,
        )
        if proc.returncode != 0:
            return {"name": "nle_project_exporter", "ok": False, "rc": proc.returncode, "error": (proc.stderr or proc.stdout)[:300]}
        jy_files = sorted(out_dir.rglob("draft_content.json"))
        fcpx_files = sorted(out_dir.rglob("*.fcpxml"))
        otio_files = sorted(out_dir.rglob("*.otio"))
        jy_ok = bool(jy_files) and isinstance(json.loads(jy_files[0].read_text(encoding="utf-8")), dict)
        fcpx_ok = bool(fcpx_files) and ET.parse(fcpx_files[0]).getroot().tag == "fcpxml"
        otio_obj = json.loads(otio_files[0].read_text(encoding="utf-8")) if otio_files else {}
        otio_ok = bool(otio_files) and otio_obj.get("OTIO_SCHEMA") == "Timeline.1"
        ok = jy_ok and fcpx_ok and otio_ok
        return {"name": "nle_project_exporter", "ok": ok, "jianying": jy_ok, "fcpxml": fcpx_ok, "otio": otio_ok}


def check_mcp_stdio_roundtrip() -> dict:
    test_script = ROOT / "mcp_server" / "test_mcp_stdio.py"
    if not test_script.is_file():
        return {"name": "mcp_stdio_roundtrip", "ok": False, "error": "mcp_server/test_mcp_stdio.py missing"}
    t0 = time.perf_counter()
    proc = subprocess.run([sys.executable, "-B", str(test_script)], capture_output=True, text=True)
    ms = round((time.perf_counter() - t0) * 1000.0, 1)
    ok = proc.returncode == 0
    return {"name": "mcp_stdio_roundtrip", "ok": ok, "rc": proc.returncode, "ms": ms,
            **({"error": (proc.stderr or proc.stdout)[:300]} if not ok else {})}


def check_vault_doctor_preflight() -> dict:
    doctor = ROOT / "scripts" / "vault_doctor.py"
    if not doctor.is_file():
        return {"name": "vault_doctor_preflight", "ok": False, "error": "scripts/vault_doctor.py missing"}
    proc = subprocess.run([sys.executable, "-B", str(doctor), "--json", "--root", str(ROOT)], capture_output=True, text=True)
    try:
        rep = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"name": "vault_doctor_preflight", "ok": False, "rc": proc.returncode, "error": (proc.stderr or proc.stdout)[:300]}
    summ = rep.get("summary") or {}
    ok = proc.returncode == 0 and int(summ.get("fail", 1)) == 0
    return {"name": "vault_doctor_preflight", "ok": ok, "pass": summ.get("pass"), "warn": summ.get("warn"), "fail": summ.get("fail")}


def check_director_autopilot_dryrun() -> dict:
    autopilot = ENGINE / "ai_director_autopilot.py"
    if not autopilot.is_file():
        return {"name": "director_autopilot_dryrun", "ok": False, "error": "ai_director_autopilot.py missing"}
    cases = [
        ("douyin_9x16", "9:16", 1080, 1920, ["--room-pack", "room_01", "--prompt", "高空总裁办公室四机位悬疑对峙", "--title", "午夜董事局密会"]),
        ("xiaohongshu_3x4", "3:4", 1080, 1440, ["--prompt", "阳光洞石展台与原木手冲咖啡日常", "--title", "清晨阳光手冲美学"]),
        ("wechat_16x9", "16:9", 1920, 1080, ["--prompt", "科技中庭与宏观数据图表科普", "--title", "全球算力供应链解码"]),
    ]
    tmp_root = Path(tempfile.mkdtemp(prefix="reg_autopilot_dry_", dir="/tmp"))
    rows, passed = [], 0
    try:
        for plat, exp_aspect, exp_w, exp_h, extra_args in cases:
            out_dir = tmp_root / plat
            t0 = time.perf_counter()
            proc = subprocess.run(
                [sys.executable, "-B", str(autopilot), "--platform", plat, *extra_args,
                 "--out-dir", str(out_dir), "--root", str(ROOT), "--dry-run", "--compact"],
                capture_output=True, text=True,
            )
            ms = round((time.perf_counter() - t0) * 1000.0, 1)
            tl_path = out_dir / "timeline.edit.json"
            ass_path = out_dir / "subtitles.ass"
            man_path = out_dir / "bundle_manifest.json"
            row = {"platform": plat, "rc": proc.returncode, "ms": ms}
            if proc.returncode != 0 or not (tl_path.is_file() and ass_path.is_file() and man_path.is_file()):
                row.update(ok=False, error=(proc.stderr or proc.stdout or "missing bundle files")[:300])
                rows.append(row)
                continue
            try:
                tl = json.loads(tl_path.read_text(encoding="utf-8"))
                man = json.loads(man_path.read_text(encoding="utf-8"))
                ass_txt = ass_path.read_text(encoding="utf-8")
                c_tl = tl.get("canvas") or {}
                c_man = man.get("canvas") or {}
                dim_ok = (
                    c_tl.get("width") == exp_w
                    and c_tl.get("height") == exp_h
                    and c_tl.get("aspect_ratio") == exp_aspect
                    and c_man.get("width") == exp_w
                    and c_man.get("height") == exp_h
                    and man.get("aspect_ratio") == exp_aspect
                )
                ass_ok = "[Script Info]" in ass_txt and "Dialogue:" in ass_txt
                case_ok = (
                    dim_ok
                    and ass_ok
                    and man.get("ok") is True
                    and man.get("platform") == plat
                    and (man.get("render_dry_run") or {}).get("status") == "dry_run"
                    and len(tl.get("shots") or []) > 0
                )
                row.update(ok=case_ok, canvas=f"{c_tl.get('width')}x{c_tl.get('height')}", aspect=c_tl.get("aspect_ratio"),
                           shots=len(tl.get("shots") or []))
            except Exception as exc:  # noqa: BLE001
                row.update(ok=False, error=str(exc)[:300])
            if row["ok"]:
                passed += 1
            rows.append(row)
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)
    return {"name": "director_autopilot_dryrun", "ok": passed == len(cases), "passed": passed,
            "total": len(cases), "rows": rows}


def check_global_integration_verify() -> dict:
    installer = ROOT / "scripts" / "install_global_integration.py"
    if not installer.is_file():
        return {"name": "global_integration_verify", "ok": False, "error": "scripts/install_global_integration.py missing"}
    proc = subprocess.run(
        [sys.executable, "-B", str(installer), "--verify", "--json"],
        capture_output=True, text=True,
    )
    try:
        rep = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"name": "global_integration_verify", "ok": False, "rc": proc.returncode,
                "error": (proc.stderr or proc.stdout)[:300]}
    summ = rep.get("summary") or {}
    ok = (
        proc.returncode == 0
        and rep.get("ok") is True
        and int(rep.get("fail_count", 1)) == 0
        and summ.get("skills_symlinks") == "18/18"
        and summ.get("mcp_configs") == "4/4"
    )
    return {
        "name": "global_integration_verify",
        "ok": ok,
        "fail_count": rep.get("fail_count"),
        "skills_symlinks": summ.get("skills_symlinks"),
        "mcp_configs": summ.get("mcp_configs"),
        "launch_agent_pid": summ.get("launch_agent_pid"),
        "http_root_status": summ.get("http_root_status"),
        "http_range_status": summ.get("http_range_status"),
    }


def check_chroma_neural_search_smoke() -> dict:
    venv_py = ROOT / ".venv" / "bin" / "python"
    script = ROOT / "scripts" / "chroma_search.py"
    if not venv_py.is_file() or not script.is_file():
        return {
            "name": "chroma_neural_search_smoke",
            "ok": False,
            "error": f"missing .venv python ({venv_py.is_file()}) or scripts/chroma_search.py ({script.is_file()})",
        }
    t0 = time.perf_counter()
    proc = subprocess.run(
        [str(venv_py), "-B", str(script), "雨夜霓虹", "--top-k", "5", "--aspect", "9:16", "--json"],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
        timeout=120,
    )
    ms = round((time.perf_counter() - t0) * 1000.0, 1)
    out_lines = [ln for ln in (proc.stdout or "").splitlines() if ln.strip()]
    if proc.returncode != 0 or not out_lines:
        return {
            "name": "chroma_neural_search_smoke",
            "ok": False,
            "rc": proc.returncode,
            "ms": ms,
            "error": (proc.stderr or proc.stdout or "empty output")[:300],
        }
    try:
        rep = json.loads(out_lines[-1])
    except json.JSONDecodeError:
        return {
            "name": "chroma_neural_search_smoke",
            "ok": False,
            "rc": proc.returncode,
            "ms": ms,
            "error": out_lines[-1][:300],
        }
    items = rep.get("items") or []
    leaks = sum(1 for it in items if it.get("contains_people") is True or it.get("contains_vocals") is True)
    bad_aspect = sum(1 for it in items if it.get("aspect_ratio") != "9:16")
    missing_files = sum(1 for it in items if not (ROOT / str(it.get("relative_path") or "")).is_file())
    scores_ordered = all(
        float(items[i].get("score", 0.0)) >= float(items[i + 1].get("score", 0.0)) - 1e-6
        for i in range(len(items) - 1)
    )
    ok = (
        rep.get("ok") is True
        and len(items) >= 1
        and leaks == 0
        and bad_aspect == 0
        and missing_files == 0
        and scores_ordered
    )
    return {
        "name": "chroma_neural_search_smoke",
        "ok": ok,
        "hits": len(items),
        "ms": ms,
        "warm": rep.get("warm"),
        "source": rep.get("source"),
        "leaks": leaks,
        "top_hit": items[0].get("relative_path") if items else None,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="AI editor end-to-end regression suite")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--quick", action="store_true", help="Sampled recipes + cats 26,47 strict (default)")
    g.add_argument("--full", action="store_true", help="All recipes + all categories")
    ap.add_argument("--json", action="store_true", help="Print full JSON report")
    args = ap.parse_args(argv)
    full = bool(args.full)
    t0 = time.perf_counter()
    checks = [
        check_retrieval(full),
        check_recipes(full),
        check_validator(full),
        check_ffmpeg(),
        check_renders(),
        check_hybrid_semantic_search(),
        check_voice_to_timeline_compiler(),
        check_receipt_and_visual_qc(),
        check_nle_project_exporter(),
        check_mcp_stdio_roundtrip(),
        check_vault_doctor_preflight(),
        check_director_autopilot_dryrun(),
        check_global_integration_verify(),
        check_chroma_neural_search_smoke(),
    ]
    report = {"suite": "cat47_ai_editor_regression", "mode": "full" if full else "quick",
              "ok": all(c["ok"] for c in checks), "elapsed_sec": round(time.perf_counter() - t0, 2), "checks": checks}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"== AI Editor Regression ({report['mode']}) ==")
        for c in checks:
            extra = {k: v for k, v in c.items() if k not in ("name", "ok", "rows", "per_category")}
            print(f"[{'PASS' if c['ok'] else 'FAIL'}] {c['name']}: {json.dumps(extra, ensure_ascii=False)}")
        print(f"[{'PASS' if report['ok'] else 'FAIL'}] overall in {report['elapsed_sec']}s")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
