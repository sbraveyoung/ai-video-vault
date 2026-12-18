#!/usr/bin/env python3
"""End-to-end stdio verification suite for mcp_server/ai_video_vault_mcp.py.

Tests both standard newline-delimited JSON-RPC 2.0 MCP stdio transport and
Content-Length framed JSON-RPC headers over real subprocess pipes.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parent.parent
SERVER_PATH = Path(__file__).resolve().parent / "ai_video_vault_mcp.py"
EXPECTED_TOOLS = {
    "vault_doctor",
    "search_assets",
    "vault_neural_search",
    "get_asset_sidecar",
    "validate_timeline",
    "render_timeline",
    "compile_voice_timeline",
    "export_nle_project",
    "run_prepublish_qc",
    "run_director_autopilot",
}


class StdioClient:
    def __init__(self, framing: str = "jsonl") -> None:
        self.framing = framing
        self._next_id = 1
        env = dict(os.environ)
        env["AI_VIDEO_VAULT_ROOT"] = str(REPO_ROOT)
        self.proc = subprocess.Popen(
            [sys.executable, "-B", str(SERVER_PATH)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(REPO_ROOT),
            env=env,
        )

    def _send(self, payload: dict[str, Any]) -> None:
        assert self.proc.stdin is not None
        raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        if self.framing == "lsp":
            self.proc.stdin.write(f"Content-Length: {len(raw)}\r\n\r\n".encode("ascii") + raw)
        else:
            self.proc.stdin.write(raw + b"\n")
        self.proc.stdin.flush()

    def _recv(self) -> dict[str, Any]:
        assert self.proc.stdout is not None
        if self.framing == "lsp":
            headers: dict[str, str] = {}
            while True:
                line = self.proc.stdout.readline()
                if not line:
                    raise EOFError("Server closed stdout while reading LSP headers")
                s = line.decode("ascii").strip()
                if not s:
                    break
                k, v = s.split(":", 1)
                headers[k.strip().lower()] = v.strip()
            length = int(headers["content-length"])
            body = self.proc.stdout.read(length)
            return json.loads(body.decode("utf-8"))
        line = self.proc.stdout.readline()
        if not line:
            raise EOFError("Server closed stdout while reading JSONL response")
        return json.loads(line.decode("utf-8"))

    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        req_id = self._next_id
        self._next_id += 1
        msg: dict[str, Any] = {"jsonrpc": "2.0", "id": req_id, "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)
        resp = self._recv()
        assert resp.get("jsonrpc") == "2.0", f"Bad jsonrpc version: {resp}"
        assert resp.get("id") == req_id, f"ID mismatch: expected {req_id}, got {resp.get('id')}"
        return resp

    def notify(self, method: str, params: dict[str, Any] | None = None) -> None:
        msg: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)

    def close(self) -> tuple[int, str]:
        assert self.proc.stdin is not None and self.proc.stderr is not None
        self.proc.stdin.close()
        stderr_txt = self.proc.stderr.read().decode("utf-8", errors="replace")
        rc = self.proc.wait(timeout=10)
        return rc, stderr_txt


def _parse_tool_result(resp: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    assert "result" in resp, f"Expected result in response, got: {resp}"
    res = resp["result"]
    content = res.get("content") or []
    assert len(content) == 1 and content[0].get("type") == "text", f"Bad MCP content: {res}"
    data = json.loads(content[0]["text"])
    return data, bool(res.get("isError", False))


def test_jsonl_full_flow() -> dict[str, Any]:
    cli = StdioClient("jsonl")
    summary: dict[str, Any] = {}
    try:
        # 1. initialize
        init_resp = cli.request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "test-mcp-stdio", "version": "1.0.0"},
        })
        init_res = init_resp["result"]
        assert init_res["protocolVersion"] == "2024-11-05"
        assert init_res["serverInfo"]["name"] == "ai-video-vault-mcp"
        assert init_res["serverInfo"]["version"] == "1.0.0"
        assert "tools" in init_res["capabilities"] and "resources" in init_res["capabilities"]

        # 2. notifications/initialized (must produce no reply)
        cli.notify("notifications/initialized")

        # 3. ping
        ping_resp = cli.request("ping")
        assert ping_resp["result"] == {}

        # 4. tools/list (assert exact 10 tools)
        tl_resp = cli.request("tools/list")
        tools = tl_resp["result"]["tools"]
        tool_names = {t["name"] for t in tools}
        assert len(tools) == 10, f"Expected 10 tools, got {len(tools)}"
        assert tool_names == EXPECTED_TOOLS, f"Tool mismatch: {tool_names ^ EXPECTED_TOOLS}"
        for t in tools:
            assert isinstance(t.get("inputSchema"), dict) and t["inputSchema"].get("type") == "object"
        summary["tools_count"] = len(tools)

        # 5. resources/list
        rl_resp = cli.request("resources/list")
        uris = {r["uri"] for r in rl_resp["result"]["resources"]}
        assert uris == {"vault://manual/agents", "vault://manual/spec", "vault://index/router"}
        summary["resources_count"] = len(uris)

        # 6. resources/read (vault://index/router + manuals)
        rr_resp = cli.request("resources/read", {"uri": "vault://index/router"})
        router_contents = rr_resp["result"]["contents"]
        assert len(router_contents) == 1 and router_contents[0]["uri"] == "vault://index/router"
        router_json = json.loads(router_contents[0]["text"])
        assert router_json["category_count"] == 50
        assert router_json["total_assets"] >= 5240
        summary["router_total_assets"] = router_json["total_assets"]

        rr_agents = cli.request("resources/read", {"uri": "vault://manual/agents"})
        assert "AGENTS.md" in rr_agents["result"]["contents"][0]["text"]

        # 7. tools/call(vault_doctor)
        doc_data, doc_err = _parse_tool_result(cli.request("tools/call", {"name": "vault_doctor", "arguments": {}}))
        assert not doc_err, f"vault_doctor tool error: {doc_data}"
        assert isinstance(doc_data.get("ok"), bool), f"vault_doctor missing boolean ok: {doc_data}"
        assert doc_data.get("source") in ("scripts/vault_doctor.py", "builtin")
        summary["vault_doctor_source"] = doc_data.get("source")
        summary["vault_doctor_ok"] = doc_data.get("ok")

        # 8. tools/call(search_assets)
        sa_data, sa_err = _parse_tool_result(
            cli.request("tools/call", {
                "name": "search_assets",
                "arguments": {"category": "08", "aspect": "9:16", "top_k": 3},
            })
        )
        assert not sa_err, f"search_assets error: {sa_data}"
        assert sa_data["returned"] == 3, f"Expected 3 results, got {sa_data['returned']}"
        for item in sa_data["results"]:
            assert item["aspect_ratio"] == "9:16"
            assert not item.get("contains_people")
            assert not item.get("contains_vocals")
        first_hit = sa_data["results"][0]
        summary["search_query_ms"] = sa_data["query_ms"]
        summary["first_hit_id"] = first_hit["asset_id"]

        # 8b. tools/call(vault_neural_search) — live cross-lingual ChromaDB check
        ns_data, ns_err = _parse_tool_result(
            cli.request("tools/call", {
                "name": "vault_neural_search",
                "arguments": {"query": "雨夜霓虹", "limit": 5, "aspect": "9:16"},
            })
        )
        assert not ns_err, f"vault_neural_search tool error: {ns_data}"
        assert ns_data.get("ok") is True, f"vault_neural_search ok!=True: {ns_data}"
        ns_items = ns_data.get("items") or []
        assert len(ns_items) >= 1, f"vault_neural_search returned 0 items: {ns_data}"
        for item in ns_items:
            assert item.get("contains_people") is not True, f"contains_people leaked: {item}"
            assert item.get("contains_vocals") is not True, f"contains_vocals leaked: {item}"
            assert item.get("aspect_ratio") == "9:16", f"aspect_ratio mismatch: {item}"
        summary["neural_search"] = {
            "returned": len(ns_items),
            "warm": ns_data.get("warm"),
            "elapsed_ms": ns_data.get("elapsed_ms"),
            "source": ns_data.get("source"),
            "top_hit": ns_items[0].get("relative_path"),
        }

        # 9. tools/call(get_asset_sidecar) by asset_id, relative_path, and traversal guard
        sc_id, sc_id_err = _parse_tool_result(
            cli.request("tools/call", {"name": "get_asset_sidecar", "arguments": {"asset_id": first_hit["asset_id"]}})
        )
        assert not sc_id_err and sc_id["sidecar"]["asset_id"] == first_hit["asset_id"]

        sc_rel, sc_rel_err = _parse_tool_result(
            cli.request("tools/call", {
                "name": "get_asset_sidecar",
                "arguments": {"relative_path": first_hit["relative_path"]},
            })
        )
        assert not sc_rel_err and sc_rel["sidecar"]["asset_id"] == first_hit["asset_id"]

        _, esc_err = _parse_tool_result(
            cli.request("tools/call", {"name": "get_asset_sidecar", "arguments": {"relative_path": "../../etc/passwd"}})
        )
        assert esc_err is True, "Path traversal outside REPO_ROOT must be rejected!"

        # 10. tools/call(validate_timeline) on recipe_01.edit.json
        vt_data, vt_err = _parse_tool_result(
            cli.request("tools/call", {
                "name": "validate_timeline",
                "arguments": {
                    "timeline_path": "26_ai_auto_edit_engine_AI自动剪辑引擎与镜头配方库/recipes/recipe_01.edit.json"
                },
            })
        )
        assert not vt_err, f"validate_timeline error: {vt_data}"
        assert vt_data["valid"] is True, f"recipe_01 failed validation: {vt_data}"
        assert vt_data["missing_assets"] == []
        assert vt_data["safety_violations"] == []
        assert vt_data["dry_run_summary"]["status"] == "dry_run"
        summary["recipe_01_duration_sec"] = vt_data["dry_run_summary"]["duration_sec"]
        summary["recipe_01_checked_assets"] = vt_data["checked_assets_count"]

        # 11. tools/call(run_prepublish_qc) on existing showcase proof
        sample_mp4 = REPO_ROOT / "07_showcase_demo_成片样片" / "demo_01_短剧开场高能样片_9x16_8s.mp4"
        if sample_mp4.is_file():
            qc_data, qc_err = _parse_tool_result(
                cli.request("tools/call", {
                    "name": "run_prepublish_qc",
                    "arguments": {
                        "video_path": str(sample_mp4.relative_to(REPO_ROOT)),
                        "profile_path": "pub_profile_01_douyin_9x16_1080p30.json",
                    },
                })
            )
            assert not qc_err and qc_data.get("verdict") in ("PASS", "FAIL")
            summary["qc_smoke_verdict"] = qc_data["verdict"]

        # 12. tools/call(run_director_autopilot) dry-run on room_01 + cleanup
        dry_dir = Path("/tmp/mcp_autopilot_dry")
        if dry_dir.exists():
            shutil.rmtree(dry_dir, ignore_errors=True)
        try:
            ap_data, ap_err = _parse_tool_result(
                cli.request("tools/call", {
                    "name": "run_director_autopilot",
                    "arguments": {
                        "dry_run": True,
                        "platform": "douyin_9x16",
                        "room_pack": "room_01",
                        "title": "午夜董事局密会",
                        "out_dir": str(dry_dir),
                    },
                })
            )
            assert not ap_err, f"run_director_autopilot tool error: {ap_data}"
            assert ap_data.get("ok") is True and ap_data.get("status") == "dry_run", f"Unexpected autopilot result: {ap_data}"
            assert ap_data.get("shots_count") == 4, f"Expected 4 room_01 angles, got {ap_data.get('shots_count')}"
            assert ap_data["safety_audit"]["contains_people_count"] == 0
            assert ap_data["safety_audit"]["contains_vocals_count"] == 0
            assert (dry_dir / "timeline.edit.json").is_file()
            assert (dry_dir / "subtitles.ass").is_file()
            assert (dry_dir / "bundle_manifest.json").is_file()
            summary["autopilot_dry_run"] = {
                "status": ap_data["status"],
                "platform": ap_data["platform"],
                "shots_count": ap_data["shots_count"],
                "duration_sec": ap_data["duration_sec"],
            }
        finally:
            if dry_dir.exists():
                shutil.rmtree(dry_dir, ignore_errors=True)
    finally:
        rc, stderr_txt = cli.close()
    assert rc == 0, f"JSONL server exited with rc={rc}, stderr={stderr_txt}"
    return summary


def test_content_length_framing() -> None:
    cli = StdioClient("lsp")
    try:
        init_resp = cli.request("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}})
        assert init_resp["result"]["serverInfo"]["name"] == "ai-video-vault-mcp"
        cli.notify("notifications/initialized")
        assert cli.request("ping")["result"] == {}
        assert len(cli.request("tools/list")["result"]["tools"]) == 10
    finally:
        rc, stderr_txt = cli.close()
    assert rc == 0, f"Content-Length server exited with rc={rc}, stderr={stderr_txt}"


def main() -> int:
    summary = test_jsonl_full_flow()
    test_content_length_framing()
    summary["content_length_framing"] = "PASS"
    summary["status"] = "PASS"
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
