"""Reminder lead times as StudyAtrium stores them: a comma-separated string of minutes.

Pure and dependency-free so that the operator's fallback list (config), the per-user setting read
from the API (studylife_client) and the reminder loop all share one parser.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


def parse_leads(raw: object) -> tuple[int, ...]:
    """Lead times, largest first, deduplicated. Unparseable or negative entries are dropped
    rather than raising: one typo should cost the reminder it names, not the whole bot. Anything
    that is not a string (a missing or malformed field) counts as an empty list."""
    if not isinstance(raw, str):
        return ()
    leads = set()
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            value = int(part)
        except ValueError:
            continue
        if value >= 0:
            leads.add(value)
    return tuple(sorted(leads, reverse=True))


@dataclass(frozen=True)
class ReminderSettings:
    """One user's own reminder preferences (UserSettings.SessionReminderMinutes and
    SessionRemindersEnabled)."""

    leads: tuple[int, ...]
    enabled: bool

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> ReminderSettings:
        # A missing flag means "on", the default in StudyAtrium itself; only an explicit false
        # switches reminders off.
        enabled = payload.get("sessionRemindersEnabled") is not False
        return cls(leads=parse_leads(payload.get("sessionReminderMinutes")), enabled=enabled)

    @property
    def effective_leads(self) -> tuple[int, ...]:
        """What the loop should actually use: nothing at all when the user turned reminders off."""
        return self.leads if self.enabled else ()
