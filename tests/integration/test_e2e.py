"""The one real end-to-end check: renders every COMBINATIONS entry for real — copier.yml's _tasks
included — and asserts the generated repo's own `inv quality.check` genuinely exits 0.

Its prerequisites are what put it in the integration tier rather than the unit one: real network,
`uv`, and the globally `uv tool install`ed repo-tasks. It is not in `inv quality.check`'s gate;
`inv test.integration` runs it, and `.github/workflows/ci.yml` calls that on every push — see
AGENTS.md, which also carries the standing rule that a combination is never excluded to make this
pass."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from tests.support import COMBINATIONS, Render


def run_in_generated_repo(dst: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run a command inside a generated repo, sandboxed to its own toolchain.

    Bare `inv`, not `uv run inv` — repo-tasks/invoke are deliberately never project dependencies
    of a generated repo (see pyproject.toml.jinja), only the globally `uv tool install`ed
    repo-tasks on this machine, the same assumption copier.yml's own _tasks and the generated
    .github/workflows/ci.yml both make. The venv's `bin` (`Scripts` on Windows) is prepended ahead
    of whatever's already on PATH so the generated repo's own ruff/pytest/basedpyright/... always win over this suite's
    own dev venv (this suite's dependencies have no reason to match a given combination's —
    confirmed live: a bare inherited PATH resolved `pytest` to *this* repo's venv instead of the
    generated one, and the generated repo's `typer` dependency was invisible there).

    Lives here rather than in a conftest deliberately: it shells out into a generated repo, which
    is precisely the capability no unit-tier test should be able to reach by accident.
    """
    scripts = dst / ".venv" / ("Scripts" if os.name == "nt" else "bin")
    return subprocess.run(
        list(args),
        cwd=dst,
        env={**os.environ, "PATH": f"{scripts}{os.pathsep}{os.environ['PATH']}"},
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize("combo_name", COMBINATIONS)
def test_generated_repo_passes_quality_check_out_of_the_box(
    render: Render, isolated_home: Path, monkeypatch: pytest.MonkeyPatch, combo_name: str
) -> None:
    """Real end-to-end: renders without skip_tasks (copier.yml's _tasks — `uv sync`, then
    `uv run inv configure` — actually runs, hitting the network and pulling repo-tasks'
    canonical configs for real), then runs the generated repo's own `inv quality.check` and
    asserts it genuinely exits 0. Parametrized over every `COMBINATIONS` entry. Full interface
    coverage matters here specifically: `orchestrator.py`'s `contextlib.suppress`/`async with` bug
    (fixed 2026-08-23) only existed in the `skill` interface's own template, invisible to a version
    of this test that only ever rendered `cli-no-fetch`.

    Deliberately `quality.check`, not `quality.precommit` — the generated repo's actual CI
    (`.github/workflows/ci.yml`) runs check-only, with no auto-fix step first. `precommit` runs
    `fix` (ruff format, dprint fmt, ...) before checking, which would silently mask exactly the
    kind of formatting bug this test exists to catch (confirmed live 2026-08-23: a dprint
    markdown-wrapping bug in the generated README.md/SKILL.md passed a `precommit`-based version
    of this test while failing every generated repo's real CI).

    Run with repo-tasks' report mode on, set here rather than inherited so CI and an agent shell
    run the same gate. The verdict line is the proof it reached the generated repo through its
    plain `from repo_tasks import ns` with nothing wired — the case a hand-built root `Collection`
    silently loses. A failing command still replays its whole output, so the assertion message
    below is no poorer for it.
    """
    dst = render(COMBINATIONS[combo_name], run_tasks=True)
    # _tasks ran for real, and the quality.check below type-checks with pyrefly
    assert (dst / "pyrefly.toml").exists()
    # `inv configure`'s user-wide write landed in the sandboxed HOME, not the dev machine's — the
    # positive half of the isolated_home fixture's promise, checked where it is cheapest. Only where
    # direnv exists: `direnv.allow` no-ops without the binary, and the CI runner has none
    # (confirmed 2026-08-25 — green locally, red in CI, on this very assertion).
    if shutil.which("direnv"):
        assert any((isolated_home / ".local" / "share" / "direnv" / "allow").iterdir())

    monkeypatch.setenv("REPO_TASKS_RUN_REPORT", "1")
    result = run_in_generated_repo(dst, "inv", "quality.check")
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.splitlines()[-1].startswith("quality.check | PASS | "), result.stdout

    # The gate above ran in a venv built from .python-version, so this is what makes it a check at
    # the declared floor rather than at whatever uv would have picked: repo-tasks' venv.check exits
    # nonzero unless the venv's interpreter and .python-version both match requires-python.
    check = run_in_generated_repo(dst, "inv", "venv.check")
    assert check.returncode == 0, check.stdout + check.stderr
