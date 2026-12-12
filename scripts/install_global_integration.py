#!/usr/bin/env python3
"""Idempotent global integration installer & verifier for AI Video Vault.

Manages:
1. Global skill symlinks (6 vault skills x 3 AI client skill dirs = 18 symlinks).
2. Global MCP server registration ("ai-video-vault") across 4 AI client configs.
3. Permanent macOS LaunchAgent for preview_hub/server.py on 127.0.0.1:18920 + devgate reg.
"""

from __future__ import annotations

import argparse
import json
import os
import plistlib
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

VAULT_ROOT = Path(os.environ.get("AI_VIDEO_VAULT_ROOT") or "/Users/sbraveyoung/Downloads/AI/video").resolve()
HOME = Path.home()
PYTHON_BIN = "/Users/sbraveyoung/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/bin/python"
MCP_SERVER_NAME = "ai-video-vault"
MCP_SCRIPT = str(VAULT_ROOT / "mcp_server" / "ai_video_vault_mcp.py")
MCP_ARGS = ["-B", MCP_SCRIPT]
MCP_ENV = {"AI_VIDEO_VAULT_ROOT": str(VAULT_ROOT)}

SKILL_NAMES = [
    "ai-video-vault-core",
    "short-drama-9x16-suspense",
    "period-historical-drama",
    "explainer-infographic-16x9",
    "commercial-product-showcase",
    "multiplatform-qc-and-nle-handoff",
]
GLOBAL_SKILL_DIRS = [
    HOME / ".agents" / "skills",
    HOME / ".gemini" / "skills",
    HOME / ".claude" / "skills",
]

BACKUP_DIR = Path("/tmp/mcp_cfg_backups")
MCP_CONFIGS = [
    {"id": "gemini_config", "path": HOME / ".gemini" / "config" / "mcp_config.json", "kind": "json", "extra": {"disabled": False}},
    {"id": "gemini_settings", "path": HOME / ".gemini" / "settings.json", "kind": "json", "extra": {"timeout": 60000}},
    {"id": "claude_json", "path": HOME / ".claude.json", "kind": "json", "extra": {"type": "stdio"}},
    {"id": "codex_toml", "path": HOME / ".codex" / "config.toml", "kind": "toml", "extra": {}},
]

LAUNCH_LABEL = "com.sbraveyoung.ai-video-vault.preview"
PLIST_PATH = HOME / "Library" / "LaunchAgents" / f"{LAUNCH_LABEL}.plist"
PREVIEW_SCRIPT = str(VAULT_ROOT / "preview_hub" / "server.py")
PREVIEW_PORT = 18920
PREVIEW_URL = f"http://127.0.0.1:{PREVIEW_PORT}"
OUT_LOG = "/tmp/ai-video-vault-preview.out.log"
ERR_LOG = "/tmp/ai-video-vault-preview.err.log"
DEVGATE_BIN = HOME / ".local" / "bin" / "devgate"


def run_cmd(cmd: list[str], timeout: int = 30) -> tuple[int, str, str]:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}")
    tmp.write_text(text, encoding="utf-8")
    if path.exists():
        shutil.copymode(path, tmp)
    os.replace(tmp, path)


def backup_config(path: Path, tag: str) -> str | None:
    if not path.exists():
        return None
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dst = BACKUP_DIR / f"{tag}_{path.name}.{ts}.bak"
    shutil.copy2(path, dst)
    return str(dst)


def expected_mcp_entry(extra: dict[str, Any]) -> dict[str, Any]:
    entry: dict[str, Any] = {}
    if "type" in extra:
        entry["type"] = extra["type"]
    entry["command"] = PYTHON_BIN
    entry["args"] = list(MCP_ARGS)
    entry["env"] = dict(MCP_ENV)
    for k, v in extra.items():
        if k != "type":
            entry[k] = v
    return entry


def apply_skills() -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    errors: list[str] = []
    for target_root in GLOBAL_SKILL_DIRS:
        target_root.mkdir(parents=True, exist_ok=True)
        for name in SKILL_NAMES:
            src = (VAULT_ROOT / "skills" / name).resolve()
            dst = target_root / name
            if not (src / "SKILL.md").is_file():
                errors.append(f"Missing source SKILL.md: {src}")
                results.append({"target": str(dst), "status": "error", "reason": "missing_source"})
                continue
            if dst.is_symlink():
                if dst.resolve() == src and os.readlink(dst) == str(src):
                    results.append({"target": str(dst), "source": str(src), "status": "unchanged"})
                    continue
                dst.unlink()
                dst.symlink_to(src)
                results.append({"target": str(dst), "source": str(src), "status": "updated"})
            elif dst.exists():
                errors.append(f"Non-symlink path already exists at {dst}; refusing to overwrite")
                results.append({"target": str(dst), "status": "error", "reason": "non_symlink_exists"})
            else:
                dst.symlink_to(src)
                results.append({"target": str(dst), "source": str(src), "status": "created"})
    return {"ok": not errors, "count": len(results), "errors": errors, "items": results}


def apply_json_mcp(cfg: dict[str, Any]) -> dict[str, Any]:
    path: Path = cfg["path"]
    if not path.is_file():
        return {"id": cfg["id"], "path": str(path), "ok": False, "error": "config_file_missing"}
    raw = path.read_text(encoding="utf-8")
    data = json.loads(raw)
    if not isinstance(data, dict):
        return {"id": cfg["id"], "path": str(path), "ok": False, "error": "root_not_object"}
    servers = data.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        return {"id": cfg["id"], "path": str(path), "ok": False, "error": "mcpServers_not_object"}
    desired = expected_mcp_entry(cfg["extra"])
    if servers.get(MCP_SERVER_NAME) == desired:
        return {"id": cfg["id"], "path": str(path), "ok": True, "status": "unchanged", "backup": None}
    bak = backup_config(path, cfg["id"])
    prior_keys = set(servers.keys())
    servers[MCP_SERVER_NAME] = desired
    serialized = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    reparsed = json.loads(serialized)
    if not prior_keys.issubset(set(reparsed["mcpServers"].keys())):
        return {"id": cfg["id"], "path": str(path), "ok": False, "error": "server_key_loss_detected"}
    atomic_write_text(path, serialized)
    return {"id": cfg["id"], "path": str(path), "ok": True, "status": "updated", "backup": bak}


def strip_toml_server_sections(raw: str) -> str:
    pat = re.compile(
        r"(?ms)^\[mcp_servers\.(?:\"?ai-video-vault\"?)(?:\.env)?\]\s*\n.*?(?=^\[|\Z)"
    )
    return pat.sub("", raw).rstrip()


def apply_toml_mcp(cfg: dict[str, Any]) -> dict[str, Any]:
    path: Path = cfg["path"]
    if not path.is_file():
        return {"id": cfg["id"], "path": str(path), "ok": False, "error": "config_file_missing"}
    raw = path.read_text(encoding="utf-8")
    parsed = tomllib.loads(raw)
    existing = parsed.get("mcp_servers", {}).get(MCP_SERVER_NAME)
    desired = expected_mcp_entry({})
    if existing == desired:
        return {"id": cfg["id"], "path": str(path), "ok": True, "status": "unchanged", "backup": None}
    bak = backup_config(path, cfg["id"])
    prior_servers = set(parsed.get("mcp_servers", {}).keys())
    base = strip_toml_server_sections(raw) if existing is not None else raw.rstrip()
    args_toml = ", ".join(json.dumps(a) for a in MCP_ARGS)
    block = (
        f"\n\n[mcp_servers.{MCP_SERVER_NAME}]\n"
        f"command = {json.dumps(PYTHON_BIN)}\n"
        f"args = [{args_toml}]\n"
        f"\n[mcp_servers.{MCP_SERVER_NAME}.env]\n"
        f"AI_VIDEO_VAULT_ROOT = {json.dumps(str(VAULT_ROOT))}\n"
    )
    updated = base + block
    reparsed = tomllib.loads(updated)
    new_servers = reparsed.get("mcp_servers", {})
    if not prior_servers.issubset(set(new_servers.keys())) or new_servers.get(MCP_SERVER_NAME) != desired:
        return {"id": cfg["id"], "path": str(path), "ok": False, "error": "toml_validation_mismatch"}
    atomic_write_text(path, updated)
    return {"id": cfg["id"], "path": str(path), "ok": True, "status": "updated", "backup": bak}


def apply_mcp_configs() -> dict[str, Any]:
    items = [apply_json_mcp(c) if c["kind"] == "json" else apply_toml_mcp(c) for c in MCP_CONFIGS]
    return {"ok": all(i["ok"] for i in items), "items": items}


def port_is_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def terminate_stray_preview_listeners() -> list[int]:
    killed: list[int] = []
    rc, out, _ = run_cmd(["lsof", "-tiTCP:" + str(PREVIEW_PORT), "-sTCP:LISTEN"])
    if rc != 0 or not out:
        return killed
    for tok in out.splitlines():
        if not tok.strip().isdigit():
            continue
        pid = int(tok.strip())
        _, args_out, _ = run_cmd(["ps", "-p", str(pid), "-o", "args="])
        if "preview_hub/server.py" in args_out or "preview_hub" in args_out:
            try:
                os.kill(pid, signal.SIGTERM)
                killed.append(pid)
            except ProcessLookupError:
                pass
    if killed:
        deadline = time.time() + 4.0
        while time.time() < deadline and port_is_open(PREVIEW_PORT):
            time.sleep(0.15)
        for pid in killed:
            try:
                os.kill(pid, 0)
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
    return killed


def build_plist_dict() -> dict[str, Any]:
    return {
        "Label": LAUNCH_LABEL,
        "ProgramArguments": [PYTHON_BIN, "-B", PREVIEW_SCRIPT],
        "WorkingDirectory": str(VAULT_ROOT),
        "EnvironmentVariables": {
            "AI_VIDEO_VAULT_ROOT": str(VAULT_ROOT),
            "PYTHONUNBUFFERED": "1",
            "HUB_PORT": str(PREVIEW_PORT),
        },
        "RunAtLoad": True,
        "KeepAlive": True,
        "ThrottleInterval": 3,
        "StandardOutPath": OUT_LOG,
        "StandardErrorPath": ERR_LOG,
    }


def apply_launch_agent() -> dict[str, Any]:
    uid = os.getuid()
    domain = f"gui/{uid}"
    service = f"{domain}/{LAUNCH_LABEL}"
    run_cmd(["launchctl", "bootout", service])
    killed_pids = terminate_stray_preview_listeners()
    deadline = time.time() + 3.0
    while time.time() < deadline and port_is_open(PREVIEW_PORT):
        time.sleep(0.15)
    plist_xml = plistlib.dumps(build_plist_dict(), fmt=plistlib.FMT_XML).decode("utf-8")
    atomic_write_text(PLIST_PATH, plist_xml)
    rc_bs, out_bs, err_bs = run_cmd(["launchctl", "bootstrap", domain, str(PLIST_PATH)])
    if rc_bs != 0:
        return {"ok": False, "step": "bootstrap", "rc": rc_bs, "stdout": out_bs, "stderr": err_bs}
    rc_ks, out_ks, err_ks = run_cmd(["launchctl", "kickstart", "-k", service])
    if rc_ks != 0:
        return {"ok": False, "step": "kickstart", "rc": rc_ks, "stdout": out_ks, "stderr": err_ks}
    ready = False
    deadline = time.time() + 8.0
    while time.time() < deadline:
        if port_is_open(PREVIEW_PORT):
            ready = True
            break
        time.sleep(0.2)
    devgate_res: dict[str, Any] = {}
    if DEVGATE_BIN.is_file():
        rc_reg, out_reg, err_reg = run_cmd([str(DEVGATE_BIN), "reg", "ai-video-vault", str(PREVIEW_PORT)])
        rc_sync, out_sync, err_sync = run_cmd([str(DEVGATE_BIN), "sync-herdr"])
        devgate_res = {
            "reg_rc": rc_reg,
            "reg_out": out_reg or err_reg,
            "sync_rc": rc_sync,
            "sync_out": out_sync or err_sync,
        }
    else:
        devgate_res = {"skipped": True, "reason": "devgate_not_found"}
    ok = ready and devgate_res.get("reg_rc", 0) == 0 and devgate_res.get("sync_rc", 0) == 0
    return {
        "ok": ok,
        "plist": str(PLIST_PATH),
        "killed_stray_pids": killed_pids,
        "port_ready": ready,
        "devgate": devgate_res,
    }


def find_sample_mp4_rel() -> str | None:
    for folder in ("07_showcase_demo_成片样片", "03_transitions_视频转场"):
        d = VAULT_ROOT / folder
        if d.is_dir():
            for p in sorted(d.glob("*.mp4")):
                if p.stat().st_size >= 2048:
                    return p.relative_to(VAULT_ROOT).as_posix()
    return None


def verify_skills() -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    passed = 0
    for target_root in GLOBAL_SKILL_DIRS:
        for name in SKILL_NAMES:
            expected_src = (VAULT_ROOT / "skills" / name).resolve()
            dst = target_root / name
            is_sym = dst.is_symlink()
            resolved = dst.resolve() if (is_sym or dst.exists()) else None
            skill_md = (dst / "SKILL.md").is_file() and (dst / "SKILL.md").stat().st_size > 0
            ok = is_sym and resolved == expected_src and skill_md
            if ok:
                passed += 1
            checks.append({"target": str(dst), "ok": ok, "is_symlink": is_sym, "resolved": str(resolved) if resolved else None, "skill_md_ok": skill_md})
    return {"ok": passed == len(checks) == 18, "passed": passed, "total": len(checks), "items": checks}


def verify_mcp_configs() -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    passed = 0
    mcp_exists = Path(MCP_SCRIPT).is_file()
    for cfg in MCP_CONFIGS:
        path: Path = cfg["path"]
        item: dict[str, Any] = {"id": cfg["id"], "path": str(path), "ok": False}
        try:
            raw = path.read_text(encoding="utf-8")
            if cfg["kind"] == "json":
                data = json.loads(raw)
                entry = data.get("mcpServers", {}).get(MCP_SERVER_NAME)
            else:
                data = tomllib.loads(raw)
                entry = data.get("mcp_servers", {}).get(MCP_SERVER_NAME)
            expected = expected_mcp_entry(cfg["extra"])
            item["parsed"] = True
            item["has_server"] = entry is not None
            item["matches_expected"] = entry == expected
            item["mcp_script_exists"] = mcp_exists
            item["ok"] = bool(mcp_exists and entry == expected)
        except Exception as exc:
            item["parsed"] = False
            item["error"] = str(exc)
        if item["ok"]:
            passed += 1
        checks.append(item)
    return {"ok": passed == len(checks) == 4, "passed": passed, "total": len(checks), "items": checks}


def verify_launch_agent() -> dict[str, Any]:
    uid = os.getuid()
    service = f"gui/{uid}/{LAUNCH_LABEL}"
    plist_ok = False
    if PLIST_PATH.is_file():
        try:
            pl = plistlib.loads(PLIST_PATH.read_bytes())
            plist_ok = pl.get("Label") == LAUNCH_LABEL and pl.get("KeepAlive") is True and pl.get("RunAtLoad") is True
        except Exception:
            plist_ok = False
    rc, out, err = run_cmd(["launchctl", "print", service])
    m_pid = re.search(r"^\s*pid\s*=\s*(\d+)\s*$", out, re.M)
    m_state = re.search(r"^\s*state\s*=\s*(\S+)\s*$", out, re.M)
    pid = int(m_pid.group(1)) if m_pid else None
    state = m_state.group(1) if m_state else None
    pid_alive = False
    if pid:
        try:
            os.kill(pid, 0)
            pid_alive = True
        except OSError:
            pid_alive = False
    lsof_rc, lsof_out, _ = run_cmd(["lsof", "-tiTCP:" + str(PREVIEW_PORT), "-sTCP:LISTEN"])
    listen_pids = [int(x) for x in lsof_out.splitlines() if x.strip().isdigit()] if lsof_rc == 0 else []
    port_bound = pid is not None and pid in listen_pids
    ok = plist_ok and rc == 0 and state == "running" and pid_alive and port_bound
    return {
        "ok": ok,
        "service": service,
        "plist_ok": plist_ok,
        "state": state,
        "pid": pid,
        "pid_alive": pid_alive,
        "listening_pids_on_18920": listen_pids,
        "port_bound_to_launch_agent": port_bound,
        "stderr": err if rc != 0 else "",
    }


def verify_http_preview() -> dict[str, Any]:
    root_ok = False
    root_status: int | None = None
    root_bytes = 0
    root_err = ""
    try:
        with urlopen(f"{PREVIEW_URL}/", timeout=5) as resp:
            body = resp.read()
            root_status = resp.status
            root_bytes = len(body)
            root_ok = root_status == 200 and root_bytes > 0
    except (HTTPError, URLError, OSError) as exc:
        root_err = str(exc)

    mp4_rel = find_sample_mp4_rel()
    range_ok = False
    range_status: int | None = None
    range_hdr = ""
    range_bytes = 0
    range_err = ""
    if mp4_rel:
        url = f"{PREVIEW_URL}/{quote(mp4_rel, safe='/')}"
        req = Request(url, headers={"Range": "bytes=0-1023"})
        try:
            with urlopen(req, timeout=5) as resp:
                data = resp.read()
                range_status = resp.status
                range_hdr = resp.headers.get("Content-Range", "")
                range_bytes = len(data)
                range_ok = range_status == 206 and range_bytes == 1024 and range_hdr.startswith("bytes 0-1023/")
        except (HTTPError, URLError, OSError) as exc:
            range_err = str(exc)
    else:
        range_err = "no_sample_mp4_found"

    return {
        "ok": root_ok and range_ok,
        "root": {"url": f"{PREVIEW_URL}/", "status": root_status, "bytes": root_bytes, "ok": root_ok, "error": root_err},
        "range_mp4": {
            "rel_path": mp4_rel,
            "status": range_status,
            "content_range": range_hdr,
            "bytes": range_bytes,
            "ok": range_ok,
            "error": range_err,
        },
    }


def verify_all() -> dict[str, Any]:
    skills = verify_skills()
    mcp = verify_mcp_configs()
    agent = verify_launch_agent()
    http = verify_http_preview()
    sections = {"skills_symlinks": skills, "mcp_configs": mcp, "launch_agent": agent, "http_preview": http}
    fail_count = sum(1 for v in sections.values() if not v["ok"])
    pass_count = len(sections) - fail_count
    return {
        "ok": fail_count == 0,
        "pass_count": pass_count,
        "fail_count": fail_count,
        "summary": {
            "skills_symlinks": f"{skills['passed']}/{skills['total']}",
            "mcp_configs": f"{mcp['passed']}/{mcp['total']}",
            "launch_agent_pid": agent["pid"],
            "http_root_status": http["root"]["status"],
            "http_range_status": http["range_mp4"]["status"],
        },
        "checks": sections,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Install & verify AI Video Vault global integration.")
    parser.add_argument("--apply", action="store_true", help="Apply symlinks, MCP configs, LaunchAgent, and devgate reg.")
    parser.add_argument("--verify", action="store_true", help="Verify all global integration targets.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")
    args = parser.parse_args()
    if not args.apply and not args.verify:
        args.verify = True

    out: dict[str, Any] = {}
    ok = True
    if args.apply:
        res_skills = apply_skills()
        res_mcp = apply_mcp_configs()
        res_agent = apply_launch_agent()
        apply_ok = res_skills["ok"] and res_mcp["ok"] and res_agent["ok"]
        out["apply"] = {"ok": apply_ok, "skills_symlinks": res_skills, "mcp_configs": res_mcp, "launch_agent": res_agent}
        ok = ok and apply_ok
    if args.verify:
        ver = verify_all()
        out["verify"] = ver
        ok = ok and ver["ok"]
    out["ok"] = ok

    if args.as_json:
        print(json.dumps(out["verify"] if (args.verify and not args.apply) else out, indent=2, ensure_ascii=False))
    else:
        if "apply" in out:
            a = out["apply"]
            print(f"[APPLY] ok={a['ok']} skills={a['skills_symlinks']['count']} mcp={a['mcp_configs']['ok']} launch_agent={a['launch_agent']['ok']}")
        if "verify" in out:
            v = out["verify"]
            s = v["summary"]
            print(f"[VERIFY] ok={v['ok']} PASS={v['pass_count']} FAIL={v['fail_count']} skills={s['skills_symlinks']} mcp={s['mcp_configs']} pid={s['launch_agent_pid']} http={s['http_root_status']}/{s['http_range_status']}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
