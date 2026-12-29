# Adapted from Jenwein/mifit 0.4.1 (https://github.com/Jenwein/mifit),
# Copyright (c) 2026 Jenwein, used under the MIT License.
# See NOTICE in the repository root for the full attribution.
# Changes for Home Assistant: relative imports, no CLI/MCP/file session
# storage, stdlib HTTP transport injected by the integration.
"""Login session model and secure local token store.

``Session`` holds the credentials obtained from a Mi account login. Secret
fields are never rendered by ``repr``/``str`` so they cannot leak through logs,
tracebacks or debugger output. Persistence is a single JSON file written with
owner-only permissions where the OS supports POSIX modes.
"""

from __future__ import annotations

from dataclasses import MISSING, dataclass, field, fields


_REDACTED = "<redacted>"


@dataclass(repr=False)
class Session:
    """The credentials of one Mi account login.

    ``created_at`` is the **login** time (UTC ISO-8601 ``Z``); an automatic
    renewal keeps it. ``renewed_at`` is the time of the last automatic renewal
    (``None`` = never renewed). ``pass_token`` and ``device_id`` are what a
    renewal needs: the account's passToken and the random device id that was
    sent to the account service at login. Sessions saved before they existed
    have both empty and cannot be renewed.
    """

    user_id: str
    c_user_id: str
    service_token: str
    ssecurity: str
    region: str
    created_at: str
    extra_cookies: dict[str, str] = field(default_factory=dict)
    pass_token: str = ""
    device_id: str = ""
    renewed_at: str | None = None

    def is_valid(self) -> bool:
        """True iff the session carries both a service token and a user id."""
        return bool(self.service_token) and bool(self.user_id)

    def can_renew(self) -> bool:
        """True iff the session carries what an automatic renewal needs."""
        return bool(self.pass_token) and bool(self.user_id)

    def __repr__(self) -> str:
        # service_token / ssecurity / pass_token are secrets and device_id is
        # redacted too; extra_cookies may hold more credentials, so only its
        # cookie names are shown.
        return (
            f"{type(self).__name__}("
            f"user_id={self.user_id!r}, "
            f"c_user_id={self.c_user_id!r}, "
            f"service_token={_REDACTED}, "
            f"ssecurity={_REDACTED}, "
            f"pass_token={_REDACTED}, "
            f"device_id={_REDACTED}, "
            f"region={self.region!r}, "
            f"created_at={self.created_at!r}, "
            f"renewed_at={self.renewed_at!r}, "
            f"extra_cookies=<{len(self.extra_cookies)} cookies: "
            f"{sorted(self.extra_cookies)!r} values redacted>)"
        )


def session_to_dict(session: Session) -> dict:
    """Serialize a session for Home Assistant config-entry storage."""
    return {f.name: getattr(session, f.name) for f in fields(session)}


def session_from_dict(data: dict) -> Session:
    """Rebuild a session from config-entry storage; raises ValueError if bad."""
    if not isinstance(data, dict):
        raise ValueError("stored session is not an object")
    required = [
        f.name
        for f in fields(Session)
        if f.default is MISSING and f.default_factory is MISSING
    ]
    missing = [name for name in required if not data.get(name)]
    if missing:
        raise ValueError(f"stored session is missing field(s): {', '.join(missing)}")
    return Session(
        **{name: data[name] for name in required},
        extra_cookies=dict(data.get("extra_cookies") or {}),
        pass_token=data.get("pass_token") or "",
        device_id=data.get("device_id") or "",
        renewed_at=data.get("renewed_at") or None,
    )
