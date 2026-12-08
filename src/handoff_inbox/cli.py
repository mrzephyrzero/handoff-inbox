# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero

import argparse
import json
import sys

from handoff_inbox.brief import brief
from handoff_inbox.route import InboxRulesError, load_rules, route
from handoff_inbox.store import Inbox, InboxError, Note


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    parser = argparse.ArgumentParser(prog="hi")
    parser.add_argument("--dir", default=".", help="Working directory (default: current directory)")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add")
    add_parser.add_argument("text", nargs="*", help="Text to add, or '-' for stdin")
    add_parser.add_argument("--tag", action="append", help="Tag to add (repeatable)")

    list_parser = subparsers.add_parser("list")
    list_parser.add_argument("--all", action="store_true", help="List all notes, not just open ones")

    next_parser = subparsers.add_parser("next")
    next_parser.add_argument("--slot", help="Filter by slot")

    done_parser = subparsers.add_parser("done")
    done_parser.add_argument("id", help="Note ID (or prefix)")

    subparsers.add_parser("hook")

    args = parser.parse_args(argv)

    try:
        inbox = Inbox(args.dir)
        rules = load_rules(args.dir)
    except (InboxError, InboxRulesError) as e:
        print(f"hi: {e}", file=sys.stderr)
        return 2

    try:
        if args.command == "add":
            text = " ".join(args.text)
            if text == "-":
                text = sys.stdin.read()
            if not text.strip():
                print("hi: Empty text", file=sys.stderr)
                return 2

            tags = args.tag or []
            # Build the same tags that Inbox.add will use
            text_tags = []
            import re

            text_tags = re.findall(r"#(\w+)", text)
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

            probe = Note(
                id="",
                text=text.strip(),
                created="",
                tags=tags_tuple,
                slot=None,
                status="open",
            )
            slot = route(probe, rules)
            note = inbox.add(text, tags=tags, slot=slot)
            print(f"added {note.id}")
            return 0

        elif args.command == "list":
            notes = inbox.list(status=None if args.all else "open")
            for note in notes:
                slot_str = note.slot if note.slot is not None else "-"
                tags_str = " ".join(f"#{tag}" for tag in note.tags)
                print(f"{note.id} [{slot_str}] {note.text} {tags_str}")
            return 0

        elif args.command == "next":
            notes = inbox.list(status="open")
            if not notes:
                print("Inbox is empty.")
                return 0
            print(brief(notes, slot=args.slot))
            return 0

        elif args.command == "done":
            note = inbox.done(args.id)
            print(f"done {note.id}")
            return 0

        elif args.command == "hook":
            notes = inbox.list(status="open")
            if not notes:
                return 0
            brief_text = brief(notes)
            output = {
                "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": brief_text}
            }
            print(json.dumps(output))
            return 0

    except (InboxError, InboxRulesError) as e:
        print(f"hi: {e}", file=sys.stderr)
        return 2

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
