---
status: idea
updated: 2026-12-29
source_repo: personal/repo-tasks
source_session: 31ddeb65-e093-4fa6-bac3-cdb703813430.jsonl
source_moment: 2026-12-28T12:16:00Z
source_plan: # the filing repo's plan that owns this decision, or blank if it reports a fact
---

# Pyrefly only and fix the type findings

## Where it stands (2026-12-29)

Landed: the e2e tier no longer needs `pyrightconfig.json`, its PATH is right on Windows, and the
template's rate limiter holds its delay on Windows.

Steps 1-6 are not started and wait for the repo-tasks 0.20.0 release (PR TheodoreAD/repo-tasks#36,
open). This repo's CI and every generated repo install the version `bootstrap-repo-tasks.sh` pins,
v0.10.0 today, which type-checks with basedpyright. So step 1 includes `inv repo-tasks.stamp`.

Measured 2026-12-29:

- v0.19.0 (latest release): e2e 11 passed in WSL. On Windows it fails in the generated repo, where
  `ensure-deps` writes a CRLF `pyproject.toml` that dprint rejects. PR #36 fixes that.
- PR #36 at bf073f8, Windows: 9 passed, 2 failed on the rate limiter, fixed here since.

Worktree setup on the Windows machine: the global repo-tasks tool was installed without
`--with-executables-from invoke`, so there is no `inv`. Not changed here.

## Context

The user, 2026-12-28, answering desk card 18:

> fix all the typing issues in the projects where the new tool finds failures. we also need to make
> sure we have the new lsp up and running if we no longer use the basedpyright lsp. the old tool
> should be removed, we have git history anyway. having two type checkers could be confusing and
> counterproductive, and would need more code to decide which to use. make sure everything works on
> windows. use vms and wsl if needed.

The new tool is pyrefly. repo-tasks has removed basedpyright (next release, 0.20.0): `configs.pull`
no longer writes `pyrightconfig.json`, it writes `pyrefly.toml` where absent, `[pyright] unchecked`
is now `[typecheck] unchecked`, `[pyright] extra-include` is gone (edit `project-includes`), and the
dev-group manifest no longer lists basedpyright. The language server is power-user-linux-setup's and
is not part of this plan.

## Found (surveyed 2026-12-28 from repo-tasks, on Windows, nothing edited)

URGENT once repo-tasks 0.20.0 is out: tests/integration/test_e2e.py and tests/unit/test_template.py
expect `pyrightconfig.json`. `inv typecheck.adopt` in copier.yml still works (kept), though
`configs.pull` now writes the file first. Root has no pyrefly.toml; pyrefly: 2
`missing-import repo_tasks` with the default preset, 1 `untyped-import yaml` with the shipped strict
profile. basedpyright left: pyrightconfig.json, dev group, copier.yml, `# pyright:` comments in
tasks.py, template/tasks.py and the cache.py template, AGENTS.md, README.md,
template/README.md.jinja, contributing/test-suite.md.

## Recommended direction

1. Bump repo-tasks to 0.20.0 or later, `inv configs.pull`, `inv configs.migrate` if it says so.
2. Delete `pyrightconfig.json`, `basedpyright` from the dev group (`inv deps.lock`, `inv venv.sync`)
   and every `# pyright:` comment (pyrefly does not read them).
3. Rename `[pyright]` in `repo-tasks.toml` to `[typecheck]`; move any `extra-include` into
   `project-includes`.
4. Rewrite docs and code that name basedpyright, except where history is told.
5. Gate on Windows and in WSL. A search for `basedpyright` finds only history.
6. Fix the findings below. `ensure-deps` adds nothing already declared, so check `pyrefly` is in the
   dev group.
