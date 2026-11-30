"""Payloads shaped exactly like CleanYourMail 2.0.1 ``tools/mail.py`` prints them.

Tests import these instead of inventing JSON, so the app is checked against
the real contract. Each constant is a fresh-copy source: call ``copy.deepcopy``
before changing one.
"""

from __future__ import annotations

import json
from typing import Any

#: ``status.PUBLIC_KEYS`` plus the two fields ``status`` adds.
STATUS_KEYS = (
    "config", "transport", "account", "secret", "last_scan", "messages_cached",
    "plan", "last_run", "undo_available", "next_step", "next_hint",
)


def status(next_step: str, **overrides: Any) -> dict[str, Any]:
    """A full ``status --json`` payload for a gmail/imap account."""
    payload: dict[str, Any] = {
        "config": "C:/Users/test/cleanyourmail.toml",
        "transport": "imap",
        "account": "me@gmail.com",
        "secret": "ok",
        "last_scan": "2026-11-01T10:00:00Z",
        "messages_cached": 1200,
        "plan": None,
        "last_run": None,
        "undo_available": False,
        "next_step": next_step,
        "next_hint": f"Next: {next_step}",
    }
    payload.update(overrides)
    return payload


def error(code: str, message: str) -> dict[str, str]:
    """What ``--json`` prints on stdout for a failed command."""
    return {"error": message, "code": code}


PLAN_BATCH: dict[str, Any] = {
    "path": "C:/Users/test/plan.json",
    "plan": {"generated": "2026-11-01T10:05:00Z", "actions": [], "groups": []},
    "rows": [
        {
            "group": "newsletter:news.example.com",
            "sender": "news@news.example.com",
            "senders": ["news@news.example.com", "deals@news.example.com"],
            "category": "newsletter",
            "messages": 12,
            "dest": "CleanYourMail/Newsletters",
            "kept": 2,
            "kept_reasons": [
                {"code": "too_recent", "count": 2, "text": "2 kept because they are newer than your minimum age"}
            ],
        },
        {
            "group": "promotion:shop.example.com",
            "sender": "offers@shop.example.com",
            "senders": ["offers@shop.example.com"],
            "category": "promotion",
            "messages": 7,
            "dest": "CleanYourMail/Promotions",
            "kept": 0,
            "kept_reasons": [],
        },
    ],
}

APPLY_DONE: dict[str, Any] = {
    "run": "20261101-100600",
    "moved": 19,
    "unsubscribes": [],
    "failures": [],
}

UNSUB_PREVIEW: dict[str, Any] = {
    "dry_run": True,
    "actions": [
        {"type": "unsubscribe", "domain": "news.example.com",
         "sender": "news@news.example.com", "target": "https://news.example.com/u/1",
         "mode": "one-click", "group": "newsletter:news.example.com"},
        {"type": "unsubscribe", "domain": "shop.example.com",
         "sender": "offers@shop.example.com", "target": "mailto:unsub@shop.example.com",
         "mode": "mailto", "group": "promotion:shop.example.com"},
        {"type": "unsubscribe", "domain": "router.example.com",
         "sender": "info@router.example.com", "target": "http://192.168.0.1/u",
         "mode": "http", "group": "newsletter:router.example.com"},
    ],
    "results": [
        {"status": "ready", "mode": "one-click", "target": "https://news.example.com/u/1",
         "code": None, "note": "would be sent", "manual_url": None},
        {"status": "ready", "mode": "mailto", "target": "mailto:unsub@shop.example.com",
         "code": None, "note": "would be sent", "manual_url": None},
        {"status": "skipped", "mode": "http", "target": "http://192.168.0.1/u",
         "code": None, "note": "not a safe target", "manual_url": None},
    ],
    "manual": [
        {"key": "promotion:manual.example.com", "category": "promotion", "domain": "manual.example.com",
         "senders": ["hi@manual.example.com"],
         "unsub": {"url": "https://manual.example.com/unsub", "automatic": False}},
    ],
}

UNSUB_SKIPPED: dict[str, Any] = {
    "skipped": True,
    "plan": "C:/Users/test/plan.json",
    "declined": 2,
}

UNSUB_SENT: dict[str, Any] = {
    "run": "20261101-101000",
    "results": [
        {"status": "sent", "mode": "one-click", "target": "https://news.example.com/u/1",
         "code": 200, "note": "", "manual_url": None},
        {"status": "sent", "mode": "mailto", "target": "mailto:unsub@shop.example.com",
         "code": None, "note": "", "manual_url": None},
    ],
    "manual": UNSUB_PREVIEW["manual"],
}

RULES_SAVED: dict[str, Any] = {
    "format": "gmail",
    "path": "C:/Users/test/gmail-filters.xml",
    "content": None,
    "filters": 3,
    "source": "journal",
}

RULES_EMPTY: dict[str, Any] = {
    "format": "gmail",
    "path": None,
    "content": None,
    "filters": 0,
    "source": "journal",
    "message": (
        "No moved senders recorded yet; journals from CleanYourMail 1.x "
        "do not include senders."
    ),
}

DOCTOR_GRAPH_OK: dict[str, Any] = {
    "ok": True,
    "transport": "graph",
    "cache": {"messages": 0, "mailboxes": []},
    "scopes": ["Mail.ReadWrite", "User.Read"],
    "mail_send": False,
}

#: ``connect outlook --no-wait --json``: one compact JSON Lines object.
CONNECT_NO_WAIT = json.dumps(
    {
        "provider": "microsoft",
        "email": "me@hotmail.com",
        "verification_uri": "https://microsoft.com/devicelogin",
        "user_code": "ABCD1234",
        "expires_in": 900,
        "pending": "C:/Users/test/oauth/pending.json",
        "next": "connect outlook --wait",
    },
    ensure_ascii=False,
) + "\n"

#: ``connect outlook --wait --json`` when the organization has not approved the app.
CONNECT_WAIT_CONSENT = json.dumps(
    {
        "error": (
            "Your organization has not approved CleanYourMail. Forward this to your "
            "IT team: approve the app with ID `11111111-2222-3333-4444-555555555555` "
            "and the delegated permissions Mail.ReadWrite (and Mail.Send) "
            "\u2014 Entra admin center \u2192 Enterprise applications."
        ),
        "code": "consent_blocked",
    },
    ensure_ascii=False,
) + "\n"

JOURNAL_RUNS: dict[str, Any] = {
    "runs": [
        {"run": "20261101-100600", "ts": "2026-11-01T10:06:00Z", "ops": 2, "messages": 19,
         "unsubs": 0, "account": "me@gmail.com"},
        {"run": "20261030-090000", "ts": "2026-10-30T09:00:00Z", "ops": 1, "messages": 5,
         "unsubs": 1, "account": "me@gmail.com"},
    ]
}
