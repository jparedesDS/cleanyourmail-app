"""Every CLI 2.0 error code has a plain message in both languages."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from cleanyourmail_app.i18n import Translator
from cleanyourmail_app.services.cli_errors import CLI_ERROR_CODES, message_key

CLI_ROOT = Path(__file__).resolve().parents[2] / "cleanyourmail"


def ast_literal_codes(path: Path) -> list[str]:
    """The keys of the ``CODES`` dict literal, in source order."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        target = None
        if isinstance(node, ast.AnnAssign):
            target = node.target
        elif isinstance(node, ast.Assign):
            target = node.targets[0]
        if isinstance(target, ast.Name) and target.id == "CODES":
            return [ast.literal_eval(key) for key in node.value.keys]
    raise AssertionError("CODES not found")


@pytest.mark.parametrize("language", ["en", "es"])
@pytest.mark.parametrize("code", [c for c in CLI_ERROR_CODES if c != "unknown"])
def test_every_cli_code_has_a_plain_message(language, code):
    assert Translator(language).t(message_key(code, "x")) != message_key(code, "x")


def test_unknown_or_missing_codes_fall_back():
    assert (
        message_key("unknown", "errors.scan")
        == message_key(None, "errors.scan")
        == message_key("not_a_code", "errors.scan")
        == "errors.scan"
    )


def test_a_known_code_maps_to_its_catalog_key():
    assert message_key("locked", "errors.apply") == "errors.code.locked"


@pytest.mark.skipif(
    not (CLI_ROOT / "tools" / "errors.py").exists(),
    reason="the CLI source is not next to the app",
)
def test_the_app_knows_exactly_the_cli_codes():
    assert CLI_ERROR_CODES == tuple(ast_literal_codes(CLI_ROOT / "tools" / "errors.py"))
