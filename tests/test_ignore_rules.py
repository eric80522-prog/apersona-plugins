"""A rule file the plugin cannot read as written keeps its folder back and names it, never counts as no rule."""

import importlib.util
import sys
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "plugin/scripts/apersona_ignore.py"


def ignore():
    spec = importlib.util.spec_from_file_location("ignore_rules_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # its dataclass looks itself up there
    spec.loader.exec_module(module)
    return module


def test_a_rule_file_that_is_not_utf8_keeps_its_folder_back_and_names_it(tmp_path):
    """Regression: a Big5 .gitignore was read with stand-ins, so the rule naming the diary matched nothing and it was
    sent."""
    (tmp_path / "筆記.md").write_text("今天的筆記", encoding="utf-8")
    (tmp_path / "私人").mkdir()
    (tmp_path / "私人" / "日記.md").write_text("我的日記", encoding="utf-8")
    (tmp_path / "私人" / ".gitignore").write_bytes("日記.md\n".encode("big5"))
    module = ignore()
    walk = module.Walk(tmp_path, {".md"})
    assert walk.files == ["筆記.md"] and walk.left_out == 0
    assert walk.rules_unread == [("私人", "不是 UTF-8 文字")]
    assert "私人（規則檔不是 UTF-8 文字）" in module.unread_sentence(walk.rules_unread)


def test_a_rule_file_saved_with_a_bom_still_keeps_its_first_rule(tmp_path):
    "Regression: a UTF-8 file saved with a BOM in front turned its first rule into one that matched nothing."
    (tmp_path / "日記.md").write_text("我的日記", encoding="utf-8")
    (tmp_path / "筆記.md").write_text("今天的筆記", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("日記.md\n", encoding="utf-8-sig")
    walk = ignore().Walk(tmp_path, {".md"})
    assert walk.files == ["筆記.md"] and walk.left_out == 1 and walk.rules_unread == []


def test_a_folder_left_out_whole_is_never_walked_into(tmp_path, monkeypatch):
    "Regression: a left-out folder (`node_modules`, an ignored one) was walked through to its last file just to count."
    (tmp_path / "筆記.md").write_text("今天的筆記", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("build/\n", encoding="utf-8")
    for folder in ("node_modules/pkg", "build/out"):
        (tmp_path / folder).mkdir(parents=True)
        (tmp_path / folder / "說明.md").write_text("套件說明", encoding="utf-8")
    module = ignore()
    listed: list[str] = []
    scandir = module.os.scandir
    monkeypatch.setattr(module.os, "scandir", lambda path: listed.append(Path(path).name) or scandir(path))
    monkeypatch.setattr(module.os, "walk", lambda *_: (_ for _ in ()).throw(AssertionError("walked into")))
    walk = module.Walk(tmp_path, {".md"})
    assert walk.files == ["筆記.md"] and walk.folders_left_out == 2 and walk.left_out == 0
    assert not {"node_modules", "build", "pkg", "out"} & set(listed)
