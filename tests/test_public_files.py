"""Users install the plugin folder from this public repo: what is in it must be fit to be read there."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

PLUGIN = Path(__file__).parents[1] / "plugin"
LISTING_ICON = PLUGIN / ".claude-plugin" / "icon.png"
CODEX_ICON = PLUGIN / "codex/skills/apersona/assets/logo.png"
#: names that only mean something inside the private product repo, and the install line that needs its key
PRIVATE = re.compile(
    r"Eric|PRD|AGENTS(?!\.md)|研究庫|產品庫|persona_framework|git\+ssh|v5\.0|M3-\d|機台|src/apersona|plugin/bin"
)


def public_files() -> list[Path]:
    return [p for p in sorted(PLUGIN.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"]


def test_nothing_in_the_plugin_folder_names_the_private_repo_or_its_paths():
    found = {
        p.relative_to(PLUGIN).as_posix(): sorted(set(PRIVATE.findall(p.read_text(encoding="utf-8"))))
        for p in public_files()
        if p not in (LISTING_ICON, CODEX_ICON)
    }
    assert {name: hits for name, hits in found.items() if hits} == {}


def test_public_scripts_keep_python_3_9_syntax_even_when_developed_on_a_newer_python():
    for script in sorted(PLUGIN.rglob("*.py")):
        if "__pycache__" not in script.parts:
            ast.parse(script.read_text(encoding="utf-8"), filename=str(script), feature_version=(3, 9))


def test_codex_installs_its_own_opaque_listing_and_skill_icon():
    package = PLUGIN / "codex"
    interface = json.loads((package / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))["interface"]
    for field in ("composerIcon", "logo", "logoDark"):
        assert package / interface[field] == CODEX_ICON
    skill = package / "skills/apersona"
    metadata = (skill / "agents/openai.yaml").read_text(encoding="utf-8")
    for field in ("icon_small", "icon_large"):
        path = re.search(rf'^ +{field}: "([^"]+)"$', metadata, re.MULTILINE)
        assert path and skill / path[1] == CODEX_ICON
    png = CODEX_ICON.read_bytes()
    assert png == LISTING_ICON.read_bytes()
    assert png.startswith(b"\x89PNG\r\n\x1a\n") and png[16:20] == png[20:24]
    assert png[25] == 2 and b"tRNS" not in png
