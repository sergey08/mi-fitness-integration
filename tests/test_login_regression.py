"""Regression tests for the v0.1.0-beta.1 sign-in failure.

Iván validated beta.1 in real use: submitting the country step showed
Home Assistant's generic "Unknown error occurred" instead of the
translated sign-in link. The progress step had no ``config.progress``
translation, the transport was urllib (the upstream library uses
requests), and only MiFitError/OSError were caught when starting the
login, so any other exception escaped to the generic banner.
"""

import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components/mi_fitness_sergey08"
LANGS = ["en", "es", "de", "fr", "it", "nl", "pt"]


class LoginRegressionTest(unittest.TestCase):
    def test_progress_translation_exists_in_every_language(self):
        for lang in LANGS:
            data = json.loads(
                (COMPONENT / f"translations/{lang}.json").read_text()
            )
            # beta.3 in real use: opening the longPolling login_url in a
            # browser without a Xiaomi session returned raw JSON (code
            # 70016). The scan step must carry the approval link
            # placeholder; the progress text no longer needs it.
            scan = data["config"]["step"]["scan"]["description"]
            self.assertIn("{login_url}", scan, lang)
            self.assertTrue(data["config"]["progress"]["wait"], lang)

    def test_default_transport_prefers_requests(self):
        src = (COMPONENT / "api/http_client.py").read_text()
        self.assertIn("class RequestsHttpClient", src)
        self.assertIn("def default_http_client", src)
        flow_and_client = (COMPONENT / "api/client.py").read_text()
        self.assertIn("default_http_client()", flow_and_client)
        self.assertNotIn("UrllibHttpClient()", flow_and_client)

    def test_config_flow_never_leaks_generic_error(self):
        src = (COMPONENT / "config_flow.py").read_text()
        # Starting and finishing the login catch broadly and answer
        # with translated error keys, never an uncaught exception.
        self.assertGreaterEqual(src.count("except Exception"), 2)
        self.assertIn('"base": "cannot_connect"', src)
        self.assertIn('"base": "unknown"', src)


if __name__ == "__main__":
    unittest.main()
