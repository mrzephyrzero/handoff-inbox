# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero

from collections import defaultdict

from handoff_inbox.store import Note


def brief(notes: list[Note], slot: str | None = None) -> str:
    # Filter by slot if provided, BEFORE checking if notes are empty
    if slot is not None:
        notes = [note for note in notes if note.slot == slot]

    if not notes:
        return "# Handoff brief\n\nInbox is empty.\n"

    # Count notes
    count = len(notes)
    note_text = "note" if count == 1 else "notes"

    # Group notes by slot
    slots = defaultdict(list)
    unsorted_notes = []

    for note in notes:
        if note.slot is not None:
            slots[note.slot].append(note)
        else:
            unsorted_notes.append(note)

    # Sort slots alphabetically
    sorted_slots = sorted(slots.keys())

    # Build the output
    result = ["# Handoff brief", "", f"{count} open {note_text}.", ""]

    # Add notes for each slot
    for s in sorted_slots:
        result.append(f"## {s}")
        result.append("")  # Blank line after heading
        for note in slots[s]:
            tags_str = ""
            if note.tags:
                tags_str = " (" + " ".join(f"#{tag}" for tag in note.tags) + ")"
            result.append(f"- [{note.id}] {note.text}{tags_str}")
        result.append("")

    # Add unsorted notes last
    if unsorted_notes:
        result.append("## Unsorted")
        result.append("")  # Blank line after heading
        for note in unsorted_notes:
            tags_str = ""
            if note.tags:
                tags_str = " (" + " ".join(f"#{tag}" for tag in note.tags) + ")"
            result.append(f"- [{note.id}] {note.text}{tags_str}")
        result.append("")

    return "\n".join(result)
