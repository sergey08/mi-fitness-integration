import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class TranslationsTest(unittest.TestCase):
    def test_audit(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/audit_translations.py")],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_steps_unit_is_translated_not_native(self):
        component = ROOT / "custom_components/mi_fitness_sergey08"
        expected = {
            "en": "steps", "es": "pasos", "de": "Schritte", "fr": "pas",
            "it": "passi", "nl": "stappen", "pt": "passos",
        }
        for lang, unit in expected.items():
            data = json.loads(
                (component / "translations" / f"{lang}.json").read_text()
            )
            self.assertEqual(
                data["entity"]["sensor"]["steps_today"]["unit_of_measurement"],
                unit,
                lang,
            )
        # A translated unit must not also set a native unit.
        self.assertNotIn('"steps"', (component / "sensor.py").read_text())


if __name__ == "__main__":
    unittest.main()
