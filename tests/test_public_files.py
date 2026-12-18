"""Users install the plugin folder from this public repo: what is in it must be fit to be read there."""

from __future__ import annotations

import ast
import json
import os
import re
import subprocess
from pathlib import Path

PLUGIN = Path(__file__).parents[1] / "plugin"
LISTING_ICON = PLUGIN / ".claude-plugin" / "icon.png"
CODEX_ICON = PLUGIN / "codex/skills/apersona/assets/logo.png"
ROOT = PLUGIN.parent
# Only report paths or commit IDs, never matching content. Private product identifiers
# are checked separately by the service that consumes this package.
SENSITIVE = re.compile(
    rb"/(?:Users|home)/[^/\s]+/|git\+ssh://|git@[a-zA-Z0-9_.-]+:|"
    rb"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|"
    rb"(?:AKIA|ASIA)[A-Z0-9]{16}|github_pat_[A-Za-z0-9_]{25,}|gh[pousr]_[A-Za-z0-9]{30,}|"
    rb"sk-[A-Za-z0-9_-]{30,}|xox[baprs]-[A-Za-z0-9-]{25,}|"
    rb"postgres(?:ql)?(?:\+\w+)?://[^\s/]+:[^\s/]+@|"
    rb"(?:src|migrations)/[a-z_]+/[a-z_]+/"
)
PRIVATE_FILE = re.compile(r"(?:^|/)\.env(?:\.|$)|\.(?:sql|dump|sqlite3?|db|pem|key|log|jsonl|zip)$", re.I)


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=ROOT)


def test_public_tree_and_new_commits_do_not_publish_private_material():
    assert SENSITIVE.search(b"ghp_" + b"x" * 36)
    assert SENSITIVE.search(b"/Users/" + b"example/private")
    assert PRIVATE_FILE.search("data/backup.sql")
    paths = git("ls-files", "-z").decode().split("\0")
    found = []
    for name in filter(None, paths):
        path = ROOT / name
        if path.is_symlink() and not path.resolve().is_relative_to(ROOT):
            found.append(name)
        elif PRIVATE_FILE.search(name) or SENSITIVE.search(name.encode()) or SENSITIVE.search(path.read_bytes()):
            found.append(name)
    base = os.environ.get("PUBLIC_CHECK_BASE")
    if base and base.strip("0"):
        for commit in git("rev-list", f"{base}..HEAD").decode().splitlines():
            # Check the additions of every commit, including files removed before the final tree.
            message = git("show", "-s", "--format=%B", commit)
            patch = git("show", "--format=", "--no-ext-diff", "--no-color", "--unified=0", commit)
            added = b"\n".join(line for line in patch.splitlines() if line.startswith(b"+"))
            if SENSITIVE.search(message) or SENSITIVE.search(added) or any(
                PRIVATE_FILE.search(line[6:]) for line in patch.decode(errors="replace").splitlines()
                if line.startswith("+++ b/")
            ):
                found.append(commit)
    assert not found, found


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


def test_all_host_manifests_share_one_unified_version():
    manifests = (
        PLUGIN / ".claude-plugin/plugin.json",
        PLUGIN / "antigravity/.antigravity-plugin/plugin.json",
        PLUGIN / "codex/.codex-plugin/plugin.json",
        PLUGIN / "gemini/gemini-extension.json",
        PLUGIN / "grok/.grok-plugin/plugin.json",
    )
    versions = {m.relative_to(ROOT).as_posix(): json.loads(m.read_text(encoding="utf-8"))["version"] for m in manifests}
    assert len(set(versions.values())) == 1, versions
