---
status: landed
updated: 2026-12-13
---

# Generated-workflows doc says repo-tasks has no releases

## Context

Found 2026-11-08 by a read-only survey of the repo family's release machinery, run from
agent-skills while designing its `release-herald` skill.

`contributing/generated-workflows.md:33-41` says repo-tasks "publishes no releases and carries no
tags". That stopped being true at repo-tasks v0.3.0 (2026-09-07): it has tags `v0.2.0`–`v0.6.0`,
GitHub Releases for `v0.3.0`–`v0.6.0`, and `inv release.create` plus a dispatch-only
`.github/workflows/release.yml`.

## Recommended direction

Re-read repo-tasks' `contributing/release-flow.md` and `release-workflows.md`, then correct the
paragraph to say what generated projects actually inherit (still no release or publish workflow of
their own) separately from what repo-tasks itself does. Check whether the reasoning that paragraph
supported still holds once the premise is fixed.

## Migrated to

- The corrected paragraph and when the pin moves: `contributing/generated-workflows.md`.
