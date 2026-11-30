"""The unsubscribe step after a verified batch.

Offline: a ``ScriptedCli`` answers with payloads shaped like the 2.0.1 sidecar's.
What these tests pin down:

* entering the step runs only the dry run, which sends nothing;
* the step says the request cannot be undone and lists each request;
* nothing is sent without an explicit Yes, and "No, thanks" runs ``--skip``;
* groups reach the CLI as a list or None, never as a bare string;
* manual links are plain text, never opened.
"""

from __future__ import annotations

import copy
import sys
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QCheckBox, QLabel, QMessageBox

from cleanyourmail_app.services.app_services import AppServices
from cleanyourmail_app.services.config import ConfigService
from cleanyourmail_app.ui.pages.review import ReviewPage

sys.path.insert(0, str(Path(__file__).parent / "fixtures"))
import cli2  # noqa: E402
from scripted_cli import ScriptedCli, result  # noqa: E402


@pytest.fixture
def cli() -> ScriptedCli:
    return ScriptedCli(status=result(cli2.status("unsubscribe")))


@pytest.fixture
def services(tmp_path, translator, settings_store, cli) -> AppServices:
    config = ConfigService(cli, tmp_path / "appdata", tmp_path / "secret.txt")
    return AppServices(cli=cli, config=config, settings=settings_store, translator=translator)


@pytest.fixture
def page(qtbot, services) -> ReviewPage:
    page = ReviewPage(services)
    qtbot.addWidget(page)
    page.show()
    return page


@pytest.fixture
def answer(monkeypatch) -> dict[str, Any]:
    """Every Yes/No question is answered by ``holder["reply"]`` and recorded."""
    holder: dict[str, Any] = {"calls": [], "reply": QMessageBox.StandardButton.Yes}

    def question(*args: object, **kwargs: object):
        holder["calls"].append(args)
        return holder["reply"]

    monkeypatch.setattr(QMessageBox, "question", staticmethod(question))
    return holder


def _wait(page: ReviewPage, qtbot) -> None:
    qtbot.waitUntil(lambda: not page.is_busy(), timeout=5000)


def _enter(page: ReviewPage, qtbot, transport: str = "imap") -> None:
    page.follow_status(cli2.status("unsubscribe", transport=transport))
    _wait(page, qtbot)


def _after_sending(cli: ScriptedCli) -> None:
    """What ``status`` says once the step is decided: on to the rules."""
    cli.results["status"] = result(cli2.status("rules"))


def _names(cli: ScriptedCli) -> list[str]:
    return [call[0] for call in cli.calls]


def _rows(page: ReviewPage) -> list[QCheckBox]:
    return page.unsubscribe_step.findChildren(QCheckBox)


def _texts(page: ReviewPage) -> list[str]:
    return [label.text() for label in page.unsubscribe_step.findChildren(QLabel)]


def _preview(actions: list[tuple[str, str]]) -> dict[str, Any]:
    """A preview whose every request is ready, as ``(domain, group)`` pairs."""
    data = copy.deepcopy(cli2.UNSUB_PREVIEW)
    data["actions"] = [
        {"type": "unsubscribe", "domain": domain, "sender": f"x@{domain}",
         "target": f"https://{domain}/u", "mode": "one-click", "group": group}
        for domain, group in actions
    ]
    data["results"] = [
        {"status": "ready", "mode": "one-click", "target": f"https://{domain}/u",
         "code": None, "note": "would be sent", "manual_url": None}
        for domain, _ in actions
    ]
    data["manual"] = []
    return data


def test_entering_unsubscribe_runs_only_a_dry_run(page, cli, qtbot):
    _enter(page, qtbot)

    assert _names(cli) == ["unsubscribe_preview"]
    assert page.current_step_name() == "unsubscribe"


def test_the_dry_run_says_it_cannot_be_undone_and_lists_each_request(page, cli, qtbot, services):
    t = services.translator.t
    _enter(page, qtbot)
    step = page.unsubscribe_step

    assert step.warning_label.objectName() == "warningPanel"
    assert step.warning_label.text() == t("review.unsub.cannot_undo")
    assert "cannot be undone" in step.warning_label.text()
    assert len(_rows(page)) == len(cli2.UNSUB_PREVIEW["actions"]) == 3
    assert _rows(page)[0].text() == " · ".join(
        ["news.example.com", t("review.plan.unsubscribe_one_click"), t("review.unsub.ready")]
    )
    assert step.send_button.objectName() == "primary"
    assert step.skip_button.objectName() == "secondary"
    assert step.skip_button.text() == "No, thanks"


def test_skipped_requests_cannot_be_selected(page, qtbot, services):
    _enter(page, qtbot)
    rows = _rows(page)

    assert [row.isChecked() for row in rows] == [True, True, False]
    assert [row.isEnabled() for row in rows] == [True, True, False]
    assert rows[2].text().endswith(services.translator.t("review.unsub.skipped"))


def test_without_matching_results_every_row_is_checkable_and_has_no_status(page, cli, qtbot):
    data = copy.deepcopy(cli2.UNSUB_PREVIEW)
    data["results"] = data["results"][:1]
    cli.results["unsubscribe_preview"] = result(data, exit_code=3)
    _enter(page, qtbot)

    rows = _rows(page)
    assert all(row.isEnabled() and row.isChecked() for row in rows)
    assert all(row.text().count(" · ") == 1 for row in rows)


def test_manual_links_are_plain_text_and_never_opened(page, qtbot, monkeypatch):
    opened: list[object] = []
    monkeypatch.setattr(
        "PySide6.QtGui.QDesktopServices.openUrl", lambda url: opened.append(url) or True
    )
    _enter(page, qtbot)

    manual = [text for text in _texts(page) if "manual.example.com" in text]
    assert manual and "https://manual.example.com/unsub" in manual[0]
    for label in page.unsubscribe_step.findChildren(QLabel):
        assert label.openExternalLinks() is False
        assert label.textFormat() == Qt.TextFormat.PlainText
    assert opened == []


def test_no_thanks_runs_skip_then_status(page, cli, qtbot):
    _enter(page, qtbot)
    _after_sending(cli)
    cli.calls.clear()

    page.unsubscribe_step.skip_button.click()
    qtbot.waitUntil(lambda: _names(cli) == ["unsubscribe_skip", "status"], timeout=5000)
    _wait(page, qtbot)

    assert _names(cli) == ["unsubscribe_skip", "status"]


def test_send_asks_first_and_sends_nothing_on_no(page, cli, qtbot, answer, services):
    answer["reply"] = QMessageBox.StandardButton.No
    _enter(page, qtbot)
    cli.calls.clear()

    page.unsubscribe_step.send_button.click()
    _wait(page, qtbot)

    t = services.translator.t
    assert answer["calls"][0][1:3] == (t("review.unsub.title"), t("review.unsub.confirm", count=2))
    assert _names(cli) == []


def test_sending_everything_passes_no_group(page, cli, qtbot, answer):
    _enter(page, qtbot)
    _after_sending(cli)
    cli.calls.clear()

    page.unsubscribe_step.send_button.click()
    qtbot.waitUntil(lambda: _names(cli)[:2] == ["unsubscribe_send", "status"], timeout=5000)
    _wait(page, qtbot)

    assert cli.calls[0][:2] == ("unsubscribe_send", None)
    assert len(answer["calls"]) == 1


def test_sending_shows_how_many_went_out(page, cli, qtbot, answer, services):
    _enter(page, qtbot)
    _after_sending(cli)
    page.unsubscribe_step.send_button.click()
    _wait(page, qtbot)

    assert page.status_label.text() == services.translator.t(
        "review.unsub.done", sent=2, failed=0
    )


def test_unchecking_one_sender_passes_the_others_as_groups(page, cli, qtbot, answer):
    _enter(page, qtbot)
    cli.calls.clear()
    _rows(page)[0].setChecked(False)

    page.unsubscribe_step.send_button.click()
    qtbot.waitUntil(lambda: _names(cli)[:1] == ["unsubscribe_send"], timeout=5000)
    _wait(page, qtbot)

    assert cli.calls[0][:2] == ("unsubscribe_send", ["promotion:shop.example.com"])


def test_groups_always_reach_the_cli_as_a_list_or_none(page, cli, qtbot, answer):
    # ``unsubscribe_send`` iterates its argument: a bare str would become one
    # ``--group`` per character.
    seen: list[object] = []
    cli.unsubscribe_send = lambda groups=None, **kw: (
        seen.append(groups) or result(cli2.UNSUB_SENT)
    )
    _enter(page, qtbot)

    _rows(page)[0].setChecked(False)
    page.unsubscribe_step.send_button.click()
    _wait(page, qtbot)
    _enter(page, qtbot)
    page.unsubscribe_step.send_button.click()
    _wait(page, qtbot)

    assert seen[0] == ["promotion:shop.example.com"]
    assert seen[1] is None
    assert all(value is None or isinstance(value, list) for value in seen)


def test_an_ambiguous_group_prefix_sends_nothing(page, cli, qtbot, answer, services):
    data = _preview([("a.com", "newsletter:a.com"), ("a.com.au", "newsletter:a.com.au")])
    cli.results["unsubscribe_preview"] = result(data, exit_code=3)
    _enter(page, qtbot)
    cli.calls.clear()
    _rows(page)[1].setChecked(False)

    page.unsubscribe_step.send_button.click()
    _wait(page, qtbot)

    assert page.error_label.text() == services.translator.t("review.unsub.ambiguous")
    assert _names(cli) == []
    assert answer["calls"] == []


def test_send_is_disabled_when_nothing_is_checked(page, qtbot):
    _enter(page, qtbot)
    for row in _rows(page):
        row.setChecked(False)

    assert page.unsubscribe_step.send_button.isEnabled() is False
    assert page.unsubscribe_step.skip_button.isEnabled() is True


def test_graph_accounts_explain_mailto_is_off(page, qtbot, services):
    _enter(page, qtbot, transport="graph")
    line = services.translator.t("review.unsub.graph_mailto")

    assert line in _texts(page)
    assert page.unsubscribe_step.graph_label.objectName() == "muted"


def test_other_accounts_do_not_show_the_graph_line(page, qtbot):
    _enter(page, qtbot)

    assert page.unsubscribe_step.graph_label.isHidden()


def test_a_zero_move_batch_with_unsubscribes_lands_on_unsubscribe(page, cli, qtbot, answer):
    moves = copy.deepcopy(cli2.PLAN_BATCH)
    moves["plan"]["actions"] = [
        {"type": "move", "category": "newsletter", "dest": "CleanYourMail/Newsletters",
         "mailbox": "INBOX", "group": "newsletter:news.example.com", "uids": [1, 2]},
    ]
    page.set_plan(result(moves))
    page.review_checkbox.setChecked(True)
    page.apply_button.click()
    _wait(page, qtbot)
    cli.results["plan"] = result(cli2.PLAN_BATCH)
    cli.results["status"] = result(cli2.status("unsubscribe"))
    cli.calls.clear()

    page.start_plan()
    qtbot.waitUntil(lambda: page.current_step_name() == "unsubscribe", timeout=5000)
    _wait(page, qtbot)

    assert _names(cli) == ["plan", "status", "unsubscribe_preview"]
    assert page.current_step_name() == "unsubscribe"


def test_an_unsubscribe_error_uses_the_code_message(page, cli, qtbot, services):
    cli.results["unsubscribe_preview"] = result(
        cli2.error("unsafe_target", "not safe"), ok=False, exit_code=1, code="unsafe_target"
    )
    _enter(page, qtbot)

    assert page.error_label.text() == services.translator.t("errors.code.unsafe_target")


def test_the_plan_toggle_no_longer_says_unsubscribe_is_unavailable(page):
    assert page.unsubscribe_unavailable.text() == (
        "You can unsubscribe after this batch is checked."
    )


def _fail_second_preview(page, cli, qtbot) -> None:
    _enter(page, qtbot)
    assert len(_rows(page)) == 3
    cli.results["unsubscribe_preview"] = result(
        cli2.error("unsafe_target", "not safe"), ok=False, exit_code=1, code="unsafe_target"
    )
    _enter(page, qtbot)


def test_a_failed_preview_on_a_later_batch_leaves_no_rows_and_no_send(page, cli, qtbot):
    _fail_second_preview(page, cli, qtbot)

    step = page.unsubscribe_step
    assert _rows(page) == []
    assert step.ready_keys() == [] and step.checked_count() == 0
    assert step.send_button.isEnabled() is False
    assert step.skip_button.isEnabled() is True
    assert page.error_label.text() != ""


def test_send_makes_no_call_after_a_failed_preview(page, cli, qtbot, answer):
    _fail_second_preview(page, cli, qtbot)
    cli.calls.clear()

    page.unsubscribe_step.send_button.click()
    page._send_unsubscribe(["newsletter:news.example.com"])
    _wait(page, qtbot)

    assert "unsubscribe_send" not in _names(cli)
    assert answer["calls"] == []


def test_an_empty_selection_shows_a_message_instead_of_failing_silently(
    page, qtbot, answer, services
):
    _enter(page, qtbot)
    page._send_unsubscribe([])

    assert page.error_label.text() == services.translator.t("review.unsub.none_selected")


# -- 0.7.1 follow-ups ----------------------------------------------------------


def _sent(statuses: list[str]) -> dict[str, Any]:
    data = copy.deepcopy(cli2.UNSUB_SENT)
    data["results"] = [
        {"status": s, "mode": "one-click", "target": f"https://x{i}.example.com/u",
         "code": None, "note": "", "manual_url": None}
        for i, s in enumerate(statuses)
    ]
    return data


def test_the_heading_carries_its_step_number_like_the_other_steps(translator):
    from cleanyourmail_app.domain.flow import REVIEW_STEPS

    for lang in ("en", "es"):
        translator.set_language(lang)
        for step, key in (
            ("check", "review.check.title"),
            ("unsubscribe", "review.unsub.heading"),
            ("finish", "review.finish.title"),
        ):
            number = REVIEW_STEPS.index(step) + 1
            assert str(number) in translator.t(key)


def test_a_send_that_exits_non_zero_with_results_is_still_a_finished_send(
    page, cli, qtbot, answer, services
):
    _enter(page, qtbot)
    _after_sending(cli)
    cli.results["unsubscribe_send"] = result(
        _sent(["sent", "failed", "sent"]), ok=False, exit_code=1
    )
    cli.calls.clear()

    page.unsubscribe_step.send_button.click()
    _wait(page, qtbot)

    assert page.status_label.text() == services.translator.t(
        "review.unsub.done", sent=2, failed=1
    )
    assert page.error_label.text() == ""
    assert "status" in _names(cli)


def test_the_done_message_counts_skipped_and_manual_rows(page, cli, qtbot, answer, services):
    _enter(page, qtbot)
    _after_sending(cli)
    cli.results["unsubscribe_send"] = result(
        _sent(["sent", "skipped", "skipped", "manual", "failed"]), ok=False, exit_code=1
    )

    page.unsubscribe_step.send_button.click()
    _wait(page, qtbot)

    assert page.status_label.text() == services.translator.t(
        "review.unsub.done_more", sent=1, failed=1, skipped=2, manual=1
    )
    assert "2" in page.status_label.text()


def test_the_confirmation_never_promises_more_than_the_cli_cap(
    page, cli, qtbot, answer, services
):
    # The CLI stops at its per-run cap, so a dry run shows fewer results than
    # actions: the cap is the number of results.
    data = _preview([(f"d{i}.example.com", f"newsletter:d{i}.example.com") for i in range(5)])
    data["results"] = data["results"][:2]
    cli.results["unsubscribe_preview"] = result(data, exit_code=3)
    answer["reply"] = QMessageBox.StandardButton.No
    _enter(page, qtbot)

    page.unsubscribe_step.send_button.click()
    _wait(page, qtbot)

    t = services.translator.t
    assert answer["calls"][0][2] == t("review.unsub.confirm", count=2)


def test_a_single_request_uses_the_singular_confirmation(page, cli, qtbot, answer, services):
    cli.results["unsubscribe_preview"] = result(_preview([("a.com", "newsletter:a.com")]), exit_code=3)
    answer["reply"] = QMessageBox.StandardButton.No
    _enter(page, qtbot)

    page.unsubscribe_step.send_button.click()
    _wait(page, qtbot)

    assert answer["calls"][0][2] == services.translator.t("review.unsub.confirm_one")
