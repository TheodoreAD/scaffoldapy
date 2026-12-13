---
status: landed
updated: 2026-12-13
source_repo: personal/repo-tasks
source_session: 84081ab1-d8d6-4570-9a3a-c910b1adc7d9.jsonl
source_moment: 2026-12-13T15:39:00Z
source_plan:
---

# This repo cannot be checked out on Windows

## Context

A clone on Windows fails at checkout: 20 paths under `template/` hold `"`, which NTFS does not allow
in a filename. So the repo can only be worked on from Linux or WSL.

## Evidence

`git ls-tree -r --name-only origin/main`, filtered for `["<>:|?*]`, on 2026-12-13. All 20 are Jinja
conditions in a file or directory name, for example
`template/tests/unit/{% if interface == \"cli\" %}test_cli.py{% endif %}.jinja`.

## Open questions

[DECISION: Yes. The user, 2026-12-13, asked whether to keep it checking out on Windows and close the plan: "Yes, close it". (decided 2026-12-13)]

The question as it stood: should scaffoldapy be workable on Windows at all? Recommended: yes, since the rest of the family now runs there.

## Recommended direction

Write the string literals in those names with single quotes (`interface == 'cli'`), which Jinja
reads the same and NTFS accepts. `>`, `<` and `|` would need the same care if a condition ever used
them. Then run the end-to-end tier, which renders every combination, and check out on Windows.

## Progress

- 2026-12-13: built. The literals are single-quoted, `tests/unit/test_repo_sync.py` fails on a
  forbidden character, unit and end-to-end tiers pass on Linux, and the repo checks out on Windows
  at `~/projects`. A much deeper clone directory fails on path length, with `core.longpaths` unset.
  What is left is the question above.

## Migrated to

- The rule and its reason: `tests/unit/test_repo_sync.py`, which fails on a name Windows forbids.
