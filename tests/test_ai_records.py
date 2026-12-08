"""`--ai ask` finds his AI conversation records on this machine in one go, Antigravity's among them."""

import importlib.util
import json
import sys
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "plugin/scripts/apersona_intake.py"


def intake():
    spec = importlib.util.spec_from_file_location("intake_ai_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def conversation(brain: Path, name: str, first_step: dict[str, object]) -> Path:
    path = brain / name / ".system_generated" / "logs" / "transcript.jsonl"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(first_step, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def test_ai_ask_lists_the_antigravity_conversations_he_typed_in(tmp_path, monkeypatch, capsys):
    "Regression: `--ai` looked only at Claude Code and Codex, so his Antigravity conversations were never offered."
    home = tmp_path / "home"
    for variable in ("HOME", "USERPROFILE"):
        monkeypatch.setenv(variable, str(home))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "claude"))
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "codex"))
    brain = home / ".gemini" / "antigravity" / "brain"
    typed = conversation(brain, "chat-typed", {"source": "USER_EXPLICIT", "type": "USER_INPUT", "content": "我想想"})
    sent_off = conversation(brain, "chat-agent", {"source": "SYSTEM", "type": "SYSTEM_MESSAGE", "content": "派工"})
    conversation(brain, "chat-private", {"source": "USER_EXPLICIT", "type": "USER_INPUT", "content": "私事"})
    (brain / ".apersonaignore").write_text("chat-private/\n", encoding="utf-8")
    module = intake()
    monkeypatch.setattr(module, "options", lambda: ("https://site.test", "", lambda: "token"))
    work = tmp_path / "work"

    assert module.ask(None, work, large=False) == 0

    plan = json.loads((work / "plan.json").read_text(encoding="utf-8"))
    assert [Path(r["path"]).parts[-5:] for r in plan["files"]] == [typed.parts[-5:]]
    assert [path for path, _ in plan["held"]] == [str(sent_off)]
    assert plan["folders_left_out"] == 1
    printed = capsys.readouterr().out
    assert "Antigravity 對話：1 份" in printed and "私事" not in printed
