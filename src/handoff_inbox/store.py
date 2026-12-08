# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
import hashlib
import json
import os
import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


class InboxError(Exception):
    pass


@dataclass(frozen=True)
class Note:
    id: str
    text: str
    created: str
    tags: tuple[str, ...]
    slot: str | None
    status: str


class Inbox:
    def __init__(self, root: Path | str):
        self.file = Path(root) / ".handoff" / "inbox.jsonl"

    def add(
        self, text: str, tags: Iterable[str] = (), slot: str | None = None, now: datetime | None = None
    ) -> Note:
        stripped_text = text.strip()
        if not stripped_text:
            raise InboxError("Empty text")

        # Extract tags from text
        text_tags = re.findall(r"#(\w+)", stripped_text)
        all_tags = list(tags) + text_tags
        # Remove duplicates while preserving order and lowercase
        seen = set()
        unique_tags = []
        for tag in all_tags:
            lower_tag = tag.lower()
            if lower_tag not in seen:
                seen.add(lower_tag)
                unique_tags.append(lower_tag)
        tags_tuple = tuple(unique_tags)

        now = now or datetime.now(timezone.utc)
        created = now.isoformat()

        # Create ID from text and created time
        id_input = f"{stripped_text}|{created}"
        id_hash = hashlib.sha256(id_input.encode()).hexdigest()
        note_id = id_hash[:8]

        note = Note(
            id=note_id, text=stripped_text, created=created, tags=tags_tuple, slot=slot, status="open"
        )

        # Create folder lazily before writing
        self.file.parent.mkdir(parents=True, exist_ok=True)

        # Write to file
        with open(self.file, "a") as f:
            json.dump(note.__dict__, f)
            f.write("\n")

        return note

    def list(self, status: str | None = "open") -> list[Note]:
        notes = []
        try:
            with open(self.file) as f:
                for i, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:  # Skip blank lines
                        continue
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError as err:
                        raise InboxError(f"line {i}") from err
                    try:
                        # Ensure tags is a tuple
                        if "tags" in data and not isinstance(data["tags"], tuple):
                            data["tags"] = tuple(data["tags"])
                        note = Note(**data)
                    except TypeError as err:
                        raise InboxError(f"line {i}") from err
                    if status is None or note.status == status:
                        notes.append(note)
        except FileNotFoundError:
            pass
        return notes

    def done(self, prefix: str) -> Note:
        if len(prefix) < 4:
            raise InboxError("Prefix must be at least 4 characters")

        # Find matching note
        all_notes = self.list(status=None)
        matches = [note for note in all_notes if note.id.startswith(prefix)]
        if len(matches) != 1:
            raise InboxError("Prefix must match exactly one note")

        note_to_update = matches[0]
        updated_note = Note(
            id=note_to_update.id,
            text=note_to_update.text,
            created=note_to_update.created,
            tags=note_to_update.tags,
            slot=note_to_update.slot,
            status="done",
        )

        # Rewrite file atomically
        tmp_file = self.file.with_suffix(".tmp")
        with open(tmp_file, "w") as f:
            for note in all_notes:
                if note.id == note_to_update.id:
                    json.dump(updated_note.__dict__, f)
                else:
                    json.dump(note.__dict__, f)
                f.write("\n")

        os.replace(tmp_file, self.file)
        return updated_note
