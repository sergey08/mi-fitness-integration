"""Full simulated config-flow tests.

Regression for beta.1/beta.2 in real use: submitting the country step
showed Home Assistant's generic "Unknown error occurred". Root cause,
reproduced against HA 2026.12.4 source: ``hass.async_create_task``
takes a coroutine, but the flow passed it the Future returned by
``async_add_executor_job``, raising ``TypeError: a coroutine was
expected, got <Future ...>`` after a successful login start. That
exception escaped every try block in the flow.

The fake hass below mirrors HA 2026.12 semantics: async_create_task
builds an asyncio.Task from its argument (rejecting Futures), and
async_add_executor_job returns a Future.
"""

import asyncio
import importlib.util
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components/mi_fitness_sergey08"


def _load_config_flow():
    vol = types.ModuleType("voluptuous")

    class Schema:
        def __init__(self, schema):
            self.schema = schema

        def __call__(self, value):
            return value

    class Optional:
        def __init__(self, key, default=None):
            self.schema = key
            self.default = default

        def __hash__(self):
            return hash(self.schema)

    vol.Schema = Schema
    vol.Optional = Optional

    selmod = types.ModuleType("homeassistant.helpers.selector")

    class QrCodeSelectorConfig:
        def __init__(self, data=None, scale=None, error_correction_level=None):
            self.data = data
            self.scale = scale
            self.error_correction_level = error_correction_level

    class QrCodeSelector:
        def __init__(self, config=None):
            self.config = config

    class QrErrorCorrectionLevel:
        QUARTILE = "quartile"

    selmod.QrCodeSelector = QrCodeSelector
    selmod.QrCodeSelectorConfig = QrCodeSelectorConfig
    selmod.QrErrorCorrectionLevel = QrErrorCorrectionLevel

    ce = types.ModuleType("homeassistant.config_entries")
    cvmod = types.ModuleType("homeassistant.helpers.config_validation")
    cvmod.string = str

    class ConfigFlow:
        def __init_subclass__(cls, domain=None):
            pass

        def async_show_form(self, **kw):
            return {"type": "form", **kw}

        def async_show_progress(self, **kw):
            return {"type": "show_progress", **kw}

        def async_show_progress_done(self, **kw):
            return {"type": "show_progress_done", **kw}

        def async_create_entry(self, **kw):
            return {"type": "create_entry", **kw}

        def async_abort(self, **kw):
            return {"type": "abort", **kw}

        async def async_set_unique_id(self, uid):
            self._uid = uid

        def _abort_if_unique_id_configured(self):
            pass

        def _abort_if_unique_id_mismatch(self, reason="unique_id_mismatch"):
            # HA compares against the reauth entry's unique_id.
            entry = getattr(self, "_reauth_entry", None)
            if entry is not None and entry.unique_id != self._uid:
                raise AbortFlow(reason)

    class AbortFlow(Exception):
        def __init__(self, reason):
            super().__init__(reason)
            self.reason = reason

    ConfigFlow.AbortFlow = AbortFlow
    ce.ConfigFlow = ConfigFlow
    ce.ConfigFlowResult = dict

    saved = {
        name: sys.modules.get(name)
        for name in (
            "voluptuous",
            "homeassistant",
            "homeassistant.config_entries",
            "homeassistant.helpers",
            "homeassistant.helpers.config_validation",
            "homeassistant.helpers.selector",
            "comp",
            "comp.config_flow",
        )
    }
    sys.modules["voluptuous"] = vol
    sys.modules["homeassistant"] = types.ModuleType("homeassistant")
    sys.modules["homeassistant.config_entries"] = ce
    sys.modules["homeassistant.helpers"] = types.ModuleType("homeassistant.helpers")
    sys.modules["homeassistant.helpers.config_validation"] = cvmod
    sys.modules["homeassistant.helpers.selector"] = selmod
    pkg = types.ModuleType("comp")
    pkg.__path__ = [str(COMPONENT)]
    sys.modules["comp"] = pkg
    try:
        spec = importlib.util.spec_from_file_location(
            "comp.config_flow", COMPONENT / "config_flow.py"
        )
        module = importlib.util.module_from_spec(spec)
        sys.modules["comp.config_flow"] = module
        spec.loader.exec_module(module)
    finally:
        for name, old in saved.items():
            if old is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = old
    return module


class FakeHass:
    """HA 2026.12 semantics for the two calls the flow uses."""

    def async_create_task(self, target, name=None, eager_start=True):
        # create_eager_task: asyncio.Task rejects non-coroutines.
        return asyncio.Task(target)

    def async_add_executor_job(self, target, *args):
        return asyncio.get_running_loop().run_in_executor(None, target, *args)


class FakeChallenge:
    login_url = "https://example.invalid/longPolling/login"
    qr_payload = "https://example.invalid/pass/qr/login"


class FakeSession:
    user_id = "123"


class ConfigFlowTest(unittest.TestCase):
    def setUp(self):
        self.cf = _load_config_flow()

    def _flow(self, qr_login):
        self.cf.QrLogin = qr_login
        self.cf.session_to_dict = lambda s: {"user_id": s.user_id}
        flow = self.cf.MiFitnessConfigFlow()
        flow.hass = FakeHass()
        return flow

    def test_full_flow_creates_entry(self):
        class Qr:
            def start(self):
                return FakeChallenge()

            def wait(self, country=None):
                return FakeSession()

        async def run():
            flow = self._flow(Qr)
            result = await flow.async_step_user({"country": ""})
            # Scan form: QR selector carries qr_payload (the /pass/qr/login
            # approval URL), never the longPolling login_url.
            self.assertEqual(result["type"], "form")
            self.assertEqual(result["step_id"], "scan")
            qr_selector = list(result["data_schema"].schema.values())[0]
            self.assertEqual(
                qr_selector.config.data, "https://example.invalid/pass/qr/login"
            )
            self.assertEqual(
                result["description_placeholders"]["login_url"],
                "https://example.invalid/pass/qr/login",
            )
            progress = await flow.async_step_scan({})
            self.assertEqual(progress["type"], "show_progress")
            self.assertEqual(progress["progress_action"], "wait")
            await flow._task
            done = await flow.async_step_wait()
            self.assertEqual(done["type"], "show_progress_done")
            finish = await flow.async_step_finish()
            self.assertEqual(finish["type"], "create_entry")
            self.assertEqual(finish["data"]["session"], {"user_id": "123"})

        asyncio.run(run())

    def test_start_failure_shows_translated_error(self):
        class Qr:
            def start(self):
                raise RuntimeError("boom with ticket")

            def wait(self, country=None):  # pragma: no cover
                raise AssertionError

        async def run():
            flow = self._flow(Qr)
            result = await flow.async_step_user({"country": ""})
            self.assertEqual(result["type"], "form")
            self.assertEqual(result["errors"], {"base": "cannot_connect"})

        asyncio.run(run())

    def test_wait_failure_shows_translated_error(self):
        class Qr:
            def start(self):
                return FakeChallenge()

            def wait(self, country=None):
                raise TimeoutError

        async def run():
            flow = self._flow(Qr)
            result = await flow.async_step_user({"country": ""})
            self.assertEqual(result["type"], "form")
            self.assertEqual(result["step_id"], "scan")
            with self.assertRaises(TimeoutError):
                await flow._task
            finish = await flow.async_step_finish()
            self.assertEqual(finish["type"], "form")
            self.assertEqual(finish["errors"], {"base": "login_expired"})

        asyncio.run(run())

    def _reauth_flow(self, session_user_id, entry_unique_id):
        class Qr:
            def start(self):
                return FakeChallenge()

            def wait(self, country=None):
                session = FakeSession()
                session.user_id = session_user_id
                return session

        flow = self._flow(Qr)
        updated = {}
        entry = types.SimpleNamespace(
            unique_id=entry_unique_id, entry_id="entry-1", data={}
        )
        flow._reauth_entry = entry

        async def reload(entry_id):
            updated["reloaded"] = entry_id

        flow.hass.config_entries = types.SimpleNamespace(
            async_update_entry=lambda e, data: updated.update(data=data),
            async_reload=reload,
        )
        return flow, updated

    def test_reauth_same_account_succeeds(self):
        async def run():
            flow, updated = self._reauth_flow("123", "123")
            await flow.async_step_user({"country": ""})
            await flow._task
            finish = await flow.async_step_finish()
            self.assertEqual(finish["type"], "abort")
            self.assertEqual(finish["reason"], "reauth_successful")
            self.assertEqual(updated["reloaded"], "entry-1")

        asyncio.run(run())

    def test_reauth_wrong_account_aborts(self):
        async def run():
            flow, updated = self._reauth_flow("999", "123")
            await flow.async_step_user({"country": ""})
            await flow._task
            with self.assertRaises(Exception) as ctx:
                await flow.async_step_finish()
            self.assertEqual(ctx.exception.reason, "wrong_account")
            self.assertNotIn("data", updated)

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
