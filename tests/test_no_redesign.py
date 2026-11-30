"""Guard: the 0.7 work adds behaviour, never a new look.

These checks lock today's styles and layout metrics. A change to ``theme.qss``
or ``style.py`` changes the hash and fails here; it needs the owner's decision.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

UI = Path(__file__).resolve().parents[1] / "src" / "cleanyourmail_app" / "ui"

THEME_SHA256 = "64d12de3126d3f6994ea3171055417483c94a174aad8bd6fb11762e9b354a6c8"
STYLE_SHA256 = "a759861d2c32adb84674d8fc63477691facd9739444b008ba7817807be07458e"
MARGINS = {
    "0, 0, 0, 0", "16, 12, 16, 12", "16, 8, 16, 8", "18, 16, 18, 16", "24, 20, 24, 20",
    "28, 10, 28, 18", "28, 24, 28, 20", "32, 12, 32, 24", "32, 24, 32, 24",
}
SPACINGS = {"0", "2", "4", "6", "8", "10", "12", "14", "16", "18"}
MIN_WIDTHS = {"110", "120", "140", "150", "170", "180", "190", "200", "220"}
KINDS = {"planCard", "reportCard"}

FORBIDDEN = ("QColor", "QPalette", "setFont", "QFont", "style=", "<font", "<span")


def _sources() -> list[Path]:
    return sorted(UI.rglob("*.py"))


def _sha256(path: Path) -> str:
    text = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(text).hexdigest()


def _literals(call: str) -> set[str]:
    found: set[str] = set()
    pattern = re.compile(rf"\.{call}\(([^)]*)\)")
    for path in _sources():
        for match in pattern.finditer(path.read_text(encoding="utf-8")):
            found.add(match.group(1).strip())
    return found


def test_theme_stylesheet_is_unchanged():
    assert _sha256(UI / "theme.qss") == THEME_SHA256


def test_style_helpers_are_unchanged():
    assert _sha256(UI / "style.py") == STYLE_SHA256


def test_only_the_main_window_sets_a_stylesheet():
    users = {
        path.name
        for path in _sources()
        if "setStyleSheet(" in path.read_text(encoding="utf-8")
    }
    assert users == {"main_window.py"}


def test_no_inline_colours_fonts_or_rich_text():
    offenders = [
        f"{path.name}: {token}"
        for path in _sources()
        for token in FORBIDDEN
        if token in path.read_text(encoding="utf-8")
    ]
    assert offenders == []


def test_layout_metrics_come_from_the_existing_set():
    assert _literals("setContentsMargins") <= MARGINS
    assert _literals("setSpacing") <= SPACINGS
    assert _literals("setMinimumWidth") <= MIN_WIDTHS


def test_kind_properties_come_from_the_existing_set():
    kinds: set[str] = set()
    for path in _sources():
        kinds.update(
            re.findall(r'setProperty\(\s*"kind"\s*,\s*"([^"]+)"', path.read_text(encoding="utf-8"))
        )
    assert kinds <= KINDS
