# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
from handoff_inbox.brief import brief
from handoff_inbox.store import Note


def n(i, text, slot=None, tags=()):
    return Note(
        id=f"{i:08x}",
        text=text,
        created="2026-12-08T09:30:00+00:00",
        tags=tuple(tags),
        slot=slot,
        status="open",
    )


NOTES = [
    n(1, "Retry logic in api/client.py", "api", ["backend"]),
    n(2, "Rename the CLI flag"),
    n(3, "New endpoint", "api"),
]


def test_brief_groups_by_slot_unsorted_last():
    text = brief(NOTES)
    assert text.startswith("# Handoff brief\n")
    assert "3 open notes" in text
    assert text.index("## api") < text.index("## Unsorted")
    assert "- [00000001] Retry logic in api/client.py (#backend)" in text
    assert "- [00000003] New endpoint" in text
    assert "- [00000002] Rename the CLI flag" in text


def test_brief_for_one_slot():
    text = brief(NOTES, slot="api")
    assert "2 open notes" in text and "Rename the CLI flag" not in text and "## Unsorted" not in text


def test_singular_and_empty():
    assert "\n1 open note.\n" in brief(NOTES[1:2])
    assert "Inbox is empty." in brief([])
