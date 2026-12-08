# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
import json

from handoff_inbox.cli import main


def run(tmp_path, *args):
    return main(["--dir", str(tmp_path), *args])


def test_add_list_next_done(tmp_path, capsys):
    (tmp_path / ".handoff").mkdir()
    (tmp_path / ".handoff" / "routes.json").write_text(json.dumps([{"slot": "api", "match": ["api/"]}]))
    assert run(tmp_path, "add", "Fix", "retries", "in", "api/client.py", "--tag", "bug") == 0
    nid = capsys.readouterr().out.split()[1]
    assert len(nid) == 8
    assert run(tmp_path, "list") == 0
    out = capsys.readouterr().out
    assert nid in out and "[api]" in out and "#bug" in out
    assert run(tmp_path, "next") == 0
    assert "## api" in capsys.readouterr().out
    assert run(tmp_path, "done", nid[:5]) == 0
    capsys.readouterr()
    assert run(tmp_path, "next") == 0
    assert "Inbox is empty." in capsys.readouterr().out


def test_add_from_stdin(tmp_path, capsys, monkeypatch):
    import io

    monkeypatch.setattr("sys.stdin", io.StringIO("from a pipe\n"))
    assert run(tmp_path, "add", "-") == 0
    capsys.readouterr()
    run(tmp_path, "list")
    assert "from a pipe" in capsys.readouterr().out


def test_errors_exit_2(tmp_path, capsys):
    assert run(tmp_path, "done", "zzzz") == 2
    assert capsys.readouterr().err.startswith("hi: ")
    assert run(tmp_path, "add", "   ") == 2


def test_hook_json(tmp_path, capsys):
    assert run(tmp_path, "hook") == 0
    assert capsys.readouterr().out == ""  # nothing open: print nothing
    run(tmp_path, "add", "remember the migration")
    capsys.readouterr()
    assert run(tmp_path, "hook") == 0
    data = json.loads(capsys.readouterr().out)
    assert data["hookSpecificOutput"]["hookEventName"] == "SessionStart"
    assert "remember the migration" in data["hookSpecificOutput"]["additionalContext"]
