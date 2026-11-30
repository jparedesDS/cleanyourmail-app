"""Widgets for the later review steps: the sender table and the Check step.

Both are built only from components the wizard already uses: the table is
configured like the journal dialog's, the buttons carry the ``primary`` and
``secondary`` roles and the labels the ``stepTitle`` and ``muted`` names.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from cleanyourmail_app.i18n import Translator

#: The sidecar's placeholder destinations (``tools/planning.py``), shown by name.
_SPECIAL_FOLDERS = {"__archive__": "review.folder.archive", "__junk__": "review.folder.junk"}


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
                "review.check.body",
                folders=", ".join(folder_label(f, self._translator) for f in self._folders),
                count=self._moved,
            )
        else:
            body = t("review.check.body_generic")
        self.body_label.setText(body)
        self.continue_button.setText(t("review.check.continue"))
        self.undo_button.setText(t("review.check.undo"))
