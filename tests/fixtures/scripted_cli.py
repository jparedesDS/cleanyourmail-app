"""A scripted stand-in for ``CliClient`` that UI tests share.

Every typed helper records ``(name, *args)`` in ``.calls`` (keyword values in a
fixed order, for example ``("plan", mode, cats, senders)``) and returns
``.results[name]``; a callable result is called with the same arguments first.
Defaults come from ``fixtures/cli2.py``. Set ``results[name]`` to change one.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

from cleanyourmail_app.domain.models import CATEGORIES
from cleanyourmail_app.services.cli import EXPECTED_CLI_VERSION

sys.path.insert(0, str(Path(__file__).parent))
import cli2  # noqa: E402


def result(data: dict[str, Any], *, ok: bool = True, exit_code: int = 0,
           code: str | None = None) -> dict[str, Any]:
    """A ``CliClient.run`` result shape around ``data``."""
    return {
        "ok": ok,
        "exit_code": exit_code,
        "data": data,
        "code": code,
        "stdout": json.dumps(data),
        "stderr": "",
    }


def default_results() -> dict[str, Any]:
    return {
        "run": result({}),
        "scan": result({"messages": 1200}),
        "report": result({}),
        "plan": result(cli2.PLAN_BATCH),
        "apply": result(cli2.APPLY_DONE),
        "status": result(cli2.status("scan")),
        "doctor": result(cli2.DOCTOR_GRAPH_OK),
        "unsubscribe_preview": result(cli2.UNSUB_PREVIEW, exit_code=3),
        "unsubscribe_send": result(cli2.UNSUB_SENT),
        "unsubscribe_skip": result(cli2.UNSUB_SKIPPED),
        "rules": result(cli2.RULES_SAVED),
        "journal": result(cli2.JOURNAL_RUNS),
        "undo": result({}),
        "version": EXPECTED_CLI_VERSION,
        "verify_version": EXPECTED_CLI_VERSION,
        "cached_version": EXPECTED_CLI_VERSION,
    }


class ScriptedCli:
    def __init__(self, **results: Any) -> None:
        self.calls: list[tuple[Any, ...]] = []
        self.results: dict[str, Any] = default_results()
        self.results.update(results)

    def _call(self, name: str, *args: Any) -> Any:
        self.calls.append((name, *args))
        value = self.results[name]
        if callable(value):
            return value(*args)
        return value

    def run(self, args: list[str], *, config_path=None, timeout: int = 120,
            cancel_event=None) -> dict[str, Any]:
        return self._call("run", list(args), config_path, timeout)

    def scan(self, days: int = 0, *, config_path=None, timeout: int | None = None):
        return self._call("scan", days, config_path)

    def report(self, top: int = 30, *, config_path=None):
        return self._call("report", top, config_path)

    def plan(self, mode: str, categories: Iterable[str] = CATEGORIES, *,
             senders: int | None = None, config_path=None):
        return self._call("plan", mode, list(categories), senders, config_path)

    def apply(self, plan_path, limit: int | None = None, *, config_path=None,
              timeout: int | None = None):
        return self._call("apply", plan_path, limit, config_path)

    def status(self, *, config_path=None):
        return self._call("status", config_path)

    def doctor(self, *, config_path=None):
        return self._call("doctor", config_path)

    def unsubscribe_preview(self, *, config_path=None):
        return self._call("unsubscribe_preview", config_path)

    def unsubscribe_send(self, groups: Sequence[str] | None = None, *,
                         config_path=None, timeout: int | None = None):
        return self._call(
            "unsubscribe_send", None if groups is None else list(groups), config_path
        )

    def unsubscribe_skip(self, *, config_path=None):
        return self._call("unsubscribe_skip", config_path)

    def rules(self, fmt: str, out, *, config_path=None):
        return self._call("rules", fmt, out, config_path)

    def journal(self, limit: int = 20, *, config_path=None):
        return self._call("journal", limit, config_path)

    def undo(self, run: str, *, config_path=None, timeout: int | None = None):
        return self._call("undo", run, config_path)

    def version(self) -> str:
        return self._call("version")

    def verify_version(self, expected: str = EXPECTED_CLI_VERSION) -> str:
        return self._call("verify_version", expected)

    @property
    def cached_version(self) -> str | None:
        return self.results["cached_version"]


