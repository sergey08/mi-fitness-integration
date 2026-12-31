"""Data coordinator: polls the Mi Fitness cloud every 20 minutes."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import AuthError, MiFitClient, session_from_dict, session_to_dict
from .api.errors import MiFitError
from .const import CONF_SESSION, DOMAIN, POLL_INTERVAL_MINUTES
from .data import map_data, stabilize_last_read

_LOGGER = logging.getLogger(__name__)


class MiFitnessCoordinator(DataUpdateCoordinator):
    """Fetch today's figures plus the latest secondary records."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=POLL_INTERVAL_MINUTES),
        )
        self.entry = entry
        self._client = MiFitClient(
            session_from_dict(entry.data[CONF_SESSION]),
            tz=dt_util.get_time_zone(hass.config.time_zone) or timezone.utc,
        )

    def _fetch(self) -> dict:
        """Blocking cloud reads; runs in the executor."""
        tz = dt_util.get_time_zone(self.hass.config.time_zone) or timezone.utc
        today = datetime.now(tz).date()
        yesterday = today - timedelta(days=1)
        month_ago = today - timedelta(days=30)
        client = self._client

        reads = {"ok": 0, "failed": 0}

        def records(call):
            try:
                result = call().records
            except AuthError:
                raise
            except (MiFitError, OSError) as err:
                _LOGGER.warning("Mi Fitness read failed: %s", type(err).__name__)
                reads["failed"] += 1
                return None
            reads["ok"] += 1
            return result

        start_epoch = int(
            datetime(today.year, today.month, today.day, tzinfo=tz).timestamp()
        )
        now_epoch = int(datetime.now(timezone.utc).timestamp())
        data = map_data(
            today=today.isoformat(),
            steps=records(lambda: client.steps(today, today)),
            consumption=records(lambda: client.consumption(today, today)),
            activity=records(lambda: client.activity_daily(today, today)),
            heart_rate_daily=records(
                lambda: client.heart_rate_daily(today, today)
            ),
            heart_rate_samples=records(
                lambda: client.heart_rate_samples(start_epoch, now_epoch)
            ),
            sleep=records(lambda: client.sleep(yesterday, today)),
            spo2=records(lambda: client.spo2_daily(yesterday, today)),
            stress=records(lambda: client.stress_daily(yesterday, today)),
            weight=records(lambda: client.weight(month_ago, today)),
            workouts=records(lambda: client.workouts(month_ago, today)),
            pai=records(lambda: client.pai(month_ago, today)),
            vo2max=records(lambda: client.vo2max(month_ago, today)),
            read_at=datetime.now(timezone.utc),
        )
        # No row for today yet (day change, before the first sync) is a
        # healthy entry with daily totals at zero, never a setup error:
        # those reads succeed and return empty lists. But when every
        # read failed (Xiaomi or the internet connection down), this is
        # an outage, not an empty day: raise so Home Assistant marks
        # the entities unavailable and retries setup instead of
        # succeeding with unknown values and a fresh "Last update".
        if reads["failed"] and not reads["ok"]:
            raise UpdateFailed("Could not reach the Mi Fitness cloud")
        return data

    async def _async_update_data(self) -> dict:
        try:
            data = await self.hass.async_add_executor_job(self._fetch)
        except AuthError as err:
            raise ConfigEntryAuthFailed(
                "Mi Fitness sign-in expired; sign in again"
            ) from err
        except UpdateFailed:
            raise
        except Exception as err:  # network and friends: plain message
            raise UpdateFailed("Could not reach the Mi Fitness cloud") from err
        # Persist a renewed session so restarts reuse it instead of
        # signing in again.
        data = stabilize_last_read(data, self.data)
        renewed = session_to_dict(self._client.session)
        if renewed != self.entry.data.get(CONF_SESSION):
            self.hass.config_entries.async_update_entry(
                self.entry, data={**self.entry.data, CONF_SESSION: renewed}
            )
        return data
