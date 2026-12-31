"""Config flow: approve a Xiaomi sign-in link, no password involved."""

from __future__ import annotations

import asyncio
import logging

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers import config_validation as cv, selector

from .api import QrLogin, session_to_dict
from .api.errors import ApiError, AuthError, MiFitError, RegionError
from .const import CONF_COUNTRY, CONF_SESSION, DOMAIN

_LOGGER = logging.getLogger(__name__)


class MiFitnessConfigFlow(ConfigFlow, domain=DOMAIN):
    """Sign in by approving a link on the phone."""

    VERSION = 1

    def __init__(self) -> None:
        self._country: str | None = None
        self._login: QrLogin | None = None
        self._login_url: str | None = None
        self._qr_payload: str | None = None
        self._task: asyncio.Task | None = None
        self._reauth_entry = None

    async def async_step_user(self, user_input=None) -> ConfigFlowResult:
        if user_input is not None:
            country = (user_input.get(CONF_COUNTRY) or "").strip().upper() or None
            self._country = country
            return await self._async_start_login()
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Optional(CONF_COUNTRY, default=""): cv.string}),
        )

    async def _async_start_login(self) -> ConfigFlowResult:
        self._login = QrLogin()
        try:
            challenge = await self.hass.async_add_executor_job(self._login.start)
        except Exception as err:  # noqa: BLE001 - never leak HA's generic error
            # Any failure starting the login (network, Xiaomi refusing,
            # unexpected payload) becomes a clear translated message.
            # Only the exception type is logged: messages can carry the
            # one-time login ticket.
            _LOGGER.warning(
                "Mi Fitness sign-in could not start (%s)", type(err).__name__
            )
            return self.async_show_form(
                step_id="user",
                data_schema=vol.Schema(
                    {vol.Optional(CONF_COUNTRY, default=""): cv.string}
                ),
                errors={"base": "cannot_connect"},
            )
        # qr_payload is the /pass/qr/login URL meant to be scanned (or
        # opened) for approval; login_url is the longPolling endpoint,
        # which answers raw JSON (code 70016) in a browser without a
        # Xiaomi session, as seen in real use on beta.3.
        self._login_url = challenge.qr_payload
        self._qr_payload = challenge.qr_payload
        try:
            # async_create_task takes a coroutine, not the Future that
            # async_add_executor_job returns: passing the Future raises
            # TypeError ("a coroutine was expected, got <Future ...>"),
            # which escaped the flow and HA showed its generic
            # "Unknown error occurred" (beta.1 and beta.2 in real use).
            self._task = self.hass.async_create_task(self._async_wait_login())
            return await self.async_step_scan()
        except Exception as err:  # noqa: BLE001 - never leak HA's generic error
            _LOGGER.warning(
                "Mi Fitness sign-in could not start (%s)", type(err).__name__
            )
            return self.async_show_form(
                step_id="user",
                data_schema=vol.Schema(
                    {vol.Optional(CONF_COUNTRY, default=""): cv.string}
                ),
                errors={"base": "cannot_connect"},
            )

    async def _async_wait_login(self):
        """Wait for approval in the executor, as a coroutine for the task."""
        return await self.hass.async_add_executor_job(
            lambda: self._login.wait(country=self._country)
        )

    async def async_step_scan(self, user_input=None) -> ConfigFlowResult:
        """Show the QR code and the approval link; submit once approved."""
        if self._task is None:
            return await self.async_step_user()
        if user_input is not None:
            return await self.async_step_wait()
        return self.async_show_form(
            step_id="scan",
            data_schema=vol.Schema(
                {
                    vol.Optional("qr"): selector.QrCodeSelector(
                        config=selector.QrCodeSelectorConfig(
                            data=self._qr_payload or "",
                            scale=6,
                            error_correction_level=(
                                selector.QrErrorCorrectionLevel.QUARTILE
                            ),
                        )
                    )
                }
            ),
            description_placeholders={"login_url": self._login_url or ""},
        )

    async def async_step_wait(self, user_input=None) -> ConfigFlowResult:
        if self._task is None:
            return await self.async_step_user()
        if not self._task.done():
            return self.async_show_progress(
                step_id="wait",
                progress_action="wait",
                progress_task=self._task,
                description_placeholders={"login_url": self._login_url or ""},
            )
        return self.async_show_progress_done(next_step_id="finish")

    async def async_step_finish(self, user_input=None) -> ConfigFlowResult:
        if self._task is None:
            return await self.async_step_user()
        try:
            session = self._task.result()
        except (TimeoutError, OSError):
            return self.async_show_form(
                step_id="user",
                data_schema=vol.Schema(
                    {vol.Optional(CONF_COUNTRY, default=""): cv.string}
                ),
                errors={"base": "login_expired"},
            )
        except (AuthError, ApiError):
            return self.async_show_form(
                step_id="user",
                data_schema=vol.Schema(
                    {vol.Optional(CONF_COUNTRY, default=""): cv.string}
                ),
                errors={"base": "login_rejected"},
            )
        except Exception as err:  # noqa: BLE001 - never leak HA's generic error
            _LOGGER.warning(
                "Mi Fitness sign-in failed (%s)", type(err).__name__
            )
            return self.async_show_form(
                step_id="user",
                data_schema=vol.Schema(
                    {vol.Optional(CONF_COUNTRY, default=""): cv.string}
                ),
                errors={"base": "unknown"},
            )
        data = {
            CONF_SESSION: session_to_dict(session),
            CONF_COUNTRY: self._country or "",
        }
        await self.async_set_unique_id(session.user_id)
        if self._reauth_entry is not None:
            # Reauth must stay on the same Xiaomi account: approving
            # with another family member's phone must not put their
            # health data into this entry.
            self._abort_if_unique_id_mismatch(reason="wrong_account")
            self.hass.config_entries.async_update_entry(
                self._reauth_entry, data={**self._reauth_entry.data, **data}
            )
            await self.hass.config_entries.async_reload(self._reauth_entry.entry_id)
            return self.async_abort(reason="reauth_successful")
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title="Mi Fitness", data=data)

    async def async_step_reauth(self, entry_data) -> ConfigFlowResult:
        self._reauth_entry = self.hass.config_entries.async_get_entry(
            self.context["entry_id"]
        )
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None) -> ConfigFlowResult:
        if user_input is not None:
            return await self._async_start_login()
        return self.async_show_form(step_id="reauth_confirm", data_schema=vol.Schema({}))
