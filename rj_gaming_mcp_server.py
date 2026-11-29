#!/usr/bin/env python3
"""
RJ SOVEREIGN GAMING & MODDING MCP SERVER (Model Context Protocol JSON-RPC 2.0 over stdio)
Exposes 5 tools to Claude Code, Cursor, Antigravity, Windsurf, or any MCP client:
  1. arcade_status   - Returns live inventory of all 23 cores, 15 emulators, and 36 console ROM folders
  2. turbo_boost     - Activates Turbo Gaming Mode (trims RAM working sets + High-Performance power profile)
  3. patch_rom       - Applies .ips, .bps, or .ups ROM hacks (standalone or non-destructive --soft patch)
  4. verify_bios     - Audits the bios/ folder and reports HLE vs required firmware status
  5. list_swarm      - Lists the 8 specialized gaming & modding AI agents
"""

import json
import subprocess
import sys
from pathlib import Path

HUB_ROOT = Path(__file__).resolve().parent


def _run_py(script: str, *args: str) -> str:
    res = subprocess.run(
        [sys.executable, str(HUB_ROOT / script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return (res.stdout + "\n" + res.stderr).strip()


TOOLS = [
    {
        "name": "arcade_status",
        "description": "Get live status of all 23 Libretro console cores, 15 standalone emulators/frontends, and ROM counts across all 36 systems.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "turbo_boost",
        "description": "Activate RJ Turbo Gaming Mode: trims background RAM working sets, kills runaway updater processes, and enables Windows High-Performance Power Profile.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "patch_rom",
        "description": "Apply an .ips, .bps, or .ups mod/hack patch to a base ROM file (supports standalone output or non-destructive soft-patching).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "rom_path": {"type": "string", "description": "Path to original base ROM"},
                "patch_path": {"type": "string", "description": "Path to .ips, .bps, or .ups patch file"},
                "soft_patch": {"type": "boolean", "description": "If true, installs as non-destructive soft-patch beside the ROM"},
            },
            "required": ["rom_path", "patch_path"],
        },
    },
    {
        "name": "verify_bios",
        "description": "Audit console BIOS & firmware files in bios/ against cryptographic MD5 hashes and report HLE readiness across all 36 systems.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "list_swarm",
        "description": "List all 8 specialized gaming, emulation, and modding AI agents in the repository.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def handle_request(req: dict) -> dict | None:
    method = req.get("method")
    req_id = req.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "rj-ultimate-gaming-hub-mcp", "version": "2.0.0"},
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params", {})
        tname = params.get("name")
        targs = params.get("arguments", {})
        if tname == "arcade_status":
            out = _run_py("rj_arcade_manager.py", "status")
        elif tname == "turbo_boost":
            out = _run_py("rj_arcade_manager.py", "turbo")
        elif tname == "patch_rom":
            cmd_args = ["patch", targs["rom_path"], targs["patch_path"]]
            if targs.get("soft_patch"):
                cmd_args.append("--soft")
            out = _run_py("rj_mod_studio.py", *cmd_args)
        elif tname == "verify_bios":
            out = _run_py("scripts/rj-bios-verifier.py")
        elif tname == "list_swarm":
            out = _run_py("agents/swarm_orchestrator.py", "--list")
        else:
            out = f"Unknown tool: {tname}"
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": out}]},
        }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> None:
    if "--self-test" in sys.argv:
        resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        print(json.dumps(resp, indent=2))
        return

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            resp = handle_request(req)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
        except Exception as e:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(e)}}
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
