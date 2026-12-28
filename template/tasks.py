"""Dogfoods the same quality tasks every template consumer gets — see README.md.

repo_tasks is deliberately not a project dependency (only the globally `uv tool install`ed
repo-tasks makes it resolvable) — invisible to a type checker that only sees this project's own
venv, where the shipped pyrefly profile's `ignore-missing-imports` covers it."""

from repo_tasks import ns

__all__ = ["ns"]
