"""Keeps every committed file free of characters that break JSON and review tools."""

import re

from tests.test_security import ROOT, project_files

# Everything below 0x20 except newline (0x0a) and carriage return (0x0d), plus DEL.
BAD_CHARS = re.compile(r"[\x00-\x09\x0b\x0c\x0e-\x1f\x7f]")


def test_no_tabs_or_control_characters_in_any_project_file():
    bad = []
    for path in project_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        if BAD_CHARS.search(text):
            bad.append(str(path.relative_to(ROOT)))
    assert not bad, f"Tabs or control characters found in: {bad}"


def test_python_files_are_plain_ascii():
    bad = []
    for path in project_files():
        if path.suffix == ".py":
            try:
                path.read_text(encoding="ascii")
            except UnicodeDecodeError:
                bad.append(str(path.relative_to(ROOT)))
    assert not bad, f"Non-ASCII characters found in: {bad}"


def test_repo_forces_lf_line_endings():
    assert "eol=lf" in (ROOT / ".gitattributes").read_text(encoding="utf-8")
