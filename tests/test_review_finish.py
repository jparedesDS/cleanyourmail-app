"""The Finish step: rules for new mail, the close-out and the reminder.

Offline: a ``ScriptedCli`` answers with payloads shaped like the 2.0.1 sidecar's.
What these tests pin down:

* Gmail and the Sieve providers save a file only after the save dialog; Cancel
  runs nothing, and Outlook and other providers get manual steps with no call;
* the rules text never suggests deleting;
* one undo line per session run, newest first, and Undo asks first;
* the reminder names the app password or the Microsoft access.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QMessageBox

from cleanyourmail_app.domain.models import AppSettings
from cleanyourmail_app.services.app_services import AppServices
from cleanyourmail_app.services.config import ConfigService
from cleanyourmail_app.ui.pages.review import ReviewPage

sys.path.insert(0, str(Path(__file__).parent / "fixtures"))
import cli2  # noqa: E402
from scripted_cli import ScriptedCli, result  # noqa: E402

SAVE_PATH = "C:/Users/test/gmail-filters.xml"
RUNS = [
    {"run": "20261130-100000", "moved": 40, "folders": ["Newsletters"]},
    {"run": "20261130-110000", "moved": 12, "folders": ["Archive"]},
]


@pytest.fixture
def cli() -> ScriptedCli:
    return ScriptedCli(status=result(cli2.status("rules")))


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
    holder: dict[str, Any] = {"calls": [], "reply": QMessageBox.StandardButton.Yes}

    def question(*args: object, **kwargs: object):
        holder["calls"].append(args)
        return holder["reply"]

    monkeypatch.setattr(QMessageBox, "question", staticmethod(question))
    return holder


def _wait(page: ReviewPage, qtbot) -> None:
    qtbot.waitUntil(lambda: not page.is_busy(), timeout=5000)


def _enter(page, qtbot, services, provider="gmail", transport="imap", step="rules"):
    services.settings.save(AppSettings(provider=provider, email="me@example.com"))
    page.follow_status(cli2.status(step, transport=transport))
    _wait(page, qtbot)


def _names(cli: ScriptedCli) -> list[str]:
    return [call[0] for call in cli.calls]


def _text(page: ReviewPage) -> str:
    return page.status_label.text()


def test_gmail_saves_filters_from_the_journal(page, cli, services, qtbot, monkeypatch):
    _enter(page, qtbot, services)
    assert page.current_step_name() == "finish"
    monkeypatch.setattr(page, "_choose_rules_path", lambda fmt: SAVE_PATH)
    cli.calls.clear()
    page.finish_step.rules_button.click()
    _wait(page, qtbot)
    assert [c[1:3] for c in cli.calls if c[0] == "rules"] == [("gmail", SAVE_PATH)]
    assert _names(cli)[-1] == "status"
    text = _text(page)
    assert SAVE_PATH in text and "3" in text
    assert "Import filters" in text


def test_fastmail_saves_sieve(page, cli, services, qtbot, monkeypatch):
    cli.results["rules"] = result({**cli2.RULES_SAVED, "format": "sieve", "path": "x.sieve"})
    _enter(page, qtbot, services, provider="fastmail")
    monkeypatch.setattr(page, "_choose_rules_path", lambda fmt: "x.sieve")
    page.finish_step.rules_button.click()
    _wait(page, qtbot)
    assert [c[1:3] for c in cli.calls if c[0] == "rules"] == [("sieve", "x.sieve")]
    assert "Sieve" in _text(page)


def test_outlook_shows_manual_rules_steps_and_never_runs_rules(page, cli, services, qtbot):
    _enter(page, qtbot, services, provider="outlook", transport="graph")
    assert not page.finish_step.rules_button.isVisibleTo(page)
    text = page.finish_step.rules_label.text()
    assert "Settings → Mail → Rules → Add new rule" in text
    assert "Never choose an action that deletes" in text
    assert "rules" not in _names(cli)


def test_yahoo_shows_the_manual_rules_text(page, cli, services, qtbot):
    _enter(page, qtbot, services, provider="yahoo")
    assert not page.finish_step.rules_button.isVisibleTo(page)
    assert "one filter per CleanYourMail folder" in page.finish_step.rules_label.text()
    assert "rules" not in _names(cli)


def test_no_moved_senders_says_so(page, cli, services, qtbot, monkeypatch):
    cli.results["rules"] = result(cli2.RULES_EMPTY)
    _enter(page, qtbot, services)
    monkeypatch.setattr(page, "_choose_rules_path", lambda fmt: SAVE_PATH)
    page.finish_step.rules_button.click()
    _wait(page, qtbot)
    assert "No moved senders" in _text(page)
    assert "Import filters" not in _text(page)


def test_cancelling_the_save_dialog_runs_nothing(page, cli, services, qtbot, monkeypatch):
    _enter(page, qtbot, services)
    monkeypatch.setattr(page, "_choose_rules_path", lambda fmt: None)
    cli.calls.clear()
    page.finish_step.rules_button.click()
    assert cli.calls == []


def test_one_undo_line_per_session_run_newest_first(page, cli, services, qtbot):
    page.session_runs.extend(RUNS)
    _enter(page, qtbot, services, step="close_out")
    lines = page.finish_step.run_lines()
    assert len(lines) == 2
    assert "20261130-110000" in lines[0][0].text()
    assert "20261130-100000" in lines[1][0].text()


def test_no_session_runs_points_to_the_journal(page, services, qtbot):
    _enter(page, qtbot, services, step="close_out")
    assert page.finish_step.run_lines() == []
    assert "journal" in page.finish_step.runs_label.text()


def test_undo_from_close_out_asks_first(page, cli, services, qtbot, answer):
    page.session_runs.extend(RUNS)
    _enter(page, qtbot, services, step="close_out")
    answer["reply"] = QMessageBox.StandardButton.No
    cli.calls.clear()
    page.finish_step.run_lines()[0][1].click()
    assert len(answer["calls"]) == 1
    assert "undo" not in _names(cli)
    answer["reply"] = QMessageBox.StandardButton.Yes
    page.finish_step.run_lines()[0][1].click()
    _wait(page, qtbot)
    assert [c[1] for c in cli.calls if c[0] == "undo"] == ["20261130-110000"]


def test_the_reminder_names_app_password_or_microsoft_access(page, services, qtbot):
    _enter(page, qtbot, services, provider="gmail")
    assert "app password" in page.finish_step.reminder_label.text()
    _enter(page, qtbot, services, provider="outlook", transport="graph")
    assert "Privacy → Apps and services" in page.finish_step.reminder_label.text()


def test_done_says_nothing_is_left(page, services, qtbot):
    _enter(page, qtbot, services, step="done")
    assert "Nothing is left to move" in page.finish_step.title_label.text()
    _enter(page, qtbot, services, step="close_out")
    assert "Nothing is left" not in page.finish_step.title_label.text()


# -- final-review fixes -------------------------------------------------------

UNDO_DONE = {"run": "20261130-120000", "source_run": "20261130-110000", "restored": 12,
             "failed": 0, "refused": 0, "operations": []}


def test_finish_offers_a_secondary_scan_for_new_mail(page, services, qtbot):
    """I4: Finish is not a dead end on a later launch."""
    _enter(page, qtbot, services, step="close_out")
    button = page.finish_step.scan_button
    assert button.objectName() == "secondary"
    assert button.text() == services.translator.t("review.finish.scan")
    assert button.isVisibleTo(page)


@pytest.mark.parametrize("step", ["close_out", "rules", "done"])
def test_scan_for_new_mail_scans_then_leads_to_a_new_plan(page, cli, services, qtbot, step):
    """status is plan-based: after a new scan it still says close_out/rules/done."""
    _enter(page, qtbot, services, step=step)
    cli.results["status"] = result(cli2.status(step))
    cli.calls.clear()

    page.finish_step.scan_button.click()
    qtbot.waitUntil(lambda: page.current_step_name() == "plan", timeout=5000)
    _wait(page, qtbot)

    assert [c[:2] for c in cli.calls] == [("scan", 0), ("status", services.config.config_path())]
    assert page.plan_button.isEnabled()
    assert not [c for c in cli.calls if c[0] in ("apply", "plan")]

    page.plan_button.click()
    _wait(page, qtbot)
    assert [c[0] for c in cli.calls][-1] in ("plan", "status")
    assert any(c[0] == "plan" for c in cli.calls)
    assert not [c for c in cli.calls if c[0] == "apply"]


def test_scan_for_new_mail_follows_any_other_status(page, cli, services, qtbot):
    _enter(page, qtbot, services, step="close_out")
    cli.results["status"] = result(cli2.status("unsubscribe"))
    page.finish_step.scan_button.click()
    qtbot.waitUntil(lambda: page.current_step_name() == "unsubscribe", timeout=5000)
    _wait(page, qtbot)


def test_a_failed_scan_for_new_mail_stays_on_finish(page, cli, services, qtbot):
    _enter(page, qtbot, services, step="close_out")
    cli.results["scan"] = result(
        cli2.error("locked", "The mailbox is locked."), ok=False, exit_code=2, code="locked"
    )
    page.finish_step.scan_button.click()
    _wait(page, qtbot)
    assert page.current_step_name() == "finish"
    # A later status (for example after rules) still lands on Finish.
    page.follow_status(cli2.status("close_out"))
    assert page.current_step_name() == "finish"


def test_an_undone_run_loses_its_undo_button(page, cli, services, qtbot, answer):
    """An undone batch cannot be undone again; the CLI would refuse it."""
    page.session_runs.extend(RUNS)
    cli.results["undo"] = result(UNDO_DONE)
    cli.results["status"] = result(cli2.status("close_out"))
    _enter(page, qtbot, services, step="close_out")

    page.finish_step.run_lines()[0][1].click()
    _wait(page, qtbot)

    lines = page.finish_step.run_lines()
    assert len(lines) == 2
    newest_label, newest_button = lines[0]
    assert not newest_button.isEnabled()
    assert newest_label.text() == services.translator.t(
        "review.finish.run_undone", batch=2, count=12, run="20261130-110000"
    )
    assert lines[1][1].isEnabled()
    cli.calls.clear()
    newest_button.click()
    assert "undo" not in _names(cli)
