"""Static checks for the OpenCode plugin package (no Node/OpenCode required)."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins" / "opencode"
CLAUDE_STYLE = ROOT / "plugins" / "nietzschian" / "output-styles" / "nietzsche.md"


def _claude_style_body() -> str:
    text = CLAUDE_STYLE.read_text(encoding="utf-8")
    return text.split("-->", 1)[1].strip("\n") + "\n"


def _opencode_prompt() -> str:
    text = (PLUGIN / "src" / "prompt.ts").read_text(encoding="utf-8")
    match = re.search(r"export const NIETZSCHE_PROMPT = `(.*)`\s*$", text, re.S)
    assert match is not None
    return match.group(1).replace("\\`", "`").replace("\\$", "$")


def test_prompt_stays_in_sync_with_claude_output_style() -> None:
    assert _opencode_prompt() == _claude_style_body()


def test_package_manifest_exports_server_entrypoint() -> None:
    manifest = json.loads((PLUGIN / "package.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "opencode-nietzschian-debugger"
    assert manifest["type"] == "module"
    assert manifest["exports"]["."] == "./src/index.ts"
    assert "@opencode/plugin" in manifest["dependencies"]
    assert "src" in manifest["files"]


def test_plugin_registers_read_only_nietzsche_agent() -> None:
    source = (PLUGIN / "src" / "index.ts").read_text(encoding="utf-8")
    assert 'AGENT_ID = "nietzsche"' in source
    assert 'id: "nietzschian.debugger"' in source
    assert '{ action: "edit", resource: "*", effect: "deny" }' in source
    assert '{ action: "subagent", resource: "*", effect: "deny" }' in source
    assert '{ action: "shell", resource: "*", effect: "ask" }' in source
