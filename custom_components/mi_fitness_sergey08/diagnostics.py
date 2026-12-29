"""Diagnostics with the session fully redacted."""

from __future__ import annotations

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN

TO_REDACT = {"session", "service_token", "ssecurity", "pass_token", "device_id", "extra_cookies"}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry):
    coordinator = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    data = coordinator.data if coordinator else None
    return {
        "entry": async_redact_data(dict(entry.data), TO_REDACT),
        "sensors": {
            key: (value.isoformat() if hasattr(value, "isoformat") else value)
            for key, value in (data or {}).items()
        },
    }
