"""The flow map is pure: no Qt, no CLI process."""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from cleanyourmail_app.domain.flow import (
    BATCH_SENDERS,
    CLI_STEPS,
    REVIEW_STEPS,
    AmbiguousGroups,
    page_for,
    review_step_for,
    rules_format,
    unsubscribe_groups,
)

CLI_STATUS = Path("C:/Users/xht/Desktop/cleanyourmail/tools/status.py")


@pytest.mark.parametrize("step,expected", [
    ("scan", "scan"), ("plan", "plan"), ("next_batch", "plan"), ("review_plan", "plan"),
    ("verify_folder", "check"), ("unsubscribe", "unsubscribe"), ("rules", "finish"),
    ("close_out", "finish"), ("done", "finish"), ("apply_small", None), ("bogus", None),
])
def test_review_step_for(step, expected):
    assert review_step_for(step) == expected


def test_page_for_covers_every_cli_step():
    assert {page_for(s) for s in CLI_STEPS} == {"provider", "connect", "review", None}


@pytest.mark.parametrize("step,expected", [
    ("init", "provider"), ("save_secret", "connect"), ("connect", "connect"),
    ("doctor", "connect"), ("scan", "review"), ("done", "review"),
    ("install_python", None), ("apply_small", None), ("bogus", None),
])
def test_page_for(step, expected):
    assert page_for(step) == expected


def test_constants():
    assert REVIEW_STEPS == ("scan", "report", "plan", "check", "unsubscribe", "finish")
    assert BATCH_SENDERS == 5
    assert len(CLI_STEPS) == 15


@pytest.mark.skipif(not CLI_STATUS.exists(), reason="CLI checkout not present")
def test_cli_steps_match_the_cli_status_module():
    tree = ast.parse(CLI_STATUS.read_text(encoding="utf-8"))
    steps = next(ast.literal_eval(n.value) for n in tree.body
                 if isinstance(n, ast.Assign) and any(
                     isinstance(t, ast.Name) and t.id == "STEPS" for t in n.targets))
    assert CLI_STEPS == tuple(steps)


def test_rules_format_by_provider_and_transport():
    assert rules_format("gmail", "imap") == "gmail" and rules_format("fastmail", "imap") == "sieve"
    assert rules_format("outlook", "graph") is None and rules_format("yahoo", "imap") is None


@pytest.mark.parametrize("provider,expected", [
    ("gmail", "gmail"), ("fastmail", "sieve"), ("proton", "sieve"), ("custom", "sieve"),
    ("yahoo", None), ("icloud", None), ("outlook", None), ("unknown", None),
])
def test_rules_format_per_provider(provider, expected):
    assert rules_format(provider, None) == expected


def test_graph_transport_has_no_rules_format():
    assert rules_format("gmail", "graph") is None


def test_all_selected_sends_without_groups():
    assert unsubscribe_groups(["a", "b"], ["a", "b"]) is None
    assert unsubscribe_groups(["b", "a"], ["a", "b"]) is None


def test_a_subset_is_passed_in_plan_order():
    assert unsubscribe_groups(["c", "a"], ["a", "b", "c"]) == ["a", "c"]


def test_a_prefix_of_an_unselected_key_is_ambiguous():
    with pytest.raises(AmbiguousGroups):
        unsubscribe_groups(["news@a.com"], ["news@a.com", "news@a.com.evil"])


def test_prefix_check_is_case_insensitive():
    with pytest.raises(AmbiguousGroups):
        unsubscribe_groups(["News@a.com"], ["News@a.com", "news@a.com.evil"])


def test_a_selected_prefix_of_another_selected_key_is_fine():
    assert unsubscribe_groups(["a", "ab"], ["a", "ab", "c"]) == ["a", "ab"]


def test_ambiguous_groups_is_a_value_error():
    assert issubclass(AmbiguousGroups, ValueError)


def test_nothing_selected_is_an_error():
    with pytest.raises(ValueError):
        unsubscribe_groups([], ["a", "b"])


def test_unknown_selected_key_is_an_error():
    with pytest.raises(ValueError):
        unsubscribe_groups(["z"], ["a", "b"])


def test_flow_has_no_qt_import():
    src = (Path(__file__).parent.parent / "src/cleanyourmail_app/domain/flow.py").read_text(encoding="utf-8")
    assert not re.search(r"^\s*(import|from)\s+(PySide|PyQt|Qt)", src, re.M)
