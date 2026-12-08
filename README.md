# Handoff Inbox

## Why

While a coding agent works you get ideas for later; typing them into the running session derails it, and keeping them in your head loses them. Handoff Inbox keeps them out of the active context and hands them to the next task as a ready brief.

## How it works

Handoff Inbox is a local tool that stores notes in an append-only JSONL file. Each note has a status (open or done), optional slot, tags, and text. Notes are routed to slots based on rules defined in `.handoff/routes.json`. When you request the next note with `hi next`, it prints a formatted brief for use as a task description.

## Install

```bash
pip install git+https://github.com/mrzephyrzero/handoff-inbox
```

For development:

```bash
pip install -e ".[dev]"
```

## Quick start

```bash
hi add "Implement user authentication"
hi add - < some_file.txt
hi list
hi next
hi done 3f2a   # any unique id prefix of 4+ characters, from hi list
```

Example brief (hi next):
```
# Handoff brief

2 open notes.

## api

- [3f2a9c1e] Retry logic in api/client.py (#backend)

## Unsorted

- [b71d04aa] Rename the --verbose flag

```

## Routing

Routing is configured in `.handoff/routes.json`. Rules are applied in order, and the first matching rule wins.

Example `.handoff/routes.json`:
```json
[
  {
    "slot": "api",
    "match": ["api/", "endpoint"],
    "tags": ["backend"]
  },
  {
    "slot": "docs",
    "match": ["readme"]
  }
]
```

A rule matches if any tag or any match string matches; first rule wins; an invalid file makes `hi` exit with an error.

## Claude Code hook

To use with Claude Code, add this to `.claude/settings.json`:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "hi hook"
          }
        ]
      }
    ]
  }
}
```

When the inbox is empty, `hi hook` prints nothing.

## Design notes

Built with a local LLM driven by test-first task cards in `.forge/tasks`. Append-only JSONL you can read and commit, atomic rewrite on done, no network, no dependencies.

## License

Apache-2.0, see [LICENSE](./LICENSE)
