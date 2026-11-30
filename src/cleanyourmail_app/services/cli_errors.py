"""Read the stable error code the CLI 2.0 attaches to a failed command.

A failure prints ``Error [code]: message`` on stderr, and with ``--json`` also
``{"error", "code"}`` on stdout. The JSON code wins; stderr covers a command
that failed before it could print JSON.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

_STDERR_CODE = re.compile(r"^Error \[([a-z_]+)\]:", re.MULTILINE)


def error_code(result: Mapping[str, Any] | None) -> str | None:
    """The CLI error code of a ``CliClient.run`` result, or ``None``."""
    if not result:
        return None
    data = result.get("data")
    if isinstance(data, Mapping):
        code = data.get("code")
        if isinstance(code, str) and code:
            return code
    stderr = result.get("stderr")
    if isinstance(stderr, str):
        match = _STDERR_CODE.search(stderr)
        if match:
            return match.group(1)
    return None
