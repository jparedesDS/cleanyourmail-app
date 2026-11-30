"""Resume on the right page and review step from ``status --json`` at start.

Offline: a ``ScriptedCli`` answers ``status``. Resuming never applies anything.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from cleanyourmail_app.domain.models import AppSettings, Preferences
from cleanyourmail_app.services.app_services import AppServices
from cleanyourmail_app.services.config import ConfigService
from cleanyourmail_app.ui.main_window import MainWindow

sys.path.insert(0, str(Path(__file__).parent / "fixtures"))
import cli2  # noqa: E402
from scripted_cli import ScriptedCli, result  # noqa: E402

SAVED = AppSettings(provider="gmail", email="me@gmail.com")
LAST_RUN = {"run": "r1", "when": "2026-11-01T10:10:00Z", "moved": 19, "undone": False}


@pytest.fixture
def window_factory(qtbot, tmp_path, translator, settings_store):
    def make(settings: AppSettings = SAVED, status_result=None, *, config: bool = True,
             toml: str = "# test\n", **results):
        if status_result is None:
            status_result = result(cli2.status("scan"))
        cli = ScriptedCli(status=status_result, **results)
        app_data = tmp_path / "appdata"
        app_data.mkdir(exist_ok=True)
        cfg = ConfigService(cli, app_data, tmp_path / "secret.txt")
        if config:
            cfg.config_path().write_text(toml, encoding="utf-8")
        else:
            cfg.config_path().unlink(missing_ok=True)
        services = AppServices(
            cli=cli, config=cfg, settings=settings_store, translator=translator
        )
        settings_store.save(settings)
        window = MainWindow(settings_store, translator, services, update_checker=None)
        qtbot.addWidget(window)
        window.show()
        if any(c[0] == "status" for c in cli.calls):
            qtbot.waitUntil(lambda: not window._resume_worker.active, timeout=3000)
            qtbot.wait(50)
        return window, cli

    return make


def _ok(next_step: str, **overrides):
    return result(cli2.status(next_step, **overrides))


def test_no_saved_account_never_calls_status(window_factory):
    window, cli = window_factory(AppSettings(provider="gmail", email=""))
    assert not [c for c in cli.calls if c[0] == "status"]
    assert window.current_page_key() == "provider"
    window, cli = window_factory(SAVED, config=False)
    assert not [c for c in cli.calls if c[0] == "status"]


def test_a_failed_status_stays_on_the_provider_page(window_factory):
    window, cli = window_factory(
        SAVED, result({}, ok=False, exit_code=1, code="config_error")
    )
    assert window.current_page_key() == "provider"
    assert not window.review_page._error_key


def test_an_old_sidecar_without_status_stays_on_the_provider_page(window_factory):
    old = {"ok": False, "exit_code": 2, "data": None, "code": None, "stdout": "",
           "stderr": "error: argument command: invalid choice: 'status'"}
    window, _ = window_factory(SAVED, old)
    assert window.current_page_key() == "provider"


def test_a_wrong_shaped_result_stays(window_factory):
    window, _ = window_factory(SAVED, {"ok": True, "data": ["x"]})
    assert window.current_page_key() == "provider"


def test_an_unknown_next_step_stays(window_factory):
    window, _ = window_factory(SAVED, _ok("something_new"))
    assert window.current_page_key() == "provider"


def test_init_and_scan_on_a_fresh_account_follow_the_flow(window_factory):
    window, _ = window_factory(SAVED, _ok("init"))
    assert window.current_page_key() == "provider"


def test_status_for_another_account_stays(window_factory):
    window, _ = window_factory(SAVED, _ok("plan", account="other@gmail.com"))
    assert window.current_page_key() == "provider"


def test_the_account_match_ignores_case(window_factory):
    window, _ = window_factory(SAVED, _ok("plan", account="ME@Gmail.com"))
    assert window.current_page_key() == "review"


def test_connect_resumes_with_the_saved_provider(window_factory):
    window, _ = window_factory(SAVED, _ok("connect"))
    assert window.current_page_key() == "connect"
    assert window.connect_page.provider.id == "gmail"


def test_verify_folder_resumes_on_the_check_step(window_factory):
    window, cli = window_factory(
        SAVED, _ok("verify_folder", last_run=LAST_RUN, undo_available=True)
    )
    assert window.current_page_key() == "review"
    review = window.review_page
    assert review.current_step_name() == "check"
    assert review._loop_active is True
    assert review.check_step._moved == 19
    assert review.check_step._folders == []
    assert not [c for c in cli.calls if c[0] == "apply"]


def test_unsubscribe_resumes_and_runs_the_dry_run(window_factory, qtbot):
    window, cli = window_factory(SAVED, _ok("unsubscribe", last_run=LAST_RUN))
    assert window.review_page.current_step_name() == "unsubscribe"
    qtbot.waitUntil(
        lambda: any(c[0] == "unsubscribe_preview" for c in cli.calls), timeout=3000
    )
    assert not [c for c in cli.calls if c[0] in ("unsubscribe_send", "unsubscribe_skip")]


def test_next_batch_resumes_on_the_plan_step_with_the_continue_label(window_factory):
    window, _ = window_factory(SAVED, _ok("next_batch", last_run=LAST_RUN))
    review = window.review_page
    assert review.current_step_name() == "plan"
    assert review.plan_button.text() == window.translator.t("review.batch.next")


def test_review_plan_resumes_without_applying(window_factory):
    window, cli = window_factory(SAVED, _ok("review_plan"))
    review = window.review_page
    assert review.current_step_name() == "plan"
    assert review.plan_button.text() == window.translator.t("review.wizard.plan.action")
    assert not [c for c in cli.calls if c[0] == "apply"]
    assert review._applied is False


def test_close_out_resumes_on_finish(window_factory):
    window, _ = window_factory(SAVED, _ok("close_out", last_run=LAST_RUN))
    assert window.current_page_key() == "review"
    assert window.review_page.current_step_name() == "finish"


def test_a_late_status_after_the_person_moved_on_is_ignored(window_factory):
    window, _ = window_factory(SAVED, _ok("plan"))
    window.show_page("connect")
    window._on_status_resumed(_ok("plan"))
    assert window.current_page_key() == "connect"


# -- final-review fixes -------------------------------------------------------

LEGACY_TOML = """\
[account]
email = "me@gmail.com"

[scan]
mailboxes = ["INBOX"]
days = 365

[policy]
min_age_days = 30
protect_answered = true
protect_flagged = true
max_messages_per_run = {run}
max_messages_per_group = {group}
"""


def test_resume_writes_the_migrated_limits_to_a_legacy_toml(window_factory, tmp_path):
    """I2: a 0.6.1 TOML keeps 50/100 while Preferences shows 500/200."""
    legacy = AppSettings(
        provider="gmail", email="me@gmail.com",
        preferences=Preferences(max_moves=50, max_per_group=100),
    )
    window, _ = window_factory(
        legacy, _ok("plan"), toml=LEGACY_TOML.format(run=50, group=100)
    )

    text = window.services.config.config_path().read_text(encoding="utf-8")
    assert "max_messages_per_run = 500\n" in text
    assert "max_messages_per_group = 200\n" in text
    # Only the two legacy limits change.
    assert "days = 365\n" in text
    assert window.current_page_key() == "review"


def test_resume_keeps_limits_the_person_chose(window_factory):
    chosen = AppSettings(
        provider="gmail", email="me@gmail.com",
        preferences=Preferences(max_moves=75, max_per_group=30),
    )
    window, _ = window_factory(chosen, _ok("plan"), toml=LEGACY_TOML.format(run=75, group=30))

    text = window.services.config.config_path().read_text(encoding="utf-8")
    assert "max_messages_per_run = 75\n" in text
    assert "max_messages_per_group = 30\n" in text


def test_resumed_check_step_can_undo_the_last_batch(window_factory):
    """I3: Undo this batch works after a restart."""
    window, cli = window_factory(
        SAVED, _ok("verify_folder", last_run=LAST_RUN, undo_available=True)
    )
    review = window.review_page
    assert review.last_run == "r1"
    assert review.check_step.undo_button.isEnabled()
    assert not [c for c in cli.calls if c[0] == "undo"]


def test_resumed_check_step_after_an_undone_run_cannot_undo_it_again(window_factory):
    undone = {**LAST_RUN, "undone": True}
    window, _ = window_factory(
        SAVED, _ok("verify_folder", last_run=undone, undo_available=False)
    )
    review = window.review_page
    assert review.last_run is None
    assert not review.check_step.undo_button.isEnabled()
