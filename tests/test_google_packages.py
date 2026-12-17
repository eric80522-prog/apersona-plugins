"""Installable Google and Codex packages must stay isolated from device-login adapters and match the six-tool API."""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[1] / "plugin"
REMOVED_TOOLS = (
    "skill_packs",
    "ask_skill",
    "report_skill_outcome",
    "skill_scorecard",
    "read_skill_source",
    "define_skill_pack",
)
#: tools folded into the six (each now refused as `unknown_tool`): a skill must never call one
RENAMED_TOOLS = (
    "workspace_status",
    "select_workspace",
    "delivery_history",
    "group",
    "my_decisions",
    "source",
    "answer_citations",
    "report_outcome",
    "deny_answer",
    "retire_turn",
    "never_rule",
    "answer_inbox",
    "rule_subject",
    "upload_files",
    "answer_upload",
    "job",
    "reply_preferences",
    "review",
    "persona_whole",
    "learned",
    "maybe_recheck",
)
SIX = ("opening", "lookup", "recall", "inbox", "claim", "workspace")


def test_google_packages_use_host_native_remote_transport() -> None:
    antigravity = json.loads((PLUGIN / "antigravity/mcp_config.json").read_text(encoding="utf-8"))
    manifest = json.loads((PLUGIN / "antigravity/.antigravity-plugin/plugin.json").read_text(encoding="utf-8"))
    gemini = json.loads((PLUGIN / "gemini/gemini-extension.json").read_text(encoding="utf-8"))
    ag = antigravity["mcpServers"]["apersona"]
    gm = gemini["mcpServers"]["apersona"]
    assert ag["serverUrl"] == gm["httpUrl"] == "https://www.apersonaai.com/mcp"
    for config in (ag, gm):
        # No local transport, stored credential, trust bypass or mandatory variable.
        assert not ({"command", "args", "headers", "env", "oauth", "trust", "variables"} & config.keys())
    assert all(value["eager"] for value in ag["tools"].values())
    assert {"opening", "lookup", "recall"} <= ag["tools"].keys()
    assert len(manifest.get("suggestedPrompts", [])) == 3
    assert not (PLUGIN / "gemini/hooks").exists()


@pytest.mark.parametrize("platform", ["antigravity", "gemini", "codex", "grok"])
def test_skills_are_self_contained_and_match_current_tools(platform: str, tmp_path: Path) -> None:
    installed = tmp_path / platform
    shutil.copytree(PLUGIN / platform, installed)
    skill = installed / "skills/apersona/SKILL.md"
    text = skill.read_text(encoding="utf-8")
    assert text.startswith("---\nname: apersona\n")
    assert "description:" in text.split("---", 2)[1]
    assert not any(path.is_symlink() for path in installed.rglob("*"))
    assert not (installed / "scripts/apersona_login.py").exists()
    for removed in REMOVED_TOOLS:
        assert removed not in text, f"removed tool {removed} found in {platform} SKILL.md"
    for renamed in RENAMED_TOOLS:
        assert not re.search(rf"(?:`{renamed}`|(?<![\w.]){renamed}\()", text), (
            f"unmerged tool call {renamed} found in {platform} SKILL.md"
        )
    for expected in (
        'inbox(mode="decisions", contract=1)',
        'claim(kind="advice"',
        'workspace(mode="create_persona"',
        'recall(mode="search"',
        'workspace(mode="decline_upload"',
        'workspace(mode="job_status"',
        'claim(kind="deny_source"|"deny_guess"|"confirm_answer"',
    ):
        assert expected in text, f"missing {expected} in {platform} SKILL.md"
    assert all(f"`{tool}`" in text for tool in SIX), f"not all six tools named in {platform} SKILL.md"
    # the server refuses `claim(kind="confirm_answer")` without the owner's words too
    assert re.search(r"`confirm_answer`[^.]* requires? `owner_reply`", text), (
        f"confirm without owner_reply in {platform}"
    )


@pytest.mark.parametrize("event", ["SessionStart", "PreInvocation"])
def test_installed_antigravity_guidance_does_not_expose_input(event: str, tmp_path: Path) -> None:
    installed = tmp_path / "installed plugin"
    shutil.copytree(PLUGIN / "antigravity", installed)
    hooks = json.loads((installed / "hooks.json").read_text(encoding="utf-8"))
    handler = hooks["apersona-guidance"][event][0]
    assert handler["command"] == "python3 scripts/remind.py"
    target = (installed / "scripts/remind.py").resolve()
    assert target.is_relative_to(installed.resolve())
    secret = "private-owner-input-do-not-echo"
    temp = tmp_path / "temp"
    temp.mkdir()
    result = subprocess.run(
        [sys.executable, str(target)],
        env={**os.environ, "TMPDIR": str(temp), "TEMP": str(temp), "TMP": str(temp)},
        input=json.dumps(
            {
                "conversationId": "chat-a",
                "hookEventName": event,
                "lastUserInput": secret,
                "transcriptPath": str(tmp_path / "missing.jsonl"),
                "invocationNum": 1,
            }
        ),
        capture_output=True,
        text=True,
        cwd=installed,
        check=True,
    )
    output = json.loads(result.stdout)
    assert "terminationBehavior" not in output
    assert len(output["injectSteps"]) == 1
    guidance = output["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert "opening" in guidance and "create_persona" not in guidance
    assert secret not in result.stdout
    assert "Stop" not in hooks["apersona-guidance"]
    assert not result.stderr


def test_antigravity_guidance_skips_repeat_pre_invocation(tmp_path: Path) -> None:
    installed = tmp_path / "antigravity"
    shutil.copytree(PLUGIN / "antigravity", installed)
    result = subprocess.run(
        [sys.executable, "scripts/remind.py"],
        input=json.dumps({"conversationId": "chat-a", "hookEventName": "PreInvocation", "invocationNum": 9}),
        capture_output=True,
        text=True,
        cwd=installed,
        check=True,
    )
    assert json.loads(result.stdout) == {}
    assert result.stderr == ""


def test_antigravity_guidance_reminds_a_conversation_once(tmp_path: Path) -> None:
    """Regressions: with no `invocationNum` PreInvocation fired the reminder on every tool call; with one, SessionStart
    and the first PreInvocation both fired it, two copies in the conversation's first turn."""
    temp = tmp_path / "temp"
    temp.mkdir()
    env = {**os.environ, "TMPDIR": str(temp), "TEMP": str(temp), "TMP": str(temp)}

    def steps(conversation: str, event: str, **more: object) -> int:
        result = subprocess.run(
            [sys.executable, str(PLUGIN / "antigravity/scripts/remind.py")],
            input=json.dumps({"conversationId": conversation, "hookEventName": event, **more}),
            capture_output=True,
            text=True,
            env=env,
            check=True,
        )
        assert result.stderr == ""
        return len(json.loads(result.stdout).get("injectSteps", []))

    assert steps("chat-a", "SessionStart") == 1
    assert steps("chat-a", "PreInvocation", invocationNum=1) == 0
    assert [steps("chat-a", "PreInvocation") for _ in range(3)] == [0, 0, 0]
    assert [steps("chat-b", "PreInvocation") for _ in range(3)] == [1, 0, 0]
    assert steps("chat-b", "SessionStart") == 0
    assert "chat-a" not in "".join(path.name for path in temp.rglob("*"))
    # A marker that cannot be written: PreInvocation stays quiet rather than remind on every call; SessionStart,
    # which fires once by itself, still reminds.
    (folder,) = temp.iterdir()
    shutil.rmtree(folder)
    folder.write_text("", encoding="utf-8")
    assert steps("chat-c", "PreInvocation") == 0
    assert steps("chat-c", "SessionStart") == 1


def test_antigravity_set_site_switches_local_and_resets(tmp_path: Path) -> None:
    installed = tmp_path / "antigravity"
    shutil.copytree(PLUGIN / "antigravity", installed)
    script = installed / "scripts/set_site.py"
    subprocess.run([sys.executable, str(script), "http://127.0.0.1:8000"], cwd=installed, check=True)
    updated = json.loads((installed / "mcp_config.json").read_text(encoding="utf-8"))
    assert updated["mcpServers"]["apersona"]["serverUrl"] == "http://127.0.0.1:8000/mcp"

    bad = subprocess.run(
        [sys.executable, str(script), "http://example.com"],
        cwd=installed,
        capture_output=True,
        text=True,
        check=False,
    )
    assert bad.returncode == 2

    subprocess.run([sys.executable, str(script), "--reset"], cwd=installed, check=True)
    reset = json.loads((installed / "mcp_config.json").read_text(encoding="utf-8"))
    assert reset["mcpServers"]["apersona"]["serverUrl"] == "https://www.apersonaai.com/mcp"


@pytest.mark.parametrize("payload", ["not-json", "[]", "{}", '{"conversationId": 3}'])
def test_antigravity_guidance_ignores_unrecognized_context(payload: str, tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, str(PLUGIN / "antigravity/scripts/remind.py")],
        input=payload,
        capture_output=True,
        text=True,
        cwd=tmp_path,
        check=True,
    )
    assert json.loads(result.stdout) == {}
    assert result.stderr == ""


def test_grok_package_manifest_mcp_and_session_start_hook(tmp_path: Path) -> None:
    marketplace = json.loads((PLUGIN.parent / ".grok-plugin/marketplace.json").read_text(encoding="utf-8"))
    assert marketplace["name"] == "apersona"
    assert marketplace["plugins"][0]["source"] == {"type": "local", "path": "./plugin/grok"}
    installed = tmp_path / "grok"
    shutil.copytree(PLUGIN / "grok", installed)
    manifest = json.loads((installed / ".grok-plugin/plugin.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "apersona"
    mcp = json.loads((installed / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["apersona"]
    assert mcp == {"type": "http", "url": "https://www.apersonaai.com/mcp"}
    assert (PLUGIN / "grok/scripts/remind.py").read_bytes() == (PLUGIN / "antigravity/scripts/remind.py").read_bytes()
    hooks = json.loads((installed / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]
    assert "Stop" not in hooks
    command = hooks["SessionStart"][0]["hooks"][0]["command"].replace("${GROK_PLUGIN_ROOT}", str(installed))
    secret = "private-owner-input-do-not-echo"
    result = subprocess.run(
        command,
        shell=True,
        input=json.dumps({"sessionId": "grok-1", "hookEventName": "SessionStart", "prompt": secret}),
        capture_output=True,
        text=True,
        cwd=installed,
        check=True,
    )
    out = json.loads(result.stdout)["hookSpecificOutput"]
    assert out["hookEventName"] == "SessionStart"
    assert "opening" in out["additionalContext"]
    assert "create_persona" not in out["additionalContext"]
    assert secret not in result.stdout
    bad = subprocess.run(
        [sys.executable, str(installed / "scripts/remind.py"), "--host", "grok"],
        input="{}",
        capture_output=True,
        text=True,
        cwd=installed,
        check=True,
    )
    assert json.loads(bad.stdout) == {}
