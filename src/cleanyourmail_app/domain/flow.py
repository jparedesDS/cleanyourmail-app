"""Map the CLI's ``status --json`` ``next_step`` to an app page and review step.

Pure domain code: no Qt, no I/O.
"""

from __future__ import annotations

from collections.abc import Sequence

# Mirrors ``STEPS`` in the CLI's tools/status.py, in the same order.
CLI_STEPS: tuple[str, ...] = (
    "install_python", "init", "save_secret", "connect", "doctor", "scan", "plan",
    "review_plan", "apply_small", "verify_folder", "next_batch", "unsubscribe", "rules",
    "close_out", "done",
)

REVIEW_STEPS: tuple[str, ...] = ("scan", "report", "plan", "check", "unsubscribe", "finish")
BATCH_SENDERS = 5

_REVIEW_STEP_BY_NEXT = {
    "scan": "scan",
    "plan": "plan",
    "review_plan": "plan",
    "next_batch": "plan",
    "verify_folder": "check",
    "unsubscribe": "unsubscribe",
    "rules": "finish",
    "close_out": "finish",
    "done": "finish",
}

_PAGE_BY_NEXT = {
    "init": "provider",
    "save_secret": "connect",
    "connect": "connect",
    "doctor": "connect",
}

_RULES_FORMAT = {"gmail": "gmail", "fastmail": "sieve", "proton": "sieve", "custom": "sieve"}


def review_step_for(next_step: str) -> str | None:
    return _REVIEW_STEP_BY_NEXT.get(next_step)


def page_for(next_step: str) -> str | None:
    if next_step in _PAGE_BY_NEXT:
        return _PAGE_BY_NEXT[next_step]
    if review_step_for(next_step) is not None:
        return "review"
    return None


def rules_format(provider_id: str, transport: str | None) -> str | None:
    """The rules file format, or None when the rules are manual steps."""
    if transport == "graph":
        return None
    return _RULES_FORMAT.get(provider_id)


class AmbiguousGroups(ValueError):
    """A selected group key is a prefix of an unselected one."""


def unsubscribe_groups(selected: Sequence[str], keys: Sequence[str]) -> list[str] | None:
    """The ``--group`` values to send, or None to send everything.

    The CLI matches ``--group`` as a case-insensitive prefix, so a subset is only
    safe when no selected key is a prefix of an unselected one.
    """
    chosen = set(selected)
    if not chosen:
        raise ValueError("nothing selected")
    if not chosen <= set(keys):
        raise ValueError("selected key not in keys")
    if chosen == set(keys):
        return None
    unselected = [key.lower() for key in keys if key not in chosen]
    for key in chosen:
        if any(other.startswith(key.lower()) for other in unselected):
            raise AmbiguousGroups(key)
    return [key for key in keys if key in chosen]
