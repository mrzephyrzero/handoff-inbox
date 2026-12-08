# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
import json
from dataclasses import dataclass
from pathlib import Path

from handoff_inbox.store import Note


class InboxRulesError(Exception):
    pass


@dataclass(frozen=True)
class Rule:
    slot: str
    match: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()


def load_rules(root: Path | str) -> list[Rule]:
    root = Path(root)
    rules_file = root / ".handoff" / "routes.json"
    try:
        content = rules_file.read_text()
    except FileNotFoundError:
        return []
    try:
        raw_rules = json.loads(content)
    except json.JSONDecodeError as err:
        raise InboxRulesError(f"Invalid JSON: {err}") from err
    if not isinstance(raw_rules, list):
        raise InboxRulesError("Rules must be a list")
    rules = []
    for i, raw_rule in enumerate(raw_rules):
        if not isinstance(raw_rule, dict):
            raise InboxRulesError(f"Rule {i} must be an object")
        if "slot" not in raw_rule:
            raise InboxRulesError(f"Rule {i} missing required 'slot' field")
        slot = raw_rule["slot"]
        if not isinstance(slot, str):
            raise InboxRulesError(f"Rule {i} 'slot' must be a string")
        match = raw_rule.get("match", ())
        if "match" in raw_rule and not isinstance(match, list):
            raise InboxRulesError(f"Rule {i} 'match' must be a list")
        if not all(isinstance(s, str) for s in match):
            raise InboxRulesError(f"Rule {i} 'match' must contain only strings")
        tags = raw_rule.get("tags", ())
        if "tags" in raw_rule and not isinstance(tags, list):
            raise InboxRulesError(f"Rule {i} 'tags' must be a list")
        if not all(isinstance(s, str) for s in tags):
            raise InboxRulesError(f"Rule {i} 'tags' must contain only strings")
        rules.append(Rule(slot=slot, match=tuple(match), tags=tuple(tags)))
    return rules


def route(note: Note, rules: list[Rule]) -> str | None:
    for rule in rules:
        if any(tag in note.tags for tag in rule.tags):
            return rule.slot
        if any(term.lower() in note.text.lower() for term in rule.match):
            return rule.slot
    return None
