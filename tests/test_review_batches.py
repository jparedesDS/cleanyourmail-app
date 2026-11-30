"""The review batch loop: five senders, a per-sender table, a Check step.

Offline: a ``ScriptedCli`` answers with payloads shaped like the 2.0.1 sidecar's.
What these tests pin down:

* the plan asks for 5 senders and shows one table row per sender with why mail
  was kept;
* apply moves the whole batch with no limit, whatever ``max_moves`` says;
* after an apply the Check step names the folders; Continue scans the whole
  inbox and lets ``status --json`` choose the next step;
* a failed scan in the loop stays on Check with Undo available.
"""

from __future__ import annotations

import copy
import sys
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QMessageBox

from cleanyourmail_app.domain.models import AppSettings, Preferences
from cleanyourmail_app.services.app_services import AppServices
from cleanyourmail_app.services.config import ConfigService
from cleanyourmail_app.ui.pages.review import ReviewPage

sys.path.insert(0, str(Path(__file__).parent / "fixtures"))
import cli2  # noqa: E402
from scripted_cli import ScriptedCli, result  # noqa: E402

PLAN_BATCH = cli2.PLAN_BATCH


def _moves_plan(total: int = 19) -> dict[str, Any]:
    """PLAN_BATCH with real move actions, so the page has something to apply."""
    data = copy.deepcopy(PLAN_BATCH)
    first = total * 12 // 19
    data["plan"]["actions"] = [
        {"type": "move", "category": "newsletter", "dest": "CleanYourMail/Newsletters",
         "mailbox": "INBOX", "group": "newsletter:news.example.com",
         "uids": list(range(1, first + 1))},
        {"type": "move", "category": "promotion", "dest": "CleanYourMail/Promotions",
         "mailbox": "INBOX", "group": "promotion:shop.example.com",
         "uids": list(range(1000, 1000 + total - first))},
    ]
    return data


@pytest.fixture
def cli() -> ScriptedCli:
    return ScriptedCli(plan=result(_moves_plan()))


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
def confirm(monkeypatch) -> dict[str, Any]:
    holder: dict[str, Any] = {"calls": []}

    def question(*args: object, **kwargs: object):
        holder["calls"].append(args)
        return QMessageBox.StandardButton.Yes

    monkeypatch.setattr(QMessageBox, "question", staticmethod(question))
    return holder


def _wait(page: ReviewPage, qtbot) -> None:
    qtbot.waitUntil(lambda: not page.is_busy(), timeout=5000)


def _apply(page: ReviewPage, qtbot) -> None:
    page.set_plan(result(_moves_plan()))
    page.review_checkbox.setChecked(True)
    page.apply_button.click()
    _wait(page, qtbot)


def test_the_first_plan_asks_for_five_senders(page, cli, qtbot):
    page.start_plan()
    _wait(page, qtbot)

    assert cli.calls[-1][0] == "plan"
    assert cli.calls[-1][3] == 5


def test_the_plan_shows_one_row_per_sender_with_kept_reasons(page, services):
    t = services.translator.t
    page.set_plan(result(PLAN_BATCH))
    table = page.sender_table

    assert table.rowCount() == len(PLAN_BATCH["rows"])
    assert table.columnCount() == 5
    assert table.item(0, 0).text() == "news@news.example.com (+1)"
    assert table.item(1, 0).text() == "offers@shop.example.com"
    assert table.item(0, 1).text() == t("preferences.category.newsletter.label")
    assert table.item(1, 1).text() == t("preferences.category.promotion.label")
    assert table.item(0, 2).text() == "12"
    assert table.item(0, 3).text() == "CleanYourMail/Newsletters"
    assert table.item(0, 4).text() == t("review.kept.too_recent", count=2)
    assert table.item(1, 4).text() == "-"


def test_an_unknown_kept_code_falls_back_to_the_cli_text(page):
    data = copy.deepcopy(PLAN_BATCH)
    data["rows"][0]["kept_reasons"] = [
        {"code": "from_the_future", "count": 1, "text": "1 message is kept for a new reason."},
        {"code": "too_recent", "count": 1, "text": "x"},
    ]
    page.set_plan(result(data))

    text = page.sender_table.item(0, 4).text()
    assert text.startswith("1 message is kept for a new reason.; ")


def test_every_cli_kept_code_has_a_catalog_key(translator):
    codes = (
        "too_recent starred answered protected protected_sender important_in_group "
        "kept_by_category unknown_date no_sender no_headers no_message_id "
        "low_confidence_spam already_junk already_filed not_in_inbox policy "
        "group_limit run_limit deferred"
    ).split()
    assert len(codes) == 19
    for code in codes:
        assert translator.t(f"review.kept.{code}", count=3) != f"review.kept.{code}"


def test_apply_moves_the_whole_batch_without_a_limit(page, cli, qtbot, confirm, services):
    _apply(page, qtbot)

    assert cli.calls[-1][:2] == ("apply", "C:/Users/test/plan.json")
    assert cli.calls[-1][2] is None
    assert confirm["calls"][0][2] == services.translator.t("apply.confirm", count=19)


def test_a_small_max_moves_preference_no_longer_clamps_apply(
    page, cli, qtbot, confirm, settings_store, services
):
    settings_store.save(AppSettings(preferences=Preferences(max_moves=7)))
    page.set_plan(result(_moves_plan(20)))
    page.review_checkbox.setChecked(True)

    assert page.apply_button.text() == services.translator.t("review.apply_count", count=20)
    page.apply_button.click()
    _wait(page, qtbot)

    assert cli.calls[-1][2] is None
    assert confirm["calls"][0][2] == services.translator.t("apply.confirm", count=20)


def test_after_apply_the_check_step_names_the_folders(page, cli, qtbot, confirm):
    _apply(page, qtbot)

    assert page.current_step_name() == "check"
    body = page.check_step.body_label.text()
    assert "CleanYourMail/Newsletters" in body and "CleanYourMail/Promotions" in body
    assert "19" in body
    assert page.session_runs == [
        {"run": "20261101-100600", "moved": 19,
         "folders": ["CleanYourMail/Newsletters", "CleanYourMail/Promotions"]}
    ]
    assert page.check_step.continue_button.objectName() == "primary"
    assert page.check_step.undo_button.objectName() == "secondary"


def test_check_continue_scans_the_whole_inbox_then_follows_status(
    page, cli, qtbot, confirm, services
):
    cli.results["status"] = result(cli2.status("next_batch"))
    _apply(page, qtbot)

    page.check_step.continue_button.click()
    qtbot.waitUntil(lambda: page.current_step_name() == "plan", timeout=5000)
    _wait(page, qtbot)

    assert ("scan", 0) in [call[:2] for call in cli.calls]
    assert cli.calls[-1][0] == "status"
    assert page.current_step_name() == "plan"
    assert page.plan_button.text() == services.translator.t("review.batch.next")
    assert page.session_runs


def test_next_batch_plans_five_senders_again(page, cli, qtbot, confirm):
    cli.results["status"] = result(cli2.status("next_batch"))
    _apply(page, qtbot)
    page.check_step.continue_button.click()
    qtbot.waitUntil(lambda: page.current_step_name() == "plan", timeout=5000)
    _wait(page, qtbot)

    page.plan_button.click()
    _wait(page, qtbot)

    plans = [call for call in cli.calls if call[0] == "plan"]
    assert plans[-1][3] == 5
    assert page.current_step_name() == "plan"


def test_a_failed_check_scan_stays_on_the_check_step_with_undo(
    page, cli, qtbot, confirm, services
):
    _apply(page, qtbot)
    cli.results["scan"] = result(
        cli2.error("locked", "The mailbox is locked."), ok=False, exit_code=2, code="locked"
    )

    page.check_step.continue_button.click()
    _wait(page, qtbot)

    assert page.current_step_name() == "check"
    assert page.check_step.undo_button.isEnabled()
    assert page.session_runs
    assert page.error_label.text() == services.translator.t("errors.code.locked")


def test_check_undo_asks_before_undoing_the_batch(page, cli, qtbot, confirm, services):
    _apply(page, qtbot)

    page.check_step.undo_button.click()
    _wait(page, qtbot)

    assert cli.calls[-1] == ("undo", "20261101-100600", services.config.config_path())
    assert len(confirm["calls"]) == 2


def test_special_destinations_are_shown_by_name_in_table_and_check(
    page, cli, qtbot, confirm, services
):
    t = services.translator.t
    data = _moves_plan()
    data["rows"][0]["dest"] = "__archive__"
    data["rows"][1]["dest"] = "__junk__"
    for action, dest in zip(data["plan"]["actions"], ("__archive__", "__junk__")):
        action["dest"] = dest
    cli.results["plan"] = result(data)
    page.set_plan(result(data))
    page.review_checkbox.setChecked(True)
    page.apply_button.click()
    _wait(page, qtbot)

    assert page.sender_table.item(0, 3).text() == t("review.folder.archive")
    assert page.sender_table.item(1, 3).text() == t("review.folder.junk")
    body = page.check_step.body_label.text()
    assert t("review.folder.archive") in body and t("review.folder.junk") in body
    assert "__" not in body
    assert page.session_runs[0]["folders"] == [
        t("review.folder.archive"), t("review.folder.junk")
    ]


def test_a_real_folder_name_is_shown_unchanged(page):
    page.set_plan(result(PLAN_BATCH))
    assert page.sender_table.item(1, 3).text() == "CleanYourMail/Promotions"


def test_verify_folder_status_shows_the_check_step(page):
    page.follow_status(cli2.status("verify_folder"))
    assert page.current_step_name() == "check"


def test_a_zero_move_batch_in_the_loop_asks_status(page, cli, qtbot, confirm, services):
    _apply(page, qtbot)
    cli.results["plan"] = result(PLAN_BATCH)
    cli.results["status"] = result(cli2.status("next_batch"))
    cli.calls.clear()

    page.start_plan()
    _wait(page, qtbot)
    qtbot.waitUntil(lambda: [c[0] for c in cli.calls] == ["plan", "status"], timeout=5000)
    _wait(page, qtbot)

    assert page.apply_button.isEnabled() is False
    assert page.review_checkbox.isEnabled() is False
    assert page.current_step_name() == "plan"
    assert page.plan_button.text() == services.translator.t("review.batch.next")


def test_a_failed_status_leaves_the_step_alone(page, cli, qtbot, confirm):
    _apply(page, qtbot)
    cli.results["status"] = result({}, ok=False, exit_code=1)

    page.refresh_status()
    _wait(page, qtbot)

    assert page.current_step_name() == "check"
    assert page.error_label.isHidden()


def test_the_step_bar_has_six_steps(page):
    assert len(page.wizard_step_labels) == 6


def test_the_check_step_is_translated(qtbot, services):
    page = ReviewPage(services)
    qtbot.addWidget(page)
    services.translator.set_language("es")
    page.retranslate()

    assert page.check_step.continue_button.text() == services.translator.t(
        "review.check.continue"
    )
    assert page.check_step.continue_button.text() != "review.check.continue"


# -- final-review fixes -------------------------------------------------------


def test_a_zero_move_first_plan_asks_status_and_offers_unsubscribe(page, cli, qtbot):
    """I1: outside the loop, a plan with only unsubscribe groups is not a dead end."""
    data = copy.deepcopy(PLAN_BATCH)
    data["plan"]["actions"] = [
        {"type": "unsubscribe", "group": "newsletter:news.example.com",
         "domain": "news.example.com", "mode": "one-click",
         "target": "https://news.example.com/u/1"},
    ]
    cli.results["plan"] = result(data)
    cli.results["status"] = result(cli2.status("unsubscribe"))
    assert page._loop_active is False

    page.start_plan()
    qtbot.waitUntil(
        lambda: any(c[0] == "unsubscribe_preview" for c in cli.calls), timeout=5000
    )
    _wait(page, qtbot)

    assert [c[0] for c in cli.calls] == ["plan", "status", "unsubscribe_preview"]
    assert page.current_step_name() == "unsubscribe"
    assert not [c for c in cli.calls if c[0] in ("apply", "unsubscribe_send")]


def test_a_first_plan_with_no_actions_reaches_finish(page, cli, qtbot):
    cli.results["plan"] = result(PLAN_BATCH)
    cli.results["status"] = result(cli2.status("done"))

    page.start_plan()
    qtbot.waitUntil(lambda: page.current_step_name() == "finish", timeout=5000)
    _wait(page, qtbot)

    assert [c[0] for c in cli.calls] == ["plan", "status"]


def test_a_plan_with_moves_does_not_ask_status(page, cli, qtbot):
    page.start_plan()
    _wait(page, qtbot)
    assert [c[0] for c in cli.calls] == ["plan"]


def test_one_moved_message_reads_in_the_singular(page, cli, qtbot, confirm, services):
    """Live Gmail run: "1 messages" in Check, the confirmation and Finish."""
    data = copy.deepcopy(PLAN_BATCH)
    data["plan"]["actions"] = [
        {"type": "move", "category": "newsletter", "dest": "CleanYourMail/Newsletters",
         "mailbox": "INBOX", "group": "newsletter:news.example.com", "uids": [7]},
    ]
    data["rows"] = data["rows"][:1]
    cli.results["apply"] = result({**cli2.APPLY_DONE, "moved": 1})
    page.set_plan(result(data))
    page.review_checkbox.setChecked(True)
    page.apply_button.click()
    _wait(page, qtbot)

    t = services.translator.t
    assert confirm["calls"][0][2] == t("apply.confirm_one")
    assert "1 messages" not in confirm["calls"][0][2]
    body = page.check_step.body_label.text()
    assert body == t("review.check.body_one", folders="CleanYourMail/Newsletters")
    assert "1 messages" not in body
    page.follow_status(cli2.status("close_out"))
    line = page.finish_step.run_lines()[0][0].text()
    assert line == t("review.finish.run_line_one", batch=1, run="20261101-100600")
    assert "1 messages" not in line


@pytest.mark.parametrize("language", ["en", "es"])
def test_the_singular_keys_exist_in_both_languages(language):
    from cleanyourmail_app.i18n import Translator

    t = Translator(language).t
    for key, args in (
        ("apply.confirm_one", {}),
        ("review.check.body_one", {"folders": "X"}),
        ("review.finish.run_line_one", {"batch": 2, "run": "r"}),
    ):
        text = t(key, **args)
        assert text != key
        assert "1 messages" not in text and "1 mensajes" not in text


def test_one_moved_message_reads_in_the_singular_after_apply(page, cli, qtbot, confirm,
                                                             services):
    """apply.done: "Done. 1 messages moved." read wrong in the live run."""
    data = copy.deepcopy(PLAN_BATCH)
    data["plan"]["actions"] = [
        {"type": "move", "category": "newsletter", "dest": "CleanYourMail/Newsletters",
         "mailbox": "INBOX", "group": "newsletter:news.example.com", "uids": [7]},
    ]
    data["rows"] = data["rows"][:1]
    cli.results["apply"] = result({**cli2.APPLY_DONE, "moved": 1})
    page.set_plan(result(data))
    page.review_checkbox.setChecked(True)
    page.apply_button.click()
    _wait(page, qtbot)

    t = services.translator.t
    text = page.status_label.text()
    assert text.startswith(t("apply.done_one"))
    assert "1 messages" not in text


@pytest.mark.parametrize("language", ["en", "es"])
def test_the_apply_done_singular_exists_in_both_languages(language):
    from cleanyourmail_app.i18n import Translator

    text = Translator(language).t("apply.done_one")
    assert text != "apply.done_one"
    assert "1 messages" not in text and "1 mensajes" not in text
