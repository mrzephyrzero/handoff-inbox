# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECTIONS = [
    "Why",
    "How it works",
    "Install",
    "Quick start",
    "Routing",
    "Claude Code hook",
    "Design notes",
    "License",
]


def test_readme_sections_in_order():
    heads = [
        line[3:].strip() for line in (ROOT / "README.md").read_text().splitlines() if line.startswith("## ")
    ]
    assert [h for h in heads if h in SECTIONS] == SECTIONS


def test_readme_mentions_commands_and_hook():
    text = (ROOT / "README.md").read_text()
    for s in ("hi add", "hi next", "hi done", "routes.json", "SessionStart", "hi hook"):
        assert s in text


def test_ci():
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    for s in ("ruff check", "ruff format --check", "pytest"):
        assert s in text
