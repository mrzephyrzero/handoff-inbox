# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
import json

import pytest

from handoff_inbox.route import InboxRulesError, Rule, load_rules, route
from handoff_inbox.store import Note

RULES = [
    Rule(slot="api", match=("api/", "endpoint"), tags=("backend",)),
    Rule(slot="docs", match=("readme",), tags=()),
]


def note(text, tags=()):
    return Note(
        id="abcd1234",
        text=text,
        created="2026-12-08T09:30:00+00:00",
        tags=tuple(tags),
        slot=None,
        status="open",
    )


def test_match_substring_case_insensitive():
    assert route(note("New ENDPOINT for users"), RULES) == "api"
    assert route(note("Update the README badge"), RULES) == "docs"


def test_tags_match():
    assert route(note("anything", tags=["backend"]), RULES) == "api"


def test_first_rule_wins_and_no_match():
    assert route(note("api/ and readme"), RULES) == "api"
    assert route(note("lunch at noon"), RULES) is None


def test_load_rules(tmp_path):
    d = tmp_path / ".handoff"
    d.mkdir()
    (d / "routes.json").write_text(
        json.dumps([{"slot": "api", "match": ["api/"], "tags": ["backend"]}, {"slot": "x"}])
    )
    assert load_rules(tmp_path) == [Rule("api", ("api/",), ("backend",)), Rule("x", (), ())]


def test_missing_rules_file_means_no_rules(tmp_path):
    assert load_rules(tmp_path) == []


@pytest.mark.parametrize("content", ["{not json", '{"slot": "a"}', '[{"match": ["x"]}]', '[{"slot": 3}]'])
def test_invalid_rules_raise(tmp_path, content):
    (tmp_path / ".handoff").mkdir()
    (tmp_path / ".handoff" / "routes.json").write_text(content)
    with pytest.raises(InboxRulesError):
        load_rules(tmp_path)
