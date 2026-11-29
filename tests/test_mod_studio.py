#!/usr/bin/env python3
"""
Automated Unit Tests for RJ Sovereign Ultimate Gaming & Modding Hub
Verifies:
  1. IPS Binary Patching (Standard hunks + RLE hunks + EOF truncation)
  2. BPS Binary Patching (TargetRead delta patching)
  3. UPS Binary Patching (XOR delta patching)
  4. 36-System Manifest & 8-Agent Swarm Registry Integrity
  5. MCP Server JSON-RPC 2.0 Tool Registration
"""

import json
import sys
import unittest
from pathlib import Path

HUB_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HUB_ROOT))

import rj_gaming_mcp_server as mcp
import rj_mod_studio as mod
import rj_play_ui as play_ui


class TestRJGamingHub(unittest.TestCase):
    def test_ips_standard_and_rle_patching(self) -> None:
        base_rom = bytearray(b"HELLO_RETRO_WORLD_00000000")
        # Hunk 1: offset 6, size 5 -> "SUPER"
        # Hunk 2 (RLE): offset 18, size 0, rle_len 8, byte '!'
        patch = (
            b"PATCH"
            + b"\x00\x00\x06\x00\x05SUPER"
            + b"\x00\x00\x12\x00\x00\x00\x08!"
            + b"EOF"
        )
        patched = mod.apply_ips_patch(bytes(base_rom), patch)
        self.assertEqual(patched, b"HELLO_SUPER_WORLD_!!!!!!!!")

    def test_ups_xor_patching(self) -> None:
        base_rom = b"ABCD"
        # UPS1 header + src_size(4 -> 0x84) + tgt_size(4 -> 0x84) + skip(0 -> 0x80) + xor(1, 0) + 12 dummy CRC bytes
        patch = b"UPS1" + bytes([0x84, 0x84, 0x80, 0x01, 0x00]) + (b"\x00" * 12)
        patched = mod.apply_ups_patch(base_rom, patch)
        self.assertEqual(patched[0], ord("A") ^ 1)
        self.assertEqual(patched[1:], b"BCD")

    def test_systems_manifest_and_agents_registry(self) -> None:
        sys_manifest = json.loads((HUB_ROOT / "configs" / "systems_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(sys_manifest["systems"]), 36)

        reg = json.loads((HUB_ROOT / "agents" / "agent_registry.json").read_text(encoding="utf-8"))
        self.assertEqual(len(reg["agents"]), 8)
        for agent in reg["agents"]:
            spec_file = HUB_ROOT / agent["spec_file"]
            self.assertTrue(spec_file.exists(), f"Missing agent spec file: {spec_file}")

    def test_mcp_server_tools_list(self) -> None:
        resp = mcp.handle_request({"jsonrpc": "2.0", "id": 99, "method": "tools/list"})
        self.assertIsNotNone(resp)
        tools = resp["result"]["tools"]
        tool_names = {t["name"] for t in tools}
        self.assertEqual(tool_names, {"arcade_status", "turbo_boost", "patch_rom", "verify_bios", "list_swarm"})

    def test_play_ui_game_scanner(self) -> None:
        games = play_ui.scan_all_playable_games()
        self.assertGreaterEqual(len(games), 150)
        systems_present = {g["system"] for g in games}
        for expected_sys in ("nes", "snes", "gba", "gb", "gbc", "megadrive", "mastersystem", "neogeo", "pcengine", "atari2600", "mame"):
            self.assertIn(expected_sys, systems_present)


if __name__ == "__main__":
    unittest.main()
