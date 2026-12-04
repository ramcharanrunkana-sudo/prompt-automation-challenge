"""Guards against the most common hackathon mistake: committing a secret."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT_DIRS = ("prompt_automation", "prompts", "outputs", "tests")
ROOT_SUFFIXES = {".py", ".md", ".txt", ".ini", ".example", ".gitignore", ".gitattributes"}

SECRET_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    re.compile(r"AQ\.[A-Za-z0-9_\-]{20,}"),
]


def project_files():
    """Files that get committed. The real .env and virtual environments are excluded."""
    for path in ROOT.iterdir():
        if path.is_file() and path.name != ".env" and (
            path.suffix in ROOT_SUFFIXES or path.name.startswith(".git") or path.name == "LICENSE"
        ):
            yield path
    for folder in PROJECT_DIRS:
        base = ROOT / folder
        if base.is_dir():
            for path in base.rglob("*"):
                if path.is_file() and "__pycache__" not in path.parts:
                    yield path


def test_env_file_is_git_ignored():
    lines = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".env" in [line.strip() for line in lines]


def test_env_example_contains_only_a_placeholder():
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "your_key_here" in text
    for pattern in SECRET_PATTERNS:
        assert not pattern.search(text)


def test_no_api_keys_in_project_files():
    leaks = []
    for path in project_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        if any(pattern.search(text) for pattern in SECRET_PATTERNS):
            leaks.append(str(path.relative_to(ROOT)))
    assert not leaks, f"Possible API key found in: {leaks}"


def test_license_and_security_policy_exist():
    assert "MIT License" in (ROOT / "LICENSE").read_text(encoding="utf-8")
    policy = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
    assert "Reporting a vulnerability" in policy
