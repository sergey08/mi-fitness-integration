# Adapted from Jenwein/mifit 0.4.1 (https://github.com/Jenwein/mifit),
# Copyright (c) 2026 Jenwein, used under the MIT License.
# See NOTICE in the repository root for the full attribution.
# Slim facade for Home Assistant: session passed in/out as data, no file
# storage, no CLI/MCP, no workout detail downloads.
"""Synchronous Mi Fitness cloud client. Call it from an executor."""

from __future__ import annotations

from datetime import datetime, timedelta, tzinfo
from typing import Any

from .auth.qr import QrChallenge, exchange_sts, new_device_id, poll_qr_login, request_qr_login
from .region import SID
from .auth.account_region import with_account_region
from .auth.renew import renew_session
from .auth.session import Session
from .domains.activity_daily import fetch_activity_daily
from .domains.base import DomainResult
from .domains.consumption import fetch_consumption
from .domains.days import local_midnight
from .domains.heart_rate import fetch_heart_rate_window
from .domains.heart_rate_daily import fetch_heart_rate_daily
from .domains.sleep import fetch_sleep
from .domains.spo2_daily import fetch_spo2_daily
from .domains.steps import fetch_steps
from .domains.stress_daily import fetch_stress_daily
from .domains.vitality import fetch_pai, fetch_vo2max
from .domains.weight import fetch_weight
from .domains.workouts import fetch_workouts
from .errors import AuthError
from .http_client import default_http_client
from .transport import Transport


def _day_bounds(day, tz: tzinfo) -> tuple[int, int]:
    start = local_midnight(day, tz)
    return start, local_midnight(day + timedelta(days=1), tz) - 1


class MiFitClient:
    """Read one Mi Fitness account; renews the session once on a 401."""

    def __init__(self, session: Session, *, tz: tzinfo, http: Any = None) -> None:
        if session is None or not session.is_valid():
            raise AuthError("No valid Mi Fitness login session.")
        self._tz = tz
        self._http = http if http is not None else default_http_client()
        self._session = session
        self._transport = Transport(session, http=self._http, renew=self._renew)

    @property
    def session(self) -> Session:
        return self._session

    def _renew(self, old: Session) -> Session:
        new = renew_session(old, http=default_http_client())
        self._session = new
        return new

    def _range(self, start_day, end_day) -> tuple[int, int]:
        return _day_bounds(start_day, self._tz)[0], _day_bounds(end_day, self._tz)[1]

    def steps(self, start_day, end_day) -> DomainResult:
        s, e = self._range(start_day, end_day)
        return fetch_steps(self._transport, s, e, tz=self._tz)

    def consumption(self, start_day, end_day) -> DomainResult:
        s, e = self._range(start_day, end_day)
        return fetch_consumption(self._transport, s, e, tz=self._tz)

    def activity_daily(self, start_day, end_day) -> DomainResult:
        s, e = self._range(start_day, end_day)
        return fetch_activity_daily(self._transport, s, e, tz=self._tz)

    def heart_rate_daily(self, start_day, end_day) -> DomainResult:
        s, e = self._range(start_day, end_day)
        return fetch_heart_rate_daily(self._transport, s, e, tz=self._tz)

    def heart_rate_samples(self, start_epoch_s: int, end_epoch_s: int) -> DomainResult:
        return fetch_heart_rate_window(self._transport, start_epoch_s, end_epoch_s)

    def sleep(self, start_day, end_day) -> DomainResult:
        s, e = self._range(start_day, end_day)
        return fetch_sleep(self._transport, s, e, tz=self._tz)

    def spo2_daily(self, start_day, end_day) -> DomainResult:
        s, e = self._range(start_day, end_day)
        return fetch_spo2_daily(self._transport, s, e, tz=self._tz)

    def stress_daily(self, start_day, end_day) -> DomainResult:
        s, e = self._range(start_day, end_day)
        return fetch_stress_daily(self._transport, s, e, tz=self._tz)

    def weight(self, start_day, end_day) -> DomainResult:
        s, e = self._range(start_day, end_day)
        return fetch_weight(self._transport, s, e)

    def pai(self, start_day, end_day) -> DomainResult:
        s, e = self._range(start_day, end_day)
        return fetch_pai(self._transport, s, e)

    def vo2max(self, start_day, end_day) -> DomainResult:
        s, e = self._range(start_day, end_day)
        return fetch_vo2max(self._transport, s, e)

    def workouts(self, start_day, end_day) -> DomainResult:
        s, e = self._range(start_day, end_day)
        return fetch_workouts(self._transport, s, e)


class QrLogin:
    """One QR/link login attempt, split so a UI can show the link first."""

    def __init__(self, *, http: Any = None) -> None:
        self._http = http if http is not None else default_http_client()
        self._challenge: QrChallenge | None = None
        self._device_id = new_device_id()

    def start(self) -> QrChallenge:
        self._challenge = request_qr_login(
            self._http, SID, device_id=self._device_id
        )
        return self._challenge

    def wait(self, *, country: str | None = None) -> Session:
        """Block until the user approves; returns the regional session."""
        if self._challenge is None:
            raise AuthError("Login was not started.")
        result = poll_qr_login(self._challenge, self._http, device_id=self._device_id)
        session = exchange_sts(result, SID, self._http, device_id=self._device_id)
        return with_account_region(session, self._http, country=country)
