"""Regression tests for the hacs/default review (PR #17689).

1. Renewal budget must be restored after a renewed request succeeds.
2. An outage (every read failing) must raise UpdateFailed, while a
   healthy empty day (day change) must not.
4. Reauth texts must point to Settings -> Xiaomi Account scanner,
   never to the Mi Fitness app, in every language.
(Point 3, reauth same account, is covered in test_config_flow.py.)
"""

import importlib
import json
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components/mi_fitness_sergey08"


def _load_api():
    pkg = types.ModuleType("mfcomp")
    pkg.__path__ = [str(COMPONENT)]
    sys.modules.setdefault("mfcomp", pkg)
    return importlib.import_module("mfcomp.api.transport")


class RenewalBudgetTest(unittest.TestCase):
    def test_budget_restored_after_renewed_success(self):
        transport_mod = _load_api()
        session_mod = importlib.import_module("mfcomp.api.auth.session")

        def make_session(token):
            return session_mod.Session(
                user_id="1", c_user_id="2", service_token=token,
                ssecurity="key", region="de",
                created_at="2026-12-31T00:00:00Z",
            )

        counter = {"n": 0}

        def renew(old):
            counter["n"] += 1
            return make_session(f"token-{counter['n']}")

        transport = transport_mod.Transport(
            make_session("token-0"), http=object(), delay_s=0,
            renew=renew, max_renewals=3,
        )
        responses = []
        for _ in range(5):  # five 401 -> renew -> success cycles
            responses.append(types.SimpleNamespace(status_code=401, text=""))
            responses.append(types.SimpleNamespace(status_code=200, text="x"))
        transport._send = lambda *a, **kw: (responses.pop(0), "nonce")
        original = transport_mod.decrypt_response_payload
        transport_mod.decrypt_response_payload = lambda *a: {"code": 0}
        try:
            for _ in range(5):
                self.assertEqual(
                    transport.get_json("data/x", {}), {"code": 0}
                )
        finally:
            transport_mod.decrypt_response_payload = original
        self.assertEqual(counter["n"], 5)


def _load_coordinator():
    # Minimal Home Assistant stubs, mirroring test_config_flow.py.
    ha = types.ModuleType("homeassistant")
    ce = types.ModuleType("homeassistant.config_entries")
    core = types.ModuleType("homeassistant.core")
    exc = types.ModuleType("homeassistant.exceptions")
    helpers = types.ModuleType("homeassistant.helpers")
    uc = types.ModuleType("homeassistant.helpers.update_coordinator")
    util = types.ModuleType("homeassistant.util")
    dtmod = types.ModuleType("homeassistant.util.dt")

    class ConfigEntryAuthFailed(Exception):
        pass

    class UpdateFailed(Exception):
        pass

    class DataUpdateCoordinator:
        def __init__(self, hass, logger, name=None, update_interval=None):
            self.hass = hass
            self.data = None

    ce.ConfigEntry = object
    core.HomeAssistant = object
    exc.ConfigEntryAuthFailed = ConfigEntryAuthFailed
    uc.DataUpdateCoordinator = DataUpdateCoordinator
    uc.UpdateFailed = UpdateFailed
    dtmod.get_time_zone = lambda name: None
    util.dt = dtmod
    helpers.update_coordinator = uc
    ha.config_entries = ce
    ha.core = core
    ha.exceptions = exc
    ha.helpers = helpers
    ha.util = util
    saved = {}
    for name, mod in {
        "homeassistant": ha,
        "homeassistant.config_entries": ce,
        "homeassistant.core": core,
        "homeassistant.exceptions": exc,
        "homeassistant.helpers": helpers,
        "homeassistant.helpers.update_coordinator": uc,
        "homeassistant.util": util,
        "homeassistant.util.dt": dtmod,
    }.items():
        saved[name] = sys.modules.get(name)
        sys.modules[name] = mod
    try:
        pkg = types.ModuleType("mfcomp2")
        pkg.__path__ = [str(COMPONENT)]
        sys.modules["mfcomp2"] = pkg
        module = importlib.import_module("mfcomp2.coordinator")
    finally:
        for name, old in saved.items():
            if old is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = old
    return module, UpdateFailed


class _Result:
    def __init__(self, records):
        self.records = records


class _FakeClient:
    """Every read either fails outright or returns an empty list."""

    def __init__(self, fail):
        self.fail = fail

    def __getattr__(self, name):
        def call(*args):
            if self.fail:
                raise OSError("network down")
            return _Result([])

        return call


class OutageTest(unittest.TestCase):
    def _coordinator(self, fail):
        module, update_failed = _load_coordinator()
        coord = module.MiFitnessCoordinator.__new__(
            module.MiFitnessCoordinator
        )
        coord.hass = types.SimpleNamespace(
            config=types.SimpleNamespace(time_zone="Europe/Madrid")
        )
        coord._client = _FakeClient(fail)
        return coord, update_failed

    def test_all_reads_failing_raises_update_failed(self):
        coord, update_failed = self._coordinator(fail=True)
        with self.assertRaises(update_failed):
            coord._fetch()

    def test_empty_day_is_healthy_with_zero_totals(self):
        coord, _ = self._coordinator(fail=False)
        data = coord._fetch()
        self.assertEqual(data["steps_today"], 0)


class ReauthTextTest(unittest.TestCase):
    def test_reauth_text_points_to_xiaomi_account_scanner(self):
        files = [COMPONENT / "strings.json"] + sorted(
            (COMPONENT / "translations").glob("*.json")
        )
        self.assertEqual(len(files), 8)  # strings + 7 languages
        for path in files:
            data = json.loads(path.read_text())
            desc = data["config"]["step"]["reauth_confirm"]["description"]
            self.assertIn("Xiaomi", desc, path.name)
            self.assertIn("wrong_account", data["config"]["abort"], path.name)
            # The old instruction told people to scan with the Mi
            # Fitness app, which cannot read the account code.
            self.assertNotIn("scan it with the Mi Fitness app", desc)
            self.assertNotIn("escanearlo con la aplicación Mi Fitness", desc)


if __name__ == "__main__":
    unittest.main()
