#!/usr/bin/env python3
"""
RJ SOVEREIGN GAMING & MODDING SWARM ORCHESTRATOR
Routes user goals or automated maintenance tasks to the 8 specialized gaming/modding agents,
and executes real CLI actions or queries the local LiteLLM (:4000) / Ollama (:11434) AI router.
"""

import argparse
import json
import socket
import subprocess
import sys
import urllib.request
from pathlib import Path

HUB_ROOT = Path(__file__).resolve().parent.parent
AGENTS_DIR = HUB_ROOT / "agents"
REGISTRY_PATH = AGENTS_DIR / "agent_registry.json"


def load_registry() -> dict:
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def list_agents() -> None:
    reg = load_registry()
    print("=" * 80)
    print(f"  {reg['swarm_name'].upper()} (v{reg['version']})")
    print("=" * 80)
    for a in reg["agents"]:
        print(f"  [{a['id']}] {a['name']}")
        print(f"      Role   : {a['role']}")
        print(f"      CLI    : {a['cli_tool']}")
        print(f"      Spec   : {a['spec_file']}")
        print(f"      Domains: {', '.join(a['domains'])}\n")
    print("=" * 80)


def auto_select_agent(task: str) -> dict:
    reg = load_registry()
    task_low = task.lower()
    best_agent = reg["agents"][0]
    best_score = -1
    for a in reg["agents"]:
        score = sum(1 for d in a["domains"] if d in task_low)
        if score > best_score:
            best_score = score
            best_agent = a
    return best_agent


def _port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", port)) == 0


def run_agent_task(agent_id: str | None, task: str) -> None:
    reg = load_registry()
    agent = None
    if agent_id:
        for a in reg["agents"]:
            if a["id"] == agent_id or a["name"].lower() == agent_id.lower():
                agent = a
                break
    if not agent:
        agent = auto_select_agent(task)

    spec_path = HUB_ROOT / agent["spec_file"]
    spec_text = spec_path.read_text(encoding="utf-8") if spec_path.exists() else ""

    print("=" * 80)
    print(f"  DISPATCHING TO AGENT: [{agent['id']}] {agent['name']}")
    print(f"  ROLE: {agent['role']}")
    print(f"  TASK: {task}")
    print("=" * 80)

    # Built-in deterministic actions
    t_low = task.lower()
    if "status" in t_low:
        subprocess.run([sys.executable, str(HUB_ROOT / "rj_arcade_manager.py"), "status"])
        return
    if "turbo" in t_low or "boost" in t_low or "fps" in t_low:
        subprocess.run([sys.executable, str(HUB_ROOT / "rj_arcade_manager.py"), "turbo"])
        return
    if "bios" in t_low or "firmware" in t_low:
        subprocess.run([sys.executable, str(HUB_ROOT / "scripts" / "rj-bios-verifier.py")])
        return
    if "scan" in t_low:
        subprocess.run([sys.executable, str(HUB_ROOT / "rj_mod_studio.py"), "scan"])
        return

    # Query local LiteLLM (:4000) or Ollama (:11434) with the agent's system prompt
    if _port_open(4000):
        payload = {
            "model": "claude-haiku-4-5-20251001",
            "messages": [
                {"role": "system", "content": spec_text},
                {"role": "user", "content": task},
            ],
            "max_tokens": 1024,
        }
        req = urllib.request.Request(
            "http://127.0.0.1:4000/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": "Bearer sk-rj-swarm-local"},
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                print(data["choices"][0]["message"]["content"].strip())
                return
        except Exception:
            pass

    print(f"[Agent Spec Loaded: {agent['spec_file']}]")
    print(f"Recommended CLI Tool: python {agent['cli_tool']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="RJ Sovereign Gaming & Modding Swarm Orchestrator")
    parser.add_argument("--list", action="store_true", help="List all 8 gaming & modding agents")
    parser.add_argument("--agent", help="Specific agent ID (e.g. 03_mod_architect)")
    parser.add_argument("--task", help="Task or command to execute")
    args = parser.parse_args()

    if args.list or not args.task:
        list_agents()
    else:
        run_agent_task(args.agent, args.task)


if __name__ == "__main__":
    main()
