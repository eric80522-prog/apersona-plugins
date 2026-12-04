"""A folder past plugin_folder_max_files lists its first files by name and says how many more it holds, not sent."""

import importlib.util
import json
import sys
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "plugin/scripts/apersona_intake.py"


def intake():
    spec = importlib.util.spec_from_file_location("intake_cap_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_a_folder_past_the_cap_lists_its_first_files_and_names_how_many_more(tmp_path, monkeypatch, capsys):
    folder = tmp_path / "素材"
    folder.mkdir()
    for name in ("a.md", "b.md", "c.md", "d.md"):
        (folder / name).write_text("我今天把報告交出去了", encoding="utf-8")
    module = intake()
    monkeypatch.setattr(module, "options", lambda: ("https://site.test", "", lambda: "token"))
    monkeypatch.setattr(module, "MAX_FOLDER_FILES", 3)
    assert module.ask(folder, tmp_path / "work", large=False) == 0
    planned = json.loads((tmp_path / "work" / "plan.json").read_text(encoding="utf-8"))["files"]
    assert [r["path"] for r in planned] == ["a.md", "b.md", "c.md"]
    printed = capsys.readouterr().out
    assert "這 3 份" in printed and "有 4 份" in printed and "其餘 1 份這次不送" in printed and "d.md" not in printed
