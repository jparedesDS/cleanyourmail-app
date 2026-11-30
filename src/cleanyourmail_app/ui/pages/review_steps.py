"""Widgets for the later review steps: the sender table, Check and Unsubscribe.

All are built only from components the wizard already uses: the table is
configured like the journal dialog's, the buttons carry the ``primary`` and
``secondary`` roles and the labels the ``stepTitle``, ``muted`` and
``warningPanel`` names.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from cleanyourmail_app.domain.flow import rules_format
from cleanyourmail_app.domain.providers import Provider
from cleanyourmail_app.i18n import Translator

#: The sidecar's placeholder destinations (``tools/planning.py``), shown by name.
_SPECIAL_FOLDERS = {"__archive__": "review.folder.archive", "__junk__": "review.folder.junk"}

#: Sidecar unsubscribe modes to catalog keys.
UNSUBSCRIBE_KEYS = {
    "one-click": "review.plan.unsubscribe_one_click",
    "mailto": "review.plan.unsubscribe_email",
    "http": "review.plan.unsubscribe_link",
    "manual": "review.plan.unsubscribe_manual",
}


def folder_label(dest: str, translator: Translator) -> str:
    """A readable folder name; real folder names are returned as they are."""
    key = _SPECIAL_FOLDERS.get(dest)
    return translator.t(key) if key else dest


_HEADER_KEYS = (
    "review.table.sender",
    "review.table.category",
    "review.table.messages",
    "review.table.folder",
    "review.table.kept",
)


class SenderTable(QTableWidget):
    """One row per sender of the batch: what moves and what stays, and why."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(0, len(_HEADER_KEYS), parent)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setAlternatingRowColors(True)
        self.setWordWrap(False)
        self.verticalHeader().setVisible(False)
        self.horizontalHeader().setVisible(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.horizontalHeader().setStretchLastSection(True)
        self.setMinimumHeight(220)

    def set_rows(self, rows: Sequence[Mapping[str, Any]], translator: Translator) -> None:
        t = translator.t
        headers = tuple(t(key) for key in _HEADER_KEYS)
        for column, text in enumerate(headers):
            item = self.horizontalHeaderItem(column)
            if item is None:
                self.setHorizontalHeaderItem(column, QTableWidgetItem(text))
            else:
                item.setText(text)
        self.setAccessibleName(", ".join(headers))
        self.setRowCount(len(rows))
        for row, data in enumerate(rows):
            cells = (
                self._sender(data),
                self._category(data, translator),
                str(self._int(data.get("messages"))),
                folder_label(str(data.get("dest") or ""), translator),
                self._kept(data, translator),
            )
            for column, text in enumerate(cells):
                item = QTableWidgetItem(text)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.setItem(row, column, item)
        self.clearSelection()

    @staticmethod
    def _int(value: object) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            return 0
        return value

    @staticmethod
    def _sender(data: Mapping[str, Any]) -> str:
        senders = data.get("senders")
        names = [s for s in senders if isinstance(s, str)] if isinstance(senders, list) else []
        if not names:
            return str(data.get("sender") or "")
        extra = len(names) - 1
        return f"{names[0]} (+{extra})" if extra > 0 else names[0]

    @staticmethod
    def _category(data: Mapping[str, Any], translator: Translator) -> str:
        category = str(data.get("category") or "")
        if not category:
            return ""
        key = f"preferences.category.{category}.label"
        text = translator.t(key)
        return text if text != key else category

    def _kept(self, data: Mapping[str, Any], translator: Translator) -> str:
        if self._int(data.get("kept")) == 0:
            return "-"
        reasons = data.get("kept_reasons")
        parts: list[str] = []
        for reason in reasons if isinstance(reasons, list) else []:
            if not isinstance(reason, Mapping):
                continue
            key = f"review.kept.{reason.get('code')}"
            text = translator.t(key, count=self._int(reason.get("count")))
            if text == key:
                text = str(reason.get("text") or "")
            if text:
                parts.append(text)
        return "; ".join(parts) if parts else "-"


class CheckStep(QWidget):
    """After a batch: look at the folders, then continue or undo the batch."""

    continueRequested = Signal()
    undoRequested = Signal()

    def __init__(self, translator: Translator, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._translator = translator
        self._folders: list[str] = []
        self._moved = 0

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.title_label = self._label("stepTitle")
        self.body_label = self._label("muted")
        layout.addWidget(self.title_label)
        layout.addWidget(self.body_label)

        self.continue_button = QPushButton(self)
        self.continue_button.setObjectName("primary")
        self.continue_button.setMinimumWidth(180)
        self.continue_button.clicked.connect(self.continueRequested)
        self.undo_button = QPushButton(self)
        self.undo_button.setObjectName("secondary")
        self.undo_button.setMinimumWidth(180)
        self.undo_button.clicked.connect(self.undoRequested)

        actions = QHBoxLayout()
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setSpacing(8)
        actions.addWidget(self.continue_button)
        actions.addStretch(1)
        actions.addWidget(self.undo_button)
        layout.addLayout(actions)

        self.retranslate()

    def _label(self, name: str) -> QLabel:
        label = QLabel(self)
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        label.setObjectName(name)
        return label

    def set_batch(self, folders: Sequence[str], moved: int) -> None:
        """Name the folders that received mail; none means a resumed session."""
        self._folders = [str(folder) for folder in folders]  # raw, labelled on show
        self._moved = int(moved)
        self.retranslate()

    def retranslate(self) -> None:
        t = self._translator.t
        self.title_label.setText(t("review.check.title"))
        if self._folders:
            body = t(
                "review.check.body_one" if self._moved == 1 else "review.check.body",
                folders=", ".join(folder_label(f, self._translator) for f in self._folders),
                count=self._moved,
            )
        else:
            body = t("review.check.body_generic")
        self.body_label.setText(body)
        self.continue_button.setText(t("review.check.continue"))
        self.undo_button.setText(t("review.check.undo"))


class UnsubscribeStep(QWidget):
    """After a checked batch: preview the requests, then send some or none.

    The dry run has already happened when this is filled in; nothing here
    sends anything. The page asks for confirmation before ``sendRequested``
    reaches the CLI. Manual links are plain text and are never opened.
    """

    sendRequested = Signal(list)
    skipRequested = Signal()

    def __init__(self, translator: Translator, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._translator = translator
        self._actions: list[Mapping[str, Any]] = []
        self._statuses: list[str] | None = None
        self._send_cap: int | None = None
        self._manual: list[Mapping[str, Any]] = []
        self._transport: str | None = None
        self._checked: list[bool] = []
        self._busy = False
        self._loaded = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.title_label = self._label("stepTitle")
        self.warning_label = self._label("warningPanel")
        self.graph_label = self._label("muted")
        self.empty_label = self._label("muted")
        layout.addWidget(self.title_label)
        layout.addWidget(self.warning_label)
        layout.addWidget(self.graph_label)
        layout.addWidget(self.empty_label)

        self._rows_box = QWidget(self)
        self._rows_layout = QVBoxLayout(self._rows_box)
        self._rows_layout.setContentsMargins(0, 0, 0, 0)
        self._rows_layout.setSpacing(6)
        layout.addWidget(self._rows_box)

        self._manual_box = QWidget(self)
        self._manual_layout = QVBoxLayout(self._manual_box)
        self._manual_layout.setContentsMargins(0, 0, 0, 0)
        self._manual_layout.setSpacing(6)
        layout.addWidget(self._manual_box)

        self.send_button = QPushButton(self)
        self.send_button.setObjectName("primary")
        self.send_button.setMinimumWidth(180)
        self.send_button.clicked.connect(self._send_clicked)
        self.skip_button = QPushButton(self)
        self.skip_button.setObjectName("secondary")
        self.skip_button.setMinimumWidth(180)
        self.skip_button.clicked.connect(self.skipRequested)

        actions = QHBoxLayout()
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setSpacing(8)
        actions.addWidget(self.send_button)
        actions.addStretch(1)
        actions.addWidget(self.skip_button)
        layout.addLayout(actions)

        self.retranslate()

    def _label(self, name: str) -> QLabel:
        label = QLabel(self)
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        label.setObjectName(name)
        return label

    # -- data ---------------------------------------------------------------

    def set_preview(self, payload: Mapping[str, Any], transport: str | None) -> None:
        """Show the dry run: one checkbox per request, manual senders as text."""
        actions = payload.get("actions")
        results = payload.get("results")
        manual = payload.get("manual")
        self._actions = _mappings(actions)
        self._manual = _mappings(manual)
        self._statuses = None
        # The CLI stops at its per-run cap and the dry run stops with it, so
        # fewer results than actions means the cap is the number of results.
        self._send_cap = (
            len(results)
            if isinstance(results, list) and 0 < len(results) < len(self._actions)
            else None
        )
        if isinstance(results, list) and len(results) == len(self._actions):
            self._statuses = [
                str(r.get("status") or "") if isinstance(r, Mapping) else "" for r in results
            ]
        self._transport = transport
        self._checked = [self._selectable(i) for i in range(len(self._actions))]
        self._loaded = True
        self.retranslate()

    def clear(self) -> None:
        """Forget the last preview: no rows, no keys, nothing that can be sent."""
        self._actions = []
        self._statuses = None
        self._send_cap = None
        self._manual = []
        self._transport = None
        self._checked = []
        self._loaded = False
        self.retranslate()

    def _selectable(self, index: int) -> bool:
        return self._statuses is None or self._statuses[index] == "ready"

    def ready_keys(self) -> list[str]:
        """The group keys of every request that can be sent, in order."""
        keys: list[str] = []
        for index, action in enumerate(self._actions):
            key = str(action.get("group") or "")
            if key and self._selectable(index) and key not in keys:
                keys.append(key)
        return keys

    def checked_groups(self) -> list[str]:
        """The group keys of the checked requests, in order."""
        keys: list[str] = []
        for index, action in enumerate(self._actions):
            key = str(action.get("group") or "")
            if key and self._checked[index] and key not in keys:
                keys.append(key)
        return keys

    def checked_count(self) -> int:
        return sum(1 for value in self._checked if value)

    def send_count(self) -> int:
        """At most this many requests go out: the checked rows, within the CLI cap."""
        count = self.checked_count()
        return min(count, self._send_cap) if self._send_cap is not None else count

    def set_busy(self, busy: bool) -> None:
        self._busy = bool(busy)
        self._refresh_buttons()

    # -- view ---------------------------------------------------------------

    def _toggled(self, index: int, value: bool) -> None:
        self._checked[index] = bool(value)
        self._refresh_buttons()

    def _send_clicked(self) -> None:
        if self.checked_count():
            self.sendRequested.emit(self.checked_groups())

    def _refresh_buttons(self) -> None:
        self.send_button.setEnabled(not self._busy and self.checked_count() > 0)
        self.skip_button.setEnabled(not self._busy)

    @staticmethod
    def _clear(layout: QVBoxLayout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

    def _row_text(self, index: int) -> str:
        t = self._translator.t
        action = self._actions[index]
        mode = str(action.get("mode") or "")
        parts = [
            str(action.get("domain") or action.get("sender") or ""),
            t(UNSUBSCRIBE_KEYS.get(mode, "review.plan.unsubscribe_manual")),
        ]
        if self._statuses is not None:
            ready = self._selectable(index)
            parts.append(t("review.unsub.ready" if ready else "review.unsub.skipped"))
        return " · ".join(parts)

    def retranslate(self) -> None:
        t = self._translator.t
        self.title_label.setText(t("review.unsub.heading"))
        self.warning_label.setText(t("review.unsub.cannot_undo"))
        self.graph_label.setText(t("review.unsub.graph_mailto"))
        self.graph_label.setVisible(self._transport == "graph")
        self.empty_label.setText(t("review.unsub.none"))
        self.empty_label.setVisible(self._loaded and not self._actions)
        self.send_button.setText(t("review.unsub.send"))
        self.skip_button.setText(t("review.unsub.skip"))

        self._clear(self._rows_layout)
        for index in range(len(self._actions)):
            box = QCheckBox(self._row_text(index), self._rows_box)
            box.setEnabled(self._selectable(index))
            box.setChecked(self._checked[index])
            box.toggled.connect(lambda value, i=index: self._toggled(i, value))
            self._rows_layout.addWidget(box)

        self._clear(self._manual_layout)
        if self._manual:
            self._manual_layout.addWidget(self._plain(t("review.unsub.manual_title")))
        for group in self._manual:
            unsub = group.get("unsub")
            unsub = unsub if isinstance(unsub, Mapping) else {}
            target = str(unsub.get("url") or unsub.get("address") or "")
            domain = str(group.get("domain") or "")
            self._manual_layout.addWidget(
                self._plain(t("review.unsub.manual_item", domain=domain, target=target))
            )
        self._manual_box.setVisible(bool(self._manual))
        self._refresh_buttons()

    def _plain(self, text: str) -> QLabel:
        label = self._label("muted")
        label.setText(text)
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        return label


class FinishStep(QWidget):
    """The last step: rules for new mail, one undo line per run, a reminder.

    Nothing here runs a command by itself: the page answers ``rulesRequested``
    after the save dialog, ``undoRequested`` after the usual confirmation and
    ``scanRequested`` with a scan that only leads to a new plan to review. A
    run marked ``undone`` keeps its line but loses its Undo button.
    """

    rulesRequested = Signal(str)
    undoRequested = Signal(str)
    scanRequested = Signal()

    def __init__(self, translator: Translator, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._translator = translator
        self._next_step = "rules"
        self._provider: Provider | None = None
        self._transport: str | None = None
        self._runs: list[Mapping[str, Any]] = []
        self._busy = False
        self._lines: list[tuple[QLabel, QPushButton]] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.title_label = self._label("stepTitle")
        self.rules_label = self._label("muted")
        layout.addWidget(self.title_label)
        layout.addWidget(self.rules_label)

        self.rules_button = QPushButton(self)
        self.rules_button.setObjectName("primary")
        self.rules_button.setMinimumWidth(180)
        self.rules_button.clicked.connect(self._rules_clicked)
        layout.addWidget(self.rules_button)

        self.scan_button = QPushButton(self)
        self.scan_button.setObjectName("secondary")
        self.scan_button.setMinimumWidth(180)
        self.scan_button.clicked.connect(self.scanRequested)
        layout.addWidget(self.scan_button)

        self.runs_label = self._label("muted")
        layout.addWidget(self.runs_label)
        self._runs_box = QWidget(self)
        self._runs_layout = QVBoxLayout(self._runs_box)
        self._runs_layout.setContentsMargins(0, 0, 0, 0)
        self._runs_layout.setSpacing(6)
        layout.addWidget(self._runs_box)

        self.reminder_label = self._label("muted")
        layout.addWidget(self.reminder_label)

        self.retranslate()

    def _label(self, name: str) -> QLabel:
        label = QLabel(self)
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        label.setObjectName(name)
        return label

    def set_state(
        self,
        next_step: str,
        provider: Provider,
        transport: str | None,
        runs: Sequence[Mapping[str, Any]],
    ) -> None:
        self._next_step = next_step
        self._provider = provider
        self._transport = transport
        self._runs = list(runs)
        self.retranslate()

    def rules_format(self) -> str | None:
        if self._provider is None:
            return None
        return rules_format(self._provider.id, self._transport)

    def run_lines(self) -> list[tuple[QLabel, QPushButton]]:
        """One ``(label, Undo button)`` pair per session run, newest first."""
        return list(self._lines)

    def set_busy(self, busy: bool) -> None:
        self._busy = busy
        self.rules_button.setEnabled(not busy)
        self.scan_button.setEnabled(not busy)
        for (_label, button), entry in zip(self._lines, reversed(self._runs)):
            button.setEnabled(not busy and not entry.get("undone"))

    def _rules_clicked(self) -> None:
        fmt = self.rules_format()
        if fmt:
            self.rulesRequested.emit(fmt)

    def retranslate(self) -> None:
        t = self._translator.t
        done = self._next_step == "done"
        self.title_label.setText(t("review.finish.done" if done else "review.finish.title"))

        fmt = self.rules_format()
        outlook = self._transport == "graph" or (
            self._provider is not None and self._provider.id == "outlook"
        )
        if fmt:
            self.rules_label.setText("")
        else:
            self.rules_label.setText(
                t("review.finish.rules_outlook" if outlook else "review.finish.rules_manual")
            )
        self.rules_label.setVisible(fmt is None)
        self.rules_button.setText(t("review.finish.rules_button"))
        self.rules_button.setVisible(fmt is not None)
        self.scan_button.setText(t("review.finish.scan"))

        self._lines = []
        while self._runs_layout.count():
            item = self._runs_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()
        total = len(self._runs)
        for position, entry in enumerate(reversed(self._runs)):
            run = str(entry.get("run") or "")
            row = QWidget(self._runs_box)
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(8)
            label = QLabel(row)
            label.setObjectName("muted")
            label.setTextFormat(Qt.TextFormat.PlainText)
            label.setWordWrap(True)
            count = self._count(entry.get("moved"))
            undone = bool(entry.get("undone"))
            key = "review.finish.run_undone" if undone else "review.finish.run_line"
            label.setText(
                t(
                    f"{key}_one" if count == 1 else key,
                    batch=total - position,
                    count=count,
                    run=run,
                )
            )
            button = QPushButton(t("review.finish.undo"), row)
            button.setObjectName("secondary")
            button.setMinimumWidth(110)
            button.setEnabled(not self._busy and not undone)
            button.clicked.connect(lambda _=False, r=run: self.undoRequested.emit(r))
            row_layout.addWidget(label, 1)
            row_layout.addWidget(button)
            self._runs_layout.addWidget(row)
            self._lines.append((label, button))
        self.runs_label.setText(t("review.finish.runs_journal"))
        self.runs_label.setVisible(not self._runs)
        self._runs_box.setVisible(bool(self._runs))

        device = self._provider is not None and self._provider.auth_kind == "device_code"
        self.reminder_label.setText(
            t("review.finish.remove_microsoft_access" if device else "review.finish.remove_app_password")
        )

    @staticmethod
    def _count(value: object) -> int:
        return value if isinstance(value, int) and not isinstance(value, bool) else 0


def _mappings(value: object) -> list[Mapping[str, Any]]:
    return [item for item in value if isinstance(item, Mapping)] if isinstance(value, list) else []
