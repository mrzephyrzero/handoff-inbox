# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
import datetime as dt
import json

import pytest

from handoff_inbox.store import Inbox, InboxError, Note

T1 = dt.datetime(2026, 12, 8, 9, 30, tzinfo=dt.timezone.utc)
T2 = dt.datetime(2026, 12, 8, 9, 31, tzinfo=dt.timezone.utc)


@pytest.fixture
def inbox(tmp_path):
    return Inbox(tmp_path)


def test_add_and_list(inbox, tmp_path):
    n = inbox.add("  Check the retry logic in api/client.py #backend #Bug  ", tags=["urgent"], now=T1)
    assert isinstance(n, Note)
    assert n.text == "Check the retry logic in api/client.py #backend #Bug"
    assert n.tags == ("urgent", "backend", "bug")
    assert n.created == "2026-12-08T09:30:00+00:00"
    assert n.status == "open" and n.slot is None
    assert len(n.id) == 8 and int(n.id, 16) >= 0
    assert inbox.list() == [n]
    line = (tmp_path / ".handoff" / "inbox.jsonl").read_text().splitlines()[0]
    assert json.loads(line)["id"] == n.id


def test_ids_differ_for_same_text_at_different_times(inbox):
    assert inbox.add("same text here", now=T1).id != inbox.add("same text here", now=T2).id


def test_empty_text_rejected(inbox):
    with pytest.raises(InboxError):
        inbox.add("   ", now=T1)


def test_add_with_slot(inbox):
    assert inbox.add("x note", slot="api", now=T1).slot == "api"


def test_done_by_prefix_and_list_filter(inbox):
    a = inbox.add("first note", now=T1)
    b = inbox.add("second note", now=T2)
    done = inbox.done(a.id[:4])
    assert done.status == "done" and done.id == a.id
    assert inbox.list() == [b]
    assert [n.id for n in inbox.list(status=None)] == [a.id, b.id]
    assert [n.id for n in inbox.list(status="done")] == [a.id]


@pytest.mark.parametrize("prefix", ["", "ab", "ffffffff0"])
def test_done_rejects_bad_prefix(inbox, prefix):
    inbox.add("a note", now=T1)
    with pytest.raises(InboxError):
        inbox.done(prefix)


def test_persistence_and_atomic_rewrite(tmp_path):
    a = Inbox(tmp_path).add("persist me", now=T1)
    Inbox(tmp_path).done(a.id)
    assert Inbox(tmp_path).list(status="done")[0].id == a.id
    assert not list((tmp_path / ".handoff").glob("*.tmp"))


def test_corrupt_line_is_reported_not_ignored(tmp_path):
    (tmp_path / ".handoff").mkdir()
    (tmp_path / ".handoff" / "inbox.jsonl").write_text("{not json\n")
    with pytest.raises(InboxError, match="line 1"):
        Inbox(tmp_path).list()
